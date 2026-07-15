from ..llm.genai_client import GenAIClient, image_to_data_url
from .provider import VisionAnalysisRequest, VisionAnalysisResult


class GenAIVisionProvider:
    provider_name = "genai_vision"

    def __init__(self, client: GenAIClient, model: str) -> None:
        self.client = client
        self.model = model

    async def analyze(self, request: VisionAnalysisRequest) -> VisionAnalysisResult:
        image_url = image_to_data_url(request.image_path)
        payload = {
            "model": self.model,
            "temperature": 0.1,
            "messages": [
                {
                    "role": "system",
                    "content": (
                        "Return concise crop image observations. Do not provide treatment advice. "
                        "If the image is not related to crops, plants, farming, soil, pests, or agriculture, "
                        "start the response with: OUT_OF_CONTEXT_IMAGE."
                    ),
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": "Identify crop, visible symptoms, possible issues, and confidence."},
                        {"type": "image_url", "image_url": {"url": image_url}},
                    ],
                },
            ],
        }
        data = await self.client.chat_completions(payload)
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return VisionAnalysisResult(
            crop=request.metadata.get("crop_hint") or None,
            visible_symptoms=[content[:500]] if content else [],
            possible_issues=[],
            confidence=0.5 if content else 0.0,
        )
