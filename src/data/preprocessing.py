from __future__ import annotations

import numpy as np
import pandas as pd


def numeric_series(df: pd.DataFrame, column: str) -> pd.Series:
    if column not in df.columns:
        return pd.Series(np.nan, index=df.index)
    return pd.to_numeric(df[column], errors="coerce")


def first_available(df: pd.DataFrame, candidates: list[str]) -> pd.Series:
    result = pd.Series(np.nan, index=df.index)
    for column in candidates:
        if column in df.columns:
            values = pd.to_numeric(df[column], errors="coerce")
            result = result.fillna(values)
    return result


def yes_no_to_binary(series: pd.Series) -> pd.Series:
    """NHANES commonly uses 1=yes, 2=no, 7/9=refused/don't know."""
    numeric = pd.to_numeric(series, errors="coerce")
    return numeric.map({1: 1, 2: 0})


def estimate_egfr_2021(age: pd.Series, sex: pd.Series, creatinine: pd.Series) -> pd.Series:
    """Approximate CKD-EPI 2021 eGFR from age, sex and serum creatinine."""
    age = pd.to_numeric(age, errors="coerce")
    creatinine = pd.to_numeric(creatinine, errors="coerce")
    female = pd.to_numeric(sex, errors="coerce").eq(2)
    kappa = np.where(female, 0.7, 0.9)
    alpha = np.where(female, -0.241, -0.302)
    scr_k = creatinine / kappa
    egfr = 142 * np.minimum(scr_k, 1) ** alpha * np.maximum(scr_k, 1) ** -1.2 * (0.9938 ** age) * np.where(female, 1.012, 1)
    return pd.Series(egfr, index=age.index).replace([np.inf, -np.inf], np.nan)


def systolic_bp_mean(df: pd.DataFrame) -> pd.Series:
    candidates = [col for col in ["BPXSY1", "BPXSY2", "BPXSY3", "BPXSY4"] if col in df.columns]
    if not candidates:
        return pd.Series(np.nan, index=df.index)
    return df[candidates].apply(pd.to_numeric, errors="coerce").mean(axis=1)


def derive_diabetes_status(df: pd.DataFrame) -> pd.Series:
    diagnosed = yes_no_to_binary(df["DIQ010"]) if "DIQ010" in df.columns else pd.Series(np.nan, index=df.index)
    hba1c = numeric_series(df, "LBXGH")
    glucose = numeric_series(df, "LBXGLU")
    insulin = yes_no_to_binary(df["DIQ050"]) if "DIQ050" in df.columns else pd.Series(np.nan, index=df.index)
    oral_meds = yes_no_to_binary(df["DIQ070"]) if "DIQ070" in df.columns else pd.Series(np.nan, index=df.index)
    return ((diagnosed == 1) | (hba1c >= 6.5) | (glucose >= 126) | (insulin == 1) | (oral_meds == 1)).astype(int)


def derive_diabetes_duration(df: pd.DataFrame) -> pd.Series:
    age = numeric_series(df, "RIDAGEYR")
    age_at_dx = numeric_series(df, "DID040")
    duration = age - age_at_dx
    return duration.where((duration >= 0) & (duration < 90))
