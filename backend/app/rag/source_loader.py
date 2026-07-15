import json
from pathlib import Path

from ..schemas.knowledge import KnowledgeDocument


class KnowledgeSourceLoader:
    def load_directory(self, source_dir: str) -> list[KnowledgeDocument]:
        directory = Path(source_dir)
        if not directory.exists():
            return []

        documents: list[KnowledgeDocument] = []
        for path in sorted(directory.glob("*.json")):
            documents.extend(self.load_file(path))
        return documents

    def load_file(self, path: Path) -> list[KnowledgeDocument]:
        with path.open("r", encoding="utf-8") as file:
            payload = json.load(file)

        if isinstance(payload, list):
            return [KnowledgeDocument.model_validate(item) for item in payload]

        if isinstance(payload, dict) and "documents" in payload:
            return [KnowledgeDocument.model_validate(item) for item in payload["documents"]]

        return [KnowledgeDocument.model_validate(payload)]
