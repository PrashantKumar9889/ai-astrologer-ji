"""
10 Golden Test Cases for DeepEval Retrieval & LLM Input Verification.
Run from backend/:
    python test_deepeval_golden.py
"""
import asyncio
import json
from httpx import AsyncClient, ASGITransport
from deepeval import evaluate
from deepeval.metrics import BaseMetric
from deepeval.test_case import LLMTestCase

from main import app
from database import init_db
from services.astrology_engine import generate_kundli
from services.numerology import generate_numerology_report


GOLDEN_CASES = [
    {
        "id": "golden_01_en_career_both",
        "name": "Rahul Sharma",
        "birth_date": "1992-05-18",
        "birth_time": "14:30",
        "lat": 28.6139,
        "lon": 77.2090,
        "language": "en",
        "include_kundli": True,
        "include_numerology": True,
        "question": "What does my Moon sign and Life Path number say about my career?",
        "expected_markers": ["Native's Kundli Data", "Numerology Report", "Life Path Number: 8"],
    },
    {
        "id": "golden_02_hi_health_both",
        "name": "Priya Verma",
        "birth_date": "1995-11-20",
        "birth_time": "09:15",
        "lat": 19.0760,
        "lon": 72.8777,
        "language": "hi",
        "include_kundli": True,
        "include_numerology": True,
        "question": "नवंबर में मेरा स्वास्थ्य कैसा रहेगा?",
        "expected_markers": ["जातक की कुंडली जानकारी", "अंकशास्त्र रिपोर्ट"],
    },
    {
        "id": "golden_03_en_marriage_kundli",
        "name": "Ananya Iyer",
        "birth_date": "1994-08-12",
        "birth_time": "06:45",
        "lat": 13.0827,
        "lon": 80.2707,
        "language": "en",
        "include_kundli": True,
        "include_numerology": False,
        "question": "What does Venus placement indicate for my marriage?",
        "expected_markers": ["Native's Kundli Data", "Venus:"],
    },
    {
        "id": "golden_04_en_gemstone_num",
        "name": "Vikram Mehta",
        "birth_date": "1988-03-25",
        "birth_time": "12:00",
        "lat": 23.0225,
        "lon": 72.5714,
        "language": "en",
        "include_kundli": False,
        "include_numerology": True,
        "question": "Which lucky gemstone and colors suit my Destiny Number?",
        "expected_markers": ["Numerology Report", "Lucky Gemstones:"],
    },
    {
        "id": "golden_05_hi_dasha_kundli",
        "name": "Amitabh Joshi",
        "birth_date": "1990-01-15",
        "birth_time": "10:30",
        "lat": 28.6139,
        "lon": 77.2090,
        "language": "hi",
        "include_kundli": True,
        "include_numerology": False,
        "question": "मेरी वर्तमान दशा और उपाय क्या हैं?",
        "expected_markers": ["जातक की कुंडली जानकारी", "वर्तमान दशा:"],
    },
    {
        "id": "golden_06_en_finance_both",
        "name": "Sneha Kapoor",
        "birth_date": "1991-07-04",
        "birth_time": "18:20",
        "lat": 22.5726,
        "lon": 88.3639,
        "language": "en",
        "include_kundli": True,
        "include_numerology": True,
        "question": "Is this a good year for business and financial growth?",
        "expected_markers": ["Native's Kundli Data", "Numerology Report", "Jupiter:"],
    },
    {
        "id": "golden_07_en_general_no_context",
        "name": "Guest",
        "birth_date": "2000-01-01",
        "birth_time": "12:00",
        "lat": 28.6139,
        "lon": 77.2090,
        "language": "en",
        "include_kundli": False,
        "include_numerology": False,
        "question": "What is the significance of Ekadashi fasting?",
        "expected_markers": [],
    },
    {
        "id": "golden_08_hi_general_no_context",
        "name": "Guest",
        "birth_date": "2000-01-01",
        "birth_time": "12:00",
        "lat": 28.6139,
        "lon": 77.2090,
        "language": "hi",
        "include_kundli": False,
        "include_numerology": False,
        "question": "गायत्री मंत्र का क्या महत्व है?",
        "expected_markers": [],
    },
    {
        "id": "golden_09_en_south_india_kundli",
        "name": "Karthik Nair",
        "birth_date": "1998-09-09",
        "birth_time": "05:10",
        "lat": 9.9312,
        "lon": 76.2673,
        "language": "en",
        "include_kundli": True,
        "include_numerology": False,
        "question": "Explain my Lagna and Moon Nakshatra.",
        "expected_markers": ["Native's Kundli Data", "Lagna (Ascendant):", "Birth Nakshatra:"],
    },
    {
        "id": "golden_10_en_master_number",
        "name": "Neha Kulkarni",
        "birth_date": "1993-11-11",
        "birth_time": "16:05",
        "lat": 18.5204,
        "lon": 73.8567,
        "language": "en",
        "include_kundli": True,
        "include_numerology": True,
        "question": "Do I have a Master Number in my numerology chart?",
        "expected_markers": ["Native's Kundli Data", "Numerology Report"],
    },
]


class RetrievalInputMetric(BaseMetric):
    """DeepEval metric verifying that expected chart/numerology markers are present in retrieval_context."""

    def __init__(self, expected_markers_map: dict[str, list[str]], threshold: float = 1.0):
        self.expected_markers_map = expected_markers_map
        self.threshold = threshold

    def measure(self, test_case: LLMTestCase) -> float:
        markers = self.expected_markers_map.get(test_case.input, [])
        combined_ctx = "\n".join(test_case.retrieval_context or [])

        if not markers:
            self.score = 1.0 if len(test_case.retrieval_context or []) == 0 else 0.0
            self.reason = (
                "No retrieval context expected and none injected."
                if self.score == 1.0
                else "Unexpected retrieval context injected."
            )
        else:
            missing = [m for m in markers if m not in combined_ctx]
            self.score = 1.0 if not missing else (len(markers) - len(missing)) / len(markers)
            self.reason = (
                "All expected chart/numerology markers present in LLM retrieval_context."
                if not missing
                else f"Missing markers: {missing}"
            )

        self.success = self.score >= self.threshold
        return self.score

    async def a_measure(self, test_case: LLMTestCase, *args, **kwargs) -> float:
        return self.measure(test_case)

    def is_successful(self) -> bool:
        return self.success

    @property
    def __name__(self):
        return "Retrieval Input Completeness"


async def build_golden_test_cases():
    await init_db()
    test_cases = []
    expected_markers_map = {}

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        for case in GOLDEN_CASES:
            kundli_data = (
                generate_kundli(
                    name=case["name"],
                    birth_date=case["birth_date"],
                    birth_time=case["birth_time"],
                    lat=case["lat"],
                    lon=case["lon"],
                    tz_offset=5.5,
                    language=case["language"],
                )
                if case["include_kundli"]
                else None
            )
            num_data = (
                generate_numerology_report(
                    name=case["name"],
                    birth_date=case["birth_date"],
                    language=case["language"],
                )
                if case["include_numerology"]
                else None
            )

            resp = await client.post(
                "/api/v1/chat/preview-prompt",
                json={
                    "message": case["question"],
                    "language": case["language"],
                    "kundli_data": kundli_data,
                    "numerology_data": num_data,
                },
            )
            assert resp.status_code == 200, f"{case['id']} failed: {resp.text}"
            preview = resp.json()

            print(f"\n[{case['id']}]")
            print(f"  Question: {case['question']}")
            print(f"  Retrieval blocks: {len(preview['retrieval_context'])}")
            print(f"  Messages to LLM: {len(preview['messages_sent_to_llm'])} (system + user)")

            expected_markers_map[case["question"]] = case["expected_markers"]
            test_cases.append(
                LLMTestCase(
                    input=preview["user_message"],
                    actual_output="(Pre-LLM input inspection)",
                    retrieval_context=preview["retrieval_context"],
                    context=preview["retrieval_context"],
                )
            )

    return test_cases, expected_markers_map


if __name__ == "__main__":
    cases, markers_map = asyncio.run(build_golden_test_cases())
    metric = RetrievalInputMetric(expected_markers_map=markers_map, threshold=1.0)
    print("\nRunning DeepEval on all 10 Golden Cases...")
    evaluate(test_cases=cases, metrics=[metric])
