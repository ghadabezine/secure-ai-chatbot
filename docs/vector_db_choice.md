# Vector Database Choice

## Decision

**ChromaDB** is the vector database for the MVP.

## Options Compared

| Criteria | ChromaDB | FAISS | Qdrant |
|----------|----------|-------|--------|
| Setup complexity | Low — pip install, local folder | Medium — index files, no built-in metadata | Medium — server or embedded mode |
| Persistence | Built-in (`PersistentClient`) | Manual save/load | Built-in |
| Metadata filtering | Yes (source, chunk number) | Limited | Yes |
| Good for MVP | Yes | Yes (research/prototypes) | Yes (production scale) |
| Local dev | Excellent | Excellent | Good |
| Learning curve | Low | Medium | Medium |

## Why ChromaDB for MVP

1. **Easiest local setup** — no separate server required; data lives in `chroma_db/`.
2. **Python-native** — fits the FastAPI backend and ingestion scripts.
3. **Metadata support** — store `source` and `chunk_number` per chunk for citations in `/chat` responses.
4. **Persistent storage** — survives restarts without extra configuration.
5. **Free and open source** — no cloud account needed for Sprint 1.

## Why Not FAISS (for now)

FAISS is fast and widely used, but it is primarily an index library, not a full vector database. Metadata, persistence, and collection management require extra code. Better suited when performance tuning is the main goal after MVP validation.

## Why Not Qdrant (for now)

Qdrant is strong for production (filtering, scaling, cloud hosting), but adds operational overhead for a first sprint demo. ChromaDB covers the same core workflow with less setup.

## Implementation

- Collection name: `company_policy`
- Storage path: `chroma_db/` (project root, gitignored)
- Embedding model: `all-MiniLM-L6-v2` (384 dimensions)
- Ingestion: `backend/scripts/store_chunks_chroma.py`
- Retrieval: `backend/app/services/retriever_service.py`

## Future Considerations

If document volume or concurrent users grow, re-evaluate Qdrant or a managed service (Pinecone, pgvector). The ingestion pipeline (extract → chunk → embed) stays the same; only the storage layer would change.
