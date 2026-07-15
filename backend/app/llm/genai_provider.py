from .genai_client import GenAIClient
from .provider import LLMRequest, LLMResponse


class GenAILLMProvider:
    def __init__(self, client: GenAIClient, model: str) -> None:
        self.client = client
        self.model = model

    async def generate(self, request: LLMRequest) -> LLMResponse:
        payload = {
            "model": self.model,
            "messages": request.messages,
            "temperature": request.temperature,
        }
        data = await self.client.chat_completions(payload)
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return LLMResponse(content=content, model=self.model, usage=data.get("usage", {}))
