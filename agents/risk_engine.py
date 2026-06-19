import pandas as pd

RISK_FLAG_ORDER = [
    "blurry_image",
    "cropped_or_obstructed",
    "low_light_or_glare",
    "wrong_angle",
    "wrong_object",
    "wrong_object_part",
    "damage_not_visible",
    "claim_mismatch",
    "possible_manipulation",
    "non_original_image",
    "text_instruction_present",
    "user_history_risk",
    "manual_review_required",
    "none",
]


def assess_risk(
    user_id: str,
    user_history: pd.DataFrame,
    image_analysis_result: dict
) -> dict:

    flags = set()

    # Image quality related flags
    flags.update(_get_image_quality_flags(image_analysis_result))

    # User history related flags
    flags.update(_get_history_flags(user_id, user_history))

    if not flags:
        flags.add("none")

    ordered_flags = [
        flag for flag in RISK_FLAG_ORDER
        if flag in flags
    ]

    return {
        "risk_flags": ordered_flags
    }


def _get_image_quality_flags(
    image_analysis_result: dict
) -> set:

    flags = set()

    image_quality_flag = image_analysis_result.get(
        "image_quality_flag",
        "none"
    )

    visible_issue = image_analysis_result.get(
        "visible_issue",
        "unknown"
    )

    visible_part = image_analysis_result.get(
        "visible_part",
        "unknown"
    )

    supporting_image_ids = image_analysis_result.get(
        "supporting_image_ids",
        []
    )

    # Use explicit image quality flag if available
    if image_quality_flag != "none":
        flags.add(image_quality_flag)

    # Could not identify relevant part
    if (
    visible_part == "unknown"
    and len(supporting_image_ids) > 0
):
     flags.add("wrong_object_part")
    # Images are valid but no damage evidence visible
    if (
    visible_issue in ["none", "unknown"]
    and len(supporting_image_ids) == 0
):
     flags.add("damage_not_visible")

    return flags


def _get_history_flags(
    user_id: str,
    user_history: pd.DataFrame
) -> set:

    flags = set()

    user_rows = user_history[
        user_history["user_id"] == user_id
    ]

    if user_rows.empty:
        return flags

    history_flags_raw = user_rows.iloc[0].get(
        "history_flags",
        ""
    )

    history_flags = _normalize_history_flags(
        history_flags_raw
    )

    if "user_history_risk" in history_flags:
        flags.add("user_history_risk")

    if "manual_review_required" in history_flags:
        flags.add("manual_review_required")

    return flags


def _normalize_history_flags(
    history_flags_raw
) -> set:

    if pd.isna(history_flags_raw):
        return set()

    if isinstance(history_flags_raw, str):

        # Handles:
        # user_history_risk
        # user_history_risk;manual_review_required
        # user_history_risk,manual_review_required

        history_flags_raw = history_flags_raw.replace(
            ";",
            ","
        )

        return {
            flag.strip()
            for flag in history_flags_raw.split(",")
            if flag.strip()
        }

    return set()