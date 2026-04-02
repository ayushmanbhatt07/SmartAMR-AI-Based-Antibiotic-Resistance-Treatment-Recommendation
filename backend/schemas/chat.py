# schemas/chat.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ChatMessage(BaseModel):
    role: str        # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str = ""
    prediction_context: Optional[dict] = None
    history: List[ChatMessage] = []
    session_id: Optional[int] = None        # ← pass this to continue a session


class ChatResponse(BaseModel):
    reply: str
    history: List[ChatMessage]
    session_id: int                          # ← always returned so frontend can save it


# ── Session list (for showing past chats) ─────────────────────────────────────
class ChatSessionSummary(BaseModel):
    id: int
    title: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ChatHistoryResponse(BaseModel):
    sessions: List[ChatSessionSummary]