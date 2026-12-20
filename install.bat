@echo off
echo ============================================
echo   JyotishAI - Install Dependencies
echo ============================================
echo.

cd /d "%~dp0\backend"

echo Installing Python dependencies...
pip install -r requirements.txt

echo.
echo Installation complete!
echo Now run start.bat to launch the app.
pause
