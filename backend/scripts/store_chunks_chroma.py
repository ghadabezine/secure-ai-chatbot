from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def read_chunks(chunks_file: str):
    """
    Read chunks from chunks.txt and return them as a list.
    """
    text = Path(chunks_file).read_text(encoding="utf-8")

    raw_chunks = text.split("--- CHUNK")

    chunks = []

    for raw_chunk in raw_chunks:
        raw_chunk = raw_chunk.strip()

        if raw_chunk:
            # Remove the chunk number line
            parts = raw_chunk.split("---", 1)

            if len(parts) == 2:
                chunk_text = parts[1].strip()
            else:
                chunk_text = raw_chunk

            chunks.append(chunk_text)

    return chunks


if __name__ == "__main__":
    print("Loading chunks...")

    chunks_path = PROJECT_ROOT / "sample_docs" / "chunks.txt"

    if not chunks_path.exists():
        print("chunks.txt not found. Run chunk_text.py first.")
        exit()

    chunks = read_chunks(str(chunks_path))

    print(f"Number of chunks loaded: {len(chunks)}")

    print("Loading embedding model...")
    model = SentenceTransformer("all-MiniLM-L6-v2")

    print("Creating ChromaDB client...")
    client = chromadb.PersistentClient(path=str(PROJECT_ROOT / "chroma_db"))

    collection = client.get_or_create_collection(name="company_policy")

    print("Generating embeddings and storing chunks...")

    for index, chunk in enumerate(chunks):
        embedding = model.encode(chunk).tolist()

        collection.add(
            ids=[f"chunk_{index + 1}"],
            embeddings=[embedding],
            documents=[chunk],
            metadatas=[
                {
                    "source": "company_policy.pdf",
                    "chunk_number": index + 1
                }
            ]
        )

    print("Chunks stored successfully in ChromaDB.")