from sqlalchemy import String, Boolean, Text, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from .database import Base
from typing import Optional, List, Dict, Any
from datetime import datetime

class Playlist(Base):
    __tablename__ = "playlists"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String, index=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

    scores: Mapped[list["Score"]] = relationship("Score", back_populates="playlist")

class Score(Base):
    __tablename__ = "scores"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    playlist_id: Mapped[int] = mapped_column(ForeignKey("playlists.id"))
    
    # Basic Info
    title: Mapped[str] = mapped_column(String, index=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # File Paths
    cover_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    sheet_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # New Sheet Content
    sheet_type: Mapped[str] = mapped_column(String, default="file") # 'file' or 'text'
    sheet_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # People
    singer: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    composer: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    lyricist: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    transcriber: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    
    # Audio Paths
    audio_backing_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    audio_instrument_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    audio_original_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    
    # Sync Data
    sync_backing: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    sync_instrument: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    sync_original: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    
    # Stats
    view_count: Mapped[int] = mapped_column(default=0)
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    playlist: Mapped["Playlist"] = relationship("Playlist", back_populates="scores")
