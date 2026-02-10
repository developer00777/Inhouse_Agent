"""RAG pipeline configuration."""

from dataclasses import dataclass

from src.config import get_settings


@dataclass
class RAGConfig:
    """Configuration for RAG pipeline."""

    top_k: int = 5
    similarity_threshold: float = 0.7
    chunk_size: int = 512
    chunk_overlap: int = 50
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    collection_name: str = "champions_club_kb"
    persist_directory: str = "./data/chroma"

    @classmethod
    def from_settings(cls) -> "RAGConfig":
        """Create config from application settings."""
        settings = get_settings()
        return cls(
            top_k=settings.rag_top_k,
            similarity_threshold=settings.rag_similarity_threshold,
            chunk_size=settings.rag_chunk_size,
            chunk_overlap=settings.rag_chunk_overlap,
            embedding_model=settings.embedding_model,
            collection_name=settings.chroma_collection_name,
            persist_directory=settings.chroma_persist_directory,
        )
