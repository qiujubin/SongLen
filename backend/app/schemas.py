from pydantic import BaseModel
from typing import Optional, List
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

# Score Schemas
class ScoreBase(BaseModel):
    title: str
    notes: Optional[str] = None
    singer: Optional[str] = None
    composer: Optional[str] = None
    lyricist: Optional[str] = None
    transcriber: Optional[str] = None
    playlist_id: int

class ScoreCreate(ScoreBase):
    # Files will be handled separately in the endpoint
    pass

class Score(ScoreBase):
    id: int
    cover_path: Optional[str] = None
    sheet_path: Optional[str] = None
    audio_backing_path: Optional[str] = None
    audio_instrument_path: Optional[str] = None
    audio_original_path: Optional[str] = None
    view_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
