# Songlen Project Documentation

## Project Overview
Songlen is a local sheet music and practice audio management system designed for instrument enthusiasts.

## Directory Structure

### Root Directory
- `.gitignore`: Specifies intentionally untracked files to ignore.
- `PROJECT_DOCS.md`: This documentation file.
- `seed.py`: Script to seed the database with initial data.

### Backend (`backend/`)
FastAPI application serving the REST API and static files.

- `requirements.txt`: Python dependencies.
- `.env`: Environment variables (Database credentials, etc.). **[NOT COMMITTED]**
- `app/`: Main application package.
    - `main.py`: Application entry point, API routes, and file handling logic.
    - `models.py`: SQLAlchemy database models (Playlist, Score).
    - `schemas.py`: Pydantic models for request/response validation.
    - `database.py`: Database connection and session management.
- `static/`: Stores uploaded files (covers, sheets, audios). **[NOT COMMITTED]**

### Frontend (`frontend/`)
Vue 3 application using Vite and Element Plus.

- `package.json`: Node.js dependencies and scripts.
- `vite.config.js`: Vite configuration (auto-imports, proxy, etc.).
- `src/`: Source code.
    - `main.js`: Application entry point (mounts Vue, Pinia, Router).
    - `App.vue`: Root component (Layout, Sidebar, Global Dialogs).
    - `api.js`: Axios instance for API requests.
    - `router/`: Routing configuration.
        - `index.js`: Route definitions.
    - `stores/`: Pinia state management.
        - `playlist.js`: Manages playlist state and logic.
    - `views/`: Page components.
        - `Home.vue`: Playlist view with score grid.
        - `Detail.vue`: Score detail view with sheet music and player.
        - `Edit.vue`: Score creation and editing form.
