from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    DEFAULT_TOP_K,
    DEFAULT_USER_CLEARANCE,
    DISTANCE_THRESHOLD,
    EMBEDDING_MODEL_NAME,
)
from app.models.classification import can_access, normalize_classification


# Chunks with distance above this threshold are considered irrelevant and filtered out.
# ChromaDB uses L2 distance: lower = more similar. Typical range is 0.0 (identical) to 2.0+
DISTANCE_THRESHOLD = 1.2

_model: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    return _model


def get_chroma_client() -> chromadb.PersistentClient:
    CHROMA_DB_PATH.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(CHROMA_DB_PATH))


def reset_collection(collection_name: str = COLLECTION_NAME) -> chromadb.Collection:
    client = get_chroma_client()

    try:
        client.delete_collection(name=collection_name)
    except Exception:
        pass

    return client.create_collection(name=collection_name)


def ensure_collection(collection_name: str = COLLECTION_NAME) -> chromadb.Collection:
    client = get_chroma_client()
    return client.get_or_create_collection(name=collection_name)


def get_collection(collection_name: str = COLLECTION_NAME) -> chromadb.Collection:
    client = get_chroma_client()

    try:
        return client.get_collection(name=collection_name)
    except Exception as error:
        raise RuntimeError(
            f"ChromaDB collection '{collection_name}' not found. "
            "Run the ingestion pipeline first."
        ) from error


def store_chunks_in_chroma(
    chunks: list[dict[str, Any]],
    collection_name: str = COLLECTION_NAME,
    reset: bool = True,
) -> int:
    """
    Generate embeddings for chunks and store them in ChromaDB with metadata.
    Returns the number of chunks stored.
    """
    if not chunks:
        return 0

    model = get_embedding_model()
    collection = reset_collection(collection_name) if reset else get_collection(collection_name)

    ids: list[str] = []
    documents: list[str] = []
    embeddings: list[list[float]] = []
    metadatas: list[dict[str, Any]] = []

    for index, chunk in enumerate(chunks):
        chunk_text = chunk["text"]
        metadata = dict(chunk.get("metadata", {}))

        source = metadata.get("source", "unknown")
        chunk_number = metadata.get("chunk_number", index + 1)
        chunk_id = f"{source}__chunk_{chunk_number}"

        ids.append(chunk_id)
        documents.append(chunk_text)
        embeddings.append(model.encode(chunk_text).tolist())
        metadatas.append(metadata)

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)


def append_chunks_to_chroma(
    chunks: list[dict[str, Any]],
    collection_name: str = COLLECTION_NAME,
) -> int:
    """Add new chunks to an existing collection without deleting prior data."""
    if not chunks:
        return 0

    import uuid

    model = get_embedding_model()
    collection = ensure_collection(collection_name)

    ids: list[str] = []
    documents: list[str] = []
    embeddings: list[list[float]] = []
    metadatas: list[dict[str, Any]] = []

    for index, chunk in enumerate(chunks):
        chunk_text = chunk["text"]
        metadata = dict(chunk.get("metadata", {}))

        source = metadata.get("source", "unknown")
        chunk_number = metadata.get("chunk_number", index + 1)
        chunk_id = f"{source}__{uuid.uuid4().hex[:8]}__chunk_{chunk_number}"

        ids.append(chunk_id)
        documents.append(chunk_text)
        embeddings.append(model.encode(chunk_text).tolist())
        metadatas.append(metadata)

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas,
    )

    return len(chunks)


def delete_chunks_by_source(
    source: str,
    collection_name: str = COLLECTION_NAME,
) -> int:
    """
    Delete all chunks belonging to a specific source file from ChromaDB.
    Returns the number of chunks deleted.
    """
    collection = get_collection(collection_name)

    results = collection.get(where={"source": source})
    ids_to_delete = results.get("ids", [])

    if not ids_to_delete:
        return 0

    collection.delete(ids=ids_to_delete)
    return len(ids_to_delete)


def filter_chunks_by_clearance(
    chunks: list[dict[str, Any]],
    user_clearance: str = DEFAULT_USER_CLEARANCE,
) -> list[dict[str, Any]]:
    clearance = normalize_classification(user_clearance)

    return [
        chunk
        for chunk in chunks
        if can_access(
            clearance,
            normalize_classification(chunk.get("classification", "internal")),
        )
    ]


def query_similar_chunks(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    collection_name: str = COLLECTION_NAME,
    user_clearance: str = DEFAULT_USER_CLEARANCE,
    distance_threshold: float = DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    """
    Search ChromaDB for the most relevant chunks.
    Pure semantic retrieval — no filename hint boosting (generalizes to new documents).
    Filters weak matches by distance, then enforces user clearance.
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not CHROMA_DB_PATH.exists():
        raise FileNotFoundError(
            f"ChromaDB folder not found: {CHROMA_DB_PATH}. "
            "Run the ingestion pipeline first."
        )

    model = get_embedding_model()
    question_embedding = model.encode(question).tolist()
    collection = get_collection(collection_name)

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=top_k * 4,
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_chunks = []

    for index, document in enumerate(documents):
        metadata = metadatas[index] if index < len(metadatas) else {}
        distance = distances[index] if index < len(distances) else None

        if distance is not None and distance > distance_threshold:
            continue

        retrieved_chunks.append(
            {
                "text": document,
                "source": metadata.get("source", "unknown"),
                "chunk_number": metadata.get("chunk_number", "unknown"),
                "page_number": metadata.get("page_number"),
                "page_end": metadata.get("page_end"),
                "classification": metadata.get("classification", "internal"),
                "distance": distance,
                "metadata": metadata,
            }
        )

    allowed = filter_chunks_by_clearance(retrieved_chunks, user_clearance=user_clearance)
    return allowed[:top_k]


def list_indexed_documents(collection_name: str = COLLECTION_NAME) -> list[dict[str, Any]]:
    """Return unique indexed documents with chunk counts and classification."""
    if not CHROMA_DB_PATH.exists():
        return []

    try:
        collection = get_collection(collection_name)
    except RuntimeError:
        return []

    data = collection.get(include=["metadatas"])
    metadatas = data.get("metadatas") or []
    counts: dict[str, int] = {}
    classifications: dict[str, str] = {}

    for metadata in metadatas:
        source = metadata.get("source", "unknown")
        counts[source] = counts.get(source, 0) + 1
        if source not in classifications:
            classifications[source] = metadata.get("classification", "internal")

    return [
        {
            "filename": filename,
            "chunk_count": count,
            "classification": classifications.get(filename, "internal"),
        }
        for filename, count in sorted(counts.items())
    ]


def delete_document_by_source(
    source: str,
    collection_name: str = COLLECTION_NAME,
) -> int:
    """Delete all chunks for a given source filename. Returns chunks removed."""
    collection = get_collection(collection_name)

    results = collection.get(where={"source": source})
    ids_to_delete = results.get("ids", [])

    if not ids_to_delete:
        return 0

    collection.delete(ids=ids_to_delete)
    return len(ids_to_delete)