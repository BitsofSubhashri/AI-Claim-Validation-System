import pandas as pd
import os


def load_claims(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def load_sample_claims(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def load_user_history(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def load_evidence_requirements(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def load_all_data(base_path: str) -> dict:
    return {
        "claims": load_claims(os.path.join(base_path, "claims.csv")),
        "sample_claims": load_sample_claims(os.path.join(base_path, "sample_claims.csv")),
        "user_history": load_user_history(os.path.join(base_path, "user_history.csv")),
        "evidence_requirements": load_evidence_requirements(os.path.join(base_path, "evidence_requirements.csv")),
    }