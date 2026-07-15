from datetime import datetime

from pydantic import BaseModel, Field


class KnowledgeSourceMetadata(BaseModel):
    source_id: str
    title: str
    source: str
    language: str = "en"
    crop: str | None = None
    disease: str | None = None
    region: str | None = None
    category: str = "general"
    topic: str | None = None
    version: str | None = None
    confidence: float | None = None


class KnowledgeDocument(BaseModel):
    metadata: KnowledgeSourceMetadata
    content: str = Field(min_length=1)


class KnowledgeChunk(BaseModel):
    chunk_id: str
    source_id: str
    content: str
    token_count: int
    metadata: KnowledgeSourceMetadata


class KnowledgeIndexStats(BaseModel):
    index_path: str
    document_count: int
    chunk_count: int
    updated_at: datetime | None = None


class KnowledgeSearchResponse(BaseModel):
    query: str
    items: list[KnowledgeChunk]
    total: int
