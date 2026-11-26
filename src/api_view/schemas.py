"""api_view 层的数据模型（与前端 SSE/JSON 契约对应）。"""

from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str
    thread_id: Optional[str] = None
    user_id: Optional[str] = None


class Message(BaseModel):
    id: str
    role: str
    content: str = ""
    created_at: datetime = Field(default_factory=datetime.now)
    tool_calls: Optional[Any] = None
    tool_call_id: Optional[str] = None
    source: Optional[str] = None
    tool_name: Optional[str] = None
    tool_status: Optional[str] = None
    text: Optional[str] = None
    images: Optional[Any] = None
    args: Optional[Any] = None


class ChatResponse(BaseModel):
    thread_id: str
    messages: List[Message]


class Session(BaseModel):
    thread_id: str
    title: str
    created_at: datetime
    updated_at: datetime
    message_count: int


class SessionListResponse(BaseModel):
    sessions: List[Session]
    total: int
    page: int
    limit: int


class SessionMessagesResponse(BaseModel):
    thread_id: str
    messages: List[Message]


class DeleteSessionResponse(BaseModel):
    success: bool
    message: str
