# Document Ingestion Flow

## Overview

PDFs are processed offline in Sprint 1. Upload via API is planned for a later sprint.

## Flow Diagram

```mermaid
flowchart LR
    A[PDF Upload<br/>sample_docs/] --> B[Extract Text<br/>PyMuPDF]
    B --> C[Clean Text<br/>normalize whitespace]
    C --> D[Chunk Text<br/>500 words, 100 overlap]
    D --> E[Generate Embeddings<br/>all-MiniLM-L6-v2]
    E --> F[Store in ChromaDB<br/>chroma_db/]
    F --> G[User Question<br/>POST /chat]
    G --> H[Query Vector DB<br/>top-k retrieval]
    H --> I[LLM Answer<br/>Groq + context]
    I --> J[Response with Sources]
```

## Step-by-Step

| Step | Script / Service | Input | Output |
|------|------------------|-------|--------|
| 1. Extract | `backend/scripts/test_pdf_extraction.py` | `sample_docs/*.pdf` | `sample_docs/extracted_text.txt` |
| 2. Chunk | `backend/scripts/chunk_text.py` | extracted text | `sample_docs/chunks.txt` |
| 3. Embed & store | `backend/scripts/store_chunks_chroma.py` | chunks | `chroma_db/` collection |
| 4. Retrieve | `backend/app/services/retriever_service.py` | user question | top-k chunks + metadata |
| 5. Generate | `backend/app/services/llm_service.py` | question + chunks | answer text |

## Chunk Metadata

Each stored chunk includes:

- `source` — PDF filename
- `chunk_number` — index within the document

These fields are returned in `/chat` responses under `sources`.

## Run Ingestion (local setup)

From the project root, after installing dependencies:

```bash
python backend/scripts/test_pdf_extraction.py
python backend/scripts/chunk_text.py
python backend/scripts/store_chunks_chroma.py
```

Then start the API:

```bash
cd backend
uvicorn main:app --reload
```
