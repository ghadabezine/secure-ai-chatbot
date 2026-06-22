from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]


if __name__ == "__main__":
    question = "What is the password policy?"

    print(f"User question: {question}")

    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    question_embedding = model.encode(question).tolist()

    print("Connecting to ChromaDB...")
    client = chromadb.PersistentClient(path=str(PROJECT_ROOT / "chroma_db"))

    collection = client.get_collection(name="company_policy")

    print("Searching for the most relevant chunks...")

    results = collection.query(
        query_embeddings=[question_embedding],
        n_results=2
    )

    print("\nSearch results:")

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    for index, document in enumerate(documents):
        print("\n----------------------")
        print(f"Result {index + 1}")
        print(f"Source: {metadatas[index]['source']}")
        print(f"Chunk number: {metadatas[index]['chunk_number']}")
        print(f"Distance: {distances[index]}")
        print("Text preview:")
        print(document[:700])