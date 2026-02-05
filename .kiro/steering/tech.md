# Technology Stack

## Backend
- **Framework**: FastAPI with Python
- **Database**: PostgreSQL with SQLAlchemy ORM
- **File Handling**: Static file serving with multipart uploads
- **Dependencies**:
  - `uvicorn` (ASGI server)
  - `python-multipart` (file uploads)
  - `aiofiles` (async file operations)
  - `pydantic` (data validation)
  - `python-dotenv` (environment variables)
  - `psycopg2-binary` (PostgreSQL driver)

## Frontend
- **Framework**: Vue 3 with Composition API (Script Setup syntax)
- **UI Library**: Element Plus with auto-import
- **Build Tool**: Vite
- **State Management**: Pinia
- **HTTP Client**: Axios
- **Styling**: Scoped CSS with SASS support
- **Routing**: Vue Router 4

## Development Setup

### 一键启动 (推荐)
```bash
# Windows 一键启动脚本
start_songlen.bat    # 自动创建conda环境、安装依赖、启动服务并打开浏览器
stop_songlen.bat     # 停止所有服务
```

### 手动启动
#### Backend Commands
```bash
cd backend
conda activate songlen  # 或创建新环境: conda create -n songlen python=3.11
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Commands
```bash
cd frontend
npm install
npm run dev    # Development server (port 4123)
npm run build  # Production build
npm run preview # Preview production build
```

## Architecture Patterns
- **API Design**: RESTful endpoints with FastAPI automatic documentation
- **File Storage**: UUID-based filenames in organized subdirectories (`static/audios/`, `static/covers/`, `static/sheets/`)
- **Data Models**: SQLAlchemy models with Pydantic schemas for API serialization
- **Frontend Structure**: Component-based architecture with centralized state management
