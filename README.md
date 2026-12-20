# 🔱 AI Astrologer JI

**Live Public URL:** https://aiastrologerji.com

**AI Astrologer JI** is a free, unlimited Vedic Astrology, Numerology, and AI Consultation web and mobile app. Users enter their birth details (date, time, and city) to generate their Kundli and Numerology chart, and then chat with an empathetic AI astrologer in **English or Hindi**.

---

## 🔄 How the App Works (Simple Flow)

```mermaid
flowchart TB
    A["1. User opens aiastrologerji.com"] --> B["2. Enters Birth Details<br/>(Name, Date, Time & City)"]
    B --> C["3. App calculates Kundli & Numerology"]
    C --> D["4. User opens AI Astrologer JI Chat"]
    D --> E["5. App combines:<br/>• User's Question<br/>• Last 10 Chat Messages<br/>• Kundli & Numerology Chart"]
    E --> F["6. Sent to AI Model (Gemma 4)"]
    F --> G["7. Warm, Human-Like Answer<br/>in English or Hindi"]
```

1. **Open the Website**: You visit `https://aiastrologerji.com` on your phone or computer (connected securely to the server via Cloudflare Tunnel).
2. **Enter Birth Details**: You enter your name, date of birth, time, and birth city.
3. **Chart Calculation**: The backend calculates your Vedic Kundli (planets, Moon sign, Lagna, Dasha) and Numerology report.
4. **AI Chat**: When you ask a question, the app sends your question, your last 10 chat messages, and your chart to the AI model (`google/gemma-4-26b-a4b-it:free` via OpenRouter) to give a warm, personal, and hopeful answer.

---

## 🐍 Python Libraries Used

- **FastAPI** — Runs the backend web server and handles all requests from the website and mobile app.
- **Uvicorn** — The fast server engine that keeps FastAPI running.
- **PyEphem (`ephem`)** — Calculates accurate planetary positions, Moon sign, Sun sign, Lagna, and Daily Panchang from your birth date, time, and location.
- **SQLAlchemy** & **aiosqlite** — Saves user sessions and chat history (up to 10 messages per session) in a lightweight local database (`jyotishai.db`).
- **HTTPX** — Connects the backend to the AI model (OpenRouter / Gemma 4) to get answers.
- **Pydantic** & **python-dotenv** — Loads settings and API keys safely from `.env` and validates incoming data.
- **python-jose** & **passlib** — Creates secure guest session tokens so users can chat without logging in.
- **DeepEval** — Used for testing what exact data and chart context is sent to the AI before it replies.
