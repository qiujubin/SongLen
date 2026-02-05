@echo off
chcp 65001 >nul 2>&1
title Stop Songlen Services

echo [INFO] Stopping Songlen services...

:: Stop related processes
taskkill /f /im "uvicorn.exe" >nul 2>&1
taskkill /f /im "node.exe" >nul 2>&1

:: Stop processes by port
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":8000"') do taskkill /f /pid %%a >nul 2>&1
for /f "tokens=5" %%a in ('netstat -aon ^| findstr ":4123"') do taskkill /f /pid %%a >nul 2>&1

echo [OK] Songlen services stopped.
timeout /t 2 >nul
