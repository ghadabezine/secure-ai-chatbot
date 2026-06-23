from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.config import DEFAULT_TOP_K
from app.schemas.chat import ChatRequest, ChatResponse, SourceItem
from app.services.llm_service import ask_llm
from app.services.retriever_service import retrieve_relevant_chunks

router = APIRouter()


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide.",
        )

    try:
        chunks = retrieve_relevant_chunks(message, top_k=DEFAULT_TOP_K)
        answer = ask_llm(message, context_chunks=chunks)

        if not answer:
            raise HTTPException(
                status_code=500,
                detail="Le LLM n'a pas retourné de réponse.",
            )

        return ChatResponse(
            answer=answer,
            timestamp=datetime.now().isoformat(),
            risk_level=None,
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
