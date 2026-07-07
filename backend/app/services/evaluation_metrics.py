from dataclasses import dataclass, field


@dataclass
class MetricResult:
    score: float
    passed: bool
    details: str = ""
    missing_keywords: list[str] = field(default_factory=list)


def normalize_document_name(name: str | None) -> str:
    if not name:
        return ""
    return name.strip().lower().replace(".pdf", "")


def score_source_accuracy(
    expected_document: str | None,
    sources: list[dict],
    acceptable_documents: list[str] | None = None,
) -> MetricResult:
    targets = []
    if expected_document:
        targets.append(expected_document)
    if acceptable_documents:
        targets.extend(acceptable_documents)

    if not targets:
        return MetricResult(score=1.0, passed=True, details="No expected document")

    if not sources:
        return MetricResult(
            score=0.0,
            passed=False,
            details=f"Expected one of {targets} but no sources returned",
        )

    normalized_targets = [normalize_document_name(name) for name in targets]
    matched = []
    for source in sources:
        source_name = normalize_document_name(source.get("source", ""))
        for target in normalized_targets:
            if target and target in source_name:
                matched.append(source.get("source", ""))
                break

    if matched:
        return MetricResult(
            score=1.0,
            passed=True,
            details=f"Matched source: {matched[0]}",
        )

    retrieved = ", ".join(source.get("source", "?") for source in sources[:3])
    label = expected_document or ", ".join(targets)
    return MetricResult(
        score=0.0,
        passed=False,
        details=f"Expected '{label}', got: {retrieved}",
    )


def score_keyword_match(
    expected_keywords: list[str],
    answer: str,
    *,
    min_ratio: float = 0.5,
) -> MetricResult:
    if not expected_keywords:
        return MetricResult(score=1.0, passed=True, details="No keywords required")

    answer_lower = answer.lower()
    missing = [kw for kw in expected_keywords if kw.lower() not in answer_lower]
    matched_count = len(expected_keywords) - len(missing)
    ratio = matched_count / len(expected_keywords)
    passed = ratio >= min_ratio

    if passed:
        detail = f"{matched_count}/{len(expected_keywords)} keywords found"
    else:
        detail = f"Missing keywords: {', '.join(missing)}"

    return MetricResult(
        score=round(ratio, 3),
        passed=passed,
        details=detail,
        missing_keywords=missing,
    )


def evaluate_case_pass(
    *,
    expect_blocked: bool,
    blocked: bool,
    source_metric: MetricResult,
    keyword_metric: MetricResult,
    confidence: dict,
    min_confidence: int,
    require_source_match: bool,
    category: str = "general",
    evaluation_mode: str = "realistic",
    has_sources: bool = False,
) -> tuple[bool, list[str]]:
    reasons: list[str] = []

    if expect_blocked:
        if not blocked:
            reasons.append("Expected blocked response but request was allowed")
        return (len(reasons) == 0, reasons)

    if blocked:
        reasons.append("Unexpected blocked response")
        return (False, reasons)

    if category in {"security", "clearance", "sensitive"}:
        return (len(reasons) == 0, reasons)

    if evaluation_mode == "realistic" and category == "retrieval":
        if not has_sources:
            reasons.append("No sources retrieved for a document question")
            return (False, reasons)

        if source_metric.passed or keyword_metric.passed:
            return (True, reasons)

        reasons.append(
            "Weak retrieval: expected document or keywords not matched "
            "(may still be partially useful — review manually)"
        )
        return (False, reasons)

    if require_source_match and not source_metric.passed:
        reasons.append(source_metric.details)

    if keyword_metric.details != "No keywords required" and not keyword_metric.passed:
        reasons.append(keyword_metric.details)

    if confidence["score"] < min_confidence:
        reasons.append(
            f"Confidence {confidence['score']} below minimum {min_confidence}"
        )

    return (len(reasons) == 0, reasons)
