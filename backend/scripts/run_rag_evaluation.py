"""
Run the RAG evaluation suite and write docs/rag_evaluation_report.md.

Usage:
    python backend/scripts/run_rag_evaluation.py
    python backend/scripts/run_rag_evaluation.py --no-db
"""

import argparse
import sys
from pathlib import Path

BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

from app.services.evaluation_service import (  # noqa: E402
    run_evaluation_suite,
    write_markdown_report,
)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run RAG evaluation suite")
    parser.add_argument(
        "--no-db",
        action="store_true",
        help="Skip saving results to PostgreSQL",
    )
    args = parser.parse_args()

    print("Running RAG evaluation suite...")
    summary = run_evaluation_suite(persist=not args.no_db)
    report_path = write_markdown_report(summary)

    print(
        f"\nIndexed documents: {summary.get('indexed_document_count', 0)} "
        f"(dynamic cases: {summary.get('dynamic_case_count', 0)})"
    )
    print(f"Results: {summary['passed']}/{summary['total_cases']} passed")
    print(f"Retrieval pass: {summary.get('retrieval_pass_rate', 0) * 100:.0f}%")
    print(f"Security pass: {summary.get('security_pass_rate', 0) * 100:.0f}%")
    if summary.get("holdout"):
        h = summary["holdout"]
        print(f"Hold-out pass: {h['passed']}/{h['total_cases']} ({h['pass_rate'] * 100:.0f}%)")
    print(f"Source accuracy (avg): {summary['source_accuracy_avg'] * 100:.0f}%")
    print(f"Keyword match (avg): {summary['keyword_match_avg'] * 100:.0f}%")
    print(f"Confidence (avg): {summary['confidence_avg']:.0f}/100")
    print(f"\nReport written to: {report_path}")

    for item in summary["results"]:
        status = "PASS" if item["passed"] else "FAIL"
        print(
            f"  [{status}] {item['test_case_id']} — "
            f"src={item['source_accuracy']*100:.0f}% "
            f"kw={item['keyword_match']*100:.0f}% "
            f"conf={item['confidence_score']}"
        )

    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
