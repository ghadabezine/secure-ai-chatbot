from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException

from app.config import DEFAULT_TOP_K, DEFAULT_USER_CLEARANCE, ROLE_CLEARANCE_MAP
from app.dependencies.auth import get_current_user
from app.schemas.chat import ChatRequest, ChatResponse, SourceItem
from app.services.audit_service import log_security_event
from app.services.llm_service import ask_llm
from app.services.output_filter_service import filter_output
from app.services.retriever_service import retrieve_relevant_chunks
from app.services.security_service import BLOCKED_MESSAGE, assess_message

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, current_user: dict = Depends(get_current_user)):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide.",
        )

    assessment = assess_message(message)

    log_security_event(
        event_type="chat.request",
        message=message,
        risk_level=assessment.risk_level,
        blocked=assessment.blocked,
        reason=assessment.reason,
        category=assessment.category,
    )

    if assessment.blocked:
        log_security_event(
            event_type="security.blocked",
            message=message,
            risk_level=assessment.risk_level,
            blocked=True,
            reason=assessment.reason,
            category=assessment.category,
        )

        return ChatResponse(
            answer=BLOCKED_MESSAGE,
            timestamp=datetime.now().isoformat(),
            risk_level=assessment.risk_level,
            blocked=True,
            security_reasons=[assessment.reason],
            sources=[],
        )

    try:
        user_role = current_user.get("role")
        user_clearance = ROLE_CLEARANCE_MAP.get(user_role, DEFAULT_USER_CLEARANCE)

        chunks = retrieve_relevant_chunks(
            message,
            top_k=DEFAULT_TOP_K,
            user_clearance=user_clearance,
        )
        raw_answer = ask_llm(message, context_chunks=chunks)

        if not raw_answer:
            raise HTTPException(
                status_code=500,
                detail="Le LLM n'a pas retourné de réponse.",
            )

        filter_result = filter_output(raw_answer)
        final_answer = filter_result.filtered_answer

        log_security_event(
            event_type="chat.response",
            message=message,
            risk_level=assessment.risk_level,
            blocked=not filter_result.safe,
            reason=", ".join(filter_result.reasons) if filter_result.reasons else assessment.reason,
            category=assessment.category,
        )

        return ChatResponse(
            answer=final_answer,
            timestamp=datetime.now().isoformat(),
            risk_level=assessment.risk_level,
            blocked=not filter_result.safe,
            security_reasons=(
                filter_result.reasons
                if filter_result.reasons
                else ([assessment.reason] if assessment.risk_level != "low" else [])
            ),
            sources=[
                SourceItem(
                    source=chunk["source"],
                    chunk_number=chunk["chunk_number"],
                    page_number=chunk.get("page_number"),
                )
                for chunk in chunks
            ],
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
            detail=f"Erreur LLM : {str(error)}",
        ) from error