"""
Generate 15 additional sample PDFs for RAG testing.

Usage:
    python backend/scripts/generate_sample_corpus_pdfs.py
"""

from pathlib import Path

import fitz

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "sample_docs"

# (filename, list of (section_title, body))
CORPUS: list[tuple[str, list[tuple[str, str]]]] = [
    (
        "customer_privacy_notice.pdf",
        [
            (
                "Customer Privacy Notice",
                "Northbridge Analytics values your privacy. This public notice explains "
                "what data we collect, why we collect it, and how you can contact us.",
            ),
            (
                "Data We Collect",
                "We collect account information such as name, email, and company name.\n"
                "Usage analytics help us improve product performance.\n"
                "Support tickets may include attachments you choose to upload.",
            ),
            (
                "Contact",
                "Privacy questions: privacy@northbridge.example\n"
                "Support: support@northbridge.example or 1-800-555-0199",
            ),
        ],
    ),
    (
        "office_visitor_guidelines.pdf",
        [
            (
                "Office Visitor Guidelines",
                "Public-facing guide for guests visiting Northbridge offices.",
            ),
            (
                "Check-in",
                "All visitors must sign in at reception and wear a guest badge.\n"
                "Photo ID is required for first-time visitors.\n"
                "Escorts must accompany guests outside lobby areas.",
            ),
            (
                "Safety",
                "Emergency exits are marked on each floor map near elevators.\n"
                "Report suspicious activity to security@northbridge.example.",
            ),
        ],
    ),
    (
        "onboarding_checklist.pdf",
        [
            (
                "New Hire Onboarding Checklist",
                "Internal checklist for managers and HR during the first 30 days.",
            ),
            (
                "Week 1",
                "Complete I-9 and tax forms.\n"
                "Set up laptop and MFA.\n"
                "Attend security awareness training.\n"
                "Meet your buddy and direct manager.",
            ),
            (
                "Week 2-4",
                "Review team documentation in the knowledge base.\n"
                "Complete role-specific compliance modules.\n"
                "Schedule 30-day check-in with HR.",
            ),
        ],
    ),
    (
        "meeting_room_booking.pdf",
        [
            (
                "Meeting Room Booking Policy",
                "Internal guidelines for reserving conference rooms.",
            ),
            (
                "Rules",
                "Book rooms through the Outlook calendar resource mailboxes.\n"
                "Default reservation limit is 2 hours; extensions require approval.\n"
                "Release unused rooms 10 minutes after start if no one arrives.\n"
                "Clean whiteboards and remove personal items after meetings.",
            ),
        ],
    ),
    (
        "email_communication_standards.pdf",
        [
            (
                "Email Communication Standards",
                "Internal policy for professional email use.",
            ),
            (
                "Expectations",
                "Use clear subject lines and identify action items.\n"
                "Do not send confidential attachments to personal email.\n"
                "External recipients on sensitive threads require manager approval.\n"
                "Report phishing messages using the 'Report Phish' button.",
            ),
        ],
    ),
    (
        "travel_expense_policy.pdf",
        [
            (
                "Travel and Expense Policy",
                "Internal rules for business travel reimbursement.",
            ),
            (
                "Air travel",
                "Economy class for flights under 6 hours; business class requires VP approval.\n"
                "Book through the corporate travel portal when possible.",
            ),
            (
                "Meals and lodging",
                "Daily meal limit is $75 domestic / $90 international.\n"
                "Hotel stays should use preferred vendor rates.\n"
                "Submit expenses within 30 days with itemized receipts.",
            ),
        ],
    ),
    (
        "performance_review_guide.pdf",
        [
            (
                "Performance Review Guide",
                "Internal manager guide for annual review cycles.",
            ),
            (
                "Timeline",
                "Self-assessments due in March.\n"
                "Manager drafts due in April.\n"
                "Calibration sessions in May.\n"
                "Final conversations completed by June 15.",
            ),
            (
                "Rating scale",
                "Exceeds expectations, Meets expectations, Needs improvement.\n"
                "Document specific examples and development goals.",
            ),
        ],
    ),
    (
        "data_retention_policy.pdf",
        [
            (
                "Data Retention Policy",
                "Internal schedule for keeping and deleting business records.",
            ),
            (
                "Retention periods",
                "Email: 7 years for finance-related threads.\n"
                "Contracts: life of agreement plus 7 years.\n"
                "Application logs: 90 days unless under legal hold.\n"
                "Employee records: 7 years after termination.",
            ),
            (
                "Legal hold",
                "When litigation is anticipated, do not delete relevant data.\n"
                "Contact legal@northbridge.example for hold notices.",
            ),
        ],
    ),
    (
        "incident_response_playbook.pdf",
        [
            (
                "Security Incident Response Playbook",
                "Internal steps for suspected security incidents.",
            ),
            (
                "Severity levels",
                "P1: active breach or ransomware — page on-call immediately.\n"
                "P2: suspected compromise — investigate within 1 hour.\n"
                "P3: policy violation — ticket within 1 business day.",
            ),
            (
                "Reporting",
                "Report incidents to security@northbridge.example or the SOC hotline.\n"
                "Preserve logs and do not reboot affected systems without approval.",
            ),
        ],
    ),
    (
        "sales_quarterly_forecast.pdf",
        [
            (
                "Q2 Sales Forecast — Confidential",
                "Internal sales leadership document. Do not share externally.",
            ),
            (
                "Pipeline summary",
                "Enterprise pipeline weighted value: $4.2M.\n"
                "Top opportunities: FinServ renewal, HealthCo expansion.\n"
                "Risk deals: delayed procurement at RetailMax.",
            ),
            (
                "Assumptions",
                "Close rates assume 60-day average cycle.\n"
                "FX impact minimal for NA region.",
            ),
        ],
    ),
    (
        "vendor_contract_terms.pdf",
        [
            (
                "Standard Vendor Contract Terms",
                "Confidential internal legal template summary.",
            ),
            (
                "Key clauses",
                "Data processing addendum required for vendors handling PII.\n"
                "Liability cap typically 12 months of fees.\n"
                "Termination for convenience with 30-day notice where negotiated.",
            ),
            (
                "Approval",
                "Contracts over $50K require Finance and Legal sign-off.",
            ),
        ],
    ),
    (
        "engineering_roadmap_internal.pdf",
        [
            (
                "Engineering Roadmap — Internal",
                "Confidential product and platform plans for H2.",
            ),
            (
                "Themes",
                "RAG assistant hardening and evaluation framework.\n"
                "SSO integration for enterprise customers.\n"
                "Observability upgrades for retrieval latency.",
            ),
            (
                "Dependencies",
                "Security review required before restricted document features ship.",
            ),
        ],
    ),
    (
        "benefits_enrollment_guide.pdf",
        [
            (
                "Benefits Enrollment Guide",
                "Confidential HR guide for open enrollment.",
            ),
            (
                "Medical plans",
                "PPO and HDHP options with HSA employer contribution.\n"
                "Dental and vision included for full-time employees.\n"
                "Enrollment window: November 1–15.",
            ),
            (
                "401(k)",
                "Company match up to 4% of eligible compensation.\n"
                "Vesting schedule: 3-year graded.",
            ),
        ],
    ),
    (
        "board_meeting_minutes.pdf",
        [
            (
                "Board Meeting Minutes — Restricted",
                "Restricted distribution. Authorized recipients only.",
            ),
            (
                "Highlights",
                "Approved annual budget with 12% R&D increase.\n"
                "Reviewed cybersecurity audit findings.\n"
                "Authorized exploration of strategic partnership discussions.",
            ),
            (
                "Action items",
                "CEO to report partnership status next quarter.\n"
                "CISO to present remediation plan in 30 days.",
            ),
        ],
    ),
    (
        "merger_due_diligence_summary.pdf",
        [
            (
                "Merger Due Diligence Summary",
                "Restricted executive summary for M&A evaluation.",
            ),
            (
                "Financial overview",
                "Target revenue growth 18% YoY.\n"
                "Key synergy areas: shared cloud infrastructure, cross-sell.",
            ),
            (
                "Risk factors",
                "Integration complexity and regulatory approvals in EU markets.\n"
                "Retention packages proposed for critical engineering staff.",
            ),
        ],
    ),
]


def build_pdf(output_path: Path, sections: list[tuple[str, str]]) -> None:
    document = fitz.open()
    page = document.new_page(width=595, height=842)
    y = 50
    line_height = 14
    bottom_margin = 780

    for title, body in sections:
        if y > bottom_margin - 60:
            page = document.new_page(width=595, height=842)
            y = 50

        page.insert_text((50, y), title, fontsize=13, fontname="helv")
        y += 22

        for paragraph in body.split("\n"):
            words = paragraph.split()
            line = ""
            for word in words:
                candidate = f"{line} {word}".strip()
                if len(candidate) > 85:
                    page.insert_text((50, y), line, fontsize=11, fontname="helv")
                    y += line_height
                    line = word
                    if y > bottom_margin:
                        page = document.new_page(width=595, height=842)
                        y = 50
                else:
                    line = candidate

            if line:
                page.insert_text((50, y), line, fontsize=11, fontname="helv")
                y += line_height
                if y > bottom_margin:
                    page = document.new_page(width=595, height=842)
                    y = 50

        y += 10

    output_path.parent.mkdir(parents=True, exist_ok=True)
    document.save(output_path)
    document.close()


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    created = 0

    for filename, sections in CORPUS:
        path = OUTPUT_DIR / filename
        build_pdf(path, sections)
        print(f"Created: {path.name}")
        created += 1

    print(f"\nGenerated {created} PDFs in {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
