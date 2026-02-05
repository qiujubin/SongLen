# Project Structure

## Root Directory
```
├── backend/           # FastAPI backend application
├── frontend/          # Vue 3 frontend application
├── static/            # Shared static files directory
├── .env               # Environment variables
├── PROJECT_DOCS.md    # Comprehensive project documentation
└── .kiro/             # Kiro IDE configuration and steering
```

## Backend Structure (`backend/`)
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI app, routes, CORS, static files
│   ├── models.py      # SQLAlchemy models (Playlist, Score)
│   ├── schemas.py     # Pydantic models for API serialization
│   └── database.py    # Database connection and session management
├── static/            # File uploads storage
│   ├── audios/        # Audio files (.mp3, .m4a)
│   ├── covers/        # Cover images
│   └── sheets/        # Sheet music files
├── requirements.txt   # Python dependencies
├── migrate_db.py      # Database migration script
└── migrate_sync.py    # Sync data migration script
```

## Frontend Structure (`frontend/`)
```
frontend/
├── src/
│   ├── components/    # Reusable Vue components
│   ├── views/         # Page-level components
│   │   ├── Home.vue   # Playlist view with score grid
│   │   ├── Detail.vue # Core practice interface with audio player
│   │   └── Edit.vue   # Score editing form
│   ├── stores/        # Pinia state management
│   │   └── playlist.js # Playlist and score state
│   ├── router/        # Vue Router configuration
│   ├── api.js         # Axios HTTP client setup
│   ├── main.js        # App initialization
│   └── App.vue        # Root component with sidebar navigation
├── public/            # Static assets
├── package.json       # Node.js dependencies and scripts
└── vite.config.js     # Vite build configuration
```

## Key Architectural Decisions

- **Monorepo Structure**: Frontend and backend in separate directories with shared static files
- **File Organization**: UUID-based file naming prevents conflicts, organized by type in subdirectories
- **Component Hierarchy**: `Detail.vue` contains the core practice functionality with custom jianpu renderer
- **State Management**: Centralized playlist/score state in Pinia store, accessed across components
- **API Integration**: RESTful endpoints with multipart form data for file uploads
