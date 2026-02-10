"""Main agent orchestrator."""

import json
import logging
import uuid
from typing import Any

from src.agent.escalation_manager import EscalationManager
from src.agent.intent_classifier import IntentClassifier
from src.agent.llm_client import LLMClient, get_llm_client
from src.rag.retriever import ContextRetriever
from src.rag.vector_store import VectorStore

logger = logging.getLogger(__name__)


class AgentCore:
    """Main agent orchestrator that coordinates all components."""

    def __init__(
        self,
        vector_store: VectorStore | None = None,
        llm_client: LLMClient | None = None,
    ):
        """Initialize agent core."""
        self.vector_store = vector_store or VectorStore()
        self.llm_client = llm_client or get_llm_client()
        self.intent_classifier = IntentClassifier(vector_store=self.vector_store)
        self.retriever = ContextRetriever(self.vector_store)
        self.escalation_manager = EscalationManager()

        # In-memory conversation store (use Redis/DB in production)
        self._conversations: dict[str, list[dict[str, str]]] = {}

    def _get_or_create_conversation(self, conversation_id: str | None) -> tuple[str, list[dict[str, str]]]:
        """Get existing conversation or create new one."""
        if conversation_id and conversation_id in self._conversations:
            return conversation_id, self._conversations[conversation_id]

        new_id = conversation_id or f"conv_{uuid.uuid4().hex[:8]}"
        self._conversations[new_id] = []
        return new_id, self._conversations[new_id]

    def _add_to_history(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ) -> None:
        """Add a message to conversation history."""
        if conversation_id not in self._conversations:
            self._conversations[conversation_id] = []

        self._conversations[conversation_id].append({
            "role": role,
            "content": content,
        })

        # Keep only last 20 messages
        if len(self._conversations[conversation_id]) > 20:
            self._conversations[conversation_id] = self._conversations[conversation_id][-20:]

    async def process_message(
        self,
        message: str,
        conversation_id: str | None = None,
    ) -> dict[str, Any]:
        """Process a user message and generate a response."""
        # Get or create conversation
        conv_id, history = self._get_or_create_conversation(conversation_id)

        # Classify intent
        classification = self.intent_classifier.classify(message)
        primary_intent = classification["primary_intent"]
        intents = classification["intents"]
        confidence = intents[0]["confidence"] if intents else 0.0

        logger.info(f"Classified intent: {primary_intent} (confidence: {confidence:.2f})")

        # Check for escalation
        should_escalate, escalation_info = self.escalation_manager.should_escalate(
            message=message,
            intent_confidence=confidence,
        )

        if should_escalate:
            logger.info(f"Escalation triggered: {escalation_info}")
            # Create escalation but still try to respond
            self.escalation_manager.create_escalation(
                conversation_id=conv_id,
                reason=escalation_info.get("trigger", "unknown"),
                context=history + [{"role": "user", "content": message}],
                priority=escalation_info.get("priority", "medium"),
                routing=escalation_info.get("routing", "general_support"),
            )

        # Retrieve relevant context
        relevant_docs = self.retriever.retrieve(message, top_k=5)
        context = self.retriever.format_context(relevant_docs)

        # Get source references
        sources = [
            doc.get("metadata", {}).get("source", "unknown")
            for doc in relevant_docs
        ]

        # Generate response using LLM
        try:
            response = await self.llm_client.generate(
                user_message=message,
                context=context,
                history=history,
            )
        except Exception as e:
            logger.error(f"LLM generation failed: {e}")
            # Fallback to intent-based response
            intent_response = self.intent_classifier.get_intent_response(primary_intent)
            response = intent_response or (
                "I apologize, but I'm having trouble processing your request. "
                "Would you like me to connect you with a human agent?"
            )

        # Update conversation history
        self._add_to_history(conv_id, "user", message)
        self._add_to_history(conv_id, "assistant", response)

        return {
            "response": response,
            "conversation_id": conv_id,
            "intent": primary_intent,
            "confidence": confidence,
            "sources": sources,
            "escalated": should_escalate,
        }

    async def suggest_keywords(
        self,
        description: str,
        limit: int = 5,
    ) -> list[dict[str, Any]]:
        """Suggest keywords based on a description."""
        # Retrieve relevant intents and scripts
        intent_docs = self.retriever.retrieve(description, category="intents", top_k=limit)
        script_docs = self.retriever.retrieve(description, category="scripts", top_k=limit)

        suggestions = []
        seen_keywords = set()

        # Extract keywords from intents
        for doc in intent_docs:
            metadata = doc.get("metadata", {})
            keywords_str = metadata.get("keywords", "[]")
            try:
                keywords = json.loads(keywords_str) if isinstance(keywords_str, str) else keywords_str
            except (json.JSONDecodeError, TypeError):
                keywords = []

            for keyword in keywords:
                if keyword not in seen_keywords:
                    seen_keywords.add(keyword)
                    suggestions.append({
                        "keyword": keyword,
                        "confidence": doc.get("similarity", 0.0),
                        "intent": metadata.get("intent_id", metadata.get("name", "unknown")),
                        "sample_script": None,
                    })

        # Extract keywords from scripts
        for doc in script_docs:
            metadata = doc.get("metadata", {})
            keywords_str = metadata.get("keywords", "[]")
            try:
                keywords = json.loads(keywords_str) if isinstance(keywords_str, str) else keywords_str
            except (json.JSONDecodeError, TypeError):
                keywords = []

            for keyword in keywords:
                if keyword not in seen_keywords:
                    seen_keywords.add(keyword)
                    suggestions.append({
                        "keyword": keyword,
                        "confidence": doc.get("similarity", 0.0),
                        "intent": metadata.get("intent", "unknown"),
                        "sample_script": metadata.get("script_id"),
                    })

        # Sort by confidence and limit
        suggestions.sort(key=lambda x: x["confidence"], reverse=True)
        return suggestions[:limit]

    def get_conversation_history(self, conversation_id: str) -> list[dict[str, str]]:
        """Get conversation history."""
        return self._conversations.get(conversation_id, [])

    def clear_conversation(self, conversation_id: str) -> bool:
        """Clear conversation history."""
        if conversation_id in self._conversations:
            del self._conversations[conversation_id]
            return True
        return False


# Global instance
_agent_core: AgentCore | None = None


def get_agent_core(vector_store: VectorStore | None = None) -> AgentCore:
    """Get or create the global agent core instance."""
    global _agent_core
    if _agent_core is None:
        _agent_core = AgentCore(vector_store=vector_store)
    return _agent_core
