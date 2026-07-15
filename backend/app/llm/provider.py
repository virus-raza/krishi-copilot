from typing import Any, Protocol

from pydantic import BaseModel, Field


class LLMRequest(BaseModel):
    prompt_name: str
    messages: list[dict[str, str]]
    temperature: float = 0.1
    metadata: dict[str, str] = Field(default_factory=dict)


class LLMResponse(BaseModel):
    content: str
    model: str
    usage: dict[str, Any] = Field(default_factory=dict)


class LLMProvider(Protocol):
    async def generate(self, request: LLMRequest) -> LLMResponse:
        """Generate a response from a configured language model."""
