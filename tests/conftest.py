"""Pytest configuration and fixtures."""

import os

import pytest
from fastapi.testclient import TestClient

# Set test environment variables
os.environ["API_KEY"] = "test-api-key"
os.environ["LLM_BASE_URL"] = "http://localhost:8001/v1"
os.environ["CHROMA_PERSIST_DIRECTORY"] = "./test_data/chroma"

from src.config import get_settings  # noqa: E402
from src.main import app  # noqa: E402


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def auth_headers():
    """Get authentication headers for API requests."""
    return {"X-API-Key": "test-api-key"}


@pytest.fixture
def settings():
    """Get application settings."""
    return get_settings()
