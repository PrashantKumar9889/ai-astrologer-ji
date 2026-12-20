"""
Numerology Router
"""
from fastapi import APIRouter, HTTPException
from datetime import date
from pydantic import BaseModel, Field
from services.numerology import generate_numerology_report

router = APIRouter(prefix="/numerology", tags=["numerology"])


class NumerologyRequest(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    birth_date: date
    language: str = "en"


@router.post("/report")
async def numerology_report(req: NumerologyRequest):
    """Generate complete numerology report"""
    try:
        result = generate_numerology_report(
            name=req.name,
            birth_date=req.birth_date.isoformat(),
            language=req.language,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/life-path/{birth_date}")
async def get_life_path(birth_date: date):
    """Calculate Life Path Number"""
    from services.numerology import calculate_life_path, LIFE_PATH_MEANINGS
    try:
        num = calculate_life_path(birth_date.isoformat())
        return {
            "life_path": num,
            "meaning_en": LIFE_PATH_MEANINGS.get(num, {}).get("en", ""),
            "meaning_hi": LIFE_PATH_MEANINGS.get(num, {}).get("hi", ""),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
