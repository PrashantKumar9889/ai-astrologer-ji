from datetime import datetime, timedelta
import re
from unittest.mock import patch

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from config import Settings
from models.user import User
from routers.chat import chats_remaining, ensure_chat_available
from services import astrology_engine
from services.llm_service import llm_service
from services.numerology import calculate_life_path, parse_birth_date


@pytest.mark.parametrize(
    ("moon_longitude", "number", "paksha", "name", "karana"),
    [
        (0, 1, "Shukla", "Pratipada", "Kimstughna"),
        (168, 15, "Shukla", "Purnima", "Vishti"),
        (180, 16, "Krishna", "Pratipada", "Balava"),
        (348, 30, "Krishna", "Amavasya", "Chatushpada"),
        (354, 30, "Krishna", "Amavasya", "Naga"),
    ],
)
def test_panchang_tithi_and_karana(moon_longitude, number, paksha, name, karana):
    with patch.object(
        astrology_engine,
        "get_sidereal_longitude",
        side_effect=[0, moon_longitude],
    ):
        result = astrology_engine.get_daily_panchang_data("2026-01-01")

    assert result["tithi"] == {"number": number, "paksha": paksha, "name": name}
    assert result["karana"] == karana


def test_vimshottari_dasha_marks_the_period_active_on_the_requested_date():
    birth = datetime(1990, 1, 1)
    dashas = astrology_engine.calculate_vimshottari_dasha(
        moon_lon=0,
        birth_dt=birth,
        as_of=birth + timedelta(days=10 * 365.25),
    )

    current = [dasha["planet"] for dasha in dashas if dasha["is_current"]]
    assert current == ["Venus"]
    start = datetime.strptime(dashas[1]["start"], "%d %b %Y")
    end = datetime.strptime(dashas[1]["end"], "%d %b %Y")
    assert end > start


def test_numerology_rejects_invalid_dates_instead_of_substituting_a_default():
    with pytest.raises(ValueError):
        parse_birth_date("not-a-date")
    with pytest.raises(ValueError):
        calculate_life_path("2000-02-30")


def test_numerology_calculates_valid_iso_birth_date():
    assert calculate_life_path("1990-01-01") == 3


def test_configured_free_chat_limit_is_enforced(monkeypatch):
    monkeypatch.setattr("routers.chat.settings.FREE_CHAT_LIMIT", 2)
    user = User(is_premium=False, chat_count=2)

    with pytest.raises(HTTPException) as exc_info:
        ensure_chat_available(user)

    assert exc_info.value.status_code == 429
    assert chats_remaining(user) == 0


def test_cors_allows_local_flutter_web_ports_only():
    settings = Settings(
        _env_file=None,
        DEBUG=True,
        SECRET_KEY="test-only-secret-key-for-jyotishai",
    )
    origin_pattern = re.compile(settings.CORS_ORIGIN_REGEX)

    assert origin_pattern.fullmatch("http://localhost:51234")
    assert origin_pattern.fullmatch("http://127.0.0.1:51234")
    assert not origin_pattern.fullmatch("http://192.168.1.25:51234")


def test_free_chat_models_are_allowlisted():
    assert llm_service.get_available_models() == [
        "meta-llama/llama-3.3-70b-instruct:free",
        "google/gemma-3-27b-it:free",
        "mistralai/mistral-7b-instruct:free",
    ]


def test_llm_without_api_key_uses_local_fallback(monkeypatch):
    import asyncio

    monkeypatch.setattr("services.llm_service.settings.OPENROUTER_API_KEY", "")
    messages = [
        {"role": "system", "content": "JyotishAI"},
        {"role": "user", "content": "Tell me about career"},
    ]

    response = asyncio.run(llm_service.chat_completion(messages))

    assert response
    assert "Career" in response


@pytest.mark.parametrize(
    "secret",
    ["", "change_this_to_a_very_long_random_secret_key_12345", "short"],
)
def test_production_settings_reject_missing_or_known_weak_secrets(secret):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, DEBUG=False, SECRET_KEY=secret)
