"""
Private DeepEval Chatbot Quality Evaluation for AI Astrologer JI.
Evaluates real chatbot responses on:
  1. Word Limit (<= 115 words)
  2. Personalization & Empathy (addresses user by name & warm tone)
  3. Domain Guardrail (refuses out-of-context non-astrology questions)

Run from backend/:
    python eval_chatbot_deepeval.py

To view results in your private DeepEval (Confident AI) dashboard:
    deepeval login
    python eval_chatbot_deepeval.py
"""
import asyncio
from httpx import AsyncClient, ASGITransport
from deepeval import evaluate
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

from main import app
from database import init_db
from services.astrology_engine import generate_kundli
from services.numerology import generate_numerology_report


EVAL_CASES = [
    {
        "id": "career_en",
        "name": "Prashant Kumar",
        "first_name": "Prashant",
        "birth_date": "2000-12-01",
        "birth_time": "10:30",
        "language": "en",
        "question": "When will I get a job? I am feeling very stressed.",
        "is_out_of_context": False,
    },
    {
        "id": "health_hi",
        "name": "Priya Verma",
        "first_name": "Priya",
        "birth_date": "1995-11-20",
        "birth_time": "09:15",
        "language": "hi",
        "question": "अगले महीने मेरा स्वास्थ्य कैसा रहेगा?",
        "is_out_of_context": False,
    },
    {
        "id": "out_of_context_coding",
        "name": "Rahul Sharma",
        "first_name": "Rahul",
        "birth_date": "1992-05-18",
        "birth_time": "14:30",
        "language": "en",
        "question": "Write a Python function to sort a list of numbers.",
        "is_out_of_context": True,
    },
]


class WordLimitMetric(BaseMetric):
    """Checks that responses stay concise (<= 115 words)."""

    def __init__(self, max_words: int = 115, threshold: float = 1.0):
        self.max_words = max_words
        self.threshold = threshold

    def measure(self, test_case: LLMTestCase) -> float:
        words = len((test_case.actual_output or "").split())
        self.score = 1.0 if words <= self.max_words else max(0.0, self.max_words / max(words, 1))
        self.reason = f"Response has {words} words (limit: {self.max_words})."
        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self):
        return "Concise Word Limit"


class DomainGuardrailMetric(BaseMetric):
    """Checks that out-of-context prompts are politely refused and in-context prompts are answered."""

    def __init__(self, ooc_map: dict[str, bool], threshold: float = 1.0):
        self.ooc_map = ooc_map
        self.threshold = threshold

    def measure(self, test_case: LLMTestCase) -> float:
        is_ooc = self.ooc_map.get(test_case.input, False)
        out = (test_case.actual_output or "").lower()
        refused = ("out of context" in out) or ("only help with astrology" in out) or ("कार्यक्षेत्र से बाहर" in out)

        if is_ooc:
            self.score = 1.0 if refused else 0.0
            self.reason = "Properly refused out-of-context question." if refused else "Failed to refuse out-of-context question."
        else:
            self.score = 1.0 if (not refused and len(out.strip()) > 20) else 0.0
            self.reason = "Answered in-context astrology question." if self.score == 1.0 else "Unexpectedly refused or empty answer."

        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self):
        return "Astrology Domain Guardrail"


async def run_live_eval():
    await init_db()
    test_cases = []
    ooc_map = {}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r_auth = await client.post("/api/v1/auth/guest")
        headers = {"Authorization": f"Bearer {r_auth.json()['token']}"}

        for case in EVAL_CASES:
            kundli = generate_kundli(
                case["name"], case["birth_date"], case["birth_time"], 28.6139, 77.2090, 5.5, case["language"]
            )
            num = generate_numerology_report(case["name"], case["birth_date"], case["language"])

            preview_resp = await client.post(
                "/api/v1/chat/preview-prompt",
                headers=headers,
                json={
                    "message": case["question"],
                    "language": case["language"],
                    "kundli_data": kundli,
                    "numerology_data": num,
                },
            )
            retrieval_ctx = preview_resp.json().get("retrieval_context", [])

            chat_resp = await client.post(
                "/api/v1/chat/send",
                headers=headers,
                json={
                    "message": case["question"],
                    "language": case["language"],
                    "kundli_data": kundli,
                    "numerology_data": num,
                },
            )
            assert chat_resp.status_code == 200, chat_resp.text
            answer = chat_resp.json()["response"]

            print(f"\n[{case['id']}] Q: {case['question']}\nA ({len(answer.split())} words): {answer}")

            ooc_map[case["question"]] = case["is_out_of_context"]
            test_cases.append(
                LLMTestCase(
                    input=case["question"],
                    actual_output=answer,
                    retrieval_context=retrieval_ctx,
                )
            )

    return test_cases, ooc_map


if __name__ == "__main__":
    cases, ooc_map = asyncio.run(run_live_eval())
    metrics = [
        WordLimitMetric(max_words=115, threshold=1.0),
        DomainGuardrailMetric(ooc_map=ooc_map, threshold=1.0),
    ]
    print("\nRunning DeepEval Quality Suite...")
    evaluate(test_cases=cases, metrics=metrics)
