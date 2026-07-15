from typing import Literal

from pydantic import BaseModel


IntentName = Literal[
    "crop_diagnosis",
    "weather_advisory",
    "fertilizer_guidance",
    "general_farming_question",
]


class IntentResult(BaseModel):
    name: IntentName
    confidence: float
    signals: list[str]


class IntentDetector:
    def detect(self, text: str | None, has_image: bool = False) -> IntentResult:
        normalized = (text or "").lower()
        signals: list[str] = []

        if has_image:
            signals.append("image_input")
            return IntentResult(name="crop_diagnosis", confidence=0.75, signals=signals)

        if any(term in normalized for term in ["yellow", "spot", "leaf", "disease", "pest"]):
            signals.append("symptom_terms")
            return IntentResult(name="crop_diagnosis", confidence=0.7, signals=signals)

        if any(term in normalized for term in ["rain", "weather", "humidity", "temperature"]):
            signals.append("weather_terms")
            return IntentResult(name="weather_advisory", confidence=0.65, signals=signals)

        if any(term in normalized for term in ["fertilizer", "nitrogen", "soil"]):
            signals.append("soil_or_fertilizer_terms")
            return IntentResult(name="fertilizer_guidance", confidence=0.65, signals=signals)

        return IntentResult(name="general_farming_question", confidence=0.5, signals=["fallback"])
