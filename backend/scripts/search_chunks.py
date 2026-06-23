import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.retriever_service import retrieve_relevant_chunks


def main() -> None:
    question = "What is the password policy?"

    print(f"User question: {question}")

    try:
        results = retrieve_relevant_chunks(question, top_k=3)
    except Exception as error:
        print(f"Error: {error}")
        return

    print("\nSearch results:")

    for index, chunk in enumerate(results, start=1):
        print("\n----------------------")
        print(f"Result {index}")
        print(f"Source: {chunk['source']}")
        print(f"Chunk number: {chunk['chunk_number']}")
        print(f"Page number: {chunk.get('page_number')}")
        print(f"Distance: {chunk['distance']}")
        print("Text preview:")
        print(chunk["text"][:700])


if __name__ == "__main__":
    main()
