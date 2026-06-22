from typing import Any

import chromadb
from sentence_transformers import SentenceTransformer

from app.config import CHROMA_DB_PATH

COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

_model = None


def get_embedding_model() -> SentenceTransformer:
    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    return _model


def retrieve_relevant_chunks(question: str, top_k: int = 2) -> list[dict[str, Any]]:
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not CHROMA_DB_PATH.exists():
        raise FileNotFoundError(
            f"ChromaDB folder not found: {CHROMA_DB_PATH}. "
            "Run store_chunks_chroma.py first."
        )

    model = get_embedding_model()
    question_embedding = model.encode(question).tolist()

    client = chromadb.PersistentClient(path=str(CHROMA_DB_PATH))

    try:
        collection = client.get_collection(name=COLLECTION_NAME)
    except Exception as error:
        raise RuntimeError(
            f"ChromaDB collection '{COLLECTION_NAME}' not found. "
            "Run store_chunks_chroma.py first."
        ) from error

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

        retrieved_chunks.append(
            {
                "text": document,
                "source": metadata.get("source", "unknown"),
                "chunk_number": metadata.get("chunk_number", "unknown"),
                "distance": distance,
            }
        )

    return retrieved_chunks


if __name__ == "__main__":
    print("Testing retriever service...")

    test_question = "What is the password policy?"
    print(f"Question: {test_question}")

    try:
        chunks = retrieve_relevant_chunks(test_question, top_k=2)

        print(f"\nNumber of chunks retrieved: {len(chunks)}")

        for index, chunk in enumerate(chunks, start=1):
            print("\n----------------------")
            print(f"Result {index}")
            print(f"Source: {chunk['source']}")
            print(f"Chunk number: {chunk['chunk_number']}")
            print(f"Distance: {chunk['distance']}")
            print("Text preview:")
            print(chunk["text"][:700])

    except Exception as error:
        print(f"Error: {error}")
