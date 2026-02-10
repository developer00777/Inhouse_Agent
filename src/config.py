"""Application configuration using Pydantic Settings."""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "Champions Club AI Agent"
    app_version: str = "1.0.0"
    debug: bool = False

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_key: str = "your-api-key-here"

    # LLM Configuration (In-house Ollama)
    llm_provider: str = "ollama"
    llm_base_url: str = "http://localhost:11434"
    llm_model: str = "llama3.2:1b"  # Lightweight 1B model
    llm_max_tokens: int = 1024
    llm_temperature: float = 0.7

    # RAG Configuration
    rag_top_k: int = 5
    rag_similarity_threshold: float = 0.7
    rag_chunk_size: int = 512
    rag_chunk_overlap: int = 50

    # Embedding Model
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # ChromaDB
    chroma_persist_directory: str = "./data/chroma"
    chroma_collection_name: str = "champions_club_kb"

    # Double Tick Integration
    doubletick_api_key: Optional[str] = None
    doubletick_api_url: str = "https://api.doubletick.io/v1"
    doubletick_webhook_secret: Optional[str] = None

    # Knowledge Base
    knowledge_base_path: str = "./knowledge_base"

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 60  # seconds


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
