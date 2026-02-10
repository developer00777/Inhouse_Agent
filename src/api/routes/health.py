"""Health check endpoint."""

from fastapi import APIRouter, Request

router = APIRouter()


@router.get("/health")
async def health_check(request: Request):
    """Check API health status."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "services": {
            "api": "up",
            "vector_store": "up" if hasattr(request.app.state, "vector_store") else "initializing",
        },
    }


@router.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Champions Club AI Agent",
        "docs": "/docs",
    }
