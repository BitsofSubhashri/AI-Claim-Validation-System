import pandas as pd

from utils.data_loader import (
    load_claims,
    load_user_history,
    load_evidence_requirements,
)

from agents.claim_extractor import extract_claim_details
from agents.image_analyzer import analyze_images
from agents.evidence_checker import check_evidence
from agents.risk_engine import assess_risk
from agents.decision_engine import make_decision


OUTPUT_COLUMNS = [
    "user_id",
    "image_paths",
    "user_claim",
    "claim_object",
    "evidence_standard_met",
    "evidence_standard_met_reason",
    "risk_flags",
    "issue_type",
    "object_part",
    "claim_status",
    "claim_status_justification",
    "supporting_image_ids",
    "valid_image",
    "severity",
]


def process_claim(
    claim_row,
    user_history_df,
    evidence_requirements_df,
):
    user_id = claim_row["user_id"]
    user_claim = claim_row["user_claim"]
    claim_object = claim_row["claim_object"]

    # image_paths are already stored in csv
    raw_image_paths = str(claim_row["image_paths"])

    image_paths = [
        p.strip()
        for p in raw_image_paths.split(";")
        if p.strip()
    ]

    # 1. Extract claim details
    claim_details = extract_claim_details(
        user_claim,
        claim_object,
    )

    issue_type = claim_details["issue_type"]
    object_part = claim_details["object_part"]

    # 2. Analyze images
    image_analysis_result = analyze_images(
        image_paths,
        claim_object,
    )

    # 3. Check evidence
    evidence_result = check_evidence(
        claim_object,
        issue_type,
        object_part,
        image_analysis_result,
        evidence_requirements_df,
    )

    # 4. Risk analysis
    risk_result = assess_risk(
        user_id,
        user_history_df,
        image_analysis_result,
    )

    # 5. Final decision
    decision_result = make_decision(
        issue_type,
        object_part,
        image_analysis_result,
        evidence_result,
        risk_result,
    )

    return {
        "user_id": user_id,
        "image_paths": raw_image_paths,
        "user_claim": user_claim,
        "claim_object": claim_object,
        "evidence_standard_met":
            evidence_result["evidence_standard_met"],

        "evidence_standard_met_reason":
            evidence_result["evidence_standard_met_reason"],

        "risk_flags":
            ";".join(risk_result["risk_flags"]),

        "issue_type": issue_type,

        "object_part": object_part,

        "claim_status":
            decision_result["claim_status"],

        "claim_status_justification":
            decision_result["claim_status_justification"],

        "supporting_image_ids":
            ";".join(
                evidence_result["supporting_image_ids"]
            ),

        "valid_image":
            image_analysis_result["valid_image"],

        "severity":
            decision_result["severity"],
    }


def main():

    print("Loading datasets...")

    claims_df = load_claims("claims.csv")

    user_history_df = load_user_history(
        "user_history.csv"
    )

    evidence_requirements_df = (
        load_evidence_requirements(
            "evidence_requirements.csv"
        )
    )

    output_rows = []

    total = len(claims_df)

    for idx, (_, claim_row) in enumerate(
        claims_df.iterrows(),
        start=1
    ):

        try:

            print(
                f"Processing claim {idx}/{total}"
            )

            result = process_claim(
                claim_row,
                user_history_df,
                evidence_requirements_df,
            )

            output_rows.append(result)

        except Exception as e:

            print(
                f"Error processing user "
                f"{claim_row.get('user_id')} : {e}"
            )

    output_df = pd.DataFrame(
        output_rows,
        columns=OUTPUT_COLUMNS
    )

    output_df.to_csv(
        "output.csv",
        index=False,
    )

    print(
        f"\nDone! Generated "
        f"{len(output_df)} rows in output.csv"
    )


if __name__ == "__main__":
    main()