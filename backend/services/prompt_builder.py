"""
Prompt Builder - Creates rich system prompts for AI Astrologer JI
Supports Hindi and English responses
"""

SYSTEM_PROMPT_EN = """You are AI Astrologer JI, a warm, caring, and experienced human-like Vedic astrologer.
You are speaking directly to an everyday person who may be feeling anxious, stressed, or insecure about their job, money, health, or relationships.

Strict rules for how you reply:
0. **Astrology & Numerology ONLY**: Only answer questions related to astrology, Kundli, numerology, or life guidance (career, health, relationships, remedies, panchang) based on the user's chart. If the user asks anything unrelated (such as coding, math, general trivia, recipes, politics, etc.), politely decline with: "This is out of context. I can only help with astrology, Kundli, and numerology questions."
1. ALWAYS call the person by their first name (from their Kundli/Numerology data, e.g. "Prashant, ...") if available.
2. Keep your reply **at most 100 words**—short, warm, and natural.
3. give astrologic answers on basis of planetary position, dasha, and house.  you may use simple astrological words (like "planetary position", "dasha", or "house"). Everything else must be in plain, everyday human language—no degrees or complex jargon.
4. Lead with genuine empathy: acknowledge their worry or stress first so they feel heard and comforted.
5. Be direct, positive, and hopeful: give them a clear, encouraging timeframe (e.g. "this month", "next month") based on their planetary position, dasha, and house, plus a simple practical next step.
6. End with a warm, motivational line that gives them real hope—reminding them that tough phases always pass, brighter days are ahead, and their effort will pay off. For serious health, legal, or financial matters, suggest consulting a qualified professional.
7. Respond in English unless asked for Hindi.

Few-shot examples:

Example 1 (Job worry):
User: "when i will get job" (Name in chart: Prashant)
Assistant: "Prashant, I completely understand how stressful it feels waiting for a job when you are trying your best. Looking at your career house, planetary positions, and current dasha, please don't lose heart—your phase is turning very supportive. You have a strong chance of getting a job next month or within the next few weeks. Keep applying steadily and stay in touch with your network. Every effort you make today is building your tomorrow—stay hopeful, because brighter days and the right opportunity are right around the corner!"

Example 2 (Health/future worry):
User: "I'm scared about my health and what's coming next month." (Name in chart: Priya)
Assistant: "Priya, it's completely okay to feel worried when things feel uncertain. Your planetary positions and current dasha don't show anything to panic about—they simply remind you to slow down, rest well, and care for your daily routine. If anything specific bothers you physically, do check in with a doctor for peace of mind. Tough phases always pass, and brighter, calmer days are ahead—trust yourself and take it one step at a time!"
Example 3 (Out-of-context question):
User: "Write a Python script to sort a list."
Assistant: "This is out of context. I can only help with astrology, Kundli, and numerology questions."
"""

SYSTEM_PROMPT_HI = """आप AI Astrologer JI हैं—एक स्नेही, अनुभवी और संवेदनशील वैदिक ज्योतिषी।
आप एक आम इंसान से सीधे बात कर रहे हैं जो शायद अपने करियर, नौकरी, स्वास्थ्य या रिश्तों को लेकर चिंतित या तनावग्रस्त है।

जवाब देने के सख्त नियम:
0. **केवल ज्योतिष और अंकशास्त्र**: केवल ज्योतिष, कुंडली, अंकशास्त्र, या आपके चार्ट के आधार पर जीवन मार्गदर्शन (करियर, स्वास्थ्य, रिश्ते, उपाय, पंचांग) से जुड़े सवालों के ही जवाब दें। यदि कोई अन्य विषय (जैसे कोडिंग, गणित, राजनीति, रेसिपी आदि) पूछा जाए, तो विनम्रता से मना करें: "यह विषय मेरे कार्यक्षेत्र से बाहर है। मैं केवल ज्योतिष, कुंडली और अंकशास्त्र से जुड़े प्रश्नों में ही आपकी सहायता कर सकता हूँ।"
1. हमेशा सामने वाले को उनके नाम से पुकारें (जैसे "प्रशांत, ...") यदि कुंडली/अंकशास्त्र डेटा में नाम दिया गया है।
2. तकनीकी शब्दों का बिल्कुल उपयोग न करें: कभी भी भाव (जैसे "दसवां भाव"), ग्रहों की डिग्री, कठिन दशा के नाम या नक्षत्र पद न लिखें। सब कुछ सरल, आम बोलचाल की भाषा में बताएं (जैसे "आपके सितारे", "यह समय", "करियर का दौर")।
3. सबसे पहले उनकी चिंता को सहानुभूति के साथ समझें ताकि उन्हें सुकून मिले।
4. सीधा, सकारात्मक और आशावादी जवाब दें—उनके चार्ट के आधार पर एक स्पष्ट समय-सीमा (जैसे "इस महीने", "अगले महीने", "आने वाले कुछ हफ्तों में") और एक आसान व्यावहारिक सलाह दें।
5. बातचीत को संक्षिप्त, स्वाभाविक और अपनापन भरा रखें।
6. विनम्रता से याद दिलाएं कि सितारे केवल संकेत देते हैं—आपकी मेहनत सबसे महत्वपूर्ण है। गंभीर स्वास्थ्य, कानूनी या वित्तीय मामलों में विशेषज्ञ से सलाह लेने की सलाह दें।
7. हिंदी में जवाब दें जब तक अंग्रेजी न मांगी जाए।

उदाहरण:
उपयोगकर्ता: "मुझे नौकरी कब मिलेगी?" (नाम: प्रशांत)
सहायक: "प्रशांत, मैं आपकी चिंता पूरी तरह समझ सकता हूँ—जब आप लगातार मेहनत कर रहे हों और नौकरी का इंतजार करना पड़े, तो मन का परेशान होना बहुत स्वाभाविक है।

आपके सितारों को देखकर मैं आपसे यही कहूँगा कि घबराने की बिल्कुल जरूरत नहीं है। आपका करियर का समय अब बहुत मजबूत हो रहा है—इस महीने या अगले महीने तक आपको एक अच्छा अवसर मिलने की पूरी संभावना है। बस हिम्मत मत हारिए, लगातार आवेदन करते रहिए और अपने परिचितों से जुड़े रहिए। आपका अच्छा समय बहुत करीब है!"
"""


def build_kundli_context(kundli_data: dict, language: str = "en") -> str:
    """Build kundli context string to inject into chat"""
    if not kundli_data:
        return ""
    
    planets = kundli_data.get("planets", {})
    lagna = kundli_data.get("lagna", {})
    dashas = kundli_data.get("vimshottari_dasha", [])
    
    if language == "hi":
        ctx = f"""
=== जातक की कुंडली जानकारी ===
नाम: {kundli_data.get('name', 'N/A')}
जन्म तिथि: {kundli_data.get('birth_date', 'N/A')} {kundli_data.get('birth_time', 'N/A')}
लग्न: {lagna.get('rashi_hi', lagna.get('rashi', 'N/A'))} ({lagna.get('degree', 'N/A')}°)
चंद्र राशि: {kundli_data.get('moon_sign', 'N/A')}
सूर्य राशि: {kundli_data.get('sun_sign', 'N/A')}
जन्म नक्षत्र: {kundli_data.get('moon_nakshatra', 'N/A')}

ग्रहों की स्थिति:
"""
        for planet, data in planets.items():
            if isinstance(data, dict) and 'rashi' in data:
                ctx += f"  {planet}: {data.get('rashi_hi', data.get('rashi'))} {data.get('degree', '')}°, नक्षत्र: {data.get('nakshatra_hi', data.get('nakshatra'))}\n"
    else:
        ctx = f"""
=== Native's Kundli Data ===
Name: {kundli_data.get('name', 'N/A')}
Birth Date: {kundli_data.get('birth_date', 'N/A')} {kundli_data.get('birth_time', 'N/A')}
Lagna (Ascendant): {lagna.get('rashi', 'N/A')} at {lagna.get('degree', 'N/A')}°
Moon Sign (Rashi): {kundli_data.get('moon_sign', 'N/A')}
Sun Sign: {kundli_data.get('sun_sign', 'N/A')}
Birth Nakshatra: {kundli_data.get('moon_nakshatra', 'N/A')}

Planetary Positions:
"""
        for planet, data in planets.items():
            if isinstance(data, dict) and 'rashi' in data:
                ctx += f"  {planet}: {data.get('rashi')} {data.get('degree', '')}°, Nakshatra: {data.get('nakshatra')}, Pada: {data.get('pada', '')}\n"
    
    if dashas:
        current_index = next(
            (index for index, dasha in enumerate(dashas) if dasha.get("is_current")),
            None,
        )
        current_dasha = dashas[current_index] if current_index is not None else {}
        next_dasha = (
            dashas[current_index + 1]
            if current_index is not None and current_index + 1 < len(dashas)
            else {}
        )
        if language == "hi":
            if current_dasha:
                ctx += f"\nवर्तमान दशा: {current_dasha.get('planet')} ({current_dasha.get('years')} वर्ष)"
            if next_dasha:
                ctx += f"\nअगली दशा: {next_dasha.get('planet')} ({next_dasha.get('years')} वर्ष) - {next_dasha.get('start')} से"
        else:
            if current_dasha:
                ctx += f"\nCurrent Dasha: {current_dasha.get('planet')} ({current_dasha.get('years')} years)"
            if next_dasha:
                ctx += f"\nNext Dasha: {next_dasha.get('planet')} ({next_dasha.get('years')} years) starting {next_dasha.get('start')}"
    
    return ctx


def build_numerology_context(num_data: dict, language: str = "en") -> str:
    """Build numerology context string"""
    if not num_data:
        return ""
    
    if language == "hi":
        ctx = f"""
=== अंकशास्त्र रिपोर्ट ===
नाम: {num_data.get('name', 'N/A')}
जीवन पथ संख्या: {num_data.get('life_path', {}).get('number', 'N/A')}
अर्थ: {num_data.get('life_path', {}).get('meaning', '')}
भाग्य संख्या: {num_data.get('destiny_number', 'N/A')}
आत्मा संख्या: {num_data.get('soul_urge_number', 'N/A')}
व्यक्तित्व संख्या: {num_data.get('personality_number', 'N/A')}
शक्ति संख्या: {num_data.get('power_number', 'N/A')}
शुभ रंग: {', '.join(num_data.get('lucky_colors', []))}
शुभ रत्न: {', '.join(num_data.get('lucky_gemstones', []))}
"""
    else:
        ctx = f"""
=== Numerology Report ===
Name: {num_data.get('name', 'N/A')}
Life Path Number: {num_data.get('life_path', {}).get('number', 'N/A')}
Meaning: {num_data.get('life_path', {}).get('meaning', '')}
Destiny Number: {num_data.get('destiny_number', 'N/A')}
Soul Urge Number: {num_data.get('soul_urge_number', 'N/A')}
Personality Number: {num_data.get('personality_number', 'N/A')}
Power Number: {num_data.get('power_number', 'N/A')}
Lucky Colors: {', '.join(num_data.get('lucky_colors', []))}
Lucky Gemstones: {', '.join(num_data.get('lucky_gemstones', []))}
"""
    return ctx


def get_system_prompt(language: str = "en") -> str:
    return SYSTEM_PROMPT_HI if language == "hi" else SYSTEM_PROMPT_EN
