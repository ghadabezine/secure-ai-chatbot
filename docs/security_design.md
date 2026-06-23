# Security Design Document

## Objective

Define how the secure AI chatbot protects company data, resists abuse, and maintains auditability. Sprint 1 covers design and basic validation; full implementation follows in later sprints.

## Threat Model (MVP Scope)

| Threat | Description | Sprint 1 | Later |
|--------|-------------|----------|-------|
| Prompt injection | User tries to override system instructions | Design + logging placeholder | Detection middleware |
| Data leakage | LLM reveals info outside allowed documents | RAG context-only system prompt | Output filtering |
| Sensitive data exposure | PII/secrets in chat or logs | Design | Masking + redaction |
| Unauthorized access | Anonymous use of internal docs | Design | Auth (JWT/OAuth) |
| Abuse / DoS | High-volume or malicious requests | Design | Rate limiting |

## Layer 1 — Input Validation

**Current (Sprint 1):**

- Reject empty messages (`400` on `/chat`).
- Trim and validate message length (future: max length cap).

**Planned:**

- Max message length (e.g. 2000 characters).
- Block known injection patterns (e.g. "ignore previous instructions").
- Sanitize input before logging (strip control characters).

## Layer 2 — Prompt Injection Detection

**Approach:**

1. Rule-based checks on user input (keywords, role-play attempts, instruction override).
2. Optional secondary classifier (small model or API) for ambiguous cases.
3. Assign `risk_level`: `low` | `medium` | `high`.

**Response behavior:**

- `low` — normal RAG + LLM flow.
- `medium` — answer with stricter system prompt; log event.
- `high` — block request; return safe message; log alert.

**Sprint 1:** `risk_level` is returned as `null` in API responses; detection is not yet wired.

## Layer 3 — Sensitive Data Masking

**Before sending to LLM or storing logs:**

- Detect patterns: emails, phone numbers, credit cards, API keys, national IDs.
- Replace with placeholders (e.g. `[EMAIL_REDACTED]`).
- Never log raw user messages containing detected secrets in production.

**RAG context:** scanned document chunks should be pre-processed during ingestion if they contain known sensitive fields.

## Layer 4 — Access Control

**MVP (Sprint 1):** open local API for development.

**Target architecture:**

- Authenticate users (company SSO or API keys).
- Scope document collections per user/role.
- Only retrieve chunks the user is allowed to see.

## Layer 5 — Audit Logs

**Events to log:**

| Event | Fields |
|-------|--------|
| `chat.request` | timestamp, user_id (when auth exists), message hash, risk_level |
| `chat.response` | timestamp, sources used, latency |
| `security.blocked` | timestamp, reason, risk_level |
| `ingestion.complete` | timestamp, document id, chunk count |

**Rules:**

- Do not store full message bodies in production logs if they may contain PII.
- Retain logs per company policy (e.g. 90 days).
- Separate security alerts for `high` risk events.

## Layer 6 — RAG Safety

- System prompt restricts answers to retrieved context only.
- Return `sources` so users can verify answers.
- If retrieval returns no relevant chunks, LLM should say it cannot answer from documents.

## API Security (Sprint 1 → Production)

| Control | Sprint 1 | Production |
|---------|----------|------------|
| HTTPS | Local HTTP | TLS termination |
| CORS | Restrict to frontend origin | Same |
| Auth | None | JWT / API key |
| Rate limit | None | Per-IP / per-user |
| Secrets | `.env` (not committed) | Secret manager |

## Environment & Secrets

- `GROQ_API_KEY` in `.env` only; never commit.
- `.env.example` documents required variables without real values.
- ChromaDB and sample docs stay on server filesystem; not exposed via static routes.

## Sprint 1 Deliverables vs Security

| Item | Status |
|------|--------|
| Security design document | This document |
| Empty input validation | Implemented in `POST /chat` |
| Context-only LLM prompt | Implemented in `llm_service.py` |
| Source citations | Implemented in `/chat` response |
| `risk_level` field | Placeholder (`null`) |
| Auth, masking, audit log | Designed; implement in Sprint 2+ |
