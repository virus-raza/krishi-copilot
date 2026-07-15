import json
from datetime import UTC, datetime
from pathlib import Path

from ..schemas.knowledge import KnowledgeChunk, KnowledgeIndexStats


class LocalKnowledgeIndex:
    def __init__(self, index_path: str) -> None:
        self.index_path = Path(index_path)

    def write(self, chunks: list[KnowledgeChunk]) -> KnowledgeIndexStats:
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "updated_at": datetime.now(UTC).isoformat(),
            "chunks": [chunk.model_dump(mode="json") for chunk in chunks],
        }
        with self.index_path.open("w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

        return self.stats()

    def read_chunks(self) -> list[KnowledgeChunk]:
        if not self.index_path.exists():
            return []

        with self.index_path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        return [KnowledgeChunk.model_validate(item) for item in payload.get("chunks", [])]

    def stats(self) -> KnowledgeIndexStats:
        chunks = self.read_chunks()
        source_ids = {chunk.source_id for chunk in chunks}
        updated_at = None

        if self.index_path.exists():
            with self.index_path.open("r", encoding="utf-8") as file:
                payload = json.load(file)
            raw_updated_at = payload.get("updated_at")
            updated_at = datetime.fromisoformat(raw_updated_at) if raw_updated_at else None

        return KnowledgeIndexStats(
            index_path=str(self.index_path),
            document_count=len(source_ids),
            chunk_count=len(chunks),
            updated_at=updated_at,
        )
