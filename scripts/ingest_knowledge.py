import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.app.config.settings import get_settings
from backend.app.rag.ingestion import KnowledgeIngestionService


def main() -> None:
    settings = get_settings()
    service = KnowledgeIngestionService(
        source_dir=settings.resolved_knowledge_source_dir,
        index_path=settings.resolved_rag_index_path,
        chunk_size_tokens=settings.rag_chunk_size_tokens,
        chunk_overlap_tokens=settings.rag_chunk_overlap_tokens,
    )
    stats = service.ingest()
    print(stats.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
