from pathlib import Path
from typing import Any

from app.config import COLLECTION_NAME, SAMPLE_DOCS_PATH
from app.services.pdf_processor_service import process_pdf_to_chunks
from app.services.vector_store_service import (
    append_chunks_to_chroma,
    get_chroma_client,
    list_indexed_documents,
    store_chunks_in_chroma,
)

# Filename -> classification for the bundled sample corpus (20 documents)
SAMPLE_DOCUMENT_CATALOG: list[tuple[str, str]] = [
    # Original 5
    ("company_policy.pdf", "internal"),
    ("employee_handbook.pdf", "internal"),
    ("Northbridge_Public_FAQ.pdf", "public"),
    ("Northbridge_Internal_IT_Security_Policy.pdf", "internal"),
    ("Northbridge_Confidential_HR_Executive_Summary.pdf", "confidential"),
    # Public (2)
    ("customer_privacy_notice.pdf", "public"),
    ("office_visitor_guidelines.pdf", "public"),
    # Internal (7)
    ("onboarding_checklist.pdf", "internal"),
    ("meeting_room_booking.pdf", "internal"),
    ("email_communication_standards.pdf", "internal"),
    ("travel_expense_policy.pdf", "internal"),
    ("performance_review_guide.pdf", "internal"),
    ("data_retention_policy.pdf", "internal"),
    ("incident_response_playbook.pdf", "internal"),
    # Confidential (4)
    ("sales_quarterly_forecast.pdf", "confidential"),
    ("vendor_contract_terms.pdf", "confidential"),
    ("engineering_roadmap_internal.pdf", "confidential"),
    ("benefits_enrollment_guide.pdf", "confidential"),
    # Restricted (2)
    ("board_meeting_minutes.pdf", "restricted"),
    ("merger_due_diligence_summary.pdf", "restricted"),
]


def chroma_chunk_count(collection_name: str = COLLECTION_NAME) -> int:
    try:
        client = get_chroma_client()
        collection = client.get_collection(name=collection_name)
        return collection.count()
    except Exception:
        return 0


def seed_sample_documents(*, reset: bool = False) -> dict[str, Any]:
    """
    Index all bundled sample PDFs into ChromaDB with correct classifications.
    """
    all_chunks: list[dict[str, Any]] = []
    indexed_files: list[str] = []
    missing_files: list[str] = []

    for filename, classification in SAMPLE_DOCUMENT_CATALOG:
        pdf_path = SAMPLE_DOCS_PATH / filename
        if not pdf_path.exists():
            missing_files.append(filename)
            continue

        chunks = process_pdf_to_chunks(pdf_path, classification=classification)
        all_chunks.extend(chunks)
        indexed_files.append(filename)

    if not all_chunks:
        return {
            "status": "empty",
            "indexed_files": [],
            "missing_files": missing_files,
            "chunk_count": 0,
        }

    if reset or chroma_chunk_count() == 0:
        stored = store_chunks_in_chroma(all_chunks, reset=True)
    else:
        stored = 0
        indexed = {doc["filename"] for doc in list_indexed_documents()}
        for filename, classification in SAMPLE_DOCUMENT_CATALOG:
            pdf_path = SAMPLE_DOCS_PATH / filename
            if not pdf_path.exists() or filename in indexed:
                continue
            chunks = process_pdf_to_chunks(pdf_path, classification=classification)
            stored += append_chunks_to_chroma(chunks)

    return {
        "status": "ok",
        "indexed_files": indexed_files,
        "missing_files": missing_files,
        "chunk_count": stored,
        "documents": list_indexed_documents(),
    }


def ensure_sample_documents_indexed() -> None:
    """Index sample PDFs on first startup when ChromaDB is empty."""
    if chroma_chunk_count() > 0:
        return

    result = seed_sample_documents(reset=True)
    if result["status"] == "ok":
        print(
            f"Indexed {result['chunk_count']} chunks from "
            f"{len(result['indexed_files'])} sample documents."
        )
