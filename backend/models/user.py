import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Float, Text
from sqlalchemy.orm import relationship
from database import Base


def utcnow():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(100), nullable=True)
    email = Column(String(200), unique=True, nullable=True)
    hashed_password = Column(String(256), nullable=True)
    
    # Guest session tracking
    session_id = Column(String(100), unique=True, nullable=True, index=True)
    
    # Subscription (Unlimited free access)
    is_premium = Column(Boolean, default=False)
    chat_count = Column(Integer, default=0)
    
    # Birth details (optional, saved for convenience)
    birth_name = Column(String(200), nullable=True)
    birth_date = Column(String(20), nullable=True)
    birth_time = Column(String(20), nullable=True)
    birth_place = Column(String(200), nullable=True)
    birth_lat = Column(Float, nullable=True)
    birth_lon = Column(Float, nullable=True)
    birth_tz = Column(String(50), nullable=True)
    
    # Language preference
    language = Column(String(10), default="en")  # "en" or "hi"

    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    chats = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")
