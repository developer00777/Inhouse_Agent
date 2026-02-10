"""Chat endpoint for main conversation."""

from fastapi import APIRouter, Request, HTTPException

from src.models.schemas import ChatRequest, ChatResponse
from src.agent.core import get_agent_core

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(request: Request, body: ChatRequest):
    """Process a chat message and return response."""
    try:
        agent = get_agent_core(request.app.state.vector_store)

        result = await agent.process_message(
            message=body.message,
            conversation_id=body.conversation_id,
        )

        return ChatResponse(
            response=result["response"],
            conversation_id=result["conversation_id"],
            intent=result.get("intent"),
            confidence=result.get("confidence"),
            sources=result.get("sources", []),
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process message: {str(e)}",
        )
