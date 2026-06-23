import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import SAMPLE_DOCS_PATH
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import store_chunks_in_chroma


def main() -> None:
    pdf_path = SAMPLE_DOCS_PATH / "company_policy.pdf"

    if not pdf_path.exists():
        print("PDF not found. Run test_pdf_extraction.py first.")
        return

    print("Processing PDF into chunks...")
    chunks = process_pdf_to_chunks(pdf_path)
    print(f"Number of chunks prepared: {len(chunks)}")

    print("Generating embeddings and storing chunks in ChromaDB...")
    stored_count = store_chunks_in_chroma(chunks, reset=True)

    print(f"Chunks stored successfully in ChromaDB: {stored_count}")


if __name__ == "__main__":
    main()
