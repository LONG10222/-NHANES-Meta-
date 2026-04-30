from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.evidence.meta_data_schema import META_LITERATURE_COLUMNS, empty_meta_template


def load_meta_template(path: str | Path) -> pd.DataFrame:
    try:
        df = pd.read_csv(path)
    except FileNotFoundError:
        return empty_meta_template()
    missing = [col for col in META_LITERATURE_COLUMNS if col not in df.columns]
    for col in missing:
        df[col] = ""
    return df[META_LITERATURE_COLUMNS]


def summarize_intervention_counts(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty or "intervention_type" not in df.columns:
        return pd.DataFrame(columns=["intervention_type", "study_count"])
    return df.groupby("intervention_type", dropna=False).size().reset_index(name="study_count")
