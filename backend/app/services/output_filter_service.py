import re
from dataclasses import dataclass, field


# Patterns that should never appear in a response returned to the user
OUTPUT_SENSITIVE_PATTERNS = [
    # API keys and tokens
    (r"(api[_\s]?key|api[_\s]?token)\s*[=:]\s*\S+", "API key or token detected in response"),
    (r"sk-[a-zA-Z0-9]{20,}", "OpenAI-style secret key detected"),
    (r"gsk_[a-zA-Z0-9]{20,}", "Groq API key detected"),
    (r"Bearer\s+[a-zA-Z0-9\-._~+/]{20,}", "Bearer token detected"),

    # Passwords
    (r"(password|passwd|pwd)\s*[=:]\s*\S+", "Password value detected in response"),

    # Private keys
    (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "Private key detected"),

    # Personal identification
    (r"\b\d{3}-\d{2}-\d{4}\b", "SSN pattern detected"),
    (r"\b\d{16}\b", "Credit card number pattern detected"),

    # Connection strings
    (r"(mongodb|postgresql|mysql|redis):\/\/[^\s]+", "Database connection string detected"),
]


@dataclass
class OutputFilterResult:
    safe: bool
    filtered_answer: str
    reasons: list[str] = field(default_factory=list)


FILTERED_MESSAGE = (
    "La réponse a été filtrée car elle pourrait contenir des informations sensibles."
)


def filter_output(answer: str) -> OutputFilterResult:
    """
    Check the LLM answer for sensitive data before returning it to the user.
    If sensitive data is detected, replace the answer with a safe message.
    """
    reasons = []

    for pattern, reason in OUTPUT_SENSITIVE_PATTERNS:
        if re.search(pattern, answer, re.IGNORECASE):
            reasons.append(reason)

    if reasons:
        return OutputFilterResult(
            safe=False,
            filtered_answer=FILTERED_MESSAGE,
            reasons=reasons,
        )

    return OutputFilterResult(
        safe=True,
        filtered_answer=answer,
        reasons=[],
    )