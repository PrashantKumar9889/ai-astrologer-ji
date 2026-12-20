@echo off
cd /d "D:\Projects\Astrology App\backend"
start "AI Astrologer JI Backend" /min "C:\Users\dell\AppData\Local\Programs\Python\Python313\python.exe" -m uvicorn main:app --host 0.0.0.0 --port 8000

timeout /t 4 /nobreak >nul

"C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://localhost:8000 run jyotishai
