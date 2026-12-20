@echo off
echo ============================================
echo   JyotishAI - Go Live (Cloudflare Tunnel)
echo ============================================
echo.

where cloudflared >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] cloudflared is not found in PATH!
    echo Please run: winget install --id Cloudflare.cloudflared
    pause
    exit /b 1
)

echo [1/2] Starting JyotishAI Backend on port 8000...
start "JyotishAI Backend" cmd /k "cd /d "%~dp0\backend" && python -m uvicorn main:app --host 0.0.0.0 --port 8000"

timeout /t 4 /nobreak >nul

echo [2/2] Starting Cloudflare Tunnel...
echo Look for your live https://....trycloudflare.com URL below!
echo Keep both windows open to stay live.
echo.

cloudflared tunnel --url http://localhost:8000
pause
