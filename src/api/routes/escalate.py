"""Escalation endpoint for human handoff."""

from fastapi import APIRouter, HTTPException

from src.models.schemas import EscalationRequest, EscalationResponse
from src.agent.escalation_manager import EscalationManager

router = APIRouter()


@router.post("/escalate", response_model=EscalationResponse)
async def create_escalation(body: EscalationRequest):
    """Create an escalation ticket for human handoff."""
    try:
        manager = EscalationManager()

        # Convert context to list of dicts
        context = [
            {"role": msg.role, "content": msg.content}
            for msg in (body.context or [])
        ]

        escalation = manager.create_escalation(
            conversation_id=body.conversation_id,
            reason=body.reason,
            context=context,
            customer_phone=body.customer_phone,
        )

        return EscalationResponse(
            escalation_id=escalation["escalation_id"],
            status=escalation["status"],
            message="Escalation created. A human agent will be assigned shortly.",
            assigned_to=escalation.get("assigned_to"),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create escalation: {str(e)}",
        )


@router.get("/escalate/{escalation_id}")
async def get_escalation(escalation_id: str):
    """Get escalation details by ID."""
    manager = EscalationManager()
    escalation = manager.get_escalation(escalation_id)

    if not escalation:
        raise HTTPException(
            status_code=404,
            detail=f"Escalation {escalation_id} not found",
        )

    return escalation


@router.get("/escalations/pending")
async def get_pending_escalations(routing: str | None = None):
    """Get all pending escalations."""
    manager = EscalationManager()
    return manager.get_pending_escalations(routing=routing)
