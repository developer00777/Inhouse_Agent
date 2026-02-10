"""ChromaDB vector store for document storage and retrieval."""

import logging
import os
from typing import Any, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from src.rag.config import RAGConfig
from src.rag.embeddings import get_embedding_model

logger = logging.getLogger(__name__)


class VectorStore:
    """ChromaDB-based vector store for knowledge base."""

    def __init__(self, config: RAGConfig | None = None):
        """Initialize vector store."""
        self.config = config or RAGConfig.from_settings()
        self.embedding_model = get_embedding_model()

        # Ensure persist directory exists
        os.makedirs(self.config.persist_directory, exist_ok=True)

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=self.config.persist_directory,
            settings=ChromaSettings(
                anonymized_telemetry=False,
            ),
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=self.config.collection_name,
            metadata={"hnsw:space": "cosine"},
        )

        logger.info(
            f"Vector store initialized. Collection '{self.config.collection_name}' "
            f"has {self.collection.count()} documents."
        )

    def add_documents(
        self,
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str] | None = None,
    ) -> list[str]:
        """Add documents to the vector store."""
        if not documents:
            return []

        # Generate IDs if not provided
        if ids is None:
            existing_count = self.collection.count()
            ids = [f"doc_{existing_count + i}" for i in range(len(documents))]

        # Generate embeddings
        embeddings = self.embedding_model.embed_texts(documents)

        # Add to collection
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas or [{}] * len(documents),
            ids=ids,
        )

        logger.info(f"Added {len(documents)} documents to vector store")
        return ids

    def query(
        self,
        query: str,
        n_results: int | None = None,
        where: dict[str, Any] | None = None,
        where_document: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Query the vector store for similar documents."""
        n_results = n_results or self.config.top_k

        # Generate query embedding
        query_embedding = self.embedding_model.embed_query(query)

        # Query collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            where_document=where_document,
            include=["documents", "metadatas", "distances"],
        )

        return results

    def query_with_threshold(
        self,
        query: str,
        n_results: int | None = None,
        threshold: float | None = None,
    ) -> list[dict[str, Any]]:
        """Query with similarity threshold filtering."""
        threshold = threshold or self.config.similarity_threshold
        results = self.query(query, n_results=n_results)

        filtered_results = []
        if results["documents"] and results["documents"][0]:
            for doc, metadata, distance in zip(
                results["documents"][0],
                results["metadatas"][0],
                results["distances"][0],
            ):
                # ChromaDB returns distance, convert to similarity (1 - distance for cosine)
                similarity = 1 - distance
                if similarity >= threshold:
                    filtered_results.append({
                        "document": doc,
                        "metadata": metadata,
                        "similarity": similarity,
                    })

        return filtered_results

    def delete(self, ids: list[str]) -> None:
        """Delete documents by IDs."""
        self.collection.delete(ids=ids)
        logger.info(f"Deleted {len(ids)} documents from vector store")

    def clear(self) -> None:
        """Clear all documents from the collection."""
        # Delete and recreate collection
        self.client.delete_collection(self.config.collection_name)
        self.collection = self.client.get_or_create_collection(
            name=self.config.collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("Vector store cleared")

    def count(self) -> int:
        """Get the number of documents in the store."""
        return self.collection.count()

    def get_all(self) -> dict[str, Any]:
        """Get all documents in the collection."""
        return self.collection.get(include=["documents", "metadatas"])
