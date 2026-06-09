from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def clean_text(text: str) -> str:
    """
    Basic cleaning:
    - Remove extra spaces
    - Remove empty lines
    """
    lines = text.splitlines()
    cleaned_lines = []

    for line in lines:
        line = line.strip()

        if line:
            cleaned_lines.append(line)

    return " ".join(cleaned_lines)


def split_text_into_chunks(text: str, chunk_size: int = 500, overlap: int = 100):
    """
    Split text into chunks using words.
    chunk_size = number of words per chunk
    overlap = repeated words between chunks
    """
    words = text.split()
    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)

        chunks.append(chunk_text)

        start = end - overlap

    return chunks


if __name__ == "__main__":
    input_path = PROJECT_ROOT / "sample_docs" / "extracted_text.txt"
    output_path = PROJECT_ROOT / "sample_docs" / "chunks.txt"

    if not input_path.exists():
        print("Extracted text file not found.")
        print("Run test_pdf_extraction.py first.")
    else:
        raw_text = input_path.read_text(encoding="utf-8")

        cleaned_text = clean_text(raw_text)
        chunks = split_text_into_chunks(cleaned_text)

        with open(output_path, "w", encoding="utf-8") as file:
            for index, chunk in enumerate(chunks, start=1):
                file.write(f"\n\n--- CHUNK {index} ---\n")
                file.write(chunk)

        print("Text cleaned and split successfully.")
        print(f"Number of chunks created: {len(chunks)}")
        print(f"Chunks saved to: {output_path}")
        print("\nFirst chunk preview:")
        print(chunks[0][:500])