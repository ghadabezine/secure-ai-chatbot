import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import SAMPLE_DOCS_PATH
from app.services.pdf_processor_service import clean_text, process_pdf_to_chunks


def main() -> None:
    pdf_path = SAMPLE_DOCS_PATH / "company_policy.pdf"
    output_path = SAMPLE_DOCS_PATH / "chunks.txt"

    if not pdf_path.exists():
        print("PDF not found. Place company_policy.pdf in sample_docs/.")
        return

    chunks = process_pdf_to_chunks(pdf_path)

    with output_path.open("w", encoding="utf-8") as file:
        for chunk in chunks:
            metadata = chunk["metadata"]
            file.write(f"\n\n--- CHUNK {metadata['chunk_number']} ---\n")
            file.write(f"Source: {metadata['source']}\n")
            file.write(f"Page: {metadata.get('page_number')}\n")
            file.write(chunk["text"])

    cleaned_preview = clean_text(chunks[0]["text"]) if chunks else ""

    print("Text cleaned and split successfully.")
    print(f"Number of chunks created: {len(chunks)}")
    print(f"Chunks saved to: {output_path}")
    print("\nFirst chunk preview:")
    print(cleaned_preview[:500])


if __name__ == "__main__":
    main()
