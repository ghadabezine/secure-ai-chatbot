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
        print(f"PDF not found: {pdf_path}")
        return

    print("Running full ingestion pipeline...")
    chunks = process_pdf_to_chunks(pdf_path, classification="internal")
    stored_count = store_chunks_in_chroma(chunks, reset=True)

    print(f"Prepared chunks: {len(chunks)}")
    print(f"Stored in ChromaDB: {stored_count}")
    print("Ingestion complete.")


if __name__ == "__main__":
    main()
