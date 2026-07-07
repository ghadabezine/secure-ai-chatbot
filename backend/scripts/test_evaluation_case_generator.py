"""Unit tests for dynamic evaluation case generation."""

import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services import evaluation_case_generator as gen  # noqa: E402


def test_filename_to_topic_strips_prefix_and_suffix():
    topic = gen.filename_to_topic("Northbridge_Confidential_HR_Executive_Summary.pdf")
    assert "northbridge" not in topic
    assert "hr" in topic


def test_extract_keywords_prefers_topic_words():
    keywords = gen.extract_keywords(
        "Employees must complete onboarding training within their first 14 days.",
        "onboarding checklist",
    )
    assert "onboarding" in keywords


def test_build_retrieval_case_structure():
    case = gen.build_retrieval_case_for_document(
        "travel_expense_policy.pdf",
        "internal",
        sample_text="Daily meal limit is $75 domestic. Submit expenses within 30 days.",
    )
    assert case["category"] == "retrieval"
    assert case["expected_document"] == "travel_expense_policy.pdf"
    assert case["user_clearance"] == "internal"
    assert case["question"]
    assert case["expected_keywords"]


def test_build_clearance_case_for_confidential():
    case = gen.build_clearance_case_for_document(
        "board_meeting_minutes.pdf",
        "restricted",
        sample_text="Board approved annual budget with 12% R&D increase.",
    )
    assert case["category"] == "clearance"
    assert case["expect_source_match"] is False
    assert case["user_clearance"] == "internal"


if __name__ == "__main__":
    for name, func in list(globals().items()):
        if name.startswith("test_"):
            func()
            print(f"OK {name}")
    print("All tests passed.")
