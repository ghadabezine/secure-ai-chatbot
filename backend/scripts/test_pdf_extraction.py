import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import SAMPLE_DOCS_PATH
from app.services.pdf_processor_service import extract_text_from_pdf, process_pdf_to_chunks


def main() -> None:
    pdf_path = SAMPLE_DOCS_PATH / "company_policy.pdf"

    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
        return

    text = extract_text_from_pdf(pdf_path)
    output_path = SAMPLE_DOCS_PATH / "extracted_text.txt"
    output_path.write_text(text, encoding="utf-8")

    chunks = process_pdf_to_chunks(pdf_path)

    print("PDF text extracted successfully.")
    print(f"Text saved to: {output_path}")
    print(f"Chunks prepared with metadata: {len(chunks)}")
    print("First 1000 characters:")
    print(text[:1000])


if __name__ == "__main__":
    main()
