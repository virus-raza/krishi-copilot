from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


MessageRole = Literal["user", "assistant", "system"]


class ConversationMessageCreate(BaseModel):
    role: MessageRole
    content: str = Field(min_length=1, max_length=4000)
    language: str = Field(default="en", min_length=2, max_length=8)
    metadata: dict[str, str] = Field(default_factory=dict)


class ConversationMessageResponse(BaseModel):
    id: str
    session_id: str
    role: MessageRole
    content: str
    language: str
    metadata: dict[str, str]
    created_at: datetime


class ConversationSummaryResponse(BaseModel):
    session_id: str
    messages: list[ConversationMessageResponse]
    total: int
