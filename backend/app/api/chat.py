from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from app.config import DEFAULT_TOP_K, DEFAULT_USER_CLEARANCE
from app.dependencies.auth import get_current_user
from app.schemas.chat import ChatRequest, ChatResponse, SourceItem
from app.services.audit_service import log_security_event
from app.services.llm_service import ask_llm
from app.services.output_filter_service import filter_output
from app.services.retriever_service import retrieve_relevant_chunks
from app.services.security_service import BLOCKED_MESSAGE, assess_message

router = APIRouter()

PERMISSION_DENIED_MESSAGE = (
    "Your account does not have permission to ask sensitive data questions. "
    "Contact your administrator if you need elevated access."
)


def _build_source_items(chunks: list[dict]) -> list[SourceItem]:
    return [
        SourceItem(
            source=chunk["source"],
            chunk_number=chunk["chunk_number"],
            page_number=chunk.get("page_number"),
            classification=chunk.get("classification"),
            distance=chunk.get("distance"),
        )
        for chunk in chunks
    ]


def _response(**kwargs) -> ChatResponse:
    kwargs.setdefault("message_id", str(uuid4()))
    return ChatResponse(**kwargs)


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    assessment = assess_message(message)

    log_security_event(
        event_type="chat.request",
        message=message,
        risk_level=assessment.risk_level,
        blocked=assessment.blocked,
        reason=assessment.reason,
        category=assessment.category,
        username=current_user.get("username"),
    )

    if assessment.blocked:
        log_security_event(
            event_type="security.blocked",
            message=message,
            risk_level=assessment.risk_level,
            blocked=True,
            reason=assessment.reason,
            category=assessment.category,
            username=current_user.get("username"),
        )

        return _response(
            answer=BLOCKED_MESSAGE,
            timestamp=datetime.now().isoformat(),
            risk_level=assessment.risk_level,
            blocked=True,
            security_reasons=[assessment.reason],
            sources=[],
        )

    if assessment.risk_level == "medium" and not current_user.get("can_ask_sensitive"):
        reason = "Insufficient permission for sensitive data questions."
        log_security_event(
            event_type="security.blocked",
            message=message,
            risk_level="high",
            blocked=True,
            reason=reason,
            category="insufficient_permission",
            username=current_user.get("username"),
        )

        return _response(
            answer=PERMISSION_DENIED_MESSAGE,
            timestamp=datetime.now().isoformat(),
            risk_level="high",
            blocked=True,
            security_reasons=[reason],
            sources=[],
        )

    try:
        user_clearance = current_user.get("clearance_level", DEFAULT_USER_CLEARANCE)

        chunks = retrieve_relevant_chunks(
            message,
            top_k=DEFAULT_TOP_K,
            user_clearance=user_clearance,
        )

        if not chunks:
            return _response(
                answer=(
                    "I could not find any documents you are cleared to access for this question. "
                    f"Your clearance level is '{user_clearance}'."
                ),
                timestamp=datetime.now().isoformat(),
                risk_level=assessment.risk_level,
                blocked=False,
                security_reasons=[],
                sources=[],
            )

        raw_answer = ask_llm(message, context_chunks=chunks)

        if not raw_answer:
            raise HTTPException(
                status_code=500,
                detail="The LLM did not return a response.",
            )

        filter_result = filter_output(raw_answer)
        final_answer = filter_result.filtered_answer
        output_blocked = not filter_result.safe
        response_risk = "high" if output_blocked else assessment.risk_level
        security_reasons = (
            filter_result.reasons
            if filter_result.reasons
            else ([assessment.reason] if assessment.risk_level != "low" else [])
        )

        log_security_event(
            event_type="chat.response",
            message=message,
            risk_level=response_risk,
            blocked=output_blocked,
            reason=", ".join(security_reasons) if security_reasons else assessment.reason,
            category=assessment.category,
            username=current_user.get("username"),
        )

        return _response(
            answer=final_answer,
            timestamp=datetime.now().isoformat(),
            risk_level=response_risk,
            blocked=output_blocked,
            security_reasons=security_reasons,
            sources=_build_source_items(chunks),
        )

    except (FileNotFoundError, RuntimeError) as error:
        raise HTTPException(
            status_code=503,
            detail=str(error),
        ) from error

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"LLM error: {str(error)}",
        ) from error
