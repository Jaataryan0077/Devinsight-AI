
# =========================
# Quality Score Calculator
# =========================

def calculate_quality_score(
    issues: list[dict]
) -> dict:

    scores = {
        "ambiguity_score": 20,
        "completeness_score": 20,
        "testability_score": 20,
        "security_score": 20,
        "clarity_score": 20
    }

    for issue in issues:

        issue_text = issue.get(
            "issue", ""
        ).lower()

        explanation = issue.get(
            "explanation", ""
        ).lower()

        combined_text = (
            f"{issue_text} {explanation}"
        )

        severity = issue.get(
            "severity", ""
        ).lower()

        # =========================
        # Severity Penalty
        # =========================

        penalty = {
            "high": 8,
            "medium": 5,
            "low": 2
        }.get(
            severity,
            2
        )

        # =========================
        # Determine Primary Category
        # =========================

        category = issue.get("score_category")
        if category not in scores:
            category = None

        # Security
        if category is None and any(word in combined_text for word in [
            "security",
            "secure",
            "encryption",
            "authentication",
            "authorization",
            "privacy",
            "vulnerability",
            "payment security"
        ]):
            category = "security_score"

        # Testability
        elif category is None and any(word in combined_text for word in [
            "testability",
            "testable",
            "measurable",
            "quantifiable",
            "objective criteria",
            "acceptance criterion",
            "verify"
        ]):
            category = "testability_score"

        # Completeness
        elif category is None and any(word in combined_text for word in [
            "missing information",
            "missing",
            "not specified",
            "not defined",
            "insufficient information",
            "incomplete"
        ]):
            category = "completeness_score"

        # Ambiguity
        elif category is None and any(word in combined_text for word in [
            "ambiguity",
            "ambiguous",
            "vague",
            "subjective",
            "unclear"
        ]):
            category = "ambiguity_score"

        # Clarity
        elif category is None and any(word in combined_text for word in [
            "clarity",
            "unclear wording",
            "unclear statement"
        ]):
            category = "clarity_score"

        # =========================
        # Apply Penalty Once
        # =========================

        if category:
            scores[category] -= penalty

    # =========================
    # Prevent Negative Scores
    # =========================

    for key in scores:
        scores[key] = max(
            0,
            min(20, scores[key])
        )

    # =========================
    # Overall Score
    # =========================

    overall_score = sum(
        scores.values()
    )

    return {
        "overall_score": overall_score,
        **scores
    }
