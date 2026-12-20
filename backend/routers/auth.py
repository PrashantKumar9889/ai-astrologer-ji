"""
Auth Router - Guest sessions + basic user registration
"""
import uuid
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, Field
from passlib.context import CryptContext
from jose import JWTError, jwt

from database import get_db
from models.user import User
from config import settings

router = APIRouter(prefix="/auth", tags=["auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_token(data: dict) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    data.update({"exp": expire})
    return jwt.encode(data, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


async def get_current_user(token: str, db: AsyncSession) -> User | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            return None
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    except JWTError:
        return None


class GuestSessionResponse(BaseModel):
    session_id: str
    token: str
    chat_count: int
    free_limit: int
    is_premium: bool


class RegisterRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=72)
    language: str = "en"


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=200, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str


@router.post("/guest", response_model=GuestSessionResponse)
async def create_guest_session(db: AsyncSession = Depends(get_db)):
    """Create a guest session for immediate use without registration"""
    session_id = str(uuid.uuid4())
    user = User(
        session_id=session_id,
        language="en",
        chat_count=0,
        is_premium=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    token = create_token({"sub": user.id, "type": "guest"})
    return GuestSessionResponse(
        session_id=session_id,
        token=token,
        chat_count=user.chat_count,
        free_limit=settings.FREE_CHAT_LIMIT,
        is_premium=user.is_premium,
    )


@router.post("/register")
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    """Register a new user account"""
    result = await db.execute(select(User).where(User.email == req.email))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed = pwd_context.hash(req.password)
    user = User(
        name=req.name,
        email=req.email.lower(),
        hashed_password=hashed,
        language=req.language,
        is_premium=False,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    token = create_token({"sub": user.id, "type": "user"})
    return {"token": token, "user_id": user.id, "name": user.name}


@router.post("/login")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    """Login with email and password"""
    result = await db.execute(select(User).where(User.email == req.email.lower()))
    user = result.scalar_one_or_none()
    
    if not user or not user.hashed_password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not pwd_context.verify(req.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_token({"sub": user.id, "type": "user"})
    return {"token": token, "user_id": user.id, "name": user.name, "is_premium": user.is_premium}


@router.get("/status")
async def get_status(
    authorization: str = Header(default=""),
    db: AsyncSession = Depends(get_db),
):
    """Get current user/session status"""
    token = authorization.removeprefix("Bearer ").strip()
    user = await get_current_user(token, db) if token else None
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return {
        "user_id": user.id,
        "name": user.name,
        "is_premium": user.is_premium,
        "chat_count": user.chat_count,
        "free_limit": settings.FREE_CHAT_LIMIT,
        "chats_remaining": (
            -1 if user.is_premium or settings.FREE_CHAT_LIMIT < 0
            else max(0, settings.FREE_CHAT_LIMIT - user.chat_count)
        ),
        "language": user.language,
    }
