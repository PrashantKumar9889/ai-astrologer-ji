"""
Vedic Astrology Engine
Supports pyswisseph (Swiss Ephemeris) with automatic pure-Python / ephem fallback.
Calculates: Planetary positions, Rashi, Nakshatra, Lagna, Houses, Vimshottari Dasha.
"""
import math
from datetime import datetime, timedelta, timezone
from typing import Optional

# Try swisseph first; if not installed (e.g., Python 3.13 on Windows without C++ tools), fallback to ephem
try:
    import swisseph as swe
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    HAS_SWISSEPH = True
except ImportError:
    swe = None
    HAS_SWISSEPH = False

try:
    import ephem
    HAS_EPHEM = True
except ImportError:
    ephem = None
    HAS_EPHEM = False


RASHIS = [
    "Mesha (Aries)", "Vrishabha (Taurus)", "Mithuna (Gemini)",
    "Karka (Cancer)", "Simha (Leo)", "Kanya (Virgo)",
    "Tula (Libra)", "Vrischika (Scorpio)", "Dhanu (Sagittarius)",
    "Makara (Capricorn)", "Kumbha (Aquarius)", "Meena (Pisces)"
]

RASHIS_HI = [
    "मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या",
    "तुला", "वृश्चिक", "धनु", "मकर", "कुम्भ", "मीन"
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishtha", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"
]

NAKSHATRAS_HI = [
    "अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा",
    "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्व फाल्गुनी", "उत्तर फाल्गुनी",
    "हस्त", "चित्रा", "स्वाती", "विशाखा", "अनुराधा", "ज्येष्ठा",
    "मूल", "पूर्व आषाढ़ा", "उत्तर आषाढ़ा", "श्रवण", "धनिष्ठा", "शतभिषा",
    "पूर्व भाद्रपद", "उत्तर भाद्रपद", "रेवती"
]

NAKSHATRA_LORDS = [
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury", "Ketu", "Venus", "Sun",
    "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury",
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu",
    "Jupiter", "Saturn", "Mercury"
]

# Vimshottari Dasha periods (years)
DASHA_PERIODS = {
    "Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10,
    "Mars": 7, "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17
}

PLANET_LORDS = {
    "Mesha (Aries)": "Mars", "Vrishabha (Taurus)": "Venus",
    "Mithuna (Gemini)": "Mercury", "Karka (Cancer)": "Moon",
    "Simha (Leo)": "Sun", "Kanya (Virgo)": "Mercury",
    "Tula (Libra)": "Venus", "Vrischika (Scorpio)": "Mars",
    "Dhanu (Sagittarius)": "Jupiter", "Makara (Capricorn)": "Saturn",
    "Kumbha (Aquarius)": "Saturn", "Meena (Pisces)": "Jupiter"
}

# Planet IDs (swe constants if available, or string identifiers)
if HAS_SWISSEPH:
    PLANETS = {
        "Sun": swe.SUN,
        "Moon": swe.MOON,
        "Mars": swe.MARS,
        "Mercury": swe.MERCURY,
        "Jupiter": swe.JUPITER,
        "Venus": swe.VENUS,
        "Saturn": swe.SATURN,
        "Rahu": swe.MEAN_NODE,
        "Ketu": None,
        "Uranus": swe.URANUS,
        "Neptune": swe.NEPTUNE,
    }
else:
    PLANETS = {
        "Sun": "Sun",
        "Moon": "Moon",
        "Mars": "Mars",
        "Mercury": "Mercury",
        "Jupiter": "Jupiter",
        "Venus": "Venus",
        "Saturn": "Saturn",
        "Rahu": "Rahu",
        "Ketu": "Ketu",
        "Uranus": "Uranus",
        "Neptune": "Neptune",
    }


def datetime_to_jd(dt: datetime, tz_offset: float = 5.5) -> float:
    """Convert datetime to Julian Day Number (UT), handling month/year boundaries accurately"""
    ut_dt = dt - timedelta(hours=tz_offset)
    decimal_hour = ut_dt.hour + (ut_dt.minute / 60.0) + (ut_dt.second / 3600.0) + (ut_dt.microsecond / 3600000000.0)
    
    if HAS_SWISSEPH:
        return swe.julday(ut_dt.year, ut_dt.month, ut_dt.day, decimal_hour)
    
    # Standard Julian Day formula
    y = ut_dt.year
    m = ut_dt.month
    d = ut_dt.day + decimal_hour / 24.0
    if m <= 2:
        y -= 1
        m += 12
    a = math.floor(y / 100)
    b = 2 - a + math.floor(a / 4)
    jd = math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + d + b - 1524.5
    return jd


def calculate_lahiri_ayanamsa(jd: float) -> float:
    """Calculate Lahiri Ayanamsa in degrees for a given Julian Day"""
    if HAS_SWISSEPH:
        return swe.get_ayanamsa_ut(jd)
    
    # Official N.C. Lahiri Ayanamsa standard formula (J2000 epoch)
    t = (jd - 2451545.0) / 36525.0
    ayanamsa = 23.853056 + 1.396971 * t + 0.000308 * (t ** 2)
    return ayanamsa


def get_sidereal_longitude(planet_id_or_name, jd: float) -> float:
    """Get sidereal longitude of a planet (0 to 360 degrees)"""
    if HAS_SWISSEPH:
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
        result = swe.calc_ut(jd, planet_id_or_name, flags)
        return result[0][0]
    
    if not HAS_EPHEM:
        raise RuntimeError("Neither swisseph nor ephem is installed for astronomical calculations.")
    
    # ephem date representation: float(ed) = JD - 2415020.0
    ed = ephem.Date(jd - 2415020.0)
    ayanamsa = calculate_lahiri_ayanamsa(jd)
    
    name = planet_id_or_name if isinstance(planet_id_or_name, str) else str(planet_id_or_name)
    
    if name == "Sun":
        body = ephem.Sun(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Moon":
        body = ephem.Moon(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Mars":
        body = ephem.Mars(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Mercury":
        body = ephem.Mercury(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Jupiter":
        body = ephem.Jupiter(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Venus":
        body = ephem.Venus(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Saturn":
        body = ephem.Saturn(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Uranus":
        body = ephem.Uranus(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name == "Neptune":
        body = ephem.Neptune(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    elif name in ("Rahu", "Mean Node", "Node"):
        # Mean Ascending Node of Moon (IAU formula)
        t = (jd - 2451545.0) / 36525.0
        tropical_lon = (125.0445550 - 1934.1361849 * t + 0.0020762 * (t ** 2) + (t ** 3) / 467410.0) % 360
    elif name == "Ketu":
        t = (jd - 2451545.0) / 36525.0
        tropical_lon = ((125.0445550 - 1934.1361849 * t + 0.0020762 * (t ** 2) + (t ** 3) / 467410.0) + 180.0) % 360
    else:
        body = getattr(ephem, name)(ed)
        el = ephem.Ecliptic(body)
        tropical_lon = math.degrees(el.lon)
    
    sidereal_lon = (tropical_lon - ayanamsa) % 360
    return sidereal_lon


def longitude_to_rashi(lon: float) -> dict:
    """Convert longitude to Rashi (sign) info"""
    rashi_idx = int(lon / 30) % 12
    degree_in_rashi = lon % 30
    return {
        "rashi": RASHIS[rashi_idx],
        "rashi_hi": RASHIS_HI[rashi_idx],
        "degree": round(degree_in_rashi, 2),
        "absolute_degree": round(lon, 2),
    }


def longitude_to_nakshatra(lon: float) -> dict:
    """Convert longitude to Nakshatra info"""
    span = 360.0 / 27.0
    nakshatra_idx = int(lon / span) % 27
    pada = int((lon % span) / (span / 4.0)) + 1
    lord = NAKSHATRA_LORDS[nakshatra_idx]
    return {
        "nakshatra": NAKSHATRAS[nakshatra_idx],
        "nakshatra_hi": NAKSHATRAS_HI[nakshatra_idx],
        "pada": min(pada, 4),
        "lord": lord,
    }


def calculate_lagna(jd: float, lat: float, lon: float) -> dict:
    """Calculate Ascendant (Lagna)"""
    if HAS_SWISSEPH:
        flags = swe.FLG_SWIEPH | swe.FLG_SIDEREAL
        try:
            cusps, ascmc = swe.houses_ex(jd, lat, lon, b"P", flags)
            asc_lon = ascmc[0]
            return {
                "longitude": round(asc_lon, 4),
                **longitude_to_rashi(asc_lon),
                **longitude_to_nakshatra(asc_lon),
            }
        except Exception:
            pass
    
    # Pure astronomical Ascendant calculation
    if HAS_EPHEM:
        obs = ephem.Observer()
        obs.date = ephem.Date(jd - 2415020.0)
        obs.lat = str(lat)
        obs.lon = str(lon)
        lst_rad = float(obs.sidereal_time())
    else:
        # Greenwhich sidereal time
        t = (jd - 2451545.0) / 36525.0
        theta0 = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * (t ** 2)
        lst_deg = (theta0 + lon) % 360
        lst_rad = math.radians(lst_deg)
    
    t = (jd - 2451545.0) / 36525.0
    eps = math.radians(23.4392911 - 0.0130042 * t)
    lat_rad = math.radians(lat)
    
    y = -math.cos(lst_rad)
    x = math.sin(eps) * math.tan(lat_rad) + math.cos(eps) * math.sin(lst_rad)
    tropical_asc = math.degrees(math.atan2(y, x)) % 360
    
    ayanamsa = calculate_lahiri_ayanamsa(jd)
    sidereal_asc = (tropical_asc - ayanamsa) % 360
    
    return {
        "longitude": round(sidereal_asc, 4),
        **longitude_to_rashi(sidereal_asc),
        **longitude_to_nakshatra(sidereal_asc),
    }


def calculate_house_cusps(jd: float, lat: float, lon: float, lagna_lon: Optional[float] = None) -> list:
    """Calculate 12 house cusps (Vedic whole sign / equal house system from Lagna)"""
    if lagna_lon is None:
        lagna_info = calculate_lagna(jd, lat, lon)
        lagna_lon = lagna_info["longitude"]
    
    houses = []
    for i in range(1, 13):
        cusp_lon = (lagna_lon + (i - 1) * 30.0) % 360
        houses.append({
            "house": i,
            "longitude": round(cusp_lon, 4),
            **longitude_to_rashi(cusp_lon),
        })
    return houses


def calculate_vimshottari_dasha(
    moon_lon: float,
    birth_dt: datetime,
    as_of: Optional[datetime] = None,
) -> list:
    """Calculate Vimshottari Dasha from Moon's Nakshatra"""
    as_of = as_of or datetime.now()
    span = 360.0 / 27.0
    nak_idx = int(moon_lon / span) % 27
    nak_lon = moon_lon % span
    nak_fraction_remaining = 1.0 - (nak_lon / span)
    
    lord = NAKSHATRA_LORDS[nak_idx]
    dasha_order_keys = list(DASHA_PERIODS.keys())
    lord_idx = dasha_order_keys.index(lord)
    
    dashas = []
    current_date = birth_dt

    # First partial dasha
    first_period = DASHA_PERIODS[lord] * nak_fraction_remaining
    end_date = current_date + timedelta(days=first_period * 365.25)
    dashas.append({
        "planet": lord,
        "years": round(first_period, 2),
        "start": current_date.strftime("%d %b %Y"),
        "end": end_date.strftime("%d %b %Y"),
        "is_current": current_date <= as_of < end_date,
    })

    current_date = end_date
    for i in range(1, 9):
        planet = dasha_order_keys[(lord_idx + i) % 9]
        period = DASHA_PERIODS[planet]
        end_date = current_date + timedelta(days=period * 365.25)
        dashas.append({
            "planet": planet,
            "years": period,
            "start": current_date.strftime("%d %b %Y"),
            "end": end_date.strftime("%d %b %Y"),
            "is_current": current_date <= as_of < end_date,
        })
        current_date = end_date
    
    return dashas


def get_daily_panchang_data(date_str: str, lat: float = 28.6139, lon: float = 77.2090, tz_offset: float = 5.5) -> dict:
    """Calculate Vedic Panchang for a given date"""
    dt = datetime.strptime(f"{date_str} 06:00", "%Y-%m-%d %H:%M")
    jd = datetime_to_jd(dt, tz_offset)
    
    sun_lon = get_sidereal_longitude("Sun", jd)
    moon_lon = get_sidereal_longitude("Moon", jd)
    
    sun_rashi = longitude_to_rashi(sun_lon)
    moon_rashi = longitude_to_rashi(moon_lon)
    moon_nak = longitude_to_nakshatra(moon_lon)
    
    # Tithi
    diff = (moon_lon - sun_lon) % 360
    tithi_num = int(diff / 12) + 1
    TITHIS = [
        "Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
        "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami",
        "Ekadashi", "Dwadashi", "Trayodashi", "Chaturdashi"
    ]
    if tithi_num == 15:
        paksha = "Shukla"
        tithi_name = "Purnima"
    elif tithi_num == 30:
        paksha = "Krishna"
        tithi_name = "Amavasya"
    elif tithi_num < 15:
        paksha = "Shukla"
        tithi_name = TITHIS[tithi_num - 1]
    else:
        paksha = "Krishna"
        tithi_name = TITHIS[tithi_num - 16]
    
    # Yoga
    yoga_num = int((sun_lon + moon_lon) / (360 / 27)) % 27
    YOGAS = [
        "Vishkambha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
        "Atiganda", "Sukarma", "Dhriti", "Shoola", "Ganda", "Vriddhi",
        "Dhruva", "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata",
        "Variyana", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha",
        "Shukla", "Brahma", "Indra", "Vaidhriti"
    ]
    yoga_name = YOGAS[yoga_num]
    
    # Karana
    karana_num = int(diff / 6) % 60
    MOVABLE_KARANAS = ["Bava", "Balava", "Kaulava", "Taitila", "Garaja", "Vanija", "Vishti"]
    if karana_num == 0:
        karana_name = "Kimstughna"
    elif karana_num < 57:
        karana_name = MOVABLE_KARANAS[(karana_num - 1) % len(MOVABLE_KARANAS)]
    else:
        karana_name = ["Shakuni", "Chatushpada", "Naga"][karana_num - 57]
    
    # Vara
    VARAS = [
        "Ravivara (Sunday)", "Somavara (Monday)", "Mangalavara (Tuesday)",
        "Budhavara (Wednesday)", "Guruvara (Thursday)", "Shukravara (Friday)", "Shanivara (Saturday)"
    ]
    weekday = datetime.strptime(date_str, "%Y-%m-%d").weekday()
    vara_map = [1, 2, 3, 4, 5, 6, 0] # Monday=0 -> Somavara=1
    vara = VARAS[vara_map[weekday]]
    
    return {
        "date": date_str,
        "vara": vara,
        "tithi": {"number": tithi_num, "paksha": paksha, "name": tithi_name},
        "nakshatra": {"name": moon_nak["nakshatra"], "hindi": moon_nak["nakshatra_hi"], "lord": moon_nak["lord"]},
        "yoga": yoga_name,
        "karana": karana_name,
        "sun_rashi": sun_rashi["rashi"],
        "moon_rashi": moon_rashi["rashi"],
        "moon_rashi_hi": moon_rashi["rashi_hi"],
    }


def generate_kundli(
    name: str,
    birth_date: str,       # "YYYY-MM-DD"
    birth_time: str,       # "HH:MM"
    lat: float,
    lon: float,
    tz_offset: float = 5.5,  # IST default
    language: str = "en",
) -> dict:
    """
    Full Vedic Kundli calculation.
    Returns planetary positions, lagna, nakshatras, and dashas.
    """
    # Parse birth datetime
    dt_str = f"{birth_date} {birth_time}"
    birth_dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
    
    # Julian Day
    jd = datetime_to_jd(birth_dt, tz_offset)
    
    # Calculate all planets
    planets_data = {}
    rahu_lon = None
    
    for planet_name, planet_id in PLANETS.items():
        if planet_name == "Ketu":
            continue
        try:
            target = planet_id if HAS_SWISSEPH else planet_name
            lon_deg = get_sidereal_longitude(target, jd)
            rashi_info = longitude_to_rashi(lon_deg)
            nak_info = longitude_to_nakshatra(lon_deg)
            planets_data[planet_name] = {
                "longitude": round(lon_deg, 4),
                **rashi_info,
                **nak_info,
            }
            if planet_name == "Rahu":
                rahu_lon = lon_deg
        except Exception as e:
            planets_data[planet_name] = {"error": str(e)}
    
    # Ketu = Rahu + 180
    if rahu_lon is not None:
        ketu_lon = (rahu_lon + 180) % 360
        planets_data["Ketu"] = {
            "longitude": round(ketu_lon, 4),
            **longitude_to_rashi(ketu_lon),
            **longitude_to_nakshatra(ketu_lon),
        }
    
    # Lagna (Ascendant)
    lagna = calculate_lagna(jd, lat, lon)
    
    # Houses
    houses = calculate_house_cusps(jd, lat, lon, lagna["longitude"])
    
    # Vimshottari Dasha
    moon_lon = planets_data.get("Moon", {}).get("longitude", 0)
    local_now = datetime.now(timezone(timedelta(hours=tz_offset))).replace(tzinfo=None)
    dashas = calculate_vimshottari_dasha(moon_lon, birth_dt, as_of=local_now)
    
    # Moon sign (Rashi) and Sun sign
    moon_rashi = planets_data.get("Moon", {}).get("rashi", "Unknown")
    sun_rashi = planets_data.get("Sun", {}).get("rashi", "Unknown")
    moon_nakshatra = planets_data.get("Moon", {}).get("nakshatra", "Unknown")
    
    return {
        "name": name,
        "birth_date": birth_date,
        "birth_time": birth_time,
        "birth_lat": lat,
        "birth_lon": lon,
        "language": language,
        "lagna": lagna,
        "moon_sign": moon_rashi,
        "sun_sign": sun_rashi,
        "moon_nakshatra": moon_nakshatra,
        "planets": planets_data,
        "houses": houses,
        "vimshottari_dasha": dashas,
    }
