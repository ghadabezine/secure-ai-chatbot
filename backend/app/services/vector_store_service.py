from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import (
    CHROMA_DB_PATH,
    COLLECTION_NAME,
    DEFAULT_TOP_K,
    EMBEDDING_MODEL_NAME,
)

<<<<<<< HEAD
# Chunks with distance above this threshold are considered irrelevant and filtered out.
# ChromaDB uses L2 distance: lower = more similar. Typical range is 0.0 (identical) to 2.0+
DISTANCE_THRESHOLD = 1.2

=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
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


<<<<<<< HEAD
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


def list_indexed_sources(
    collection_name: str = COLLECTION_NAME,
) -> list[dict[str, Any]]:
    """
    List all unique source files indexed in ChromaDB with their chunk count.
    Returns a list of dicts: {source, chunk_count}
    """
    collection = get_collection(collection_name)
    results = collection.get(include=["metadatas"])

    metadatas = results.get("metadatas", [])

    source_counts: dict[str, int] = {}
    for metadata in metadatas:
        source = metadata.get("source", "unknown")
        source_counts[source] = source_counts.get(source, 0) + 1

    return [
        {"source": source, "chunk_count": count}
        for source, count in sorted(source_counts.items())
    ]


=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
def query_similar_chunks(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    collection_name: str = COLLECTION_NAME,
<<<<<<< HEAD
    distance_threshold: float = DISTANCE_THRESHOLD,
) -> list[dict[str, Any]]:
    """
    Search ChromaDB for the most relevant chunks.
    Filters out chunks whose distance exceeds distance_threshold.
    """
=======
) -> list[dict[str, Any]]:
    """Search ChromaDB for the most relevant chunks."""
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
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
        n_results=top_k,
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]

    retrieved_chunks = []

    for index, document in enumerate(documents):
        metadata = metadatas[index] if index < len(metadatas) else {}
        distance = distances[index] if index < len(distances) else None

<<<<<<< HEAD
        # Filter out chunks that are too far (not relevant enough)
        if distance is not None and distance > distance_threshold:
            continue

=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
        retrieved_chunks.append(
            {
                "text": document,
                "source": metadata.get("source", "unknown"),
                "chunk_number": metadata.get("chunk_number", "unknown"),
                "page_number": metadata.get("page_number"),
                "page_end": metadata.get("page_end"),
                "distance": distance,
                "metadata": metadata,
            }
        )

<<<<<<< HEAD
    return retrieved_chunks
=======
    return retrieved_chunks
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
