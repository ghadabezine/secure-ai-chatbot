from typing import Any

from app.config import DEFAULT_TOP_K, DEFAULT_USER_CLEARANCE
from app.services.vector_store_service import query_similar_chunks


def retrieve_relevant_chunks(
    question: str,
    top_k: int = DEFAULT_TOP_K,
    user_clearance: str = DEFAULT_USER_CLEARANCE,
) -> list[dict[str, Any]]:
    return query_similar_chunks(
        question=question,
        top_k=top_k,
        user_clearance=user_clearance,
    )


if __name__ == "__main__":
    print("Testing retriever service...")

    test_question = "What is the password policy?"
    print(f"Question: {test_question}")

    try:
        chunks = retrieve_relevant_chunks(test_question, top_k=DEFAULT_TOP_K)

        print(f"\nNumber of chunks retrieved: {len(chunks)}")

        for index, chunk in enumerate(chunks, start=1):
            print("\n----------------------")
            print(f"Result {index}")
            print(f"Source: {chunk['source']}")
            print(f"Chunk number: {chunk['chunk_number']}")
            print(f"Page number: {chunk.get('page_number')}")
            print(f"Distance: {chunk['distance']}")
            print("Text preview:")
            print(chunk["text"][:700])

    except Exception as error:
        print(f"Error: {error}")
