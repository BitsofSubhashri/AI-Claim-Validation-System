import pandas as pd


def check_evidence(
    claim_object: str,
    claimed_issue_type: str,
    claimed_object_part: str,
    image_analysis_result: dict,
    evidence_requirements: pd.DataFrame,
) -> dict:

    valid_image = image_analysis_result.get("valid_image", False)
    visible_issue = image_analysis_result.get("visible_issue", "unknown")
    visible_part = image_analysis_result.get("visible_part", "unknown")
    supporting_image_ids = image_analysis_result.get("supporting_image_ids", [])
    image_quality_flag = image_analysis_result.get(
        "image_quality_flag",
        "none"
    )

    # Image quality problems
    if image_quality_flag != "none":
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                f"Image quality issue detected: {image_quality_flag}.",
            "supporting_image_ids": []
        }

    # No usable image
    if not valid_image:
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                "No valid image available for review.",
            "supporting_image_ids": []
        }

    # No supporting evidence
    if not supporting_image_ids:
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                "Images are valid but do not show supporting evidence.",
            "supporting_image_ids": []
        }

    # Verify object exists in requirements
    requirement_row = _get_requirement_row(
        claim_object,
        evidence_requirements
    )

    if requirement_row is None:
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                f"No evidence requirements found for '{claim_object}'.",
            "supporting_image_ids": []
        }

    issue_match = _issue_matches(
        claimed_issue_type,
        visible_issue
    )

    part_match = _part_matches(
        claimed_object_part,
        visible_part
    )

    # Perfect match
    if issue_match and part_match:
       return {
        "evidence_standard_met": True,
        "evidence_standard_met_reason":
            f"Visible issue ({visible_issue}) and part ({visible_part}) support the claim.",
        "supporting_image_ids": supporting_image_ids
    }

    # Issue matches but part doesn't
    if issue_match and not part_match:
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                f"Issue matches ({visible_issue}) but object part "
                f"does not match ({visible_part}).",
            "supporting_image_ids": []
        }

    # Part matches but issue doesn't
    if part_match and not issue_match:
        return {
            "evidence_standard_met": False,
            "evidence_standard_met_reason":
                f"Object part matches ({visible_part}) but issue "
                f"does not match ({visible_issue}).",
            "supporting_image_ids": []
        }

    # Nothing matches
    return {
        "evidence_standard_met": False,
        "evidence_standard_met_reason":
            "Visible issue and object part do not match the claim.",
        "supporting_image_ids": []
    }


def _get_requirement_row(
    claim_object: str,
    evidence_requirements: pd.DataFrame
):
    matches = evidence_requirements[
        evidence_requirements["claim_object"]
        .astype(str)
        .str.lower()
        == str(claim_object).lower()
    ]

    if matches.empty:
        return None

    return matches.iloc[0]


def _issue_matches(
    claimed_issue_type: str,
    visible_issue: str
) -> bool:

    if (
        claimed_issue_type in ["unknown", "none"]
        or visible_issue in ["unknown"]
    ):
        return False

    claimed = claimed_issue_type.strip().lower()
    visible = visible_issue.strip().lower()

    if claimed == visible:
        return True

    SIMILAR_ISSUES = {
        "glass_shatter": ["crack"],
        "crack": ["glass_shatter"],
        "broken_part": ["missing_part"],
        "missing_part": ["broken_part"],
        "water_damage": ["stain"],
        "stain": ["water_damage"],
    }

    return visible in SIMILAR_ISSUES.get(claimed, [])


def _part_matches(
    claimed_object_part: str,
    visible_part: str
) -> bool:

    if (
        claimed_object_part in ["unknown"]
        or visible_part in ["unknown"]
    ):
        return False

    claimed = claimed_object_part.strip().lower()
    visible = visible_part.strip().lower()

    if claimed == visible:
        return True

    SIMILAR_PARTS = {
        "front_bumper": ["body"],
        "rear_bumper": ["body"],
        "door": ["body"],
        "hood": ["body"],
        "fender": ["body"],
        "quarter_panel": ["body"],

        "screen": ["lid"],
        "lid": ["screen"],

        "package_corner": ["box"],
        "package_side": ["box"],
        "seal": ["box"],
        "label": ["box"],
    }

    return visible in SIMILAR_PARTS.get(claimed, [])