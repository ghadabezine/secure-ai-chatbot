"""Generate a second sample PDF for RAG testing."""

from pathlib import Path

import fitz

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "sample_docs" / "employee_handbook.pdf"

SECTIONS = [
    (
        "Employee Handbook - HR Policies",
        "Version 1.0 - For AI Chatbot Testing Only\n\n"
        "This fictional employee handbook supplements the company security policy. "
        "It covers HR topics such as leave, expenses, training, and workplace conduct.",
    ),
    (
        "1. Vacation and Leave Policy",
        "Full-time employees receive 20 paid vacation days per year.\n"
        "Vacation requests must be submitted at least 2 weeks in advance through the HR portal.\n"
        "Unused vacation days may roll over up to 5 days into the next calendar year.\n"
        "Sick leave is separate: employees receive 10 sick days per year.\n"
        "Extended medical leave requires documentation from a licensed healthcare provider.",
    ),
    (
        "2. Working Hours and Hybrid Schedule",
        "Standard working hours are 9:00 AM to 5:00 PM, Monday through Friday.\n"
        "Employees may work a hybrid schedule: up to 3 days per week from home.\n"
        "At least 2 days per week must be spent in the office unless approved by a manager.\n"
        "Core collaboration hours are 10:00 AM to 3:00 PM when all team members should be available.",
    ),
    (
        "3. Expense Reimbursement",
        "Employees may submit business expenses for reimbursement within 30 days of purchase.\n"
        "Allowed expenses include travel, client meals, and approved software subscriptions.\n"
        "Personal expenses, alcohol without client presence, and unapproved gifts are not reimbursable.\n"
        "All receipts must be uploaded to the finance portal with a short business justification.",
    ),
    (
        "4. Training and Compliance",
        "New employees must complete onboarding training within their first 14 days.\n"
        "Annual security awareness training is mandatory for all staff.\n"
        "Role-specific compliance training must be finished before accessing restricted systems.\n"
        "Failure to complete required training may result in suspended system access.",
    ),
    (
        "5. Workplace Conduct",
        "Employees must treat colleagues, clients, and partners with respect.\n"
        "Harassment, discrimination, and retaliation are strictly prohibited.\n"
        "Conflicts of interest must be disclosed to HR before accepting outside work or gifts.\n"
        "Violations should be reported to HR or through the anonymous ethics hotline.",
    ),
]


def build_pdf(output_path: Path) -> None:
    document = fitz.open()
    page = document.new_page(width=595, height=842)  # A4

    y = 50
    line_height = 14
    bottom_margin = 780

    for title, body in SECTIONS:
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


if __name__ == "__main__":
    build_pdf(OUTPUT_PATH)
    print(f"Created: {OUTPUT_PATH}")
