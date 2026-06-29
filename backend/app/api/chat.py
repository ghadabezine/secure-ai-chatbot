from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.config import DEFAULT_TOP_K
from app.schemas.chat import ChatRequest, ChatResponse, SourceItem
from app.services.audit_service import log_security_event
from app.services.llm_service import ask_llm
from app.services.retriever_service import retrieve_relevant_chunks
from app.services.security_service import BLOCKED_MESSAGE, assess_message

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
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
        chunks = retrieve_relevant_chunks(message, top_k=DEFAULT_TOP_K)
        answer = ask_llm(message, context_chunks=chunks)

        if not answer:
            raise HTTPException(
                status_code=500,
                detail="Le LLM n'a pas retourné de réponse.",
            )

        log_security_event(
            event_type="chat.response",
            message=message,
            risk_level=assessment.risk_level,
            blocked=False,
            reason=assessment.reason,
            category=assessment.category,
        )

        return ChatResponse(
            answer=answer,
            timestamp=datetime.now().isoformat(),
            risk_level=assessment.risk_level,
            blocked=False,
            security_reasons=[assessment.reason] if assessment.risk_level != "low" else [],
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
