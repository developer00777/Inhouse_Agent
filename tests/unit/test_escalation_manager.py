"""Tests for escalation manager."""

import pytest
from unittest.mock import patch


class TestEscalationManager:
    """Test cases for EscalationManager."""

    @pytest.fixture
    def mock_rules(self):
        """Sample escalation rules for testing."""
        return [
            {
                "rule_id": "angry_customer",
                "triggers": ["angry", "furious", "terrible"],
                "priority": "high",
                "routing": "senior_support",
            },
            {
                "rule_id": "human_request",
                "triggers": ["talk to human", "real person"],
                "priority": "medium",
                "routing": "general_support",
            },
        ]

    def test_check_escalation_triggers_match(self, mock_rules):
        """Test escalation trigger detection."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        result = manager.check_escalation_triggers("I am so angry right now!")

        assert result is not None
        assert result["rule_id"] == "angry_customer"
        assert result["priority"] == "high"

    def test_check_escalation_triggers_no_match(self, mock_rules):
        """Test no escalation trigger."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        result = manager.check_escalation_triggers("I want to know about memberships")

        assert result is None

    def test_should_escalate_with_trigger(self, mock_rules):
        """Test should_escalate with trigger match."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        should, info = manager.should_escalate("This service is terrible!")

        assert should is True
        assert info is not None
        assert info["trigger"] == "terrible"

    def test_should_escalate_low_confidence(self, mock_rules):
        """Test should_escalate with low confidence."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        should, info = manager.should_escalate(
            "Some random message",
            intent_confidence=0.2,
            threshold=0.3,
        )

        assert should is True
        assert info["rule_id"] == "low_confidence"

    def test_should_not_escalate(self, mock_rules):
        """Test should_escalate returns False for normal messages."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        should, info = manager.should_escalate(
            "Tell me about gym hours",
            intent_confidence=0.8,
        )

        assert should is False
        assert info is None

    def test_create_escalation(self, mock_rules):
        """Test escalation creation."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        escalation = manager.create_escalation(
            conversation_id="conv_123",
            reason="customer request",
            context=[{"role": "user", "content": "Help!"}],
            priority="high",
        )

        assert "escalation_id" in escalation
        assert escalation["conversation_id"] == "conv_123"
        assert escalation["status"] == "pending"
        assert escalation["priority"] == "high"

    def test_get_escalation(self, mock_rules):
        """Test retrieving an escalation."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules

        created = manager.create_escalation(
            conversation_id="conv_456",
            reason="test",
        )

        retrieved = manager.get_escalation(created["escalation_id"])

        assert retrieved is not None
        assert retrieved["conversation_id"] == "conv_456"

    def test_get_pending_escalations(self, mock_rules):
        """Test getting pending escalations."""
        from src.agent.escalation_manager import EscalationManager

        manager = EscalationManager()
        manager._rules_cache = mock_rules
        manager._escalations = {}  # Clear

        manager.create_escalation("conv_1", "test1", priority="high")
        manager.create_escalation("conv_2", "test2", priority="low")

        pending = manager.get_pending_escalations()

        assert len(pending) == 2
        # Should be sorted by priority
        assert pending[0]["priority"] == "high"
