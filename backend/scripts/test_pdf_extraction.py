from pathlib import Path

import fitz  # PyMuPDF

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from a PDF file.
    """
    document = fitz.open(pdf_path)
    full_text = ""

    for page_number, page in enumerate(document, start=1):
        page_text = page.get_text()
        full_text += f"\n\n--- Page {page_number} ---\n"
        full_text += page_text

    document.close()
    return full_text

if __name__ == "__main__":
    pdf_path = PROJECT_ROOT / "sample_docs" / "company_policy.pdf"

    if not pdf_path.exists():
        print(f"File not found: {pdf_path}")
    else:
        text = extract_text_from_pdf(str(pdf_path))

        output_path = PROJECT_ROOT / "sample_docs" / "extracted_text.txt"

        with open(output_path, "w", encoding="utf-8") as file:
            file.write(text)

        print("PDF text extracted successfully.")
        print(f"Text saved to: {output_path}")
        print("First 1000 characters:")
        print(text[:1000])