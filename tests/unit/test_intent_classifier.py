"""Tests for intent classifier."""

import pytest
from unittest.mock import MagicMock, patch


class TestIntentClassifier:
    """Test cases for IntentClassifier."""

    @pytest.fixture
    def mock_intents(self):
        """Sample intents for testing."""
        return [
            {
                "intent_id": "greeting",
                "name": "Greeting",
                "keywords": ["hi", "hello", "hey"],
                "suggested_responses": ["Hello!"],
                "confidence_boost": 0.1,
            },
            {
                "intent_id": "membership_inquiry",
                "name": "Membership Inquiry",
                "keywords": ["membership", "join", "price"],
                "suggested_responses": ["Let me tell you about memberships."],
                "confidence_boost": 0.0,
            },
        ]

    def test_keyword_match_single(self, mock_intents):
        """Test keyword matching with single keyword."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            result = classifier._keyword_match("hello there")

            assert len(result) > 0
            assert result[0]["intent"] == "greeting"
            assert "hello" in result[0]["keywords"]

    def test_keyword_match_multiple(self, mock_intents):
        """Test keyword matching with multiple keywords."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            result = classifier._keyword_match("hi hello hey")

            assert len(result) > 0
            assert result[0]["intent"] == "greeting"
            # Should have higher confidence with more matches
            assert result[0]["confidence"] > 0.3

    def test_keyword_match_no_match(self, mock_intents):
        """Test keyword matching with no matches."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            result = classifier._keyword_match("random text with no keywords")

            assert len(result) == 0

    def test_classify_returns_structure(self, mock_intents):
        """Test that classify returns expected structure."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            result = classifier.classify("hello", use_rag=False)

            assert "intents" in result
            assert "primary_intent" in result
            assert "message" in result
            assert result["message"] == "hello"

    def test_get_intent_response(self, mock_intents):
        """Test getting response for an intent."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            response = classifier.get_intent_response("greeting")

            assert response == "Hello!"

    def test_get_intent_response_not_found(self, mock_intents):
        """Test getting response for unknown intent."""
        with patch("src.agent.intent_classifier.IntentClassifier.intents", mock_intents):
            from src.agent.intent_classifier import IntentClassifier

            classifier = IntentClassifier()
            classifier._intents_cache = mock_intents

            response = classifier.get_intent_response("unknown_intent")

            assert response is None
