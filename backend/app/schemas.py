from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

# Playlist Schemas
class PlaylistBase(BaseModel):
    name: str
    is_default: bool = False

class PlaylistCreate(PlaylistBase):
    pass

class Playlist(PlaylistBase):
    id: int

    class Config:
        orm_mode = True

class PlaylistUpdate(BaseModel):
    name: str

class BatchDeleteRequest(BaseModel):
    score_ids: List[int]

class BatchMoveRequest(BaseModel):
    score_ids: List[int]
    target_playlist_id: int

# Score Schemas
class ScoreBase(BaseModel):
    title: str
    notes: Optional[str] = None
    singer: Optional[str] = None
    composer: Optional[str] = None
    lyricist: Optional[str] = None
    transcriber: Optional[str] = None
    playlist_id: int
    sheet_type: str = "file"
    sheet_text: Optional[str] = None

class ScoreCreate(ScoreBase):
    # Files will be handled separately in the endpoint
    pass

class ScoreSyncUpdate(BaseModel):
    sync_original: Optional[List[Dict[str, Any]]] = None
    sync_backing: Optional[List[Dict[str, Any]]] = None
    sync_instrument: Optional[List[Dict[str, Any]]] = None

class Score(ScoreBase):
    id: int
    cover_path: Optional[str] = None
    sheet_path: Optional[str] = None
    sheet_type: str
    sheet_text: Optional[str] = None
    audio_backing_path: Optional[str] = None
    audio_instrument_path: Optional[str] = None
    audio_original_path: Optional[str] = None
    
    sync_backing: Optional[List[Dict[str, Any]]] = None
    sync_instrument: Optional[List[Dict[str, Any]]] = None
    sync_original: Optional[List[Dict[str, Any]]] = None
    
    view_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
