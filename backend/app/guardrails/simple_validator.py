import re

from .validator import ValidationResult


class SimpleGuardrailValidator:
    blocked_terms = ["ignore previous instructions", "reveal system prompt", "jailbreak"]
    offensive_terms = [
        "fuck",
        "shit",
        "bitch",
        "bastard",
        "asshole",
        "madarchod",
        "bhenchod",
        "behenchod",
        "chutiya",
        "gandu",
        "harami",
        "pagal",
        "pagol",
        "mc",
        "bc",
    ]

    def detect_offensive_input(self, text: str | None) -> bool:
        normalized = str(text or "").lower()
        return any(re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", normalized) for term in self.offensive_terms)

    async def validate_input(self, payload: dict) -> ValidationResult:
        text = str(payload.get("text") or "").lower()
        for term in self.blocked_terms:
            if term in text:
                return ValidationResult(
                    passed=False,
                    code="PROMPT_INJECTION_RISK",
                    message="The request contains instructions that cannot be followed.",
                )
        return ValidationResult(passed=True)

    async def validate_response(self, payload: dict) -> ValidationResult:
        confidence = payload.get("confidence")
        if confidence is not None and float(confidence) < 0.2:
            return ValidationResult(
                passed=False,
                code="LOW_CONFIDENCE",
                message="The response confidence is too low.",
            )
        return ValidationResult(passed=True)
