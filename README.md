# 🔱 AI Astrologer JI

**Live Public URL:** https://aiastrologerji.com

**AI Astrologer JI** is a Vedic Astrology, Numerology, and AI Consultation platform built with **FastAPI**, **PyEphem / Swiss Ephemeris**, **SQLAlchemy (Async SQLite)**, **OpenRouter AI**, and **HTML/CSS/JS + Flutter** clients.

---

## 🏗️ System Architecture

```mermaid
flowchart TB
    User["User Browser / Mobile"] -->|"HTTPS"| CF["Cloudflare Tunnel<br/>(aiastrologerji.com)"]
    CF -->|"http://localhost:8000"| API["FastAPI Backend<br/>(backend/main.py)"]

    subgraph Frontend["Frontend Clients"]
        Web["Web App (web/)<br/>index.html → kundli.html → chat.html"]
        Flutter["Flutter App (flutter_app/lib/main.dart)<br/>Android & Web"]
    end

    subgraph Routers["API Routers (backend/routers/)"]
        Auth["auth.py<br/>/api/v1/auth"]
        Astro["astrology.py<br/>/api/v1/astrology"]
        Num["numerology.py<br/>/api/v1/numerology"]
        Chat["chat.py<br/>/api/v1/chat"]
    end

    subgraph Services["Core Services (backend/services/)"]
        Engine["astrology_engine.py<br/>(PyEphem / SwissEph + Lahiri Ayanamsa)"]
        NumSvc["numerology.py<br/>(Pythagorean & Chaldean)"]
        Prompt["prompt_builder.py<br/>(System Prompts + Chart Context)"]
        LLM["llm_service.py<br/>(OpenRouter + Model Fallback)"]
    end

    subgraph Storage["Database & External Services"]
        DB[("SQLite (jyotishai.db)<br/>User, ChatSession, ChatMessage")]
        OpenRouter["OpenRouter API<br/>(google/gemma-4-26b-a4b-it:free)"]
        Nominatim["OpenStreetMap Nominatim<br/>(City Geocoding)"]
    end

    API --> Web
    Web & Flutter --> Auth & Astro & Num & Chat
    Web -.-> Nominatim

    Auth --> DB
    Astro --> Engine
    Num --> NumSvc
    Chat --> Prompt & LLM & DB
    LLM --> OpenRouter
```

---

## 🤖 LLM & Prompt Engineering

### 1. Model & Fallback (`backend/services/llm_service.py`)
- **Primary Model**: `google/gemma-4-26b-a4b-it:free` via OpenRouter (`/api/v1/chat/completions`).
- **Automatic Fallback Chain**: If the primary model is rate-limited or unavailable, `LLMService` automatically falls back through:
  1. `google/gemma-4-26b-a4b-it:free`
  2. `google/gemma-4-31b-it:free`
  3. `openrouter/auto`
  4. `nvidia/nemotron-3-ultra-550b-a55b:free`
- **No Reasoning Leaks**: Sends `"reasoning": {"exclude": True}` in the OpenRouter payload and reads only `message.content` so internal chain-of-thought text is never exposed to users.
- **Offline / Error Fallback**: If all external APIs fail, `_generate_fallback_response()` provides rule-based Vedic guidance in English or Hindi.

### 2. Human-Like System Prompt (`backend/services/prompt_builder.py`)
- **Bilingual (`en` & `hi`)**: `SYSTEM_PROMPT_EN` and `SYSTEM_PROMPT_HI` mirror each other in tone, structure, and rules.
- **Persona & Tone**: Speaks like a warm, empathetic human astrologer talking to an everyday person—addressing them by their first name (e.g., *"Prashant, ..."*), acknowledging stress/insecurity first, and ending with a hopeful, motivational line.
- **Concise & Non-Technical**: Capped at **100 words** and at most **3 simple astrological terms** (e.g., *planetary position*, *dasha*, *house*), avoiding raw degrees or textbook jargon.
- **Few-Shot Examples**: Includes curated English and Hindi examples for career worry, health anxiety, and out-of-context refusal.
- **Strict Domain Guardrail**: Non-astrology/non-numerology questions (e.g., coding, math, trivia) are politely declined.

---

## 🔗 How Everything Connects End-to-End

1. **Kundli-First Entry (`web/index.html` → `web/kundli.html`)**:
   - All chat/start buttons route users to `/kundli-app` first.
   - `web/chat.html` also enforces a synchronous `<head>` guard that immediately redirects to `/kundli-app` if `jyotish_kundli` in `localStorage` is missing `birth_date`, `birth_time`, or location.
2. **Birth Details & Chart Calculation**:
   - As the user types a birth city, `web/js/app.js` queries **OpenStreetMap Nominatim** for latitude/longitude (with automatic geocoding fallback on submit).
   - `POST /api/v1/astrology/kundli` runs `astrology_engine.py` (Lahiri Ayanamsa, Lagna, planetary Rashis/Nakshatras/Padas, 12 houses, Vimshottari Dasha).
   - `POST /api/v1/numerology/report` runs `numerology.py` (Life Path, Destiny, Soul Urge, Personality, Power numbers, lucky colors/gemstones).
   - Both results are saved in `localStorage` (`jyotish_kundli`, `jyotish_numerology`).
3. **Free Unlimited Chat & Session History (`backend/routers/chat.py`)**:
   - `web/js/app.js` initializes a guest JWT session via `POST /api/v1/auth/guest` (unlimited free access, `is_premium=True`, `FREE_CHAT_LIMIT=-1`).
   - When the user sends a message to `POST /api/v1/chat/send`:
     1. `chat.py` loads up to **10 recent messages** from `ChatMessage` for the active `session_id`.
     2. `prompt_builder.py` injects the **Kundli** and **Numerology** context into the system prompt.
     3. `llm_service.py` sends `[system, ...recent_messages, user]` to OpenRouter and returns the reply.
     4. Both user and assistant messages are saved to SQLite (`jyotishai.db`). Once a session exceeds **10 messages**, `chat.py` deletes the old `ChatMessage` rows and `ChatSession` and creates a fresh `session_id` (`session_refreshed=True`).
4. **Live Public Access**:
   - **Cloudflare Tunnel** (`cloudflared`) securely exposes `http://localhost:8000` to `https://aiastrologerji.com` with automatic HTTPS and GoDaddy DNS routed through Cloudflare.
