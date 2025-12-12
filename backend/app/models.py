from sqlalchemy import Column, Integer, String, Boolean, Text, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

class Playlist(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    is_default = Column(Boolean, default=False)

    scores = relationship("Score", back_populates="playlist")

class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    playlist_id = Column(Integer, ForeignKey("playlists.id"))
    
    # Basic Info
    title = Column(String, index=True)
    notes = Column(Text, nullable=True)
    
    # File Paths
    cover_path = Column(String(500), nullable=True)
    sheet_path = Column(String(500), nullable=True)
    
    # People
    singer = Column(String, nullable=True)
    composer = Column(String, nullable=True)
    lyricist = Column(String, nullable=True)
    transcriber = Column(String, nullable=True)
    
    # Audio Paths
    audio_backing_path = Column(String(500), nullable=True)
    audio_instrument_path = Column(String(500), nullable=True)
    audio_original_path = Column(String(500), nullable=True)
    
    # Stats
    view_count = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), server_default=func.now())

    playlist = relationship("Playlist", back_populates="scores")
