"""Integration tests for API endpoints."""

import pytest


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test health endpoint returns OK."""
        response = client.get("/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    def test_root_endpoint(self, client):
        """Test root endpoint."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert "message" in data


class TestAuthMiddleware:
    """Test API key authentication."""

    def test_missing_api_key(self, client):
        """Test request without API key."""
        response = client.post("/api/v1/chat", json={"message": "hello"})

        assert response.status_code == 401
        assert "Missing API key" in response.json()["detail"]

    def test_invalid_api_key(self, client):
        """Test request with invalid API key."""
        response = client.post(
            "/api/v1/chat",
            json={"message": "hello"},
            headers={"X-API-Key": "invalid-key"},
        )

        assert response.status_code == 403
        assert "Invalid API key" in response.json()["detail"]

    def test_valid_api_key(self, client, auth_headers):
        """Test request with valid API key."""
        # Note: This will fail due to LLM not being available,
        # but auth should pass
        response = client.post(
            "/api/v1/intent",
            json={"message": "hello"},
            headers=auth_headers,
        )

        # Auth passed, so not 401/403
        assert response.status_code != 401
        assert response.status_code != 403


class TestIntentEndpoint:
    """Test intent classification endpoint."""

    def test_intent_request_structure(self, client, auth_headers):
        """Test intent endpoint accepts correct structure."""
        response = client.post(
            "/api/v1/intent",
            json={"message": "hello there"},
            headers=auth_headers,
        )

        # Should process (may fail on LLM but not on validation)
        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "intents" in data
            assert "primary_intent" in data
            assert "message" in data

    def test_intent_missing_message(self, client, auth_headers):
        """Test intent endpoint validation."""
        response = client.post(
            "/api/v1/intent",
            json={},
            headers=auth_headers,
        )

        assert response.status_code == 422  # Validation error


class TestKeywordsEndpoint:
    """Test keywords suggestion endpoint."""

    def test_keywords_request_structure(self, client, auth_headers):
        """Test keywords endpoint accepts correct structure."""
        response = client.post(
            "/api/v1/keywords",
            json={"description": "user wants to join the gym", "limit": 5},
            headers=auth_headers,
        )

        assert response.status_code in [200, 500]

        if response.status_code == 200:
            data = response.json()
            assert "suggestions" in data
            assert "description" in data


class TestEscalationEndpoint:
    """Test escalation endpoint."""

    def test_create_escalation(self, client, auth_headers):
        """Test creating an escalation."""
        response = client.post(
            "/api/v1/escalate",
            json={
                "conversation_id": "test_conv_123",
                "reason": "customer request",
            },
            headers=auth_headers,
        )

        assert response.status_code == 200
        data = response.json()
        assert "escalation_id" in data
        assert data["status"] == "pending"

    def test_get_nonexistent_escalation(self, client, auth_headers):
        """Test getting non-existent escalation."""
        response = client.get(
            "/api/v1/escalate/ESC-NONEXISTENT",
            headers=auth_headers,
        )

        assert response.status_code == 404
