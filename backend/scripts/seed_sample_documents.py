"""
Index all bundled sample PDFs into ChromaDB.

Usage:
    python backend/scripts/seed_sample_documents.py
    python backend/scripts/seed_sample_documents.py --reset
"""

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.document_seed_service import seed_sample_documents  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed ChromaDB with sample PDFs")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Replace the entire index (recommended after corpus changes)",
    )
    args = parser.parse_args()

    print("Indexing sample documents into ChromaDB...")
    result = seed_sample_documents(reset=args.reset)

    if result["status"] != "ok":
        print("No sample PDFs found to index.")
        return 1

    print(f"Indexed {result['chunk_count']} chunks.")
    print("Files:", ", ".join(result["indexed_files"]))
    if result["missing_files"]:
        print("Missing:", ", ".join(result["missing_files"]))

    print("\nDocuments in index:")
    for doc in result["documents"]:
        print(
            f"  - {doc['filename']} ({doc['chunk_count']} chunks, "
            f"{doc['classification']})"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
