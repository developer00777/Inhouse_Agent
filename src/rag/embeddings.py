"""Embedding generation using sentence-transformers."""

import logging
from typing import Union

from sentence_transformers import SentenceTransformer

from src.rag.config import RAGConfig

logger = logging.getLogger(__name__)


class EmbeddingModel:
    """Wrapper for sentence-transformer embedding model."""

    def __init__(self, config: RAGConfig | None = None):
        """Initialize embedding model."""
        self.config = config or RAGConfig.from_settings()
        self._model = None

    @property
    def model(self) -> SentenceTransformer:
        """Lazy load the model."""
        if self._model is None:
            logger.info(f"Loading embedding model: {self.config.embedding_model}")
            self._model = SentenceTransformer(self.config.embedding_model)
        return self._model

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        embeddings = self.model.encode(texts, convert_to_numpy=True)
        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        """Generate embedding for a query (alias for embed_text)."""
        return self.embed_text(query)


# Global instance
_embedding_model: EmbeddingModel | None = None


def get_embedding_model() -> EmbeddingModel:
    """Get or create the global embedding model instance."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = EmbeddingModel()
    return _embedding_model
