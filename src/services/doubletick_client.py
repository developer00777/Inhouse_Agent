"""Double Tick API client for WhatsApp integration."""

import hashlib
import hmac
import logging
from typing import Any

import httpx

from src.config import get_settings

logger = logging.getLogger(__name__)


class DoubleTickClient:
    """Client for Double Tick WhatsApp Business API."""

    def __init__(self):
        """Initialize Double Tick client."""
        self.settings = get_settings()
        self.api_key = self.settings.doubletick_api_key
        self.api_url = self.settings.doubletick_api_url
        self.webhook_secret = self.settings.doubletick_webhook_secret

    def _get_headers(self) -> dict[str, str]:
        """Get authentication headers."""
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str,
    ) -> bool:
        """Verify webhook signature from Double Tick."""
        if not self.webhook_secret:
            logger.warning("Webhook secret not configured, skipping verification")
            return True

        expected_signature = hmac.new(
            self.webhook_secret.encode(),
            payload,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(signature, expected_signature)

    async def send_message(
        self,
        to: str,
        message: str,
        message_type: str = "text",
    ) -> dict[str, Any]:
        """Send a message via Double Tick API."""
        if not self.api_key:
            logger.error("Double Tick API key not configured")
            raise ValueError("Double Tick API key not configured")

        payload = {
            "to": to,
            "type": message_type,
            "text": {"body": message} if message_type == "text" else message,
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_url}/messages",
                    headers=self._get_headers(),
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(
                f"Failed to send message: {e.response.status_code} - {e.response.text}"
            )
            raise
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            raise

    async def send_template(
        self,
        to: str,
        template_name: str,
        template_params: list[str] | None = None,
        language_code: str = "en",
    ) -> dict[str, Any]:
        """Send a template message via Double Tick API."""
        if not self.api_key:
            raise ValueError("Double Tick API key not configured")

        payload = {
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {"code": language_code},
            },
        }

        if template_params:
            payload["template"]["components"] = [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": param}
                        for param in template_params
                    ],
                }
            ]

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.api_url}/messages",
                    headers=self._get_headers(),
                    json=payload,
                )
                response.raise_for_status()
                return response.json()

        except Exception as e:
            logger.error(f"Error sending template: {e}")
            raise

    async def mark_as_read(self, message_id: str) -> bool:
        """Mark a message as read."""
        if not self.api_key:
            return False

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    f"{self.api_url}/messages/{message_id}/read",
                    headers=self._get_headers(),
                )
                return response.status_code == 200

        except Exception as e:
            logger.error(f"Error marking message as read: {e}")
            return False

    async def get_contact_info(self, phone_number: str) -> dict[str, Any] | None:
        """Get contact information from Double Tick."""
        if not self.api_key:
            return None

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{self.api_url}/contacts/{phone_number}",
                    headers=self._get_headers(),
                )
                if response.status_code == 200:
                    return response.json()
                return None

        except Exception as e:
            logger.error(f"Error getting contact info: {e}")
            return None


# Global instance
_doubletick_client: DoubleTickClient | None = None


def get_doubletick_client() -> DoubleTickClient:
    """Get or create the global Double Tick client instance."""
    global _doubletick_client
    if _doubletick_client is None:
        _doubletick_client = DoubleTickClient()
    return _doubletick_client
