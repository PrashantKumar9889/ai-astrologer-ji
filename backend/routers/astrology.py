"""
Astrology Router - Kundli generation and chart endpoints
"""
# pyrefly: ignore[missing-import]
from fastapi import APIRouter, HTTPException, Query
from datetime import date as Date, time as Time
from pydantic import BaseModel, Field

from services.astrology_engine import generate_kundli

router = APIRouter(prefix="/astrology", tags=["astrology"])


class KundliRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    birth_date: Date
    birth_time: Time
    birth_place: str = Field(max_length=200)
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    tz_offset: float = Field(default=5.5, ge=-12, le=14)
    language: str = "en"


@router.post("/kundli")
async def create_kundli(req: KundliRequest):
    """Generate a complete Vedic Kundli"""
    try:
        result = generate_kundli(
            name=req.name,
            birth_date=req.birth_date.isoformat(),
            birth_time=req.birth_time.strftime("%H:%M"),
            lat=req.lat,
            lon=req.lon,
            tz_offset=req.tz_offset,
            language=req.language,
        )
        result["birth_place"] = req.birth_place
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Kundli calculation failed: {str(e)}")


@router.get("/rashis")
async def get_rashis():
    """Get list of all 12 Rashis"""
    from services.astrology_engine import RASHIS, RASHIS_HI
    return [{"index": i, "name": r, "hindi": RASHIS_HI[i]} for i, r in enumerate(RASHIS)]


@router.get("/nakshatras")
async def get_nakshatras():
    """Get list of all 27 Nakshatras"""
    from services.astrology_engine import NAKSHATRAS, NAKSHATRAS_HI, NAKSHATRA_LORDS
    return [
        {
            "index": i,
            "name": NAKSHATRAS[i],
            "hindi": NAKSHATRAS_HI[i],
            "lord": NAKSHATRA_LORDS[i],
        }
        for i in range(27)
    ]


@router.get("/daily-panchang")
async def get_daily_panchang(
    date: Date = Query(default=None, description="Date YYYY-MM-DD"),
    lat: float = Query(default=28.6139, ge=-90, le=90, description="Latitude"),
    lon: float = Query(default=77.2090, ge=-180, le=180, description="Longitude"),
    tz_offset: float = Query(default=5.5, ge=-12, le=14, description="Timezone offset"),
):
    """Get Panchang (Hindu almanac) for a given day"""
    from datetime import date as dt_date
    from services.astrology_engine import get_daily_panchang_data
    
    if not date:
        date = dt_date.today()
    
    try:
        return get_daily_panchang_data(date.isoformat(), lat, lon, tz_offset)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
