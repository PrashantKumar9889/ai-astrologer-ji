"""
JyotishAI - Main FastAPI Application
Vedic Astrology + Numerology AI Chatbot
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import os

from config import settings
from database import init_db
from routers import auth, astrology, numerology, chat


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup"""
    await init_db()
    yield


app = FastAPI(
    title="JyotishAI API",
    description="Vedic Astrology & Numerology AI Chatbot Backend",
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_origin_regex=settings.CORS_ORIGIN_REGEX,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API Routes
app.include_router(auth.router, prefix="/api/v1")
app.include_router(astrology.router, prefix="/api/v1")
app.include_router(numerology.router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")

# Serve static web frontend
web_dir = os.path.join(os.path.dirname(__file__), "..", "web")
if os.path.exists(web_dir):
    app.mount("/static", StaticFiles(directory=web_dir), name="static")

    @app.get("/", include_in_schema=False)
    async def serve_index():
        return FileResponse(os.path.join(web_dir, "index.html"))

    @app.get("/chat-app", include_in_schema=False)
    async def serve_chat():
        return FileResponse(os.path.join(web_dir, "chat.html"))

    @app.get("/kundli-app", include_in_schema=False)
    async def serve_kundli():
        return FileResponse(os.path.join(web_dir, "kundli.html"))

    @app.get("/robots.txt", include_in_schema=False)
    async def serve_robots():
        return FileResponse(os.path.join(web_dir, "robots.txt"), media_type="text/plain")

    @app.get("/sitemap.xml", include_in_schema=False)
    async def serve_sitemap():
        return FileResponse(os.path.join(web_dir, "sitemap.xml"), media_type="application/xml")

    @app.get("/favicon.ico", include_in_schema=False)
    async def serve_favicon():
        return FileResponse(os.path.join(web_dir, "favicon.ico"), media_type="image/x-icon")

    @app.get("/manifest.json", include_in_schema=False)
    async def serve_manifest():
        return FileResponse(os.path.join(web_dir, "manifest.json"), media_type="application/manifest+json")


@app.get("/api/v1/health")
async def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "llm_model": settings.LLM_MODEL,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=settings.DEBUG,
    )
