from datetime import datetime

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.api import documents
from app.config import DEFAULT_TOP_K
from app.services.llm_service import ask_llm
from app.services.retriever_service import retrieve_relevant_chunks

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/documents", tags=["documents"])


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def root():
    return {"message": "Bienvenue sur le chatbot sécurisé !"}


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now().isoformat()}


@app.post("/chat")
def chat(request: ChatRequest):
    if not request.message or request.message.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide.",
        )

    try:
        chunks = retrieve_relevant_chunks(request.message, top_k=DEFAULT_TOP_K)
        answer = ask_llm(request.message, context_chunks=chunks)

        if not answer:
            raise HTTPException(
                status_code=500,
                detail="Le LLM n'a pas retourné de réponse.",
            )

        return {
            "answer": answer,
            "timestamp": datetime.now().isoformat(),
            "risk_level": None,
            "sources": [
                {
                    "source": chunk["source"],
                    "chunk_number": chunk["chunk_number"],
                    "page_number": chunk.get("page_number"),
                }
                for chunk in chunks
            ],
        }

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
