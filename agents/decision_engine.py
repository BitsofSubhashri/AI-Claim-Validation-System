ALLOWED_CLAIM_STATUS = {
    "supported",
    "contradicted",
    "not_enough_information"
}

ALLOWED_SEVERITY = {
    "none",
    "low",
    "medium",
    "high",
    "unknown"
}


def make_decision(
    claimed_issue_type: str,
    claimed_object_part: str,
    image_analysis_result: dict,
    evidence_result: dict,
    risk_result: dict,
) -> dict:

    valid_image = image_analysis_result.get(
        "valid_image",
        False
    )

    visible_issue = image_analysis_result.get(
        "visible_issue",
        "unknown"
    )

    visible_severity = image_analysis_result.get(
        "severity",
        "unknown"
    )

    evidence_standard_met = evidence_result.get(
        "evidence_standard_met",
        False
    )

    evidence_reason = evidence_result.get(
        "evidence_standard_met_reason",
        ""
    )

    risk_flags = risk_result.get(
        "risk_flags",
        []
    )

    # Invalid images
    if not valid_image:
        return _build_result(
            status="not_enough_information",
            justification=(
                "Submitted images are invalid or unusable "
                "for automated review."
            ),
            severity="unknown",
        )

    # Could not determine visible issue
    if visible_issue == "unknown":
        return _build_result(
            status="not_enough_information",
            justification=(
                "Images are available but the visible issue "
                "cannot be determined confidently."
            ),
            severity="unknown",
        )

    # User history / risk-based manual review
    if "manual_review_required" in risk_flags:
        return _build_result(
            status="not_enough_information",
            justification=(
                "Claim requires manual review due to risk signals "
                "or historical claim patterns."
            ),
            severity=visible_severity,
        )

    # Evidence supports claim
    if evidence_standard_met:
        return _build_result(
            status="supported",
            justification=(
                f"Visual evidence supports the claim. "
                f"{evidence_reason}"
            ),
            severity=visible_severity,
        )

    # Visible object but no damage
    if visible_issue == "none" or claimed_issue_type != visible_issue:
        return _build_result(
        status="contradicted",
        justification=(
            f"Claimed issue '{claimed_issue_type}' on part '{claimed_object_part}' "
            f"is not visible in the provided images. {evidence_reason}"
        ),
        severity=visible_severity,
    )

    # Different damage visible than claimed
    if (
        claimed_issue_type != "unknown"
        and visible_issue != claimed_issue_type
    ):
        return _build_result(
            status="contradicted",
            justification=(
                f"Claimed issue '{claimed_issue_type}' does not match "
                f"the visible issue '{visible_issue}'."
            ),
            severity=visible_severity,
        )

    # Fallback
    return _build_result(
        status="not_enough_information",
        justification=(
            f"Evidence is inconclusive. {evidence_reason}"
        ),
        severity=visible_severity,
    )


def _build_result(
    status: str,
    justification: str,
    severity: str
) -> dict:

    if status not in ALLOWED_CLAIM_STATUS:
        status = "not_enough_information"

    if severity not in ALLOWED_SEVERITY:
        severity = "unknown"

    return {
        "claim_status": status,
        "claim_status_justification": justification,
        "severity": severity,
    }