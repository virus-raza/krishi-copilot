from ..schemas.knowledge import KnowledgeChunk
from .local_index import LocalKnowledgeIndex
from .retriever import RetrievalRequest, RetrievedChunk
from .tokenizer import tokenize


class KeywordRetriever:
    def __init__(self, index_path: str) -> None:
        self.index = LocalKnowledgeIndex(index_path)

    async def retrieve(self, request: RetrievalRequest) -> list[RetrievedChunk]:
        query_tokens = set(tokenize(request.query))
        if not query_tokens:
            return []

        scored_chunks = [
            (self._score(chunk, query_tokens, request.filters), chunk)
            for chunk in self.index.read_chunks()
        ]
        matches = [(score, chunk) for score, chunk in scored_chunks if score > 0]
        matches.sort(key=lambda item: item[0], reverse=True)

        return [
            RetrievedChunk(
                content=chunk.content,
                source=chunk.metadata.source,
                title=chunk.metadata.title,
                score=score,
                metadata=chunk.metadata.model_dump(mode="json"),
            )
            for score, chunk in matches[: request.top_k]
        ]

    @staticmethod
    def _score(chunk: KnowledgeChunk, query_tokens: set[str], filters: dict[str, str]) -> float:
        metadata = chunk.metadata.model_dump(mode="json")
        for key, expected in filters.items():
            if expected and str(metadata.get(key, "")).lower() != expected.lower():
                return 0.0

        chunk_tokens = set(tokenize(chunk.content))
        overlap = len(query_tokens.intersection(chunk_tokens))
        if overlap == 0:
            return 0.0

        metadata_bonus = sum(
            0.25
            for value in metadata.values()
            if isinstance(value, str) and tokenize(value) and query_tokens.intersection(tokenize(value))
        )
        return round(overlap + metadata_bonus, 4)
