"""Intent classification using keyword matching and RAG."""

import json
import logging
from typing import Any

from src.rag.retriever import ContextRetriever
from src.rag.vector_store import VectorStore
from ingestion.loader import DataLoader

logger = logging.getLogger(__name__)


class IntentClassifier:
    """Classify user messages into intents."""

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        loader: DataLoader | None = None,
    ):
        """Initialize intent classifier."""
        self.vector_store = vector_store or VectorStore()
        self.retriever = ContextRetriever(self.vector_store)
        self.loader = loader or DataLoader()
        self._intents_cache: list[dict[str, Any]] | None = None

    @property
    def intents(self) -> list[dict[str, Any]]:
        """Lazy load intents from knowledge base."""
        if self._intents_cache is None:
            try:
                self._intents_cache = self.loader.load_intents()
            except Exception as e:
                logger.error(f"Failed to load intents: {e}")
                self._intents_cache = []
        return self._intents_cache

    def reload_intents(self) -> None:
        """Force reload intents from knowledge base."""
        self._intents_cache = None
        _ = self.intents  # Trigger reload

    def _keyword_match(self, message: str) -> list[dict[str, Any]]:
        """Match message against intent keywords."""
        message_lower = message.lower()
        matches = []

        for intent in self.intents:
            keywords = intent.get("keywords", [])
            matched_keywords = []

            for keyword in keywords:
                if keyword.lower() in message_lower:
                    matched_keywords.append(keyword)

            if matched_keywords:
                # Calculate confidence based on keyword matches
                base_confidence = len(matched_keywords) / max(len(keywords), 1)
                confidence_boost = intent.get("confidence_boost", 0.0)
                confidence = min(base_confidence + confidence_boost, 1.0)

                matches.append({
                    "intent": intent.get("intent_id", intent.get("name", "unknown")),
                    "confidence": confidence,
                    "keywords": matched_keywords,
                    "suggested_responses": intent.get("suggested_responses", []),
                })

        # Sort by confidence descending
        matches.sort(key=lambda x: x["confidence"], reverse=True)
        return matches

    def _rag_match(self, message: str, top_k: int = 3) -> list[dict[str, Any]]:
        """Match message using RAG retrieval."""
        results = self.retriever.retrieve(
            query=message,
            top_k=top_k,
            category="intents",
        )

        matches = []
        for result in results:
            metadata = result.get("metadata", {})

            # Parse keywords from metadata
            keywords_str = metadata.get("keywords", "[]")
            try:
                keywords = json.loads(keywords_str) if isinstance(keywords_str, str) else keywords_str
            except json.JSONDecodeError:
                keywords = []

            matches.append({
                "intent": metadata.get("intent_id", metadata.get("name", "unknown")),
                "confidence": result.get("similarity", 0.0),
                "keywords": keywords,
                "source": "rag",
            })

        return matches

    def classify(
        self,
        message: str,
        use_rag: bool = True,
        top_k: int = 5,
    ) -> dict[str, Any]:
        """Classify a message into intents."""
        # Get keyword matches
        keyword_matches = self._keyword_match(message)

        # Get RAG matches if enabled
        rag_matches = []
        if use_rag:
            rag_matches = self._rag_match(message, top_k=top_k)

        # Combine and deduplicate matches
        all_intents = {}

        for match in keyword_matches:
            intent_id = match["intent"]
            if intent_id not in all_intents:
                all_intents[intent_id] = match
            else:
                # Boost confidence if matched by multiple methods
                all_intents[intent_id]["confidence"] = min(
                    all_intents[intent_id]["confidence"] + 0.1,
                    1.0,
                )

        for match in rag_matches:
            intent_id = match["intent"]
            if intent_id not in all_intents:
                all_intents[intent_id] = match
            else:
                # Average the confidences
                existing = all_intents[intent_id]["confidence"]
                all_intents[intent_id]["confidence"] = (existing + match["confidence"]) / 2

        # Sort by confidence
        sorted_intents = sorted(
            all_intents.values(),
            key=lambda x: x["confidence"],
            reverse=True,
        )[:top_k]

        # Determine primary intent
        primary_intent = sorted_intents[0]["intent"] if sorted_intents else "unknown"

        return {
            "intents": sorted_intents,
            "primary_intent": primary_intent,
            "message": message,
        }

    def get_intent_response(self, intent_id: str) -> str | None:
        """Get a suggested response for an intent."""
        for intent in self.intents:
            if intent.get("intent_id") == intent_id:
                responses = intent.get("suggested_responses", [])
                return responses[0] if responses else None
        return None
