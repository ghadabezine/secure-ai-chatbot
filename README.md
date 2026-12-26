# Secure AI Chatbot

![CI](https://github.com/ghadabezine/secure-ai-chatbot/actions/workflows/ci.yml/badge.svg)

**A company chatbot that answers from internal documents, but only the ones the user is allowed to see.**

- **Document clearance:** each file is public, internal, confidential or restricted, and search skips what is above the user's level.
- **Attack blocking:** prompt injection and bulk data requests, in English and French, are scored and blocked before they reach the model.
- **Accountability:** logins with roles, an audit log, a security dashboard and an attack simulator.

```
question ─► login and role ─► risk check ─► search (filtered by clearance) ─► LLM ─► output filter ─► answer + sources
                                  │
                                  └─► high risk: blocked and logged
```

## Results

From the [evaluation report](docs/rag_evaluation_report.md) of 2026-07-07:

| Check | Result |
|---|---|
| Security rule tests | 12/12 |
| Evaluation suite (retrieval, clearance, security) | 29/31 |
| Held-out questions, never used for tuning | 2/5 |

The held-out score shows the main weakness: retrieval still misses questions worded differently from the documents. The attack rules are patterns, so new wording can get past them.

## Stack

- **Backend:** FastAPI, ChromaDB, sentence-transformers, Groq LLM
- **Database:** PostgreSQL (users, audit events, feedback) via SQLModel
- **Frontend:** React (Vite)

## Quick start

**1. Start PostgreSQL**

```powershell
docker run -d --name secure-chatbot-postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=secure_chatbot -p 5432:5432 postgres:16
```

Or use full stack: `docker compose up --build`

**2. Backend**

```powershell
pip install -r backend/requirements-db.txt python-jose[cryptography] passlib bcrypt
cd backend
python -m uvicorn main:app --reload
```

**3. Frontend**

```powershell
cd frontend
npm install
npm run dev
```

- Backend: http://127.0.0.1:8000
- Frontend: http://localhost:5173
- Health (includes DB status): http://127.0.0.1:8000/health
- Copy `.env.example` to `.env` and set `GROQ_API_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`

**Demo logins (stored in PostgreSQL `users` table):**

| User | Password | Role | Clearance | Sensitive questions |
|------|----------|------|-----------|---------------------|
| employee | employee123 | employee | internal | No |
| manager | manager123 | manager | confidential | Yes |
| admin | admin123 | admin | restricted | Yes |

Users are seeded automatically on first backend startup.

## PostgreSQL tables

| Table | Purpose |
|-------|---------|
| `users` | Accounts, roles, clearance, permissions |
| `audit_events` | Chat requests, blocks, responses |
| `feedback` | Thumbs up/down per answer (one vote per user per message) |

Migrate old JSONL audit logs (optional):

```powershell
python backend/scripts/migrate_audit_jsonl_to_postgres.py
```

Test DB connection:

```powershell
python backend/scripts/test_postgres_connection.py
```

Index all sample PDFs into ChromaDB (run after clone or when retrieval tests fail):

```powershell
python backend/scripts/seed_sample_documents.py --reset
```

Sample docs are also auto-indexed on backend startup when ChromaDB is empty.

## User management

**Frontend (after login):**

| Page | Route | Who |
|------|-------|-----|
| Profile | `/profile` | All users — view permissions, change password |
| Users | `/users` | Admin only — create, edit, deactivate accounts |
| Security Dashboard | `/dashboard` | Manager/admin — audit stats + feedback analytics |

**Auth API**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/login` | Returns JWT + role, clearance, `can_ask_sensitive` |
| GET | `/auth/me` | Current user profile + capability flags |
| POST | `/auth/change-password` | Change own password (204) |

**Users API (admin only)**

| Method | Path | Description |
|--------|------|-------------|
| GET | `/users` | List all users (including inactive) |
| POST | `/users` | Create user |
| PATCH | `/users/{username}` | Update role, clearance, permissions, password |

**Feedback API**

| Method | Path | Description |
|--------|------|-------------|
| POST | `/feedback` | Submit thumbs up (`rating: 1`) or down (`rating: -1`) |
| GET | `/feedback/stats` | Manager/admin — totals, satisfaction rate, recent bad answers |

**Permissions by role**

| Capability | employee | manager | admin |
|------------|----------|---------|-------|
| Chat | Yes | Yes | Yes |
| Upload / delete documents | No | Yes | Yes |
| Security dashboard | No | Yes | Yes |
| Manage users | No | No | Yes |

## Docker

```powershell
docker compose up --build
```

Starts PostgreSQL + backend + frontend.

## Tests

```powershell
python backend/scripts/test_security_rules.py
python backend/scripts/security_test_chat.py
```

## CI

GitHub Actions runs `test_security_rules.py` on every push to `main`.

## Contributors

| Member | Main work, from the git history |
|---|---|
| Ghada Bezine (`ghadabezine`) | RAG pipeline and chat endpoint, security layer, PostgreSQL and user management, feedback, evaluation and attack simulator |
| Tiba | JWT login and role-based clearance, audit dashboard, chunking and document management, output filter, Docker |
