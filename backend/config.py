from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, field_validator, model_validator
from typing import List
import json
import secrets


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # App
    APP_NAME: str = "JyotishAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # LLM
    OPENROUTER_API_KEY: str = ""
    LLM_MODEL: str = "google/gemma-4-26b-a4b-it:free"

    # Private Observability (LangSmith — never exposed to website users)
    LANGSMITH_TRACING: bool = False
    LANGSMITH_API_KEY: str = ""
    LANGSMITH_PROJECT: str = "ai-astrologer-ji"
    LANGSMITH_ENDPOINT: str = "https://api.smith.langchain.com"
    LANGSMITH_WORKSPACE_ID: str = ""

    # JWT
    SECRET_KEY: str = ""
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 days

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./jyotishai.db"

    # Freemium (-1 = Unlimited Free Chats)
    FREE_CHAT_LIMIT: int = Field(default=-1, ge=-1)

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:8000", "http://127.0.0.1:8000"]
    CORS_ORIGIN_REGEX: str = r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except Exception:
                return [v]
        return v

    @model_validator(mode="after")
    def validate_secret_key(self):
        weak_secret = (
            len(self.SECRET_KEY) < 32
            or "change_this" in self.SECRET_KEY.lower()
            or self.SECRET_KEY == "jyotishai_super_secret_key_change_in_production_2024"
        )
        if not self.SECRET_KEY or weak_secret:
            if not self.DEBUG:
                raise ValueError("Set a random SECRET_KEY of at least 32 characters when DEBUG is disabled")
            self.SECRET_KEY = secrets.token_urlsafe(48)
        return self


settings = Settings()
