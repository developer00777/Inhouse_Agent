"""Escalation management for human handoff."""

import json
import logging
import uuid
from datetime import datetime
from typing import Any

from ingestion.loader import DataLoader

logger = logging.getLogger(__name__)


class EscalationManager:
    """Manage escalation triggers and human handoff."""

    def __init__(self, loader: DataLoader | None = None):
        """Initialize escalation manager."""
        self.loader = loader or DataLoader()
        self._rules_cache: list[dict[str, Any]] | None = None
        self._escalations: dict[str, dict[str, Any]] = {}  # In-memory storage

    @property
    def rules(self) -> list[dict[str, Any]]:
        """Lazy load escalation rules from knowledge base."""
        if self._rules_cache is None:
            try:
                self._rules_cache = self.loader.load_escalations()
            except Exception as e:
                logger.error(f"Failed to load escalation rules: {e}")
                self._rules_cache = []
        return self._rules_cache

    def reload_rules(self) -> None:
        """Force reload escalation rules."""
        self._rules_cache = None
        _ = self.rules

    def check_escalation_triggers(self, message: str) -> dict[str, Any] | None:
        """Check if message triggers an escalation."""
        message_lower = message.lower()

        for rule in self.rules:
            triggers = rule.get("triggers", [])
            for trigger in triggers:
                if trigger.lower() in message_lower:
                    return {
                        "rule_id": rule.get("rule_id"),
                        "trigger": trigger,
                        "priority": rule.get("priority", "medium"),
                        "routing": rule.get("routing", "general_support"),
                    }

        return None

    def should_escalate(
        self,
        message: str,
        intent_confidence: float | None = None,
        threshold: float = 0.3,
    ) -> tuple[bool, dict[str, Any] | None]:
        """Determine if a conversation should be escalated."""
        # Check explicit escalation triggers
        trigger_match = self.check_escalation_triggers(message)
        if trigger_match:
            return True, trigger_match

        # Check confidence threshold
        if intent_confidence is not None and intent_confidence < threshold:
            return True, {
                "rule_id": "low_confidence",
                "trigger": "low_intent_confidence",
                "priority": "medium",
                "routing": "general_support",
            }

        return False, None

    def create_escalation(
        self,
        conversation_id: str,
        reason: str,
        context: list[dict[str, str]] | None = None,
        customer_phone: str | None = None,
        priority: str = "medium",
        routing: str = "general_support",
    ) -> dict[str, Any]:
        """Create an escalation ticket."""
        escalation_id = f"ESC-{uuid.uuid4().hex[:8].upper()}"

        escalation = {
            "escalation_id": escalation_id,
            "conversation_id": conversation_id,
            "reason": reason,
            "context": context or [],
            "customer_phone": customer_phone,
            "priority": priority,
            "routing": routing,
            "status": "pending",
            "created_at": datetime.utcnow().isoformat(),
            "assigned_to": None,
        }

        # Store escalation (in production, this would go to a database)
        self._escalations[escalation_id] = escalation

        logger.info(
            f"Created escalation {escalation_id} for conversation {conversation_id}"
        )

        return escalation

    def get_escalation(self, escalation_id: str) -> dict[str, Any] | None:
        """Get an escalation by ID."""
        return self._escalations.get(escalation_id)

    def update_escalation(
        self,
        escalation_id: str,
        status: str | None = None,
        assigned_to: str | None = None,
    ) -> dict[str, Any] | None:
        """Update an escalation ticket."""
        escalation = self._escalations.get(escalation_id)
        if not escalation:
            return None

        if status:
            escalation["status"] = status
        if assigned_to:
            escalation["assigned_to"] = assigned_to

        escalation["updated_at"] = datetime.utcnow().isoformat()

        return escalation

    def get_pending_escalations(self, routing: str | None = None) -> list[dict[str, Any]]:
        """Get all pending escalations, optionally filtered by routing."""
        pending = [
            e for e in self._escalations.values()
            if e["status"] == "pending"
        ]

        if routing:
            pending = [e for e in pending if e["routing"] == routing]

        # Sort by priority and creation time
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        pending.sort(
            key=lambda x: (
                priority_order.get(x["priority"], 2),
                x["created_at"],
            )
        )

        return pending

    def format_escalation_context(self, escalation: dict[str, Any]) -> str:
        """Format escalation for human agent."""
        context_messages = escalation.get("context", [])
        context_text = "\n".join(
            f"{msg['role'].upper()}: {msg['content']}"
            for msg in context_messages
        )

        return (
            f"Escalation ID: {escalation['escalation_id']}\n"
            f"Priority: {escalation['priority']}\n"
            f"Reason: {escalation['reason']}\n"
            f"Customer Phone: {escalation.get('customer_phone', 'N/A')}\n"
            f"Created: {escalation['created_at']}\n"
            f"\n--- Conversation History ---\n{context_text}"
        )
