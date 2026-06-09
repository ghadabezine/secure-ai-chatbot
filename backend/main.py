from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import datetime
from app.services.llm_service import ask_llm

app = FastAPI()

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

    # Vérifier que le message n'est pas vide
    if not request.message or request.message.strip() == "":
        raise HTTPException(
            status_code=400,
            detail="Le message ne peut pas être vide."
        )

    try:
        answer = ask_llm(request.message)

        # Vérifier que la réponse n'est pas vide
        if not answer:
            raise HTTPException(
                status_code=500,
                detail="Le LLM n'a pas retourné de réponse."
            )

        return {
            "answer": answer,
            "timestamp": datetime.now().isoformat(),
            "risk_level": None,
            "sources": []
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur LLM : {str(e)}"
        )
