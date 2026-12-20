"""
Chat Router - AI Astrology Chatbot with freemium gating
"""
import json
from fastapi import APIRouter, Depends, HTTPException, Header
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from pydantic import BaseModel, Field
from typing import Optional

from database import get_db
from models.user import User
from models.chat import ChatSession, ChatMessage
from services.llm_service import llm_service
from services.prompt_builder import (
    get_system_prompt,
    build_kundli_context,
    build_numerology_context
)
from config import settings
from routers.auth import get_current_user

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: Optional[str] = None       # chat session ID (from previous messages)
    language: str = "en"                    # "en" or "hi"
    kundli_data: Optional[dict] = None     # optional kundli context
    numerology_data: Optional[dict] = None # optional numerology context
    model: Optional[str] = None


class NewSessionRequest(BaseModel):
    language: str = "en"
    context_type: str = "general"


def ensure_chat_available(user: User) -> None:
    if (
        not user.is_premium
        and settings.FREE_CHAT_LIMIT >= 0
        and user.chat_count >= settings.FREE_CHAT_LIMIT
    ):
        raise HTTPException(status_code=429, detail="Free chat limit reached")


def chats_remaining(user: User) -> int:
    if user.is_premium or settings.FREE_CHAT_LIMIT < 0:
        return -1
    return max(0, settings.FREE_CHAT_LIMIT - user.chat_count)


async def get_user_from_header(
    authorization: str = Header(default=None),
    db: AsyncSession = Depends(get_db)
) -> User | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    return await get_current_user(token, db)


@router.post("/session")
async def create_chat_session(
    req: NewSessionRequest,
    user: User = Depends(get_user_from_header),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chat session"""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    session = ChatSession(
        user_id=user.id,
        language=req.language,
        context_type=req.context_type,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return {"session_id": session.id}


@router.post("/send")
async def send_message(
    req: ChatRequest,
    user: User = Depends(get_user_from_header),
    db: AsyncSession = Depends(get_db),
):
    """Send a message to the AI astrologer (non-streaming)"""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    ensure_chat_available(user)
    if req.model and req.model not in llm_service.get_available_models():
        raise HTTPException(status_code=422, detail="Unsupported model")
    
    # Get or create session
    if req.session_id:
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == req.session_id,
                ChatSession.user_id == user.id
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
    else:
        session = ChatSession(
            user_id=user.id,
            language=req.language,
        )
        db.add(session)
        await db.flush()
    
    # Load recent messages
    if req.session_id:
        result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.session_id == session.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(10)
        )
        recent_messages = list(reversed(result.scalars().all()))
    else:
        recent_messages = []
    
    # Build context
    kundli_ctx = build_kundli_context(req.kundli_data or {}, req.language)
    num_ctx = build_numerology_context(req.numerology_data or {}, req.language)
    context_str = kundli_ctx + num_ctx
    
    # Build messages
    system_prompt = get_system_prompt(req.language)
    if context_str:
        system_prompt += f"\n\n{context_str}"
    
    messages = [{"role": "system", "content": system_prompt}]
    for msg in recent_messages:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": req.message})
    
    # LLM call
    try:
        response = await llm_service.chat_completion(
            messages,
            max_tokens=1024,
            model_name=req.model,
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"AI service error: {str(e)}")
    
    # Save messages
    user_msg = ChatMessage(session_id=session.id, role="user", content=req.message)
    ai_msg = ChatMessage(session_id=session.id, role="assistant", content=response)
    db.add(user_msg)
    db.add(ai_msg)
    await db.flush()

    # Maintain at most 10 messages in history; if exceeded, delete old history and refresh session
    count_res = await db.execute(
        select(func.count(ChatMessage.id)).where(ChatMessage.session_id == session.id)
    )
    total_msgs = count_res.scalar() or 0
    session_refreshed = False
    if total_msgs > 10:
        await db.execute(delete(ChatMessage).where(ChatMessage.session_id == session.id))
        await db.delete(session)
        session = ChatSession(user_id=user.id, language=req.language)
        db.add(session)
        await db.flush()
        session_refreshed = True
    
    # Increment chat count
    user.chat_count += 1
    await db.commit()
    
    return {
        "response": response,
        "session_id": session.id,
        "session_refreshed": session_refreshed,
        "chat_count": user.chat_count,
        "chats_remaining": chats_remaining(user),
        "free_limit": settings.FREE_CHAT_LIMIT,
        "is_premium": user.is_premium,
    }


@router.post("/stream")
async def stream_message(
    req: ChatRequest,
    user: User = Depends(get_user_from_header),
    db: AsyncSession = Depends(get_db),
):
    """Stream response from AI astrologer (SSE)"""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    ensure_chat_available(user)
    if req.model and req.model not in llm_service.get_available_models():
        raise HTTPException(status_code=422, detail="Unsupported model")
    
    # Build context and messages
    kundli_ctx = build_kundli_context(req.kundli_data or {}, req.language)
    num_ctx = build_numerology_context(req.numerology_data or {}, req.language)
    system_prompt = get_system_prompt(req.language) + kundli_ctx + num_ctx
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": req.message},
    ]
    
    async def generate():
        full_response = ""
        async for chunk in llm_service.stream_completion(messages, model_name=req.model):
            full_response += chunk
            yield f"data: {json.dumps({'chunk': chunk})}\n\n"
        
        # Save to DB after streaming
        target_session_id = req.session_id
        try:
            if target_session_id:
                res = await db.execute(
                    select(ChatSession).where(
                        ChatSession.id == target_session_id,
                        ChatSession.user_id == user.id
                    )
                )
                if not res.scalar_one_or_none():
                    raise HTTPException(status_code=404, detail="Session not found")
            
            if not target_session_id:
                session = ChatSession(user_id=user.id, language=req.language)
                db.add(session)
                await db.flush()
                target_session_id = session.id
            
            user_msg = ChatMessage(session_id=target_session_id, role="user", content=req.message)
            ai_msg = ChatMessage(session_id=target_session_id, role="assistant", content=full_response)
            db.add(user_msg)
            db.add(ai_msg)
            user.chat_count += 1
            await db.commit()
        except Exception:
            await db.rollback()
            yield f"data: {json.dumps({'error': 'Could not save chat history'})}\n\n"
            return
        
        yield f"data: {json.dumps({'done': True, 'session_id': target_session_id or 'new'})}\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


@router.get("/history/{session_id}")
async def get_chat_history(
    session_id: str,
    user: User = Depends(get_user_from_header),
    db: AsyncSession = Depends(get_db),
):
    """Get chat history for a session"""
    if not user:
        raise HTTPException(status_code=401, detail="Authentication required")
    
    result = await db.execute(
        select(ChatMessage)
        .join(ChatSession)
        .where(
            ChatSession.id == session_id,
            ChatSession.user_id == user.id
        )
        .order_by(ChatMessage.created_at)
    )
    messages = result.scalars().all()
    return {
        "session_id": session_id,
        "messages": [
            {
                "role": m.role,
                "content": m.content,
                "created_at": m.created_at.isoformat(),
            }
            for m in messages
        ]
    }


@router.post("/preview-prompt")
async def preview_llm_prompt(
    req: ChatRequest,
    user: User = Depends(get_user_from_header),
    db: AsyncSession = Depends(get_db),
):
    """Preview the exact payload and retrieval context sent to the LLM before generation"""
    recent_messages = []
    if user and req.session_id:
        result = await db.execute(
            select(ChatMessage)
            .join(ChatSession)
            .where(
                ChatSession.id == req.session_id,
                ChatSession.user_id == user.id,
            )
            .order_by(ChatMessage.created_at.desc())
            .limit(10)
        )
        recent_messages = list(reversed(result.scalars().all()))

    kundli_ctx = build_kundli_context(req.kundli_data or {}, req.language)
    num_ctx = build_numerology_context(req.numerology_data or {}, req.language)
    retrieval_context = [ctx.strip() for ctx in (kundli_ctx, num_ctx) if ctx and ctx.strip()]

    base_system_prompt = get_system_prompt(req.language)
    full_system_prompt = base_system_prompt
    if retrieval_context:
        full_system_prompt += "\n\n" + "\n".join(retrieval_context)

    messages = [{"role": "system", "content": full_system_prompt}]
    for msg in recent_messages:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": req.message})

    return {
        "user_message": req.message,
        "language": req.language,
        "base_system_prompt": base_system_prompt,
        "kundli_context": kundli_ctx.strip(),
        "numerology_context": num_ctx.strip(),
        "retrieval_context": retrieval_context,
        "recent_messages": [{"role": m.role, "content": m.content} for m in recent_messages],
        "messages_sent_to_llm": messages,
    }


@router.get("/models")
async def list_models():
    """Get list of available LLM models"""
    return {"models": llm_service.get_available_models(), "current": llm_service.model}
