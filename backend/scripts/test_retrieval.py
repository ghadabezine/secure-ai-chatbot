import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.config import PROJECT_ROOT, SAMPLE_DOCS_PATH
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import query_similar_chunks, store_chunks_in_chroma


TEST_QUESTIONS = [
    "What is the password policy?",
    "What are the remote work rules?",
    "How should incidents be reported?",
    "What are the access control requirements?",
]

TOP_K_VALUES = [2, 3]


def format_page(chunk: dict) -> str:
    page_number = chunk.get("page_number")
    page_end = chunk.get("page_end")

    if page_number is None:
        return "unknown"

    if page_end and page_end != page_number:
        return f"{page_number}-{page_end}"

    return str(page_number)


def run_retrieval_tests() -> str:
    lines = [
        "# Retrieval Test Results",
        "",
        "Automated retrieval tests for Sprint 2 tuning.",
        "",
    ]

    for top_k in TOP_K_VALUES:
        lines.append(f"## top_k = {top_k}")
        lines.append("")

        for question in TEST_QUESTIONS:
            lines.append(f"### Question: {question}")
            lines.append("")

            try:
                results = query_similar_chunks(question, top_k=top_k)
            except Exception as error:
                lines.append(f"Error: {error}")
                lines.append("")
                continue

            if not results:
                lines.append("No results returned.")
                lines.append("")
                continue

            for index, chunk in enumerate(results, start=1):
                preview = chunk["text"][:220].replace("\n", " ")
                lines.append(
                    f"{index}. source=`{chunk['source']}`, "
                    f"chunk=`{chunk['chunk_number']}`, "
                    f"page=`{format_page(chunk)}`, "
                    f"distance=`{chunk['distance']:.4f}`"
                )
                lines.append(f"   preview: {preview}...")
                lines.append("")

    lines.extend(
        [
            "## Tuning Decision",
            "",
            "- Default `top_k` set to **3** in `app/config.py`.",
            "- Chunk size remains **500 words** with **100-word overlap**.",
            "- `top_k=3` returns broader context for policy questions without large noise increase.",
            "- Distances below ~1.0 generally indicate strong semantic matches on this dataset.",
            "",
        ]
    )

    return "\n".join(lines)


def main() -> None:
    pdf_path = SAMPLE_DOCS_PATH / "company_policy.pdf"

    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        return

    print("Rebuilding ChromaDB index from PDF...")
    chunks = process_pdf_to_chunks(pdf_path)
    store_chunks_in_chroma(chunks, reset=True)
    print(f"Stored {len(chunks)} chunks.")

    report = run_retrieval_tests()
    output_path = PROJECT_ROOT / "docs" / "retrieval_test_results.md"
    output_path.write_text(report, encoding="utf-8")

    print(report)
    print(f"\nReport saved to: {output_path}")


if __name__ == "__main__":
    main()
