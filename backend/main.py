from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, documents
from app.api.audit import router as audit_router
from app.api.auth import router as auth_router
from app.api.evaluation import router as evaluation_router
from app.api.feedback import router as feedback_router
from app.api.security import router as security_router
from app.api.users import router as users_router
from app.db.database import check_database_connection
from app.services.document_seed_service import ensure_sample_documents_indexed
from app.services.user_service import init_db

app = FastAPI()


@app.on_event("startup")
def on_startup():
    init_db()
    ensure_sample_documents_indexed()


app.include_router(audit_router)
app.include_router(auth_router)
app.include_router(users_router)
app.include_router(feedback_router)
app.include_router(evaluation_router)
app.include_router(security_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router, prefix="/documents", tags=["documents"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])


@app.get("/")
def root():
    return {"message": "Welcome to the secure chatbot!"}


@app.get("/health")
def health():
    db_status = check_database_connection()
    return {
        "status": "ok" if db_status.get("status") == "connected" else "degraded",
        "timestamp": datetime.now().isoformat(),
        "database": db_status,
    }
