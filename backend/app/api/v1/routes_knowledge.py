from fastapi import APIRouter, Depends, Query

from ...config.settings import Settings, get_settings
from ...rag.ingestion import KnowledgeIngestionService
from ...rag.keyword_retriever import KeywordRetriever
from ...rag.local_index import LocalKnowledgeIndex
from ...rag.retriever import RetrievalRequest
from ...schemas.knowledge import KnowledgeIndexStats, KnowledgeSearchResponse

router = APIRouter(prefix="/knowledge")


@router.get("/status", response_model=KnowledgeIndexStats)
async def get_knowledge_status(settings: Settings = Depends(get_settings)) -> KnowledgeIndexStats:
    return LocalKnowledgeIndex(settings.resolved_rag_index_path).stats()


@router.post("/ingest", response_model=KnowledgeIndexStats)
async def ingest_knowledge(settings: Settings = Depends(get_settings)) -> KnowledgeIndexStats:
    service = KnowledgeIngestionService(
        source_dir=settings.resolved_knowledge_source_dir,
        index_path=settings.resolved_rag_index_path,
        chunk_size_tokens=settings.rag_chunk_size_tokens,
        chunk_overlap_tokens=settings.rag_chunk_overlap_tokens,
    )
    return service.ingest()


@router.get("/search", response_model=KnowledgeSearchResponse)
async def search_knowledge(
    query: str = Query(min_length=1),
    top_k: int = Query(default=5, ge=1, le=20),
    language: str = Query(default="en", min_length=2, max_length=8),
    settings: Settings = Depends(get_settings),
) -> KnowledgeSearchResponse:
    retriever = KeywordRetriever(settings.resolved_rag_index_path)
    results = await retriever.retrieve(RetrievalRequest(query=query, top_k=top_k, language=language))
    chunks = [
        item
        for item in LocalKnowledgeIndex(settings.resolved_rag_index_path).read_chunks()
        if any(item.content == result.content for result in results)
    ]
    return KnowledgeSearchResponse(query=query, items=chunks, total=len(chunks))
