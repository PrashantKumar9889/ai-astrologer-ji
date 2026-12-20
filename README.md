# 🔱 AI Astrologer JI

**AI Astrologer JI** is a Vedic Astrology, Numerology, and AI Consultation web & mobile application built with **FastAPI**, **PyEphem / Swiss Ephemeris**, **OpenRouter AI**, and **Flutter**.

---

## ✨ Features

- **Vedic Kundli Generator**: Calculates Lagna (Ascendant), Moon & Sun signs, Nakshatras, planetary positions, 12 houses, and Vimshottari Dasha.
- **Numerology Report**: Life Path, Destiny, Soul Urge, Personality, Birthday, and Power numbers with lucky colors and gemstones.
- **Daily Panchang**: Tithi, Nakshatra, Yoga, Karana, and Vara.
- **Free Unlimited AI Chat**: Empathetic, human-like astrology consultations in **English & Hindi** grounded in the user's Kundli and Numerology chart (maintains up to 10 messages of chat history per session).
- **Kundli-First Flow**: Ensures users enter their birth details (DOB, time, and birthplace) before starting AI chat.
- **Flutter Client**: Cross-platform Android & Web app in `flutter_app/`.
- **DeepEval Testing**: Prompt preview endpoint (`/api/v1/chat/preview-prompt`) and 10 golden test cases (`backend/test_deepeval_golden.py`).

---

## 🚀 Quick Start (Windows)

1. **Install dependencies**:
   ```bat
   install.bat
   ```
2. **Configure environment**:
   - Copy `backend\.env.example` to `backend\.env` and add your `OPENROUTER_API_KEY`.
3. **Run locally**:
   ```bat
   start.bat
   ```
   - Web App: `http://localhost:8000`
   - API Docs: `http://localhost:8000/docs`

---

## 🌐 Go Live on the Internet

- **Self-host from PC (Cloudflare Tunnel)**:
  Run `go_live.bat` (or `cloudflared tunnel --url http://localhost:8000`).
- **Docker / Render.com**:
  Includes `Dockerfile` and `render.yaml` for 1-click cloud deployment.

---

## 🧪 Running Tests

From `backend/`:
```powershell
python test_deepeval_input.py
python test_deepeval_golden.py
```
