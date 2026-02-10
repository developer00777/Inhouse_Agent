"""LLM client for Ollama (in-house) integration."""

import json
import logging
from collections.abc import AsyncGenerator
from typing import Any

import httpx

from src.config import get_settings

logger = logging.getLogger(__name__)


class LLMClient:
    """LLM client for in-house Ollama deployment."""

    def __init__(self):
        """Initialize LLM client."""
        self.settings = get_settings()
        self.provider = self.settings.llm_provider.lower()
        self.base_url = self.settings.llm_base_url
        self.model = self.settings.llm_model
        self.max_tokens = self.settings.llm_max_tokens
        self.temperature = self.settings.llm_temperature

        logger.info(f"LLM Client initialized: {self.provider} - {self.model}")

    def _get_api_url(self) -> str:
        """Get the Ollama API URL."""
        return f"{self.base_url}/api/chat"

    def _get_headers(self) -> dict[str, str]:
        """Get headers for API request."""
        return {"Content-Type": "application/json"}

    def _build_messages(
        self,
        user_message: str,
        context: str | None = None,
        system_prompt: str | None = None,
        history: list[dict[str, str]] | None = None,
    ) -> list[dict[str, str]]:
        """Build messages array for chat completion."""
        messages = []

        # System prompt
        default_system = (
            "You are a helpful assistant for Champions Club, a fitness and wellness center. "
            "You help users with membership inquiries, class schedules, and general support. "
            "Be friendly, concise, and helpful. If you don't know something, say so and offer "
            "to connect them with a human agent."
        )

        if context:
            system_content = f"{system_prompt or default_system}\n\nRelevant context:\n{context}"
        else:
            system_content = system_prompt or default_system

        messages.append({"role": "system", "content": system_content})

        # Add conversation history
        if history:
            for msg in history:
                messages.append(msg)

        # Add current user message
        messages.append({"role": "user", "content": user_message})

        return messages

    def _build_payload(
        self,
        messages: list[dict[str, str]],
        max_tokens: int | None = None,
        temperature: float | None = None,
        stream: bool = False,
    ) -> dict[str, Any]:
        """Build Ollama request payload."""
        return {
            "model": self.model,
            "messages": messages,
            "stream": stream,
            "options": {
                "num_predict": max_tokens or self.max_tokens,
                "temperature": temperature or self.temperature,
            },
        }

    def _parse_response(self, data: dict[str, Any]) -> str:
        """Parse Ollama response."""
        return data.get("message", {}).get("content", "")

    async def generate(
        self,
        user_message: str,
        context: str | None = None,
        system_prompt: str | None = None,
        history: list[dict[str, str]] | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> str:
        """Generate a response using the LLM."""
        messages = self._build_messages(
            user_message=user_message,
            context=context,
            system_prompt=system_prompt,
            history=history,
        )

        payload = self._build_payload(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=False,
        )

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    self._get_api_url(),
                    headers=self._get_headers(),
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()

                return self._parse_response(data)

        except httpx.TimeoutException:
            logger.error("LLM request timed out")
            raise
        except httpx.HTTPStatusError as e:
            logger.error(f"LLM request failed: {e.response.status_code} - {e.response.text}")
            raise
        except Exception as e:
            logger.error(f"LLM request error: {e}")
            raise

    async def generate_stream(
        self,
        user_message: str,
        context: str | None = None,
        system_prompt: str | None = None,
        history: list[dict[str, str]] | None = None,
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> AsyncGenerator[str, None]:
        """Generate a streaming response using the LLM."""
        messages = self._build_messages(
            user_message=user_message,
            context=context,
            system_prompt=system_prompt,
            history=history,
        )

        payload = self._build_payload(
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=True,
        )

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    self._get_api_url(),
                    headers=self._get_headers(),
                    json=payload,
                ) as response:
                    response.raise_for_status()

                    async for line in response.aiter_lines():
                        # Ollama streams JSON objects directly
                        try:
                            chunk = json.loads(line)
                            content = chunk.get("message", {}).get("content", "")
                            if content:
                                yield content
                            if chunk.get("done", False):
                                break
                        except json.JSONDecodeError:
                            continue

        except Exception as e:
            logger.error(f"LLM stream error: {e}")
            raise

    async def health_check(self) -> bool:
        """Check if Ollama is available."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[str]:
        """List available Ollama models."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                if response.status_code == 200:
                    data = response.json()
                    return [m["name"] for m in data.get("models", [])]
        except Exception as e:
            logger.error(f"Failed to list models: {e}")
        return []


# Global instance
_llm_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    """Get or create the global LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = LLMClient()
    return _llm_client
