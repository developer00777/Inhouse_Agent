"""Double Tick webhook endpoint."""

import logging

from fastapi import APIRouter, Request, HTTPException, Header
from typing import Any

from src.models.schemas import WebhookResponse
from src.agent.core import get_agent_core
from src.services.doubletick_client import get_doubletick_client

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/webhook/doubletick", response_model=WebhookResponse)
async def doubletick_webhook(
    request: Request,
    x_doubletick_signature: str | None = Header(None, alias="X-DoubleTick-Signature"),
):
    """Handle incoming messages from Double Tick webhook."""
    try:
        # Get raw body for signature verification
        body = await request.body()

        # Verify signature if secret is configured
        client = get_doubletick_client()
        if x_doubletick_signature:
            if not client.verify_webhook_signature(body, x_doubletick_signature):
                raise HTTPException(status_code=401, detail="Invalid signature")

        # Parse payload
        payload = await request.json()
        logger.info(f"Received webhook: {payload.get('event', 'unknown')}")

        # Extract message details
        event = payload.get("event", "")

        # Only process incoming messages
        if event != "message.received":
            return WebhookResponse(
                status="ignored",
                message_id=None,
            )

        message_data = payload.get("message", {})
        from_number = message_data.get("from", "")
        message_text = message_data.get("text", "")
        message_id = message_data.get("message_id", "")

        if not message_text:
            return WebhookResponse(
                status="ignored",
                message_id=None,
            )

        # Process message through agent
        agent = get_agent_core(request.app.state.vector_store)

        # Use phone number as conversation ID for continuity
        result = await agent.process_message(
            message=message_text,
            conversation_id=f"wa_{from_number}",
        )

        # Send response back via Double Tick
        try:
            response_result = await client.send_message(
                to=from_number,
                message=result["response"],
            )
            response_message_id = response_result.get("message_id")
        except Exception as e:
            logger.error(f"Failed to send response: {e}")
            response_message_id = None

        # Mark incoming message as read
        await client.mark_as_read(message_id)

        return WebhookResponse(
            status="processed",
            message_id=response_message_id,
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Webhook processing error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Webhook processing failed: {str(e)}",
        )


@router.get("/webhook/doubletick")
async def verify_webhook(
    hub_mode: str | None = None,
    hub_challenge: str | None = None,
    hub_verify_token: str | None = None,
):
    """Handle webhook verification (if Double Tick uses verification)."""
    # Return challenge for webhook verification
    if hub_mode == "subscribe" and hub_challenge:
        return int(hub_challenge)

    return {"status": "ok"}
