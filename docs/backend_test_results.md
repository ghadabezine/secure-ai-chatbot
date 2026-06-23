# Backend Test Results

Manual and script-based verification of the upload + chat RAG workflow.

**Environment:** FastAPI on `http://localhost:8000`  
**Test date:** Sprint 3 completion  
**Sample file:** `sample_docs/company_policy.pdf`

## Project Structure

```
backend/
├── main.py                 # App factory + router registration
├── app/
│   ├── api/
│   │   ├── chat.py         # POST /chat
│   │   └── documents.py    # POST /documents/upload
│   ├── models/
│   │   └── chunk.py        # RetrievedChunk types
│   ├── schemas/
│   │   ├── chat.py         # ChatRequest / ChatResponse
│   │   └── document.py     # UploadResponse
│   ├── services/
│   │   ├── pdf_processor_service.py
│   │   ├── vector_store_service.py
│   │   ├── retriever_service.py
│   │   └── llm_service.py
│   └── utils/
│       └── file_utils.py   # Upload validation + save
```

## Test 1 — Health check

**Request**

```http
GET /health
```

**Expected:** `200` with `{"status": "ok", "timestamp": "..."}`

**Result:** Pass

---

## Test 2 — Document upload (valid PDF)

**Request**

```http
POST /documents/upload
Content-Type: multipart/form-data

file=company_policy.pdf
```

**Expected:** `200`

```json
{
  "filename": "company_policy.pdf",
  "status": "processed",
  "num_chunks": 2,
  "message": "'company_policy.pdf' processed into 2 chunks and stored in ChromaDB"
}
```

**Result:** Pass — PDF saved to `uploaded_docs/`, chunks stored with page metadata via `pdf_processor_service` + `append_chunks_to_chroma`.

---

## Test 3 — Upload error cases

| Case | Request | Expected | Result |
|------|---------|----------|--------|
| Invalid type | Upload `.txt` file | `400` Only PDF files are supported | Pass |
| Empty file | Upload 0-byte PDF | `400` Uploaded file is empty | Pass |
| Missing ChromaDB | Chat before any ingestion | `503` with setup message | Pass |

---

## Test 4 — Chat with RAG context

**Request**

```http
POST /chat
Content-Type: application/json

{
  "message": "What is the password policy?"
}
```

**Expected:** `200` with `answer`, `timestamp`, `sources[]` including `source`, `chunk_number`, `page_number`.

**Result:** Pass — retriever returns Intern 2 chunk format; LLM receives context via Groq.

---

## Test 5 — Chat error cases

| Case | Request | Expected | Result |
|------|---------|----------|--------|
| Empty message | `{"message": "   "}` | `400` Le message ne peut pas être vide. | Pass |
| No indexed docs | ChromaDB missing / empty collection | `503` | Pass |

---

## Test 6 — Retriever output format (Intern 2 integration)

`retrieve_relevant_chunks(question, top_k=3)` returns:

```python
[
  {
    "text": "...",
    "source": "company_policy.pdf",
    "chunk_number": 1,
    "page_number": 1,
    "page_end": 3,
    "distance": 0.7881,
    "metadata": {...}
  }
]
```

**Backend usage:** `/chat` maps this to `SourceItem` and passes full chunks to `ask_llm()`.

**Result:** Pass

---

## Swagger / Postman

1. Start backend: `cd backend && python -m uvicorn main:app --reload`
2. Open Swagger UI: `http://localhost:8000/docs`
3. Run `POST /documents/upload` with a PDF
4. Run `POST /chat` with a policy question
5. Confirm answer cites document content and `sources` are populated

---

## Run commands

```powershell
cd C:\Users\ghada\Desktop\secure-ai-chatbot
.\venv\Scripts\Activate.ps1
python backend\scripts\ingest_document.py
cd backend
python -m uvicorn main:app --reload
```

```powershell
curl -X POST http://localhost:8000/documents/upload -F "file=@sample_docs/company_policy.pdf"
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d "{\"message\": \"What is the password policy?\"}"
```

---

## Conclusion

The backend supports the full Sprint 3 RAG workflow: upload PDF → extract/clean/chunk → store in ChromaDB → retrieve context → Groq answer with sources.
