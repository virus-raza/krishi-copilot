from typing import Any, Protocol

from pydantic import BaseModel, Field


class RetrievalRequest(BaseModel):
    query: str
    language: str = "en"
    filters: dict[str, str] = Field(default_factory=dict)
    top_k: int = 5


class RetrievedChunk(BaseModel):
    content: str
    source: str
    title: str | None = None
    score: float | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Retriever(Protocol):
    async def retrieve(self, request: RetrievalRequest) -> list[RetrievedChunk]:
        """Return source-backed knowledge chunks for prompt assembly."""
