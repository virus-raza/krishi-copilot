from typing import Protocol

from pydantic import BaseModel, Field


class ValidationResult(BaseModel):
    passed: bool
    code: str | None = None
    message: str | None = None
    details: dict[str, str] = Field(default_factory=dict)


class GuardrailValidator(Protocol):
    async def validate_input(self, payload: dict) -> ValidationResult:
        """Validate user input before orchestration."""

    async def validate_response(self, payload: dict) -> ValidationResult:
        """Validate model output before returning it to the user."""
