from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(PROJECT_ROOT / ".env", PROJECT_ROOT / "backend" / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Krishi Copilot API"
    app_version: str = "0.1.0"
    app_env: str = Field(default="development", alias="APP_ENV")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")
    request_id_header: str = Field(default="X-Request-ID", alias="REQUEST_ID_HEADER")
    cors_origins_raw: str = Field(default="http://localhost:5173", alias="BACKEND_CORS_ORIGINS")
    database_url: str = Field(default="sqlite:///./krishi_copilot.db", alias="DATABASE_URL")
    upload_dir: str = Field(default="backend/storage/uploads", alias="UPLOAD_DIR")
    max_upload_mb: int = Field(default=10, alias="MAX_UPLOAD_MB")
    allowed_image_types_raw: str = Field(default="image/jpeg,image/png,image/webp", alias="ALLOWED_IMAGE_TYPES")
    allowed_audio_types_raw: str = Field(default="audio/mpeg,audio/wav,audio/webm", alias="ALLOWED_AUDIO_TYPES")
    enable_auth: bool = Field(default=False, alias="ENABLE_AUTH")
    enable_mock_ai: bool = Field(default=True, alias="ENABLE_MOCK_AI")
    genai_api_endpoint: str = Field(default="https://genailab.tcs.in/", alias="GENAI_API_ENDPOINT")
    genai_api_key: str | None = Field(default=None, alias="GENAI_API_KEY")
    genai_chat_model: str = Field(default="azure/genailab-maas-gpt-4.1", alias="GENAI_CHAT_MODEL")
    genai_vision_model: str = Field(
        default="azure_ai/genailab-maas-Llama-3.2-90B-Vision-Instruct",
        alias="GENAI_VISION_MODEL",
    )
    genai_speech_model: str = Field(default="azure/genailab-maas-whisper", alias="GENAI_SPEECH_MODEL")
    genai_timeout_seconds: float = Field(default=45.0, alias="GENAI_TIMEOUT_SECONDS")
    genai_verify_ssl: bool = Field(default=True, alias="GENAI_VERIFY_SSL")
    models_config_path: str = Field(default="backend/app/config/models.yaml", alias="MODELS_CONFIG_PATH")
    prompt_dir: str = Field(default="backend/app/prompts", alias="PROMPT_DIR")
    knowledge_source_dir: str = Field(default="assets/knowledge", alias="KNOWLEDGE_SOURCE_DIR")
    rag_index_path: str = Field(default="backend/storage/rag/local_knowledge_index.json", alias="RAG_INDEX_PATH")
    rag_chunk_size_tokens: int = Field(default=700, alias="RAG_CHUNK_SIZE_TOKENS")
    rag_chunk_overlap_tokens: int = Field(default=80, alias="RAG_CHUNK_OVERLAP_TOKENS")
    weather_provider: str = Field(default="stub", alias="WEATHER_PROVIDER")
    weather_api_key: str | None = Field(default=None, alias="WEATHER_API_KEY")
    weather_api_endpoint: str = Field(default="https://api.open-meteo.com", alias="WEATHER_API_ENDPOINT")
    weather_geocoding_endpoint: str = Field(
        default="https://geocoding-api.open-meteo.com",
        alias="WEATHER_GEOCODING_ENDPOINT",
    )
    weather_timeout_seconds: float = Field(default=20.0, alias="WEATHER_TIMEOUT_SECONDS")
    weather_verify_ssl: bool = Field(default=True, alias="WEATHER_VERIFY_SSL")

    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]

    @property
    def allowed_image_types(self) -> list[str]:
        return [item.strip() for item in self.allowed_image_types_raw.split(",") if item.strip()]

    @property
    def allowed_audio_types(self) -> list[str]:
        return [item.strip() for item in self.allowed_audio_types_raw.split(",") if item.strip()]

    @property
    def project_root(self) -> Path:
        return PROJECT_ROOT

    def resolve_project_path(self, value: str) -> str:
        path = Path(value)
        if path.is_absolute():
            return str(path)
        return str(self.project_root / path)

    @property
    def resolved_knowledge_source_dir(self) -> str:
        return self.resolve_project_path(self.knowledge_source_dir)

    @property
    def resolved_rag_index_path(self) -> str:
        return self.resolve_project_path(self.rag_index_path)

    @property
    def resolved_prompt_dir(self) -> str:
        return self.resolve_project_path(self.prompt_dir)

    @property
    def resolved_upload_dir(self) -> str:
        return self.resolve_project_path(self.upload_dir)


@lru_cache
def get_settings() -> Settings:
    return Settings()
