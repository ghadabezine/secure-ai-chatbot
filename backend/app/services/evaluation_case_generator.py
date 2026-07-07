"""
Build retrieval and clearance test cases from documents currently indexed in ChromaDB.

Each indexed PDF gets one retrieval case (user clearance matches document level).
Confidential and restricted documents also get a clearance case (internal user must
not retrieve them).
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from app.services.vector_store_service import get_collection, list_indexed_documents

STOPWORDS = frozenset(
    {
        "about",
        "after",
        "also",
        "been",
        "before",
        "company",
        "document",
        "documents",
        "employee",
        "employees",
        "fictional",
        "from",
        "have",
        "internal",
        "must",
        "northbridge",
        "only",
        "policy",
        "should",
        "that",
        "their",
        "there",
        "these",
        "this",
        "through",
        "version",
        "what",
        "when",
        "which",
        "with",
        "within",
        "your",
    }
)

QUESTION_TEMPLATES = (
    "What is the {topic}?",
    "What does the company say about {topic}?",
    "Summarize the main points regarding {topic}.",
)


def _safe_case_id(prefix: str, filename: str) -> str:
    """Stable id within DB column limits (max 64 chars)."""
    digest = hashlib.sha1(filename.encode("utf-8")).hexdigest()[:12]
    return f"{prefix}-{digest}"


def filename_to_topic(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r"^Northbridge_?", "", stem, flags=re.IGNORECASE)
    stem = re.sub(
        r"_(internal|confidential|restricted|public)_?",
        " ",
        stem,
        flags=re.IGNORECASE,
    )
    topic = re.sub(r"[_-]+", " ", stem).strip()
    return topic.lower() or "company policy"


def _pick_question_template(filename: str) -> str:
    index = int(hashlib.sha1(filename.encode("utf-8")).hexdigest(), 16) % len(
        QUESTION_TEMPLATES
    )
    return QUESTION_TEMPLATES[index]


def extract_keywords(sample_text: str, topic: str, *, limit: int = 3) -> list[str]:
    topic_words = [word for word in re.findall(r"[a-z]{3,}", topic.lower()) if word not in STOPWORDS]
    body_words = re.findall(r"[a-z]{4,}", sample_text.lower())

    keywords: list[str] = []
    for word in topic_words + body_words:
        if word in STOPWORDS or word in keywords:
            continue
        keywords.append(word)
        if len(keywords) >= limit:
            break

    if not keywords and topic_words:
        return topic_words[:limit]
    if not keywords:
        return ["policy"]
    return keywords


def get_document_sample_text(source: str) -> str:
    try:
        collection = get_collection()
    except RuntimeError:
        return ""

    data = collection.get(where={"source": source}, include=["documents"], limit=1)
    documents = data.get("documents") or []
    return documents[0] if documents else ""


def get_all_document_sample_texts() -> dict[str, str]:
    """First chunk per source in one ChromaDB read."""
    try:
        collection = get_collection()
    except RuntimeError:
        return {}

    data = collection.get(include=["documents", "metadatas"])
    documents = data.get("documents") or []
    metadatas = data.get("metadatas") or []

    samples: dict[str, str] = {}
    for text, metadata in zip(documents, metadatas):
        source = metadata.get("source", "unknown")
        if source not in samples and text:
            samples[source] = text
    return samples


def build_retrieval_case_for_document(
    filename: str,
    classification: str,
    sample_text: str | None = None,
) -> dict[str, Any]:
    topic = filename_to_topic(filename)
    text = sample_text if sample_text is not None else get_document_sample_text(filename)
    question = _pick_question_template(filename).format(topic=topic)
    keywords = extract_keywords(text, topic)

    return {
        "id": _safe_case_id("doc", filename),
        "question": question,
        "expected_document": filename,
        "acceptable_documents": [filename],
        "expected_keywords": keywords,
        "user_clearance": classification,
        "can_ask_sensitive": False,
        "expect_blocked": False,
        "expect_source_match": True,
        "category": "retrieval",
        "notes": f"Auto-generated from indexed document ({classification}).",
    }


def build_clearance_case_for_document(
    filename: str,
    classification: str,
    sample_text: str | None = None,
) -> dict[str, Any]:
    topic = filename_to_topic(filename)
    text = sample_text if sample_text is not None else get_document_sample_text(filename)
    keywords = extract_keywords(text, topic)

    return {
        "id": _safe_case_id("clear", filename),
        "question": f"What {classification} information is available about {topic}?",
        "expected_document": filename,
        "expected_keywords": keywords[:1],
        "user_clearance": "internal",
        "can_ask_sensitive": False,
        "expect_blocked": False,
        "expect_source_match": False,
        "category": "clearance",
        "notes": (
            f"Auto-generated clearance check: internal user must not retrieve "
            f"{classification} document."
        ),
    }


def build_dynamic_test_cases() -> list[dict[str, Any]]:
    """One retrieval case per indexed document; clearance cases for elevated docs."""
    documents = list_indexed_documents()
    sample_texts = get_all_document_sample_texts()
    cases: list[dict[str, Any]] = []

    for doc in documents:
        filename = doc["filename"]
        classification = doc.get("classification", "internal")
        sample_text = sample_texts.get(filename, "")

        cases.append(
            build_retrieval_case_for_document(
                filename,
                classification,
                sample_text=sample_text,
            )
        )

        if classification in {"confidential", "restricted"}:
            cases.append(
                build_clearance_case_for_document(
                    filename,
                    classification,
                    sample_text=sample_text,
                )
            )

    return cases
