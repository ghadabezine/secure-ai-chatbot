from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func
from sqlmodel import select

from app.db.database import get_session
from app.db.models import FeedbackRecord

ALLOWED_RATINGS = frozenset({1, -1})


def submit_feedback(
    *,
    message_id: str,
    username: str,
    rating: int,
    question_preview: str | None = None,
    answer_preview: str | None = None,
) -> dict:
    if rating not in ALLOWED_RATINGS:
        raise ValueError("Rating must be 1 (thumbs up) or -1 (thumbs down).")

    message_id = message_id.strip()
    if not message_id:
        raise ValueError("message_id is required.")

    with get_session() as session:
        existing = session.exec(
            select(FeedbackRecord).where(
                FeedbackRecord.message_id == message_id,
                FeedbackRecord.username == username,
            )
        ).first()

        if existing:
            existing.rating = rating
            existing.question_preview = (question_preview or "")[:500] or None
            existing.answer_preview = (answer_preview or "")[:500] or None
            existing.timestamp = datetime.now(timezone.utc)
            session.add(existing)
            session.commit()
            session.refresh(existing)
            record = existing
        else:
            record = FeedbackRecord(
                message_id=message_id,
                username=username,
                rating=rating,
                question_preview=(question_preview or "")[:500] or None,
                answer_preview=(answer_preview or "")[:500] or None,
            )
            session.add(record)
            session.commit()
            session.refresh(record)

        return _feedback_to_dict(record)


def build_feedback_stats(recent_limit: int = 10) -> dict[str, Any]:
    with get_session() as session:
        total = session.exec(select(func.count()).select_from(FeedbackRecord)).one()
        thumbs_up = session.exec(
            select(func.count())
            .select_from(FeedbackRecord)
            .where(FeedbackRecord.rating == 1)
        ).one()
        thumbs_down = session.exec(
            select(func.count())
            .select_from(FeedbackRecord)
            .where(FeedbackRecord.rating == -1)
        ).one()

        average_rating = 0.0
        if total > 0:
            average_rating = round((thumbs_up - thumbs_down) / total, 3)

        recent_negative = session.exec(
            select(FeedbackRecord)
            .where(FeedbackRecord.rating == -1)
            .order_by(FeedbackRecord.timestamp.desc())
            .limit(recent_limit)
        ).all()

        return {
            "total_feedback": total,
            "thumbs_up": thumbs_up,
            "thumbs_down": thumbs_down,
            "average_rating": average_rating,
            "satisfaction_rate": round(thumbs_up / total, 3) if total > 0 else 0.0,
            "recent_negative": [_feedback_to_dict(item) for item in recent_negative],
        }


def _feedback_to_dict(record: FeedbackRecord) -> dict:
    timestamp = record.timestamp
    return {
        "id": record.id,
        "message_id": record.message_id,
        "username": record.username,
        "rating": record.rating,
        "question_preview": record.question_preview,
        "answer_preview": record.answer_preview,
        "timestamp": timestamp.isoformat() if timestamp else None,
    }
