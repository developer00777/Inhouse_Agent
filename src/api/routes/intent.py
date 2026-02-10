"""Intent classification endpoint."""

from fastapi import APIRouter, Request, HTTPException

from src.models.schemas import IntentRequest, IntentResponse, IntentResult
from src.agent.intent_classifier import IntentClassifier

router = APIRouter()


@router.post("/intent", response_model=IntentResponse)
async def classify_intent(request: Request, body: IntentRequest):
    """Classify the intent of a message."""
    try:
        classifier = IntentClassifier(vector_store=request.app.state.vector_store)

        result = classifier.classify(body.message)

        intents = [
            IntentResult(
                intent=i["intent"],
                confidence=i["confidence"],
                keywords=i.get("keywords", []),
            )
            for i in result["intents"]
        ]

        return IntentResponse(
            intents=intents,
            primary_intent=result["primary_intent"],
            message=body.message,
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to classify intent: {str(e)}",
        )
