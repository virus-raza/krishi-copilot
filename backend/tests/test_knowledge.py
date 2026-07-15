from pathlib import Path

from fastapi.testclient import TestClient

try:
    from backend.app.config.settings import get_settings
    from backend.app.main import app
    from backend.app.rag.chunker import TextChunker
    from backend.app.rag.ingestion import KnowledgeIngestionService
    from backend.app.rag.keyword_retriever import KeywordRetriever
    from backend.app.rag.retriever import RetrievalRequest
    from backend.app.schemas.knowledge import KnowledgeDocument, KnowledgeSourceMetadata
except ModuleNotFoundError:
    from app.config.settings import get_settings
    from app.main import app
    from app.rag.chunker import TextChunker
    from app.rag.ingestion import KnowledgeIngestionService
    from app.rag.keyword_retriever import KeywordRetriever
    from app.rag.retriever import RetrievalRequest
    from app.schemas.knowledge import KnowledgeDocument, KnowledgeSourceMetadata


TEST_INDEX_PATH = Path("storage/test-indexes/knowledge_index_contract.json")


def _remove_test_index() -> None:
    if TEST_INDEX_PATH.exists():
        TEST_INDEX_PATH.unlink()


def test_text_chunker_creates_overlapping_chunks() -> None:
    document = KnowledgeDocument(
        metadata=KnowledgeSourceMetadata(
            source_id="test-source",
            title="Test Source",
            source="unit-test",
        ),
        content="one two three four five six seven",
    )

    chunks = TextChunker(chunk_size_tokens=4, chunk_overlap_tokens=1).chunk(document)

    assert len(chunks) == 2
    assert chunks[0].content == "one two three four"
    assert chunks[1].content == "four five six seven"


def test_ingestion_builds_local_index() -> None:
    _remove_test_index()
    service = KnowledgeIngestionService(
        source_dir="../assets/knowledge",
        index_path=str(TEST_INDEX_PATH),
        chunk_size_tokens=80,
        chunk_overlap_tokens=10,
    )

    stats = service.ingest()

    assert stats.document_count >= 2
    assert stats.chunk_count >= 2
    assert TEST_INDEX_PATH.exists()


async def test_keyword_retriever_returns_source_backed_chunks() -> None:
    _remove_test_index()
    KnowledgeIngestionService(
        source_dir="../assets/knowledge",
        index_path=str(TEST_INDEX_PATH),
        chunk_size_tokens=80,
        chunk_overlap_tokens=10,
    ).ingest()

    results = await KeywordRetriever(str(TEST_INDEX_PATH)).retrieve(
        RetrievalRequest(query="rice yellowing water stress", top_k=3)
    )

    assert results
    assert results[0].title == "Sample Rice Leaf Yellowing Advisory"
    assert results[0].source == "Krishi Copilot development sample"


def test_knowledge_api_status_ingest_and_search() -> None:
    _remove_test_index()

    class TestSettings:
        resolved_rag_index_path = str(TEST_INDEX_PATH)
        resolved_knowledge_source_dir = "../assets/knowledge"
        rag_chunk_size_tokens = 80
        rag_chunk_overlap_tokens = 10

    app.dependency_overrides[get_settings] = lambda: TestSettings()
    client = TestClient(app)
    try:
        ingest_response = client.post("/api/v1/knowledge/ingest")
        assert ingest_response.status_code == 200
        assert ingest_response.json()["chunk_count"] >= 2

        search_response = client.get("/api/v1/knowledge/search", params={"query": "tomato humidity"})
        assert search_response.status_code == 200
        payload = search_response.json()
        assert payload["total"] >= 1
        assert payload["items"][0]["metadata"]["crop"] == "tomato"
    finally:
        app.dependency_overrides.clear()
