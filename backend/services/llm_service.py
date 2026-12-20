"""
LLM Service - OpenRouter integration (swappable)
Supports streaming and standard completion with automatic model fallback.
"""
import httpx
import json
import os
from typing import AsyncGenerator, Optional
from config import settings

# Optional private LangSmith tracing (never exposed to website users)
if settings.LANGSMITH_API_KEY:
    os.environ.setdefault("LANGSMITH_TRACING", str(settings.LANGSMITH_TRACING).lower())
    os.environ.setdefault("LANGCHAIN_TRACING_V2", str(settings.LANGSMITH_TRACING).lower())
    os.environ.setdefault("LANGSMITH_API_KEY", settings.LANGSMITH_API_KEY.strip())
    os.environ.setdefault("LANGCHAIN_API_KEY", settings.LANGSMITH_API_KEY.strip())
    os.environ.setdefault("LANGSMITH_PROJECT", settings.LANGSMITH_PROJECT)
    os.environ.setdefault("LANGCHAIN_PROJECT", settings.LANGSMITH_PROJECT)
    if settings.LANGSMITH_ENDPOINT:
        os.environ.setdefault("LANGSMITH_ENDPOINT", settings.LANGSMITH_ENDPOINT.strip())
        os.environ.setdefault("LANGCHAIN_ENDPOINT", settings.LANGSMITH_ENDPOINT.strip())
    if settings.LANGSMITH_WORKSPACE_ID:
        os.environ.setdefault("LANGSMITH_WORKSPACE_ID", settings.LANGSMITH_WORKSPACE_ID.strip())

try:
    from langsmith import traceable
except ImportError:
    def traceable(*args, **kwargs):
        def decorator(fn):
            return fn
        return decorator


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

FALLBACK_MODELS = [
    "google/gemma-4-26b-a4b-it:free",
    "google/gemma-4-31b-it:free",
    "openrouter/auto",
    "nvidia/nemotron-3-ultra-550b-a55b:free",
]


class LLMService:
    """
    Pluggable LLM service. Currently uses OpenRouter.
    To switch providers, change the base_url and auth headers.
    """
    
    def __init__(self):
        self.model = settings.LLM_MODEL
        self.base_url = OPENROUTER_BASE_URL

    @property
    def api_key(self) -> str:
        return settings.OPENROUTER_API_KEY

    def get_headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "JyotishAI",
        }
    
    @traceable(run_type="llm", name="ai_astrologer_ji_chat")
    async def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        model_name: Optional[str] = None,
    ) -> str:
        """Non-streaming chat completion with automatic fallback"""
        if not self.api_key:
            return self._generate_fallback_response(messages)

        selected_model = model_name or self.model
        if selected_model not in self.get_available_models():
            raise ValueError("Unsupported model")
        models_to_try = [selected_model] + [m for m in FALLBACK_MODELS if m != selected_model]
        last_error = None

        for model_name in models_to_try:
            payload = {
                "model": model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "reasoning": {"exclude": True},
            }
            
            try:
                async with httpx.AsyncClient(timeout=45.0) as client:
                    resp = await client.post(
                        f"{self.base_url}/chat/completions",
                        headers=self.get_headers(),
                        json=payload,
                    )
                    
                    if resp.status_code == 200:
                        data = resp.json()
                        choices = data.get("choices", [])
                        if choices:
                            msg = choices[0].get("message", {})
                            content = msg.get("content")
                            if content and content.strip():
                                return content.strip()
                    
                    last_error = f"Model {model_name} returned status {resp.status_code}: {resp.text[:150]}"
            except Exception as e:
                last_error = str(e)
                continue
        
        # If all API calls fail, provide intelligent astrological fallback response
        return self._generate_fallback_response(messages)

    async def stream_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1024,
        model_name: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """Streaming chat completion - yields chunks with fallback"""
        if not self.api_key:
            yield self._generate_fallback_response(messages)
            return

        selected_model = model_name or self.model
        if selected_model not in self.get_available_models():
            raise ValueError("Unsupported model")
        models_to_try = [selected_model] + [m for m in FALLBACK_MODELS if m != selected_model]
        yielded_any = False

        for model_name in models_to_try:
            payload = {
                "model": model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True,
            }
            
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    async with client.stream(
                        "POST",
                        f"{self.base_url}/chat/completions",
                        headers=self.get_headers(),
                        json=payload,
                    ) as resp:
                        if resp.status_code != 200:
                            continue
                        
                        async for line in resp.aiter_lines():
                            if line.startswith("data: "):
                                chunk = line[6:]
                                if chunk.strip() == "[DONE]":
                                    break
                                try:
                                    data = json.loads(chunk)
                                    delta = data["choices"][0].get("delta", {})
                                    content = delta.get("content") or delta.get("reasoning", "")
                                    if content:
                                        yielded_any = True
                                        yield content
                                except Exception:
                                    pass
                if yielded_any:
                    return
            except Exception:
                continue

        # If streaming didn't yield anything, return fallback text
        fallback_text = self._generate_fallback_response(messages)
        yield fallback_text

    def _generate_fallback_response(self, messages: list[dict]) -> str:
        """Rule-based astrological fallback when external LLM is temporarily unreachable"""
        last_user_msg = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last_user_msg = m.get("content", "").lower()
                break

        is_hindi = any(m.get("content", "").startswith("आप जोतिषAI") for m in messages if m.get("role") == "system")

        if is_hindi:
            if "रत्न" in last_user_msg or "gemstone" in last_user_msg:
                return (
                    "🔱 **ज्योतिषीय रत्न परामर्श:**\n\n"
                    "वैदिक ज्योतिष के अनुसार, रत्न धारण करने से पहले कुंडली में लग्नेश और योगकारक ग्रहों की स्थिति देखना आवश्यक है।\n"
                    "- सूर्य के लिए: माणिक्य (Ruby) तांबे या सोने में, अनामिका उंगली में।\n"
                    "- चंद्र के लिए: सच्चा मोती (Pearl) चांदी में, कनिष्ठिका उंगली में।\n"
                    "- बृहस्पति के लिए: पीला पुखराज (Yellow Sapphire) तर्जनी उंगली में।\n\n"
                    "*सुझाव:* रत्न धारण करने से पूर्व उचित प्राण-प्रतिष्ठा और शुभ मुहूर्त का ध्यान रखें।"
                )
            elif "करियर" in last_user_msg or "नौकरी" in last_user_msg or "काम" in last_user_msg:
                return (
                    "🔱 **करियर एवं आजीविका मार्गदर्शन:**\n\n"
                    "आपकी कुंडली में दशम भाव (10th House) कर्म और करियर का कारक होता है।\n"
                    "- यदि शनि या मंगल बली हों तो तकनीकी, प्रशासनिक या व्यापारिक क्षेत्र में सफलता मिलती है।\n"
                    "- बुध की शुभ दृष्टि संचार, वित्त और आईटी क्षेत्र में विशेष प्रगति दिलाती है।\n\n"
                    "**उपाय:** प्रतिदिन सुबह सूर्य देव को तांबे के लोटे से अर्घ्य दें और 'ॐ घृणि सूर्याय नमः' का जाप करें।"
                )
            else:
                return (
                    "🔱 **ज्योतिषीय अंतर्दृष्टि:**\n\n"
                    "ग्रहों की चाल दर्शाती है कि यह समय आत्म-चिंतन और धैर्य का है। कुंडली में शुभ ग्रहों के प्रभाव को बढ़ाने के लिए नियमित साधना और सत्कर्म लाभकारी सिद्ध होंगे।\n\n"
                    "- अपने दैनिक कार्यों में एकाग्रता बनाए रखें।\n"
                    "- शनिवार के दिन जरूरतमंदों को अन्न या वस्त्र दान करें।\n"
                    "- 'ॐ नमः शिवाय' महामंत्र का 108 बार जाप मानसिक शांति प्रदान करेगा।"
                )
        else:
            if "gemstone" in last_user_msg or "stone" in last_user_msg:
                return (
                    "🔱 **Vedic Gemstone Guidance:**\n\n"
                    "In Vedic astrology, gemstones amplify the benefic energies of your Lagna lord and Yogakaraka planets:\n\n"
                    "- **Yellow Sapphire (Pukhraj):** For wisdom, spirituality, and career growth ruled by Jupiter.\n"
                    "- **Ruby (Manik):** For vitality, confidence, and leadership ruled by the Sun.\n"
                    "- **Pearl (Moti):** For emotional calm and mental peace ruled by the Moon.\n\n"
                    "*Guidance:* Always wear gemstones after proper purification (Prana Pratishtha) during an auspicious Muhurta."
                )
            elif "career" in last_user_msg or "job" in last_user_msg or "business" in last_user_msg:
                return (
                    "🔱 **Career & Karma Guidance:**\n\n"
                    "Your 10th house (Karma Bhava) and its ruler govern your professional achievements.\n\n"
                    "- Key planetary periods (Mahadasha and Antardasha) determine major career inflection points.\n"
                    "- Benefic aspects from Jupiter or Mercury bring favorable opportunities in leadership, analysis, and communication.\n\n"
                    "**Remedy:** Offer water to the rising Sun daily in a copper vessel with the mantra *'Om Suryaya Namaha'* for professional clarity and recognition."
                )
            else:
                return (
                    "🔱 **Vedic Astrological Insight:**\n\n"
                    "Planetary placements show tendencies and karma cycles, while your conscious efforts (Purushartha) guide your outcomes.\n\n"
                    "- Align with your natural planetary strengths by maintaining discipline and mindfulness.\n"
                    "- Regular chanting of the Gayatri Mantra or *'Om Namah Shivaya'* helps balance celestial energies.\n"
                    "- Auspicious days for taking initiative: Thursdays (Jupiter) and Sundays (Sun)."
                )

    def get_available_models(self) -> list[str]:
        """List of active free models on OpenRouter"""
        return FALLBACK_MODELS.copy()


# Singleton instance
llm_service = LLMService()
