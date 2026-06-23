# RAG Pipeline Design

## Objective

The RAG pipeline lets the chatbot answer questions using company PDF documents. The LLM receives retrieved context instead of relying only on general knowledge.

## Implementation Status (Sprint 2)

| Step | Service / Script | Status |
|------|------------------|--------|
| PDF extraction | `app/services/pdf_processor_service.py` | Implemented |
| Text cleaning | `clean_text()` in `pdf_processor_service.py` | Implemented |
| Chunking + metadata | `chunk_pages_with_metadata()` | Implemented |
| Embedding + storage | `app/services/vector_store_service.py` | Implemented |
| Retrieval | `app/services/retriever_service.py` | Implemented |
| LLM answer | `app/services/llm_service.py` | Implemented |
| Chat API | `POST /chat` in `backend/main.py` | Implemented |

## Pipeline

1. Load PDF from `sample_docs/`.
2. Extract text per page with PyMuPDF.
3. Clean text (whitespace, empty lines, repeated lines).
4. Split into word-based chunks (500 words, 100 overlap).
5. Attach metadata: `source`, `page_number`, optional `page_end`, `chunk_number`.
6. Generate embeddings with `all-MiniLM-L6-v2`.
7. Store vectors + metadata in ChromaDB (`chroma_db/`, collection `company_policy`).
8. On user question, embed query and retrieve top-k chunks.
9. Send question + chunks to Groq LLM.
10. Return answer with source citations.

## Architecture

```mermaid
flowchart TB
    subgraph ingestion [Ingestion Services]
        PDF[PDF Document] --> PPS[pdf_processor_service]
        PPS --> Clean[clean_text]
        Clean --> Chunk[chunk_pages_with_metadata]
        Chunk --> VSS[vector_store_service]
        VSS --> VDB[(ChromaDB)]
    end

    subgraph query [Query Path]
        User[User Question] --> RS[retriever_service]
        RS --> VSSQ[vector_store_service.query_similar_chunks]
        VSSQ --> VDB
        VSSQ --> LLM[llm_service]
        LLM --> Answer[Answer + Sources]
    end
```

## Service Functions (ready for backend endpoints)

### `pdf_processor_service.py`

| Function | Purpose |
|----------|---------|
| `extract_pages_from_pdf(pdf_path)` | Page-level text extraction |
| `extract_text_from_pdf(pdf_path)` | Full-text export for debugging |
| `clean_text(text)` | Normalize and deduplicate text |
| `split_text_into_chunks(...)` | Generic word-based chunking |
| `chunk_pages_with_metadata(pages, source, ...)` | Chunks with source/page metadata |
| `process_pdf_to_chunks(pdf_path, ...)` | End-to-end PDF → chunks |

### `vector_store_service.py`

| Function | Purpose |
|----------|---------|
| `store_chunks_in_chroma(chunks, reset=True)` | Embed and persist chunks |
| `query_similar_chunks(question, top_k=3)` | Semantic search |
| `get_embedding_model()` | Shared embedding model loader |

### `retriever_service.py`

| Function | Purpose |
|----------|---------|
| `retrieve_relevant_chunks(question, top_k=3)` | Thin wrapper used by `/chat` |

## Configuration (`app/config.py`)

| Constant | Value | Notes |
|----------|-------|-------|
| `COLLECTION_NAME` | `company_policy` | ChromaDB collection |
| `EMBEDDING_MODEL_NAME` | `all-MiniLM-L6-v2` | 384-dim embeddings |
| `DEFAULT_CHUNK_SIZE` | `500` | Words per chunk |
| `DEFAULT_CHUNK_OVERLAP` | `100` | Word overlap |
| `DEFAULT_TOP_K` | `3` | Tuned in Sprint 2 retrieval tests |

## Chunk Metadata Schema

```json
{
  "source": "company_policy.pdf",
  "chunk_number": 1,
  "page_number": 2,
  "page_end": 3
}
```

`page_end` is included only when a chunk spans multiple pages.

## Cleaning Rules

- Replace Windows/Mac line endings with `\n`
- Collapse repeated spaces/tabs
- Drop empty lines
- Remove consecutive duplicate lines
- Join remaining lines into normalized paragraph text before chunking

## Retrieval Tuning (Sprint 2)

Tested questions:

- Password policy
- Remote work rules
- Incident reporting
- Access control requirements

Compared `top_k=2` vs `top_k=3`. **Default set to 3** for better coverage on policy-style questions. See `docs/retrieval_test_results.md`.

## Run Commands

From project root (with venv activated):

```bash
python backend/scripts/ingest_document.py
python backend/scripts/test_retrieval.py
cd backend
python -m uvicorn main:app --reload
```

## Error Handling

| Failure | Behavior |
|---------|----------|
| Empty user message | HTTP 400 |
| ChromaDB not initialized | HTTP 503 with setup instructions |
| LLM API error | HTTP 500 with error detail |
| No relevant chunks | LLM instructed to say answer is not in documents |

## Related Documents

- Vector DB choice: `docs/vector_db_choice.md`
- Ingestion flow: `docs/document_ingestion_diagram.md`
- Retrieval tests: `docs/retrieval_test_results.md`
- API contract: `docs/api_contract.md`
- Security design: `docs/security_design.md`
