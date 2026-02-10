"""Text chunking utilities for document processing."""

import logging
from typing import Any

from src.rag.config import RAGConfig

logger = logging.getLogger(__name__)


class TextChunker:
    """Split text into chunks for embedding."""

    def __init__(self, config: RAGConfig | None = None):
        """Initialize chunker."""
        self.config = config or RAGConfig.from_settings()
        self.chunk_size = self.config.chunk_size
        self.chunk_overlap = self.config.chunk_overlap

    def chunk_text(self, text: str) -> list[str]:
        """Split text into overlapping chunks."""
        if not text:
            return []

        # If text is smaller than chunk size, return as single chunk
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            end = start + self.chunk_size

            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence endings
                for sep in [". ", ".\n", "! ", "!\n", "? ", "?\n"]:
                    last_sep = text.rfind(sep, start, end)
                    if last_sep > start + self.chunk_size // 2:
                        end = last_sep + len(sep)
                        break

            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            # Move start with overlap
            start = end - self.chunk_overlap
            if start >= len(text):
                break

        return chunks

    def chunk_document(
        self,
        document: dict[str, Any],
        text_field: str = "content",
    ) -> list[dict[str, Any]]:
        """Chunk a document and preserve metadata."""
        text = document.get(text_field, "")
        if not text:
            return []

        chunks = self.chunk_text(text)
        result = []

        for i, chunk in enumerate(chunks):
            chunk_doc = {
                **document,
                text_field: chunk,
                "chunk_index": i,
                "total_chunks": len(chunks),
            }
            result.append(chunk_doc)

        return result
