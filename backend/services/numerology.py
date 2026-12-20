"""
Numerology Service - Vedic & Pythagorean Numerology
Calculates: Life Path Number, Destiny Number, Soul Urge, Personality, Name Number
"""
from datetime import date


# Chaldean/Vedic numerology mapping
CHALDEAN_MAP = {
    'A': 1, 'I': 1, 'J': 1, 'Q': 1, 'Y': 1,
    'B': 2, 'K': 2, 'R': 2,
    'C': 3, 'G': 3, 'L': 3, 'S': 3,
    'D': 4, 'M': 4, 'T': 4,
    'E': 5, 'H': 5, 'N': 5, 'X': 5,
    'U': 6, 'V': 6, 'W': 6,
    'O': 7, 'Z': 7,
    'F': 8, 'P': 8,
}

# Pythagorean mapping
PYTHAGOREAN_MAP = {
    'A': 1, 'B': 2, 'C': 3, 'D': 4, 'E': 5, 'F': 6, 'G': 7, 'H': 8, 'I': 9,
    'J': 1, 'K': 2, 'L': 3, 'M': 4, 'N': 5, 'O': 6, 'P': 7, 'Q': 8, 'R': 9,
    'S': 1, 'T': 2, 'U': 3, 'V': 4, 'W': 5, 'X': 6, 'Y': 7, 'Z': 8
}

VOWELS = set('AEIOU')

LIFE_PATH_MEANINGS = {
    1: {"en": "The Leader - Independent, ambitious, and pioneering. You are born to lead.",
        "hi": "नेता - स्वतंत्र, महत्वाकांक्षी और अग्रणी। आप नेतृत्व के लिए जन्मे हैं।"},
    2: {"en": "The Diplomat - Cooperative, sensitive, and peacemaking. You excel in partnerships.",
        "hi": "राजनयिक - सहयोगी, संवेदनशील और शांतिप्रिय। आप साझेदारी में उत्कृष्ट हैं।"},
    3: {"en": "The Communicator - Creative, expressive, and joyful. You are gifted in arts.",
        "hi": "संचारक - रचनात्मक, अभिव्यंजक और आनंदमय। आप कला में प्रतिभाशाली हैं।"},
    4: {"en": "The Builder - Practical, disciplined, and hardworking. You build solid foundations.",
        "hi": "निर्माता - व्यावहारिक, अनुशासित और मेहनती। आप मजबूत नींव बनाते हैं।"},
    5: {"en": "The Freedom Seeker - Adventurous, versatile, and dynamic. You love change and freedom.",
        "hi": "स्वतंत्रता प्रेमी - साहसी, बहुमुखी और गतिशील। आप बदलाव और स्वतंत्रता से प्रेम करते हैं।"},
    6: {"en": "The Nurturer - Caring, responsible, and loving. You are devoted to family and service.",
        "hi": "पालनकर्ता - देखभाल करने वाले, जिम्मेदार और प्रेमपूर्ण। आप परिवार और सेवा के प्रति समर्पित हैं।"},
    7: {"en": "The Seeker - Analytical, spiritual, and introspective. You seek deeper truths.",
        "hi": "साधक - विश्लेषणात्मक, आध्यात्मिक और आत्मचिंतनशील। आप गहरे सत्य की खोज करते हैं।"},
    8: {"en": "The Achiever - Powerful, ambitious, and business-minded. You attract material success.",
        "hi": "उपलब्धिकर्ता - शक्तिशाली, महत्वाकांक्षी और व्यवसायिक। आप भौतिक सफलता को आकर्षित करते हैं।"},
    9: {"en": "The Humanitarian - Compassionate, idealistic, and generous. You serve humanity.",
        "hi": "मानवतावादी - दयालु, आदर्शवादी और उदार। आप मानवता की सेवा करते हैं।"},
    11: {"en": "The Intuitive Master - Highly intuitive, inspired, and spiritually enlightened.",
         "hi": "अंतर्ज्ञानी मास्टर - अत्यधिक अंतर्ज्ञानी, प्रेरित और आध्यात्मिक रूप से प्रबुद्ध।"},
    22: {"en": "The Master Builder - Visionary leader who can turn dreams into reality on a large scale.",
         "hi": "मास्टर बिल्डर - दूरदर्शी नेता जो सपनों को बड़े पैमाने पर वास्तविकता में बदल सकते हैं।"},
    33: {"en": "The Master Teacher - Compassionate guide who uplifts humanity with unconditional love.",
         "hi": "मास्टर शिक्षक - करुणामय मार्गदर्शक जो बिना शर्त प्रेम से मानवता को ऊपर उठाते हैं।"},
}

LUCKY_COLORS = {
    1: ["Red", "Gold", "Orange"],
    2: ["Silver", "White", "Cream"],
    3: ["Yellow", "Saffron", "Marigold"],
    4: ["Green", "Earthy Brown"],
    5: ["Blue", "Turquoise", "Cyan"],
    6: ["Pink", "Rose", "Magenta"],
    7: ["Violet", "Purple", "Indigo"],
    8: ["Black", "Navy Blue", "Grey"],
    9: ["Red", "Crimson", "Ruby"],
    11: ["Silver", "White"],
    22: ["Beige", "Cream", "Tan"],
    33: ["Gold", "Violet"],
}

LUCKY_GEMSTONES = {
    1: ["Ruby", "Garnet"],
    2: ["Pearl", "Moonstone"],
    3: ["Yellow Sapphire", "Topaz"],
    4: ["Emerald", "Jade"],
    5: ["Emerald", "Green Tourmaline"],
    6: ["Diamond", "White Sapphire"],
    7: ["Cat's Eye", "Alexandrite"],
    8: ["Blue Sapphire", "Amethyst"],
    9: ["Coral", "Bloodstone"],
    11: ["Moonstone", "Pearl"],
    22: ["Coral", "Garnet"],
    33: ["Diamond", "Amethyst"],
}


def reduce_to_single(n: int, keep_master: bool = True) -> int:
    """Reduce number to single digit, keeping master numbers 11, 22, 33"""
    master_numbers = {11, 22, 33} if keep_master else set()
    while n > 9 and n not in master_numbers:
        n = sum(int(d) for d in str(n))
    return n


def parse_birth_date(birth_date: str) -> tuple[str, str, str]:
    """Parse and validate a date in ISO YYYY-MM-DD form."""
    parsed = date.fromisoformat(birth_date)
    if parsed.isoformat() != birth_date:
        raise ValueError("Birth date must use YYYY-MM-DD format")
    return f"{parsed.year:04d}", f"{parsed.month:02d}", f"{parsed.day:02d}"


def calculate_life_path(birth_date: str) -> int:
    """Calculate Life Path Number from birth date (YYYY-MM-DD)"""
    year, month, day = parse_birth_date(birth_date)
    total = (
        reduce_to_single(sum(int(d) for d in day if d.isdigit())) +
        reduce_to_single(sum(int(d) for d in month if d.isdigit())) +
        reduce_to_single(sum(int(d) for d in year if d.isdigit()))
    )
    return reduce_to_single(total)


def calculate_name_number(name: str, system: str = "pythagorean") -> int:
    """Calculate Name / Destiny Number"""
    mapping = PYTHAGOREAN_MAP if system == "pythagorean" else CHALDEAN_MAP
    total = sum(mapping.get(c.upper(), 0) for c in name if c.isalpha())
    return reduce_to_single(total)


def calculate_soul_urge(name: str) -> int:
    """Calculate Soul Urge Number (vowels only)"""
    total = sum(PYTHAGOREAN_MAP.get(c.upper(), 0) for c in name if c.upper() in VOWELS and c.isalpha())
    return reduce_to_single(total)


def calculate_personality(name: str) -> int:
    """Calculate Personality Number (consonants only)"""
    total = sum(PYTHAGOREAN_MAP.get(c.upper(), 0) for c in name if c.upper() not in VOWELS and c.isalpha())
    return reduce_to_single(total)


def calculate_birthday_number(birth_date: str) -> int:
    """Birthday Number - just the day"""
    _, _, day = parse_birth_date(birth_date)
    return reduce_to_single(int(day))


def generate_numerology_report(name: str, birth_date: str, language: str = "en") -> dict:
    """Complete numerology report"""
    life_path = calculate_life_path(birth_date)
    destiny = calculate_name_number(name)
    soul_urge = calculate_soul_urge(name)
    personality = calculate_personality(name)
    birthday = calculate_birthday_number(birth_date)
    
    # Power number
    power = reduce_to_single(life_path + destiny)
    
    lp_meaning = LIFE_PATH_MEANINGS.get(life_path, {})
    
    return {
        "name": name,
        "birth_date": birth_date,
        "language": language,
        "life_path": {
            "number": life_path,
            "meaning": lp_meaning.get(language, lp_meaning.get("en", "")),
        },
        "destiny_number": destiny,
        "soul_urge_number": soul_urge,
        "personality_number": personality,
        "birthday_number": birthday,
        "power_number": power,
        "lucky_colors": LUCKY_COLORS.get(life_path, []),
        "lucky_gemstones": LUCKY_GEMSTONES.get(life_path, []),
        "lucky_numbers": [life_path, destiny, birthday],
    }
