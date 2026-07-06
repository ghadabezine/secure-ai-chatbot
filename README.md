# Secure AI Chatbot

Enterprise RAG chatbot with document classification, security risk scoring, and audit logging.

![CI](https://github.com/ghadabezine/secure-ai-chatbot/actions/workflows/ci.yml/badge.svg)

## Stack

- **Backend:** FastAPI, ChromaDB, sentence-transformers, Groq LLM
- **Frontend:** React (Vite)

## Quick start

```powershell
# Backend
cd backend
pip install -r ../requirements.txt
python -m uvicorn main:app --reload

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

- Backend: http://127.0.0.1:8000
- Frontend: http://localhost:5173
- Set `GROQ_API_KEY` in `.env` at project root

## Tests

```powershell
# Offline security rule tests (no server needed)
python backend/scripts/test_security_rules.py

# Integration tests (backend must be running)
python backend/scripts/security_test_chat.py
```

## CI

GitHub Actions runs `test_security_rules.py` on every push to `main`.
