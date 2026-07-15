from uuid import uuid5, NAMESPACE_URL

from ..schemas.knowledge import KnowledgeChunk, KnowledgeDocument
from .tokenizer import tokenize


class TextChunker:
    def __init__(self, chunk_size_tokens: int, chunk_overlap_tokens: int) -> None:
        if chunk_size_tokens <= 0:
            raise ValueError("chunk_size_tokens must be greater than zero.")
        if chunk_overlap_tokens < 0:
            raise ValueError("chunk_overlap_tokens cannot be negative.")
        if chunk_overlap_tokens >= chunk_size_tokens:
            raise ValueError("chunk_overlap_tokens must be smaller than chunk_size_tokens.")

        self.chunk_size_tokens = chunk_size_tokens
        self.chunk_overlap_tokens = chunk_overlap_tokens

    def chunk(self, document: KnowledgeDocument) -> list[KnowledgeChunk]:
        tokens = tokenize(document.content)
        if not tokens:
            return []

        chunks: list[KnowledgeChunk] = []
        step = self.chunk_size_tokens - self.chunk_overlap_tokens

        for index, start in enumerate(range(0, len(tokens), step)):
            token_slice = tokens[start : start + self.chunk_size_tokens]
            if not token_slice:
                continue

            content = " ".join(token_slice)
            chunk_id = str(uuid5(NAMESPACE_URL, f"{document.metadata.source_id}:{index}:{content}"))
            chunks.append(
                KnowledgeChunk(
                    chunk_id=chunk_id,
                    source_id=document.metadata.source_id,
                    content=content,
                    token_count=len(token_slice),
                    metadata=document.metadata,
                )
            )

            if start + self.chunk_size_tokens >= len(tokens):
                break

        return chunks
