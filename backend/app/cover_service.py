"""
封面服务模块 - 处理音乐封面的搜索和下载
"""
import os
import uuid
import requests
from typing import Dict, List


# 网易云音乐API配置
NETEASE_SEARCH_URL = "https://music.163.com/api/search/get/web"
NETEASE_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Referer': 'https://music.163.com/'
}
REQUEST_TIMEOUT = 10


def search_netease_cover(song_name: str) -> Dict:
    """
    搜索网易云音乐封面

    Args:
        song_name: 歌曲名称

    Returns:
        包含搜索结果的字典，格式：
        {
            "success": bool,
            "results": List[Dict],  # 歌曲信息列表
            "message": str,
            "has_covers": bool
        }
    """
    try:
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

        print(f"[DEBUG] 搜索歌曲: {song_name}")
        response = requests.get(NETEASE_SEARCH_URL, params=params, headers=NETEASE_HEADERS, timeout=REQUEST_TIMEOUT)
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

                    # 获取封面URL
                    cover_url = _get_song_cover_url(song_id)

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


def _get_song_cover_url(song_id: str) -> str:
    """
    获取歌曲封面URL（内部辅助函数）

    Args:
        song_id: 歌曲ID

    Returns:
        封面URL字符串，如果获取失败则返回空字符串
    """
    if not song_id:
        return ''

    try:
        detail_url = f"https://music.163.com/api/song/detail/?id={song_id}&ids=[{song_id}]"
        detail_response = requests.get(detail_url, headers=NETEASE_HEADERS, timeout=REQUEST_TIMEOUT)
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
                    print(f"[DEBUG] 获取到封面URL: {pic_url}")
                    return pic_url
                else:
                    print(f"[DEBUG] 歌曲详情API未返回封面URL")
        return ''
    except Exception as e:
        print(f"[DEBUG] 获取歌曲详情失败: {str(e)}")
        return ''


def download_cover_from_url(cover_url: str, static_dir: str) -> Dict:
    """
    从URL下载封面图片到本地

    Args:
        cover_url: 封面图片URL
        static_dir: 静态文件根目录路径

    Returns:
        包含下载结果的字典，格式：
        {
            "success": bool,
            "cover_path": str,  # 相对路径，如 "covers/xxx.jpg"
            "message": str      # 错误消息（仅在失败时）
        }
    """
    try:
        print(f"[DEBUG] 接收到封面URL: {cover_url}")

        if not cover_url or cover_url.strip() == '':
            return {"success": False, "message": "该歌曲没有可用的封面图片"}

        print(f"[DEBUG] 开始下载图片: {cover_url}")
        response = requests.get(cover_url, headers=NETEASE_HEADERS, timeout=30)
        print(f"[DEBUG] 图片请求状态码: {response.status_code}")

        if response.status_code == 200:
            # 检查响应内容类型
            content_type = response.headers.get('content-type', '')
            print(f"[DEBUG] 响应内容类型: {content_type}")

            if not content_type.startswith('image/'):
                print(f"[DEBUG] 响应不是图片类型: {content_type}")
                return {"success": False, "message": "获取的内容不是有效的图片"}

            # 创建covers目录
            covers_dir = os.path.join(static_dir, "covers")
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


def debug_netease_search(song_name: str) -> Dict:
    """
    调试网易云音乐搜索API，查看原始数据结构

    Args:
        song_name: 歌曲名称

    Returns:
        原始API响应数据或错误信息
    """
    try:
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

        response = requests.get(NETEASE_SEARCH_URL, params=params, headers=NETEASE_HEADERS, timeout=REQUEST_TIMEOUT)

        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"HTTP {response.status_code}"}

    except Exception as e:
        return {"error": str(e)}
