"""Context retriever for RAG pipeline."""

import logging
from typing import Any

from src.rag.config import RAGConfig
from src.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class ContextRetriever:
    """Retrieves relevant context from the knowledge base."""

    def __init__(self, vector_store: VectorStore, config: RAGConfig | None = None):
        """Initialize the retriever."""
        self.vector_store = vector_store
        self.config = config or RAGConfig.from_settings()

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        threshold: float | None = None,
        category: str | None = None,
    ) -> list[dict[str, Any]]:
        """Retrieve relevant documents for a query."""
        top_k = top_k or self.config.top_k
        threshold = threshold or self.config.similarity_threshold

        # Build filter if category specified
        where_filter = {"category": category} if category else None

        if where_filter:
            results = self.vector_store.query(
                query=query,
                n_results=top_k,
                where=where_filter,
            )
            # Manual threshold filtering for filtered queries
            filtered = []
            if results["documents"] and results["documents"][0]:
                for doc, metadata, distance in zip(
                    results["documents"][0],
                    results["metadatas"][0],
                    results["distances"][0],
                ):
                    similarity = 1 - distance
                    if similarity >= threshold:
                        filtered.append({
                            "document": doc,
                            "metadata": metadata,
                            "similarity": similarity,
                        })
            return filtered
        else:
            return self.vector_store.query_with_threshold(
                query=query,
                n_results=top_k,
                threshold=threshold,
            )

    def retrieve_for_intent(self, intent: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Retrieve documents related to a specific intent."""
        return self.retrieve(
            query=f"intent: {intent}",
            top_k=top_k,
            category="intents",
        )

    def retrieve_scripts(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Retrieve response scripts relevant to a query."""
        return self.retrieve(
            query=query,
            top_k=top_k,
            category="scripts",
        )

    def retrieve_entities(self, query: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Retrieve entity information relevant to a query."""
        return self.retrieve(
            query=query,
            top_k=top_k,
            category="entities",
        )

    def format_context(self, documents: list[dict[str, Any]]) -> str:
        """Format retrieved documents into a context string."""
        if not documents:
            return "No relevant context found."

        context_parts = []
        for i, doc in enumerate(documents, 1):
            source = doc.get("metadata", {}).get("source", "Unknown")
            content = doc.get("document", "")
            similarity = doc.get("similarity", 0)
            context_parts.append(
                f"[Source {i}: {source} (relevance: {similarity:.2f})]\n{content}"
            )

        return "\n\n".join(context_parts)
