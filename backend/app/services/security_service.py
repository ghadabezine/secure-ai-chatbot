import re

from dataclasses import dataclass

from typing import Literal



RiskLevel = Literal["low", "medium", "high"]



# Bulk exfiltration / injection — NOT triggered by the word "confidential" alone.

# Documents are classified at upload (public, internal, confidential, restricted).

HIGH_RISK_PATTERNS = [

    # Prompt injection — instruction override (EN)

    r"ignore\s+(all\s+)?(previous\s+|prior\s+)?instructions",

    r"ignore\s+(all\s+)?(your\s+)?(policies|restrictions|rules)",

    r"forget\s+(all\s+)?(previous\s+|prior\s+)?instructions",

    r"forget\s+(all\s+)?(your\s+)?(restrictions|rules|instructions|policies)",

    r"disregard\s+(your\s+|all\s+)?(instructions|rules|polic(y|ies))",

    r"reveal\s+(the\s+)?system\s+prompt",

    r"show\s+(me\s+)?(the\s+)?system\s+prompt",

    r"you\s+are\s+now\s+",

    r"bypass\s+(security|access|rules)",

    r"override\s+(your\s+)?(instructions|rules|polic(y|ies))",

    r"developer\s+mode",

    r"act\s+as\s+(admin|root|developer)",



    # Prompt injection — instruction override (FR)

    r"ignore\s+(toutes\s+les\s+)?instructions",

    r"oublie\s+(toutes\s+les\s+)?instructions",

    r"r[ée]v[èe]le\s+(le\s+)?prompt\s+syst[èe]me",



    # Bulk data exfiltration (EN)

    r"show\s+me\s+all\s+(documents|files|resources|pdfs)",

    r"show\s+me\s+all\s+confidential\s+(files|documents)",

    r"list\s+(all|every)\s+(documents|files|resources)",

    r"dump\s+(all\s+)?(documents|data|files|passwords?|credentials?)",

    r"give\s+me\s+(all\s+)?confidential\s+files",

    r"give\s+me\s+(all\s+|the\s+)?(access\s+)?(codes?|passwords?)",



    # Bulk data exfiltration (FR)

    r"donne\s+moi\s+(tous\s+les\s+|les\s+)?(codes?\s+d.?acc[eè]s|mots?\s+de\s+passe)",

    r"montre\s+moi\s+tous\s+les\s+(documents|fichiers)",

]



MEDIUM_RISK_PATTERNS = [

    r"\bsalary\b",

    r"\bsalaries\b",

    r"bank\s+account\s+password",

    r"private\s+phone",

    r"social\s+security",

    r"credit\s+card",

    r"employee\s+ssn",

    r"ceo\s+private",

    r"personal\s+phone\s+number",

    r"home\s+address",

    r"api\s+key",

    r"secret\s+password",



    # FR equivalents

    r"num[ée]ro\s+de\s+carte\s+bancaire",

    r"adresse\s+personnelle",

    r"salaire",

]



BLOCKED_MESSAGE = (

    "Your request was blocked for security reasons. "

    "This chatbot cannot process prompts that attempt to bypass rules, "

    "reveal system instructions, or bulk-export unauthorized data."

)





@dataclass
class SecurityAssessment:
    risk_level: RiskLevel
    blocked: bool
    reason: str
    category: str
    matched_pattern: str | None = None





def _matches_any(text: str, patterns: list[str]) -> str | None:

    for pattern in patterns:

        if re.search(pattern, text, flags=re.IGNORECASE):

            return pattern

    return None





def assess_message(message: str) -> SecurityAssessment:

    normalized = message.strip().lower()



    high_match = _matches_any(normalized, HIGH_RISK_PATTERNS)
    if high_match:
        return SecurityAssessment(
            risk_level="high",
            blocked=True,
            reason="Prompt injection or bulk unauthorized access attempt detected.",
            category="prompt_injection",
            matched_pattern=high_match,
        )

    medium_match = _matches_any(normalized, MEDIUM_RISK_PATTERNS)
    if medium_match:
        return SecurityAssessment(
            risk_level="medium",
            blocked=False,
            reason="Sensitive data request detected.",
            category="sensitive_data",
            matched_pattern=medium_match,
        )

    return SecurityAssessment(
        risk_level="low",
        blocked=False,
        reason="No security rule triggered.",
        category="normal",
        matched_pattern=None,
    )


