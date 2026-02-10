"""Keyword suggestion endpoint."""

from fastapi import APIRouter, Request, HTTPException

from src.models.schemas import KeywordRequest, KeywordResponse, KeywordSuggestion
from src.agent.core import get_agent_core

router = APIRouter()


@router.post("/keywords", response_model=KeywordResponse)
async def suggest_keywords(request: Request, body: KeywordRequest):
    """Suggest keywords based on a description."""
    try:
        agent = get_agent_core(request.app.state.vector_store)

        suggestions = await agent.suggest_keywords(
            description=body.description,
            limit=body.limit,
        )

        keyword_suggestions = [
            KeywordSuggestion(
                keyword=s["keyword"],
                confidence=s["confidence"],
                intent=s["intent"],
                sample_script=s.get("sample_script"),
            )
            for s in suggestions
        ]

        return KeywordResponse(
            suggestions=keyword_suggestions,
            description=body.description,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to suggest keywords: {str(e)}",
        )
