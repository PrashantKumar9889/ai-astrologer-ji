@echo off
setlocal
set "BIND_HOST=127.0.0.1"
if /I "%~1"=="--lan" set "BIND_HOST=0.0.0.0"
echo ============================================
echo   JyotishAI - Vedic Astrology ^& Numerology
echo ============================================
echo.

where python >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found in your PATH!
    echo Please install Python 3.10+ from https://python.org and ensure "Add Python to PATH" is checked.
    pause
    exit /b 1
)

cd /d "%~dp0\backend"
if errorlevel 1 (
    echo [ERROR] Could not locate the backend folder.
    pause
    exit /b 1
)

echo [1/3] Checking environment configuration...
if not exist .env (
    echo Creating .env from template...
    copy .env.example .env
    if errorlevel 1 (
        echo [ERROR] Could not create backend\.env from .env.example.
        pause
        exit /b 1
    )
    python -c "import secrets; from pathlib import Path; p=Path('.env'); value=p.read_text(encoding='utf-8'); p.write_text(value.replace('SECRET_KEY=', 'SECRET_KEY='+secrets.token_urlsafe(48)), encoding='utf-8')"
    if errorlevel 1 (
        echo [ERROR] Could not generate a secure JWT secret.
        pause
        exit /b 1
    )
    echo.
    echo NOTE: Default free AI model is enabled. You can add your OpenRouter API key in backend\.env
    echo.
)

echo [2/3] Checking dependencies...
python -c "import main" >nul 2>&1
if %errorlevel% neq 0 (
    echo Missing dependencies detected. Installing requirements...
    python -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install dependencies.
        pause
        exit /b 1
    )
    python -c "import main" >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] The backend still cannot start after dependency installation.
        echo Run this command from the backend folder to see the full error:
        echo python -c "import main"
        pause
        exit /b 1
    )
)

echo [3/3] Starting JyotishAI Server...
echo ============================================
echo   Web App:  http://127.0.0.1:8000
echo   API Docs: http://127.0.0.1:8000/docs
echo ============================================
if "%BIND_HOST%"=="0.0.0.0" (
    echo   LAN mode enabled for a trusted private network only.
    echo   Do not expose this development server to the public internet.
)
echo.

python -c "import json,urllib.request; d=json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health',timeout=2)); raise SystemExit(0 if d.get('app')=='JyotishAI' else 1)" >nul 2>&1
if not errorlevel 1 goto :open_app

python -c "import socket; s=socket.socket(); s.bind(('127.0.0.1',8000)); s.close()" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Port 8000 is already being used by another application.
    echo Close the other app or change its port, then run start.bat again.
    pause
    exit /b 1
)

start "JyotishAI Server" /D "%~dp0\backend" cmd /k "python -m uvicorn main:app --host %BIND_HOST% --port 8000 --reload"

for /l %%i in (1,1,30) do (
    python -c "import json,urllib.request; d=json.load(urllib.request.urlopen('http://127.0.0.1:8000/api/v1/health',timeout=2)); raise SystemExit(0 if d.get('app')=='JyotishAI' else 1)" >nul 2>&1
    if not errorlevel 1 goto :open_app
    timeout /t 1 /nobreak >nul
)

echo [ERROR] JyotishAI did not become ready within 30 seconds.
echo Check the JyotishAI Server window for the startup error.
pause
exit /b 1

:open_app
echo JyotishAI is ready. Opening the web app...
start "" "http://127.0.0.1:8000"
pause
exit /b 0
