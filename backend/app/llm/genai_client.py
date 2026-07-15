import base64
from pathlib import Path
from typing import Any

import httpx


class GenAIClient:
    def __init__(
        self,
        endpoint: str,
        api_key: str,
        timeout_seconds: float = 45.0,
        verify_ssl: bool = True,
    ) -> None:
        self.endpoint = endpoint.rstrip("/")
        self.api_key = api_key
        self.timeout_seconds = timeout_seconds
        self.verify_ssl = verify_ssl

    @property
    def headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "api-key": self.api_key,
        }

    async def chat_completions(self, payload: dict[str, Any]) -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=self.timeout_seconds, verify=self.verify_ssl) as client:
            response = await client.post(
                f"{self.endpoint}/v1/chat/completions",
                headers={**self.headers, "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            return response.json()

    async def transcribe(self, model: str, audio_path: str) -> dict[str, Any]:
        path = Path(audio_path)
        async with httpx.AsyncClient(timeout=self.timeout_seconds, verify=self.verify_ssl) as client:
            with path.open("rb") as audio_file:
                response = await client.post(
                    f"{self.endpoint}/v1/audio/transcriptions",
                    headers=self.headers,
                    data={"model": model},
                    files={"file": (path.name, audio_file, "application/octet-stream")},
                )
            response.raise_for_status()
            return response.json()


def image_to_data_url(path: str) -> str:
    image_path = Path(path)
    suffix = image_path.suffix.lower()
    content_type = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".webp": "image/webp",
    }.get(suffix, "image/jpeg")
    data = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:{content_type};base64,{data}"
