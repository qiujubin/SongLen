from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import shutil
import os
import uuid
import requests
import re
from . import models, schemas, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Songlen API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static Files
STATIC_DIR = "static"
if not os.path.exists(STATIC_DIR):
    os.makedirs(STATIC_DIR)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

def save_upload_file(upload_file: Optional[UploadFile], sub_dir: str) -> Optional[str]:
    if not upload_file or not upload_file.filename:
        return None

    # Create sub_dir if not exists
    target_dir = os.path.join(STATIC_DIR, sub_dir)
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)

    # Generate unique filename
    file_ext = os.path.splitext(upload_file.filename)[1]
    filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(target_dir, filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)

    # Return relative path for URL
    return f"{sub_dir}/{filename}"


def validate_and_normalize_cover_path(cover_path: str) -> str:
    """
    Validate and normalize cover path for consistency
    Requirements: 5.1, 5.3
    """
    if not cover_path or not cover_path.strip():
        raise HTTPException(status_code=400, detail="封面路径不能为空")

    # Normalize path separators and remove leading/trailing whitespace
    normalized_path = cover_path.strip().replace("\\", "/")

    # Ensure path doesn't start with slash (should be relative)
    if normalized_path.startswith("/"):
        normalized_path = normalized_path[1:]

    # Validate path format - should be in covers/ directory
    if not normalized_path.startswith("covers/"):
        # If it's just a filename, prepend covers/
        if "/" not in normalized_path:
            normalized_path = f"covers/{normalized_path}"
        else:
            raise HTTPException(status_code=400, detail="封面路径格式无效，应该在 covers/ 目录下")

    # Validate file extension
    valid_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
    file_ext = os.path.splitext(normalized_path)[1].lower()
    if file_ext not in valid_extensions:
        raise HTTPException(status_code=400, detail=f"不支持的封面文件格式，支持的格式: {', '.join(valid_extensions)}")

    return normalized_path


def check_cover_file_exists(cover_path: str) -> bool:
    """
    Check if cover file exists in the static directory
    Requirements: 5.1
    """
    if not cover_path:
        return False

    full_path = os.path.join(STATIC_DIR, cover_path)
    return os.path.exists(full_path) and os.path.isfile(full_path)

# Playlists
@app.get("/playlists", response_model=List[schemas.Playlist])
def read_playlists(skip: int = 0, limit: int = 100, db: Session = Depends(database.get_db)):
    playlists = db.query(models.Playlist).offset(skip).limit(limit).all()
    return playlists

@app.post("/playlists", response_model=schemas.Playlist)
def create_playlist(playlist: schemas.PlaylistCreate, db: Session = Depends(database.get_db)):
    db_playlist = models.Playlist(name=playlist.name, is_default=playlist.is_default)
    db.add(db_playlist)
    db.commit()
    db.refresh(db_playlist)
    return db_playlist

@app.delete("/playlists/{id}")
def delete_playlist(id: int, db: Session = Depends(database.get_db)):
    playlist = db.query(models.Playlist).filter(models.Playlist.id == id).first()
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")

    if playlist.is_default:
        raise HTTPException(status_code=400, detail="Cannot delete default playlist")

    # Find default playlist to move scores to
    # Logic: The default playlist with the largest ID (as per requirement)
    default_playlist = db.query(models.Playlist).filter(models.Playlist.is_default == True).order_by(models.Playlist.id.desc()).first()

    if not default_playlist:
        # If no default playlist exists, create one? Or prevent deletion?
        # Requirement says "ID 最大的 is_default=TRUE 的歌单为默认歌单"
        # If none exists, we might need to create one or error out.
        # Let's create one if not exists for safety, or just fail.
        # Better to fail and ask user to create one, or just create a fallback.
        # Let's create a fallback.
        default_playlist = models.Playlist(name="默认歌单", is_default=True)
        db.add(default_playlist)
        db.commit()
        db.refresh(default_playlist)

    # Move scores
    scores = db.query(models.Score).filter(models.Score.playlist_id == id).all()
    for score in scores:
        score.playlist_id = default_playlist.id

    db.delete(playlist)
    db.commit()
    return {"ok": True}

@app.put("/playlists/{id}", response_model=schemas.Playlist)
def update_playlist(id: int, playlist_update: schemas.PlaylistUpdate, db: Session = Depends(database.get_db)):
    playlist = db.query(models.Playlist).filter(models.Playlist.id == id).first()
    if not playlist:
        raise HTTPException(status_code=404, detail="Playlist not found")

    playlist.name = playlist_update.name
    db.commit()
    db.refresh(playlist)
    return playlist

# Scores
@app.get("/scores/playlist/{playlist_id}", response_model=List[schemas.Score])
def read_scores_by_playlist(playlist_id: int, db: Session = Depends(database.get_db)):
    scores = db.query(models.Score).filter(models.Score.playlist_id == playlist_id).all()
    return scores

@app.post("/scores", response_model=schemas.Score)
def create_score(
    title: str = Form(...),
    playlist_id: int = Form(...),
    notes: Optional[str] = Form(None),
    singer: Optional[str] = Form(None),
    composer: Optional[str] = Form(None),
    lyricist: Optional[str] = Form(None),
    transcriber: Optional[str] = Form(None),
    sheet_type: str = Form("file"),
    sheet_text: Optional[str] = Form(None),
    cover_file: Optional[UploadFile] = File(None),
    cover_path: Optional[str] = Form(None),  # 新增：支持直接传递封面路径
    sheet_file: Optional[UploadFile] = File(None),
    audio_backing_file: Optional[UploadFile] = File(None),
    audio_instrument_file: Optional[UploadFile] = File(None),
    audio_original_file: Optional[UploadFile] = File(None),
    audio_backing_url: Optional[str] = Form(None),
    audio_instrument_url: Optional[str] = Form(None),
    audio_original_url: Optional[str] = Form(None),
    db: Session = Depends(database.get_db)
):
    print(f"[DEBUG] 创建歌曲 - 接收到的参数:")
    print(f"[DEBUG] title: {title}")
    print(f"[DEBUG] cover_file: {cover_file}")
    print(f"[DEBUG] cover_path: {cover_path}")
    print(f"[DEBUG] cover_path type: {type(cover_path)}")
    print(f"[DEBUG] cover_path repr: {repr(cover_path)}")

    # Handle files
    final_cover_path = save_upload_file(cover_file, "covers")
    print(f"[DEBUG] 上传文件处理结果: {final_cover_path}")

    # 如果没有上传文件但有封面路径，使用传递的路径
    print(f"[DEBUG] 检查条件: not final_cover_path = {not final_cover_path}, cover_path = {bool(cover_path)}")
    if not final_cover_path and cover_path:
        print(f"[DEBUG] 进入封面路径处理逻辑")
        try:
            # Validate and normalize the cover path
            normalized_cover_path = validate_and_normalize_cover_path(cover_path)
            final_cover_path = normalized_cover_path
            print(f"[DEBUG] 使用传递的封面路径: {final_cover_path}")
        except HTTPException as e:
            print(f"[DEBUG] 封面路径验证失败: {e.detail}")
            raise e
    else:
        print(f"[DEBUG] 跳过封面路径处理: final_cover_path={final_cover_path}, cover_path={cover_path}")

    sheet_path = save_upload_file(sheet_file, "sheets")

    # Handle audio paths (File > URL)
    audio_backing_path = save_upload_file(audio_backing_file, "audios")
    if not audio_backing_path and audio_backing_url:
        audio_backing_path = audio_backing_url

    audio_instrument_path = save_upload_file(audio_instrument_file, "audios")
    if not audio_instrument_path and audio_instrument_url:
        audio_instrument_path = audio_instrument_url

    audio_original_path = save_upload_file(audio_original_file, "audios")
    if not audio_original_path and audio_original_url:
        audio_original_path = audio_original_url

    print(f"[DEBUG] 最终封面路径: {final_cover_path}")

    db_score = models.Score(
        title=title,
        playlist_id=playlist_id,
        notes=notes,
        singer=singer,
        composer=composer,
        lyricist=lyricist,
        transcriber=transcriber,
        sheet_type=sheet_type,
        sheet_text=sheet_text,
        cover_path=final_cover_path,
        sheet_path=sheet_path,
        audio_backing_path=audio_backing_path,
        audio_instrument_path=audio_instrument_path,
        audio_original_path=audio_original_path
    )
    db.add(db_score)
    db.commit()
    db.refresh(db_score)

    print(f"[DEBUG] 保存后的封面路径: {db_score.cover_path}")
    return db_score

@app.post("/scores/batch/delete")
def batch_delete_scores(request: schemas.BatchDeleteRequest, db: Session = Depends(database.get_db)):
    if not request.score_ids:
        return {"ok": True, "count": 0}

    # Delete scores
    # Use synchronize_session=False for efficiency
    count = db.query(models.Score).filter(models.Score.id.in_(request.score_ids)).delete(synchronize_session=False)
    db.commit()
    return {"ok": True, "count": count}

@app.post("/scores/batch/move")
def batch_move_scores(request: schemas.BatchMoveRequest, db: Session = Depends(database.get_db)):
    if not request.score_ids:
        return {"ok": True, "count": 0}

    # Check target playlist exists
    target_playlist = db.query(models.Playlist).filter(models.Playlist.id == request.target_playlist_id).first()
    if not target_playlist:
        raise HTTPException(status_code=404, detail="Target playlist not found")

    # Update scores
    count = db.query(models.Score).filter(models.Score.id.in_(request.score_ids)).update({models.Score.playlist_id: request.target_playlist_id}, synchronize_session=False)
    db.commit()
    return {"ok": True, "count": count}

@app.get("/scores/{id}", response_model=schemas.Score)
def read_score(id: int, db: Session = Depends(database.get_db)):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")
    return score

@app.put("/scores/{id}", response_model=schemas.Score)
def update_score(
    id: int,
    title: Optional[str] = Form(None),
    playlist_id: Optional[int] = Form(None),
    notes: Optional[str] = Form(None),
    singer: Optional[str] = Form(None),
    composer: Optional[str] = Form(None),
    lyricist: Optional[str] = Form(None),
    transcriber: Optional[str] = Form(None),
    sheet_type: Optional[str] = Form(None),
    sheet_text: Optional[str] = Form(None),
    cover_file: Optional[UploadFile] = File(None),
    cover_path: Optional[str] = Form(None),  # 新增：支持直接传递封面路径
    sheet_file: Optional[UploadFile] = File(None),
    audio_backing_file: Optional[UploadFile] = File(None),
    audio_instrument_file: Optional[UploadFile] = File(None),
    audio_original_file: Optional[UploadFile] = File(None),
    audio_backing_url: Optional[str] = Form(None),
    audio_instrument_url: Optional[str] = Form(None),
    audio_original_url: Optional[str] = Form(None),
    db: Session = Depends(database.get_db)
):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")

    if title: score.title = title
    if playlist_id: score.playlist_id = playlist_id
    if notes: score.notes = notes
    if singer: score.singer = singer
    if composer: score.composer = composer
    if lyricist: score.lyricist = lyricist
    if transcriber: score.transcriber = transcriber
    if sheet_type: score.sheet_type = sheet_type
    if sheet_text is not None: score.sheet_text = sheet_text # Allow empty string

    # 处理封面：优先使用上传的文件，其次使用传递的路径
    if cover_file:
        score.cover_path = save_upload_file(cover_file, "covers")
    elif cover_path is not None:
        try:
            # Validate and normalize the cover path
            normalized_cover_path = validate_and_normalize_cover_path(cover_path)
            score.cover_path = normalized_cover_path
        except HTTPException as e:
            raise e

    if sheet_file: score.sheet_path = save_upload_file(sheet_file, "sheets")

    # Audio updates: File > URL > Existing
    if audio_backing_file:
        score.audio_backing_path = save_upload_file(audio_backing_file, "audios")
    elif audio_backing_url is not None:
        score.audio_backing_path = audio_backing_url

    if audio_instrument_file:
        score.audio_instrument_path = save_upload_file(audio_instrument_file, "audios")
    elif audio_instrument_url is not None:
        score.audio_instrument_path = audio_instrument_url

    if audio_original_file:
        score.audio_original_path = save_upload_file(audio_original_file, "audios")
    elif audio_original_url is not None:
        score.audio_original_path = audio_original_url

    db.commit()
    db.refresh(score)
    return score

@app.put("/scores/{id}/sync", response_model=schemas.Score)
def update_score_sync(id: int, sync_data: schemas.ScoreSyncUpdate, db: Session = Depends(database.get_db)):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")

    if sync_data.sync_original is not None: score.sync_original = sync_data.sync_original
    if sync_data.sync_backing is not None: score.sync_backing = sync_data.sync_backing
    if sync_data.sync_instrument is not None: score.sync_instrument = sync_data.sync_instrument

    db.commit()
    db.refresh(score)
    return score

@app.delete("/scores/{id}")
def delete_score(id: int, db: Session = Depends(database.get_db)):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")

    # Optionally delete files from disk?
    # For now, let's keep them or implement cleanup later.

    db.delete(score)
    db.commit()
    return {"ok": True}

@app.post("/scores/{id}/view")
def increment_view_count(id: int, db: Session = Depends(database.get_db)):
    score = db.query(models.Score).filter(models.Score.id == id).first()
    if not score:
        raise HTTPException(status_code=404, detail="Score not found")

    score.view_count += 1
    # 手动触发updated_at更新，确保"最近点击"排序正确工作
    from datetime import datetime
    score.updated_at = datetime.now()
    db.commit()
    return {"ok": True}

@app.get("/test/version")
def test_version():
    """测试版本 - 验证代码更新"""
    return {"version": "debug_cover_path_v4", "timestamp": "2026-02-05"}

@app.get("/search/netease-cover")
def search_netease_cover(song_name: str):
    """搜索网易云音乐封面"""
    try:
        # 网易云音乐搜索API (使用公开的搜索接口)
        search_url = "https://music.163.com/api/search/get/web"
        params = {
            'csrf_token': '',
            'hlpretag': '<span class="s-fc7">',
            'hlposttag': '</span>',
            'limit': 5,
            'offset': 0,
            's': song_name,
            'type': 1,
            'total': True
        }

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://music.163.com/'
        }

        print(f"[DEBUG] 搜索歌曲: {song_name}")
        response = requests.get(search_url, params=params, headers=headers, timeout=10)
        print(f"[DEBUG] 搜索API状态码: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            print(f"[DEBUG] API响应数据结构: {list(data.keys()) if data else 'None'}")

            if data.get('result') and data['result'].get('songs'):
                songs = data['result']['songs']
                print(f"[DEBUG] 找到 {len(songs)} 首歌曲")
                results = []

                for i, song in enumerate(songs[:3]):  # 只返回前3个结果
                    song_id = song.get('id', '')
                    song_name_result = song.get('name', '')
                    album = song.get('album', {})

                    print(f"[DEBUG] 歌曲 {i+1}: {song_name_result} (ID: {song_id})")

                    # 使用歌曲详情API获取封面
                    cover_url = ''
                    if song_id:
                        try:
                            detail_url = f"https://music.163.com/api/song/detail/?id={song_id}&ids=[{song_id}]"
                            detail_response = requests.get(detail_url, headers=headers, timeout=10)
                            print(f"[DEBUG] 歌曲详情API状态码: {detail_response.status_code}")

                            if detail_response.status_code == 200:
                                detail_data = detail_response.json()
                                detail_songs = detail_data.get('songs', [])
                                if detail_songs:
                                    detail_album = detail_songs[0].get('album', {})
                                    pic_url = detail_album.get('picUrl', '')
                                    if pic_url:
                                        # 处理图片URL，移除参数获取原图，并确保使用HTTPS
                                        pic_url = pic_url.split('?')[0]
                                        if pic_url.startswith('http://'):
                                            pic_url = pic_url.replace('http://', 'https://')
                                        cover_url = pic_url
                                        print(f"[DEBUG] 获取到封面URL: {cover_url}")
                                    else:
                                        print(f"[DEBUG] 歌曲详情API未返回封面URL")
                        except Exception as e:
                            print(f"[DEBUG] 获取歌曲详情失败: {str(e)}")

                    # 添加结果
                    if song_name_result:
                        song_info = {
                            'song_name': song_name_result,
                            'artist': ', '.join([artist.get('name', '') for artist in song.get('artists', [])]),
                            'album': album.get('name', ''),
                            'cover_url': cover_url,
                            'song_id': song_id,
                            'album_id': album.get('id', ''),
                            'netease_url': f"https://music.163.com/#/song?id={song_id}" if song_id else ''
                        }
                        results.append(song_info)

                print(f"[DEBUG] 返回 {len(results)} 个结果")

                # 统计有效封面数量
                valid_covers = [r for r in results if r['cover_url']]
                if len(valid_covers) > 0:
                    message = f"找到 {len(results)} 首相关歌曲，其中 {len(valid_covers)} 首有封面图片。"
                else:
                    message = f"找到 {len(results)} 首相关歌曲，但未能获取到封面图片。您可以手动输入封面URL。"

                return {
                    "success": True,
                    "results": results,
                    "message": message,
                    "has_covers": len(valid_covers) > 0
                }
            else:
                print("[DEBUG] API响应中没有找到歌曲数据")
                return {"success": False, "message": "未找到相关歌曲"}
        else:
            print(f"[DEBUG] 搜索API请求失败，状态码: {response.status_code}")
            return {"success": False, "message": "搜索请求失败"}

    except requests.RequestException as e:
        print(f"[DEBUG] 网络请求异常: {str(e)}")
        return {"success": False, "message": f"网络请求错误: {str(e)}"}
    except Exception as e:
        print(f"[DEBUG] 其他异常: {str(e)}")
        return {"success": False, "message": f"搜索失败: {str(e)}"}

@app.get("/debug/netease-search")
def debug_netease_search(song_name: str):
    """调试网易云音乐搜索API，查看原始数据结构"""
    try:
        search_url = "https://music.163.com/api/search/get/web"
        params = {
            'csrf_token': '',
            'hlpretag': '<span class="s-fc7">',
            'hlposttag': '</span>',
            'limit': 1,
            'offset': 0,
            's': song_name,
            'type': 1,
            'total': True
        }

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://music.163.com/'
        }

        response = requests.get(search_url, params=params, headers=headers, timeout=10)

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"error": str(e)}

@app.post("/download-cover")
def download_cover(request: dict):
    """下载网易云音乐封面到本地"""
    try:
        cover_url = request.get('cover_url')
        print(f"[DEBUG] 接收到封面URL: {cover_url}")

        if not cover_url or cover_url.strip() == '':
            return {"success": False, "message": "该歌曲没有可用的封面图片"}

        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': 'https://music.163.com/'
        }

        print(f"[DEBUG] 开始下载图片: {cover_url}")
        response = requests.get(cover_url, headers=headers, timeout=30)
        print(f"[DEBUG] 图片请求状态码: {response.status_code}")

        if response.status_code == 200:
            # 检查响应内容类型
            content_type = response.headers.get('content-type', '')
            print(f"[DEBUG] 响应内容类型: {content_type}")

            if not content_type.startswith('image/'):
                print(f"[DEBUG] 响应不是图片类型: {content_type}")
                return {"success": False, "message": "获取的内容不是有效的图片"}

            # 创建covers目录
            covers_dir = os.path.join(STATIC_DIR, "covers")
            if not os.path.exists(covers_dir):
                os.makedirs(covers_dir)
                print(f"[DEBUG] 创建目录: {covers_dir}")

            # 生成唯一文件名
            file_ext = ".jpg"  # 网易云的图片通常是jpg格式
            filename = f"{uuid.uuid4()}{file_ext}"
            file_path = os.path.join(covers_dir, filename)
            print(f"[DEBUG] 保存文件路径: {file_path}")

            # 保存文件
            with open(file_path, "wb") as f:
                f.write(response.content)

            print(f"[DEBUG] 文件保存成功，大小: {len(response.content)} bytes")

            # 返回相对路径
            result = {"success": True, "cover_path": f"covers/{filename}"}
            print(f"[DEBUG] 返回结果: {result}")
            return result
        else:
            print(f"[DEBUG] 图片下载失败，状态码: {response.status_code}")
            return {"success": False, "message": f"下载图片失败，状态码: {response.status_code}"}

    except requests.RequestException as e:
        print(f"[DEBUG] 网络请求异常: {str(e)}")

        # 提供更具体的错误消息
        error_message = "下载失败，请稍后重试"

        if isinstance(e, requests.exceptions.Timeout):
            error_message = "下载超时，请稍后重试"
        elif isinstance(e, requests.exceptions.ConnectionError):
            error_message = "网络连接失败，请检查网络连接"
        elif isinstance(e, requests.exceptions.HTTPError):
            error_message = "封面资源访问失败，请尝试其他封面"
        elif isinstance(e, requests.exceptions.RequestException):
            error_message = "网络请求失败，请稍后重试"

        return {"success": False, "message": error_message}
    except OSError as e:
        print(f"[DEBUG] 文件系统错误: {str(e)}")
        return {"success": False, "message": "文件保存失败，请检查磁盘空间"}
    except Exception as e:
        print(f"[DEBUG] 其他异常: {str(e)}")
        return {"success": False, "message": "保存失败，请稍后重试"}


