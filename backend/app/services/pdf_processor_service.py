import re
from pathlib import Path
from typing import Any

import fitz

from app.config import DEFAULT_CHUNK_OVERLAP, DEFAULT_CHUNK_SIZE


def extract_pages_from_pdf(pdf_path: str | Path) -> list[dict[str, Any]]:
    """Extract text from each PDF page with page numbers."""
    pdf_path = Path(pdf_path)
    document = fitz.open(pdf_path)

    pages = []
    for page_index in range(document.page_count):
        page = document[page_index]
        pages.append(
            {
                "page_number": page_index + 1,
                "text": page.get_text(),
            }
        )

    document.close()
    return pages


def extract_text_from_pdf(pdf_path: str | Path) -> str:
    """Extract all PDF text as a single string (useful for debugging/export)."""
    pages = extract_pages_from_pdf(pdf_path)
    parts = []

    for page in pages:
        parts.append(f"\n\n--- Page {page['page_number']} ---\n")
        parts.append(page["text"])

    return "".join(parts)


<<<<<<< HEAD
def remove_boilerplate(text: str) -> str:
    """
    Remove PDF boilerplate noise before chunking:
    - Page markers added by extract_text_from_pdf (--- Page X ---)
    - Standalone page numbers (e.g. lines that are just "1", "2", "42")
    - Very short lines (1-2 words) that are likely headers/footers repeated
    - Repeated consecutive lines
    """
    # Remove "--- Page X ---" markers
    text = re.sub(r"---\s*Page\s*\d+\s*---", "", text)

    # Normalize whitespace
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)

    lines = [line.strip() for line in text.split("\n")]
    cleaned_lines = []
    previous_line = None

    for line in lines:
        # Skip empty lines
        if not line:
            continue

        # Skip standalone page numbers (pure digits)
        if re.fullmatch(r"\d{1,4}", line):
            continue

        # Skip very short lines likely to be boilerplate (1-3 words, under 20 chars)
        if len(line) < 20 and len(line.split()) <= 3:
            continue

        # Skip repeated consecutive lines
        if line == previous_line:
            continue

        cleaned_lines.append(line)
        previous_line = line

    return " ".join(cleaned_lines)


=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
def clean_text(text: str) -> str:
    """
    Clean extracted text:
    - normalize whitespace
    - remove empty lines
    - collapse repeated spaces
    - remove repeated consecutive lines
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)

    lines = [line.strip() for line in text.split("\n")]
    cleaned_lines = []
    previous_line = None

    for line in lines:
        if not line:
            continue

        if line == previous_line:
            continue

        cleaned_lines.append(line)
        previous_line = line

    return " ".join(cleaned_lines)


def split_text_into_chunks(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
    source: str = "unknown",
    page_number: int | None = None,
    start_chunk_number: int = 1,
) -> list[dict[str, Any]]:
    """
    Split text into word-based chunks with overlap.
    Returns chunks with metadata ready for vector storage.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than 0.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between 0 and chunk_size - 1.")

    words = text.split()
    if not words:
        return []

    chunks = []
    start = 0
    chunk_number = start_chunk_number

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)

        metadata: dict[str, Any] = {
            "source": source,
            "chunk_number": chunk_number,
        }

        if page_number is not None:
            metadata["page_number"] = page_number

        chunks.append(
            {
                "text": chunk_text,
                "metadata": metadata,
            }
        )

        chunk_number += 1

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def chunk_pages_with_metadata(
    pages: list[dict[str, Any]],
    source: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
    """
    Build chunks from page-level text while preserving page metadata.
<<<<<<< HEAD
    Applies boilerplate removal before chunking.
=======
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
    Tracks primary page and page range when a chunk spans pages.
    """
    words_with_pages: list[dict[str, Any]] = []

    for page in pages:
<<<<<<< HEAD
        # Apply boilerplate removal on top of basic cleaning
        raw_text = page.get("text", "")
        cleaned_page_text = remove_boilerplate(clean_text(raw_text))
=======
        cleaned_page_text = clean_text(page.get("text", ""))
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
        page_number = page.get("page_number")

        for word in cleaned_page_text.split():
            words_with_pages.append(
                {
                    "word": word,
                    "page_number": page_number,
                }
            )

    if not words_with_pages:
        return []

    chunks = []
    start = 0
    chunk_number = 1

    while start < len(words_with_pages):
        end = min(start + chunk_size, len(words_with_pages))
        segment = words_with_pages[start:end]

        page_numbers = [item["page_number"] for item in segment]
        primary_page = page_numbers[0]
        last_page = page_numbers[-1]

        metadata: dict[str, Any] = {
            "source": source,
            "chunk_number": chunk_number,
            "page_number": primary_page,
        }

        if last_page != primary_page:
            metadata["page_end"] = last_page

        chunks.append(
            {
                "text": " ".join(item["word"] for item in segment),
                "metadata": metadata,
            }
        )

        chunk_number += 1

        if end >= len(words_with_pages):
            break

        start = end - overlap

    return chunks


def process_pdf_to_chunks(
    pdf_path: str | Path,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[dict[str, Any]]:
<<<<<<< HEAD
    """Full PDF pipeline: extract pages, clean, remove boilerplate, chunk with metadata."""
=======
    """Full PDF pipeline: extract pages, clean, chunk with metadata."""
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
    pdf_path = Path(pdf_path)
    pages = extract_pages_from_pdf(pdf_path)

    return chunk_pages_with_metadata(
        pages=pages,
        source=pdf_path.name,
        chunk_size=chunk_size,
        overlap=overlap,
<<<<<<< HEAD
    )
=======
    )
>>>>>>> 0733bf046ad5d69f03132d87cbb84a119833d8c5
