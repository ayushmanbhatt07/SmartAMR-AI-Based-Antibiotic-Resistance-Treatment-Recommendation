# routes/chat.py
import logging
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.security import get_current_user
from db.database import get_db
from models.chat_history import ChatSession, ChatMessage as ChatMessageModel
from models.user import User
from schemas.chat import (
    ChatRequest, ChatResponse, ChatMessage,
    ChatHistoryResponse, ChatSessionSummary,
)
from services.chatbot import get_opening_message, chat_reply, generate_session_title

router = APIRouter(prefix="/chat", tags=["Chat"])

logger = logging.getLogger(__name__)


def _load_history_from_db(session: ChatSession) -> list[dict]:
    """Convert DB messages to plain dicts for the chatbot service."""
    return [
        {"role": msg.role, "content": msg.content}
        for msg in session.messages
    ]


def _save_messages(
    db: Session,
    session_id: int,
    messages: list[dict],
):
    """Save a list of {role, content} dicts to chat_messages table."""
    for msg in messages:
        db.add(ChatMessageModel(
            session_id=session_id,
            role=msg["role"],
            content=msg["content"],
        ))
    db.commit()


@router.post("/start", response_model=ChatResponse)
def start_chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Start a new chat session and save it to DB.
    Returns session_id — frontend must save this for follow-up messages.
    """
    if not request.prediction_context:
        raise HTTPException(
            status_code=400,
            detail=(
                "prediction_context is required to start a chat. "
                "Run /predict/batch first and pass its response here."
            ),
        )

    # Generate opening message
    try:
        opening = get_opening_message(request.prediction_context)
    except Exception as e:
        logger.warning(f"[CHAT] Opening message failed: {e}")
        opening = (
            "Prediction results loaded. Ask me anything about the "
            "resistance profile or suggested antibiotics. "
            "Always consult a physician before treatment decisions."
        )

    # Auto-generate session title
    title = generate_session_title(request.prediction_context)

    # Save session to DB
    session = ChatSession(
        user_id=current_user.id,
        title=title,
        prediction_context=request.prediction_context,
    )
    db.add(session)
    db.commit()
    db.refresh(session)

    # Save opening message to DB
    _save_messages(db, session.id, [
        {"role": "assistant", "content": opening}
    ])

    history = [ChatMessage(role="assistant", content=opening)]

    return ChatResponse(
        reply=opening,
        history=history,
        session_id=session.id,
    )


@router.post("/message", response_model=ChatResponse)
def send_message(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Send a follow-up message.
    Pass session_id from /chat/start — history is loaded from DB automatically.
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    if not request.session_id:
        raise HTTPException(
            status_code=400,
            detail="session_id is required. Start a session with /chat/start first."
        )

    # Load session from DB
    session = db.query(ChatSession).filter(
        ChatSession.id      == request.session_id,
        ChatSession.user_id == current_user.id,     # security: own sessions only
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    # Load history from DB
    history_dicts = _load_history_from_db(session)

    # Use stored prediction_context from DB (no need to pass it every time)
    prediction_context = session.prediction_context

    # Get reply from LLM
    try:
        reply = chat_reply(
            message=request.message,
            history=history_dicts,
            prediction_context=prediction_context,
        )
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Chat service unavailable: {str(e)}",
        )

    # Save user message + assistant reply to DB
    _save_messages(db, session.id, [
        {"role": "user",      "content": request.message},
        {"role": "assistant", "content": reply},
    ])

    # Build updated history for response
    updated_history = [
        ChatMessage(role=m["role"], content=m["content"])
        for m in history_dicts
    ] + [
        ChatMessage(role="user",      content=request.message),
        ChatMessage(role="assistant", content=reply),
    ]

    return ChatResponse(
        reply=reply,
        history=updated_history,
        session_id=session.id,
    )


@router.get("/sessions", response_model=ChatHistoryResponse)
def get_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get all past chat sessions for the current user.
    """
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == current_user.id
    ).order_by(ChatSession.created_at.desc()).all()

    return ChatHistoryResponse(
        sessions=[
            ChatSessionSummary(
                id=s.id,
                title=s.title,
                created_at=s.created_at,
            )
            for s in sessions
        ]
    )


@router.get("/sessions/{session_id}", response_model=ChatResponse)
def get_session_history(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Load a past chat session by ID — returns full message history.
    """
    session = db.query(ChatSession).filter(
        ChatSession.id      == session_id,
        ChatSession.user_id == current_user.id,
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    history = [
        ChatMessage(role=msg.role, content=msg.content)
        for msg in session.messages
    ]
    last_reply = history[-1].content if history else ""

    return ChatResponse(
        reply=last_reply,
        history=history,
        session_id=session.id,
    )


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a chat session and all its messages.
    """
    session = db.query(ChatSession).filter(
        ChatSession.id      == session_id,
        ChatSession.user_id == current_user.id,
    ).first()

    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    db.query(ChatMessageModel).filter(
        ChatMessageModel.session_id == session_id
    ).delete()
    db.delete(session)
    db.commit()

    return {"message": f"Session {session_id} deleted successfully."}