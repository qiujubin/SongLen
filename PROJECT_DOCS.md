# Songlen Project Documentation

## Project Overview
Songlen is a web-based sheet music and audio practice companion designed for musicians. It allows users to manage their collection of scores (Jianpu/Numbered Notation), bind audio tracks to specific lines of the sheet music, and practice with advanced playback controls.

## Features

### 1. Score Management
- **Playlists**: Organize scores into custom playlists.
- **Formats**: Supports both Image-based sheets (JPG/PNG) and Text-based Jianpu (Markdown-like).
- **Metadata**: Track Singer, Composer, Lyricist, Transcriber, and detailed notes.

### 2. Intelligent Jianpu Renderer (Text Mode)
- **Automatic Formatting**: Parses plain text numbers (1-7) into styled notation.
- **Key Signature Detection**:
  - Automatically detects `1=#` (Sharp key) or `1=C` (Normal key) in the first line.
  - **Color Coding**:
    - **Normal Mode**: Regular notes are black, sharps (`#`) are blue.
    - **Sharp Mode**: Regular notes are blue, flats (`b`) are black.
- **Octave Indicators**:
  - `(1)` renders as low octave (dot below).
  - `[1]` renders as high octave (dot above).
- **Clean Display**: Automatically hides accidental characters (`#`, `b`) from view while retaining their color logic.
- **Auto-Layout**: Centered lines with auto-scrolling to keep the active line in view.

### 3. Advanced Practice Player
- **Multi-Track Support**: Switch between Original (原曲), Backing (伴奏), and Instrument (示范) tracks.
- **Synchronization (Binding)**:
  - Bind audio timestamps (Start/End) to each line of the sheet music.
  - **Import Sync**: Copy sync data from one track to another.
  - **Visual Tracking**: Active line is highlighted, enlarged, and bolded.
- **Playback Controls**:
  - **Speed Control**: 0.5x to 1.5x playback rate.
  - **Volume Control**: Integrated volume slider.
  - **A-B Loop**: Set custom loop points.
  - **Segment Playback**: Click any line to play just that segment (stops automatically at the end).
  - **Keyboard Shortcuts**:
    - `Space`: Play / Pause
    - `Arrow Left/Right`: Seek -5s / +5s
    - `Arrow Up/Down`: Volume +10% / -10%
    - `M`: Toggle Metronome
- **Interlude Management**:
  - **Detection**: Automatically identifies gaps >10s as interludes (Intro, Middle, Outro).
  - **Auto-Skip**: Option to automatically skip interludes (jumps to 3s before next section).
  - **Manual Skip**: "Skip Immediately" button appears during interludes.
  - **Countdown**: Dynamic 3-2-1 visual countdown for Intros (gaps > 3s) and Interludes (gaps > 10s).
- **Metronome**:
  - Built-in synthesizer-based metronome.
  - Adjustable BPM (30-240).

## Directory Structure

### Root Directory
- `PROJECT_DOCS.md`: This documentation file.
- `seed.py`: Script to seed the database with initial data.

### Backend (`backend/`)
FastAPI application serving the REST API and static files.
- `app/`: Main application package.
    - `main.py`: API routes, static file serving (handled `api.defaults.baseURL` dynamic resolution).
    - `models.py`: SQLAlchemy models (Playlist, Score, Sync Data).
    - `schemas.py`: Pydantic models.
- `static/`: Media storage.

### Frontend (`frontend/`)
Vue 3 + Element Plus application.
- `src/views/Detail.vue`: Core component containing:
    - `renderJianpu`: Custom parser for notation.
    - `checkInterlude`: Logic for gap detection.
    - `checkLoop`: Main playback loop watcher.
    - `startMetronome`: Web Audio API oscillator logic.
    - `handleKeydown`: Keyboard shortcut handler.

## Technical Details
- **Frontend**: Vue 3 (Script Setup), Element Plus, Axios.
- **Backend**: FastAPI, SQLite (via SQLAlchemy).
- **State Management**: Pinia (for Playlists).
- **Styling**: Scoped CSS with dynamic class bindings for player states.
