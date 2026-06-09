from typing import List, Dict, Any
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


CHROMA_DB_PATH = "chroma_db"
COLLECTION_NAME = "company_policy"
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"


_model = None


def get_embedding_model() -> SentenceTransformer:
    """
    Load the embedding model only once.
    This avoids reloading the model every time we search.
    """
    global _model

    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL_NAME)

    return _model


def retrieve_relevant_chunks(question: str, top_k: int = 2) -> List[Dict[str, Any]]:
    """
    Retrieve the most relevant document chunks from ChromaDB
    based on the user's question.

    Args:
        question: The user question.
        top_k: Number of chunks to retrieve.

    Returns:
        A list of dictionaries containing:
        - text
        - source
        - chunk_number
        - distance
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not Path(CHROMA_DB_PATH).exists():
        raise FileNotFoundError(
            f"ChromaDB folder not found: {CHROMA_DB_PATH}. "
            "Run store_chunks_chroma.py first."
        )

    model = get_embedding_model()
    question_embedding = model.encode(question).tolist()

    client = chromadb.PersistentClient(path=CHROMA_DB_PATH)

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