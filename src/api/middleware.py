"""API middleware components."""

from fastapi import HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from src.config import get_settings


class APIKeyMiddleware(BaseHTTPMiddleware):
    """Middleware for API key authentication."""

    EXEMPT_PATHS = {
        "/",
        "/health",
        "/docs",
        "/redoc",
        "/openapi.json",
        "/api/v1/webhook/doubletick",  # Webhook has its own auth
    }

    async def dispatch(self, request: Request, call_next) -> Response:
        """Validate API key for protected routes."""
        settings = get_settings()

        # Skip authentication for exempt paths
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        # Check for API key in header
        api_key = request.headers.get("X-API-Key")

        if not api_key:
            raise HTTPException(
                status_code=401,
                detail="Missing API key. Include 'X-API-Key' header.",
            )

        if api_key != settings.api_key:
            raise HTTPException(
                status_code=403,
                detail="Invalid API key.",
            )

        return await call_next(request)
