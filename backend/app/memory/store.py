from typing import Protocol

from pydantic import BaseModel, Field


class MemoryItem(BaseModel):
    session_id: str
    key: str
    value: str
    metadata: dict[str, str] = Field(default_factory=dict)


class MemoryStore(Protocol):
    async def remember(self, item: MemoryItem) -> None:
        """Persist short-term session memory."""

    async def recall(self, session_id: str) -> list[MemoryItem]:
        """Return session memory for context building."""
