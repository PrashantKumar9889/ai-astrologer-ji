# 🔱 JyotishAI - AI Vedic Astrology & Numerology App

> *ज्योतिष का ज्ञान, AI की शक्ति*

A locally hosted astrology and numerology app with a FastAPI backend and web UI. Kundli and numerology calculations run locally. **AI chat sends your message and any supplied birth-chart or numerology context to OpenRouter**; do not use AI chat with information you do not want sent to that provider.

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🌐 Vedic Kundli | PyEphem calculations with Lahiri Ayanamsa; Swiss Ephemeris is optional |
| 🪐 Nakshatra & Dasha | All 27 Nakshatras, Vimshottari Dasha with dates |
| 📅 Daily Panchang | Tithi, Nakshatra, Yoga, Karana, Vara |
| 🔢 Numerology | Life Path, Destiny, Soul Urge, Personality, Lucky gems & colors |
| 🤖 AI Jyotishi | Chat in Hindi or English, context-aware from your Kundli |
| 🔒 Chat limit | Unlimited by default; configure a free-chat cap in `.env` |
| 🌐 Hindi + English | Full bilingual support |
| 🔄 Swappable LLM | OpenRouter (Llama, Gemma, Mistral) - change with one config |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip

### Installation

```bash
# 1. Clone/download and navigate to the project
cd "d:\Projects\Astrology App"

# 2. Install dependencies
install.bat
# OR manually:
cd backend
pip install -r requirements.txt

# 3. Optional: add your OpenRouter API key for provider-backed AI responses
# Edit backend\.env and set OPENROUTER_API_KEY=your_key_here

# 4. Start the server
start.bat
# OR:
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### Access the App
- 🌐 **Web App**: http://localhost:8000
- 🌟 **Kundli Generator**: http://localhost:8000/kundli-app
- 💬 **AI Chat**: http://localhost:8000/chat-app
- 📖 **API Docs**: http://localhost:8000/docs

---

## ⚙️ Configuration

Edit `backend/.env`:

```env
# OpenRouter API key. AI chat uses an offline generic fallback when unset.
OPENROUTER_API_KEY=your_key_here

# Choose one of the allowlisted free models (per-chat selection is also available):
LLM_MODEL=meta-llama/llama-3.3-70b-instruct:free
# LLM_MODEL=google/gemma-3-27b-it:free
# LLM_MODEL=mistralai/mistral-7b-instruct:free

# -1 means unlimited; nonnegative values are enforced for non-premium users
FREE_CHAT_LIMIT=-1

# Use a random secret of at least 32 characters outside DEBUG mode
SECRET_KEY=generate_a_random_secret_here
```

`start.bat` creates a random local `SECRET_KEY` when it first creates `.env`. For a deployed instance, set a persistent secret of at least 32 characters, keep `DEBUG=false`, and configure only trusted `CORS_ORIGINS`. Never expose the development server to the public internet.

---

## 🏗️ Architecture

```
backend/
├── main.py               # FastAPI app
├── config.py             # Settings
├── database.py           # SQLite (async)
├── models/               # SQLAlchemy models
│   ├── user.py
│   └── chat.py
├── routers/              # API endpoints
│   ├── auth.py           # Guest/user auth
│   ├── astrology.py      # Kundli + Panchang
│   ├── numerology.py     # Numerology
│   └── chat.py           # AI chat (freemium)
└── services/
    ├── astrology_engine.py  # Swiss Ephemeris if installed, otherwise PyEphem
    ├── numerology.py        # Pure Python numerology
    ├── llm_service.py       # OpenRouter (swappable)
    └── prompt_builder.py    # Hindi/English prompts

web/
├── index.html            # Landing page
├── chat.html             # AI chat interface
├── kundli.html           # Kundli generator
├── css/style.css         # Hindu cosmic design
└── js/
    ├── app.js            # Shared utilities
    ├── chat.js           # Chat logic
    └── kundli.js         # Kundli logic
```

---

## 🔄 Switching LLMs

The LLM is **completely swappable** at runtime:

Models are selected per chat request and checked against the server's free-model allowlist; changing one user's choice does not modify the model used by other users.

**Via `.env`:**
```env
LLM_MODEL=google/gemma-3-27b-it:free
```

**Supported free models:**
- `meta-llama/llama-3.3-70b-instruct:free`
- `google/gemma-3-27b-it:free`
- `mistralai/mistral-7b-instruct:free`

The app sends chat text and the selected chart/numerology context to OpenRouter. Kundli and numerology calculations themselves are performed locally. PyEphem is installed by default; `pyswisseph` is optional and may require a C++ compiler to install on Windows.
- The app sends chat text and the selected chart/numerology context to OpenRouter. Kundli and numerology calculations themselves are performed locally.

---

## 📱 Mobile App (Flutter)

An Android Flutter client is available in [`flutter_app/`](./flutter_app/). It
includes Panchang, Kundli generation, numerology, and AI chat using this
FastAPI backend. See [`flutter_app/README.md`](./flutter_app/README.md) for
Android setup and emulator/phone connection instructions.

---

## 💰 Freemium Model

- **Free tier**: Unlimited AI chats by default; set `FREE_CHAT_LIMIT` to a nonnegative cap
- **Free forever**: Kundli generation, Numerology, Panchang
- Non-premium users are subject to the configured cap. Payment/subscription management is not implemented; existing records are migrated to remove the old default premium entitlement.

---

## 🛠️ Tech Stack (All Free)

| Component | Tool |
|-----------|------|
| Backend | FastAPI + Uvicorn |
| Database | SQLite + SQLAlchemy (async) |
| Astrology | PyEphem by default; optional pyswisseph |
| LLM | OpenRouter (Llama 3.3, Gemma 3, Mistral) |
| Auth | JWT + bcrypt |
| Frontend | HTML + CSS + Vanilla JS |
| Mobile | Flutter (future) |
| City Search | Nominatim OpenStreetMap (free) |

## 🧪 Tests

Run the backend regression tests from the project root:

```bash
python -m pytest backend/tests
```

---

*🔱 Made with devotion · ॐ नमः शिवाय*
