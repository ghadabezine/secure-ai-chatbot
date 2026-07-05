from typing import Literal

ClassificationLevel = Literal["public", "internal", "confidential", "restricted"]

CLASSIFICATION_LEVELS: tuple[ClassificationLevel, ...] = (
    "public",
    "internal",
    "confidential",
    "restricted",
)

LEVEL_RANK = {
    "public": 0,
    "internal": 1,
    "confidential": 2,
    "restricted": 3,
}


def normalize_classification(value: str | None) -> ClassificationLevel:
    if not value:
        return "internal"

    normalized = value.strip().lower()
    if normalized not in CLASSIFICATION_LEVELS:
        raise ValueError(
            f"Invalid classification '{value}'. "
            f"Use one of: {', '.join(CLASSIFICATION_LEVELS)}."
        )

    return normalized  # type: ignore[return-value]


def can_access(user_clearance: ClassificationLevel, document_level: ClassificationLevel) -> bool:
    """User can access documents at or below their clearance level."""
    return LEVEL_RANK[document_level] <= LEVEL_RANK[user_clearance]
