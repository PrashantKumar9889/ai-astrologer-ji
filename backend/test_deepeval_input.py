"""
Inspect exact LLM input payload & validate with DeepEval before LLM generation.
Run from backend/:
    python test_deepeval_input.py
"""
import asyncio
import json
from httpx import AsyncClient, ASGITransport
from deepeval.test_case import LLMTestCase

from main import app
from database import init_db
from services.astrology_engine import generate_kundli
from services.numerology import generate_numerology_report


async def run_inspection():
    await init_db()

    # 1. Generate real Kundli & Numerology data
    kundli_data = generate_kundli(
        name="Rahul Sharma",
        birth_date="1992-05-18",
        birth_time="14:30",
        lat=28.6139,
        lon=77.2090,
        tz_offset=5.5,
        language="en",
    )
    numerology_data = generate_numerology_report(
        name="Rahul Sharma",
        birth_date="1992-05-18",
        language="en",
    )

    user_question = "What does my Moon sign and Life Path number say about my career?"

    # 2. Create guest session & seed 1 prior turn so chat history is present
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        auth_resp = await client.post("/api/v1/auth/guest")
        assert auth_resp.status_code == 200
        headers = {"Authorization": f"Bearer {auth_resp.json()['token']}"}

        prior_resp = await client.post(
            "/api/v1/chat/send",
            headers=headers,
            json={
                "message": "Hi, I am feeling stressed about my job.",
                "language": "en",
                "kundli_data": kundli_data,
                "numerology_data": numerology_data,
            },
        )
        assert prior_resp.status_code == 200
        session_id = prior_resp.json()["session_id"]

        # 3. Call /api/v1/chat/preview-prompt with session_id to inspect exact LLM input + chat history
        resp = await client.post(
            "/api/v1/chat/preview-prompt",
            headers=headers,
            json={
                "message": user_question,
                "session_id": session_id,
                "language": "en",
                "kundli_data": kundli_data,
                "numerology_data": numerology_data,
            },
        )
        assert resp.status_code == 200, f"Preview failed: {resp.text}"
        preview = resp.json()

    # 3. Print exact data going into the LLM
    print("=" * 70)
    print("1. RETRIEVAL CONTEXT (Kundli + Numerology)")
    print("=" * 70)
    for idx, ctx in enumerate(preview["retrieval_context"], 1):
        print(f"\n--- Context Block {idx} ---\n{ctx}")

    print("\n" + "=" * 70)
    print("2. EXACT MESSAGES PAYLOAD SENT TO LLM")
    print("=" * 70)
    print(json.dumps(preview["messages_sent_to_llm"], indent=2, ensure_ascii=False))

    # 4. Build & validate DeepEval LLMTestCase before LLM generation
    test_case = LLMTestCase(
        input=preview["user_message"],
        actual_output="(Pre-LLM input check — no LLM call made yet)",
        retrieval_context=preview["retrieval_context"],
        context=preview["retrieval_context"],
    )

    assert test_case.input == user_question
    assert test_case.retrieval_context is not None and len(test_case.retrieval_context) == 2
    assert "Native's Kundli Data" in test_case.retrieval_context[0]
    assert "Numerology Report" in test_case.retrieval_context[1]
    assert preview["messages_sent_to_llm"][0]["role"] == "system"
    assert preview["messages_sent_to_llm"][-1]["role"] == "user"

    print("\n" + "=" * 70)
    print("3. DEEPEVAL LLMTestCase VALIDATION PASSED")
    print("=" * 70)
    print(f"Input: {test_case.input}")
    print(f"Retrieval Context Blocks: {len(test_case.retrieval_context)}")


if __name__ == "__main__":
    asyncio.run(run_inspection())
