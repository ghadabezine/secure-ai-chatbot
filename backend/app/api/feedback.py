from fastapi import APIRouter, Depends, HTTPException, status

from app.dependencies.auth import get_current_user
from app.dependencies.permissions import require_dashboard_access
from app.schemas.feedback import FeedbackCreateRequest, FeedbackResponse, FeedbackStatsResponse
from app.services.feedback_service import build_feedback_stats, submit_feedback

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def create_feedback(
    body: FeedbackCreateRequest,
    current_user: dict = Depends(get_current_user),
):
    try:
        record = submit_feedback(
            message_id=body.message_id,
            username=current_user["username"],
            rating=body.rating,
            question_preview=body.question_preview,
            answer_preview=body.answer_preview,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    return FeedbackResponse(**record)


@router.get("/stats", response_model=FeedbackStatsResponse)
def feedback_stats(_user: dict = Depends(require_dashboard_access)):
    data = build_feedback_stats()
    return FeedbackStatsResponse(**data)
