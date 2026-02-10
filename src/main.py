"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.middleware import APIKeyMiddleware
from src.api.routes import admin, chat, escalate, health, intent, keywords, webhook
from src.config import get_settings
from src.rag.vector_store import VectorStore

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    logger.info("Starting Champions Club AI Agent...")

    # Initialize vector store
    app.state.vector_store = VectorStore()
    logger.info("Vector store initialized")

    yield

    # Cleanup
    logger.info("Shutting down Champions Club AI Agent...")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered assistant for WhatsApp bot creators",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add API Key authentication middleware
app.add_middleware(APIKeyMiddleware)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(intent.router, prefix="/api/v1", tags=["Intent"])
app.include_router(keywords.router, prefix="/api/v1", tags=["Keywords"])
app.include_router(escalate.router, prefix="/api/v1", tags=["Escalation"])
app.include_router(webhook.router, prefix="/api/v1", tags=["Webhook"])
app.include_router(admin.router, prefix="/api/v1", tags=["Admin"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )
