# Secure AI Chatbot

Enterprise RAG chatbot with document classification, security risk scoring, JWT auth, PostgreSQL persistence, and audit logging.

![CI](https://github.com/ghadabezine/secure-ai-chatbot/actions/workflows/ci.yml/badge.svg)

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
