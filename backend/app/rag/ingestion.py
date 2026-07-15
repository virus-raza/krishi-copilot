from ..schemas.knowledge import KnowledgeIndexStats
from .chunker import TextChunker
from .local_index import LocalKnowledgeIndex
from .source_loader import KnowledgeSourceLoader


class KnowledgeIngestionService:
    def __init__(
        self,
        source_dir: str,
        index_path: str,
        chunk_size_tokens: int,
        chunk_overlap_tokens: int,
    ) -> None:
        self.source_dir = source_dir
        self.loader = KnowledgeSourceLoader()
        self.chunker = TextChunker(chunk_size_tokens, chunk_overlap_tokens)
        self.index = LocalKnowledgeIndex(index_path)

    def ingest(self) -> KnowledgeIndexStats:
        documents = self.loader.load_directory(self.source_dir)
        chunks = []
        for document in documents:
            chunks.extend(self.chunker.chunk(document))

        return self.index.write(chunks)
