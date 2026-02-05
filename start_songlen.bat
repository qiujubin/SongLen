@echo off
chcp 65001 >nul 2>&1
title Songlen Startup

echo ========================================
echo    Songlen Music Practice Companion
echo ========================================
echo.

:: Check if conda is installed
where conda >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Conda not found. Please install Anaconda or Miniconda first.
    pause
    exit /b 1
)

:: Check PostgreSQL service
echo [INFO] Checking PostgreSQL service...
sc query postgresql-x64-14 | findstr "RUNNING" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Starting PostgreSQL service...
    net start postgresql-x64-14 >nul 2>&1
    if %errorlevel% neq 0 (
        echo [WARN] Could not start PostgreSQL service automatically.
        echo        Please ensure PostgreSQL is installed and start it manually.
        echo.
    ) else (
        echo [OK] PostgreSQL service started successfully.
    )
) else (
    echo [OK] PostgreSQL service is already running.
)

:: Check if songlen environment exists
echo [INFO] Checking conda environment...
conda info --envs | findstr "songlen" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Creating songlen conda environment...
    conda create -n songlen python=3.11 -y >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to create conda environment.
        pause
        exit /b 1
    )
    echo [OK] Conda environment created successfully.
) else (
    echo [OK] Songlen environment already exists.
)

:: Activate environment and install backend dependencies
echo [INFO] Installing backend dependencies...
call conda activate songlen
cd /d "%~dp0backend"
pip install -r requirements.txt >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install backend dependencies.
    pause
    exit /b 1
)
echo [OK] Backend dependencies installed.

:: Check Node.js
cd /d "%~dp0frontend"
where node >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js not found. Please install Node.js first.
    pause
    exit /b 1
)

:: Install frontend dependencies
echo [INFO] Installing frontend dependencies...
if not exist "node_modules" (
    npm install >nul 2>&1
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install frontend dependencies.
        pause
        exit /b 1
    )
    echo [OK] Frontend dependencies installed.
) else (
    echo [OK] Frontend dependencies already exist.
)

:: Initialize database
echo [INFO] Initializing database...
cd /d "%~dp0"
python init_db.py
if %errorlevel% neq 0 (
    echo [WARN] Database initialization failed. Please check PostgreSQL configuration.
    echo        Continuing with service startup...
)

:: Start backend service (background)
echo [INFO] Starting backend service...
cd /d "%~dp0backend"
start /b cmd /c "call conda activate songlen && uvicorn app.main:app --host 0.0.0.0 --port 8000 >nul 2>&1"

:: Wait for backend to start
timeout /t 5 >nul

:: Start frontend service (background)
echo [INFO] Starting frontend service...
cd /d "%~dp0frontend"
start /b cmd /c "npm run dev >nul 2>&1"

:: Wait for frontend to start
echo [INFO] Waiting for services to start...
timeout /t 8 >nul

:: Open browser
echo [INFO] Opening browser...
start http://localhost:4123

echo.
echo ========================================
echo    Songlen Started Successfully!
echo    Frontend: http://localhost:4123
echo    Backend API: http://localhost:8000
echo    API Docs: http://localhost:8000/docs
echo    Database: PostgreSQL (localhost:5432)
echo ========================================
echo.
echo Tips:
echo    - Closing this window will stop all services
echo    - Press any key to exit and stop services
echo    - If you encounter database connection issues, check PostgreSQL service
echo.

:: Wait for user input to keep window open
pause >nul

:: Cleanup processes
echo [INFO] Stopping services...
taskkill /f /im "uvicorn.exe" >nul 2>&1
taskkill /f /im "node.exe" >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000"') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":4123"') do taskkill /f /pid %%a >nul 2>&1

echo [OK] Services stopped.
timeout /t 2 >nul
