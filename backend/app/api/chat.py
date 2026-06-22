from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
 
from app.services.llm_service import ask_llm
from app.services.retriever_service import retrieve_relevant_chunks
 
router = APIRouter()
 
 
class ChatRequest(BaseModel):
    question: str
 
 
class ChatResponse(BaseModel):
    answer: str
    sources: list[str]
 
 
@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    question = request.question.strip()
 
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty")
 
    try:
        chunks = retrieve_relevant_chunks(question, top_k=3)
    except (FileNotFoundError, RuntimeError) as error:
        # No documents uploaded yet / collection doesn't exist
        raise HTTPException(status_code=503, detail=str(error)) from error
 
    answer = ask_llm(question, context_chunks=chunks)
    sources = sorted({chunk["source"] for chunk in chunks})
 
    return ChatResponse(answer=answer, sources=sources)