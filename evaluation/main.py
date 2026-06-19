import pandas as pd


def evaluate():

    try:
        predictions = pd.read_csv("../output.csv")
        sample = pd.read_csv("../sample_claims.csv")

        print("\n===== EVALUATION =====")

        print(f"Predictions rows: {len(predictions)}")
        print(f"Sample rows: {len(sample)}")

        common_cols = [
            col
            for col in sample.columns
            if col in predictions.columns
        ]

        print("\nCommon Columns:")
        for col in common_cols:
            print(f"- {col}")

        if "claim_status" in common_cols:

            merged = sample.merge(
                predictions,
                on="user_id",
                suffixes=("_actual", "_pred")
            )

            if not merged.empty:

                correct = (
                    merged["claim_status_actual"]
                    == merged["claim_status_pred"]
                ).sum()

                total = len(merged)

                accuracy = (
                    correct / total * 100
                )

                print(
                    f"\nClaim Status Accuracy: "
                    f"{accuracy:.2f}%"
                )

        print("\nEvaluation complete.")

    except Exception as e:
        print(f"Evaluation failed: {e}")


if __name__ == "__main__":
    evaluate()