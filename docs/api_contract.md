# API Contract

Base URL (local development): `http://localhost:8000`

Content-Type: `application/json`

## Endpoints

### GET /

Health/welcome check.

**Response `200`**

```json
{
  "message": "Bienvenue sur le chatbot sécurisé !"
}
```

---

### GET /health

Service health check.

**Response `200`**

```json
{
  "status": "ok",
  "timestamp": "2026-06-15T10:30:00.123456"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `status` | string | `"ok"` when service is running |
| `timestamp` | string | ISO 8601 datetime |

---

### POST /chat

Send a user message and receive an AI answer grounded in company documents (RAG).

**Request body**

```json
{
  "message": "What is the password policy?"
}
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `message` | string | yes | User question; must be non-empty after trim |

**Response `200`**

```json
{
  "answer": "According to company policy, passwords must be at least 12 characters...",
  "timestamp": "2026-06-15T10:30:05.654321",
  "risk_level": null,
  "sources": [
    {
      "source": "company_policy.pdf",
      "chunk_number": 3
    }
  ]
}
```

| Field | Type | Description |
|-------|------|-------------|
| `answer` | string | LLM-generated answer using retrieved context |
| `timestamp` | string | ISO 8601 datetime of response |
| `risk_level` | string \| null | Security risk assessment (`null` in Sprint 1) |
| `sources` | array | Document chunks used for the answer |
| `sources[].source` | string | Source filename |
| `sources[].chunk_number` | number \| string | Chunk index in source document |
| `sources[].page_number` | number \| null | Primary PDF page for the chunk |

**Error responses**

| Status | Condition | Example `detail` |
|--------|-----------|-------------------|
| `400` | Empty message | `"Le message ne peut pas être vide."` |
| `500` | LLM returned no content | `"Le LLM n'a pas retourné de réponse."` |
| `503` | ChromaDB missing or collection not found | Path/collection error message |
| `500` | Other LLM errors | `"Erreur LLM : ..."` |

**Example (curl)**

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the password policy?"}'
```

**Example (fetch — frontend)**

```javascript
const response = await fetch("http://localhost:8000/chat", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({ message: userInput }),
});
const data = await response.json();
```

## Future Endpoints (not implemented in Sprint 1)

| Method | Path | Purpose |
|--------|------|---------|
| POST | `/documents/upload` | Upload PDF for ingestion |
| GET | `/documents` | List indexed documents |
| DELETE | `/documents/{id}` | Remove document from index |

## CORS

The backend allows requests from the Vite dev server (`http://localhost:5173`) for local frontend development.
