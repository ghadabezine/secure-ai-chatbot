from app.config import DEFAULT_TOP_K, DISTANCE_THRESHOLD


def calculate_confidence(
    sources: list[dict],
    risk_level: str,
    blocked: bool,
) -> dict:
    """Explainable confidence score (0-100) from retrieval quality and risk."""
    if blocked:
        return {
            "score": 0,
            "level": "none",
            "reasons": ["Response was blocked by security rules"],
        }

    if not sources:
        return {
            "score": 10,
            "level": "low",
            "reasons": ["No document sources were retrieved"],
        }

    distances = [
        source.get("distance", DISTANCE_THRESHOLD) for source in sources
    ]
    avg_distance = sum(distances) / len(distances)
    best_distance = min(distances)

    distance_score = max(
        0.0,
        min(100.0, (1 - avg_distance / DISTANCE_THRESHOLD) * 100),
    )
    best_match_score = max(
        0.0,
        min(100.0, (1 - best_distance / DISTANCE_THRESHOLD) * 100),
    )
    source_count_score = min(100.0, (len(sources) / DEFAULT_TOP_K) * 100)

    risk_penalty = {"low": 0, "medium": 12, "high": 35}.get(risk_level, 8)

    raw_score = (
        distance_score * 0.35
        + best_match_score * 0.25
        + source_count_score * 0.20
        + 20
        - risk_penalty
    )
    score = int(max(0, min(100, round(raw_score))))

    if score >= 70:
        level = "high"
    elif score >= 40:
        level = "medium"
    else:
        level = "low"

    reasons = [
        f"{len(sources)} source(s) retrieved",
        f"Best match distance: {best_distance:.3f}",
        f"Average distance: {avg_distance:.3f}",
        f"Risk level: {risk_level}",
    ]

    return {"score": score, "level": level, "reasons": reasons}
