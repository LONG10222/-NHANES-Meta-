from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.data.preprocessing import (
    derive_diabetes_duration,
    derive_diabetes_status,
    estimate_egfr_2021,
    first_available,
    numeric_series,
    systolic_bp_mean,
    yes_no_to_binary,
)


EXPECTED_VARIABLES = {
    "RIDAGEYR": "Age in years",
    "RIAGENDR": "Sex, 1=male, 2=female",
    "DIQ010": "Doctor told you have diabetes",
    "DID040": "Age when first told diabetes",
    "DIQ050": "Taking insulin",
    "DIQ070": "Taking diabetic pills",
    "LBXGH": "Glycohemoglobin HbA1c",
    "LBXGLU": "Fasting glucose",
    "BMXBMI": "Body mass index",
    "BPXSY1": "Systolic blood pressure reading 1",
    "SMQ020": "Smoked at least 100 cigarettes",
    "LBXSCR": "Serum creatinine",
    "LBXTC": "Total cholesterol",
    "LBDHDD": "HDL cholesterol",
}


@dataclass
class RiskDatasetResult:
    dataset: pd.DataFrame
    data_dictionary: pd.DataFrame
    missing_variables: list[str]
    used_demo_data: bool = False


def create_demo_nhanes_like_data(n: int = 320, random_state: int = 42) -> pd.DataFrame:
    """Create clearly marked demo data so the app remains runnable without network access."""
    rng = np.random.default_rng(random_state)
    age = rng.integers(35, 86, n)
    sex = rng.choice([1, 2], n)
    bmi = np.clip(rng.normal(29, 5.5, n), 18, 50)
    duration = np.clip(rng.normal(8, 6, n), 0, 35)
    hba1c = np.clip(rng.normal(7.5, 1.4, n), 5.4, 13.5)
    sbp = np.clip(rng.normal(132, 18, n), 90, 210)
    smoker = rng.binomial(1, 0.45, n)
    egfr = np.clip(rng.normal(82, 22, n) - (age - 55) * 0.4, 15, 130)
    glucose = np.clip(rng.normal(145, 40, n), 75, 340)
    score = (
        (age >= 65).astype(int)
        + (duration >= 10).astype(int)
        + (hba1c >= 8.0).astype(int)
        + (bmi >= 30).astype(int)
        + smoker
        + (egfr < 60).astype(int)
        + (sbp >= 140).astype(int)
    )
    return pd.DataFrame(
        {
            "SEQN": range(1, n + 1),
            "age": age,
            "sex": sex,
            "diabetes_duration_years": duration.round(1),
            "hba1c": hba1c.round(1),
            "fasting_glucose": glucose.round(1),
            "bmi": bmi.round(1),
            "systolic_bp": sbp.round(0),
            "smoker": smoker,
            "egfr": egfr.round(1),
            "total_cholesterol": np.clip(rng.normal(190, 42, n), 95, 340).round(0),
            "hdl_cholesterol": np.clip(rng.normal(48, 13, n), 20, 105).round(0),
            "diabetes_status": 1,
            "proxy_risk_score": score,
            "diabetic_foot_proxy_high_risk": (score >= 3).astype(int),
            "data_origin": "demo_synthetic_not_nhanes",
        }
    )


def build_risk_features(df: pd.DataFrame) -> RiskDatasetResult:
    if df.empty:
        demo = create_demo_nhanes_like_data()
        return RiskDatasetResult(demo, make_data_dictionary(demo), list(EXPECTED_VARIABLES), used_demo_data=True)

    missing = [var for var in EXPECTED_VARIABLES if var not in df.columns]
    out = pd.DataFrame({"SEQN": df["SEQN"] if "SEQN" in df.columns else range(1, len(df) + 1)})
    out["age"] = numeric_series(df, "RIDAGEYR")
    out["sex"] = numeric_series(df, "RIAGENDR")
    out["diabetes_duration_years"] = derive_diabetes_duration(df)
    out["hba1c"] = numeric_series(df, "LBXGH")
    out["fasting_glucose"] = first_available(df, ["LBXGLU", "LBXGLT"])
    out["bmi"] = numeric_series(df, "BMXBMI")
    out["systolic_bp"] = systolic_bp_mean(df)
    out["smoker"] = yes_no_to_binary(df["SMQ020"]) if "SMQ020" in df.columns else np.nan
    out["egfr"] = estimate_egfr_2021(out["age"], out["sex"], numeric_series(df, "LBXSCR"))
    out["total_cholesterol"] = numeric_series(df, "LBXTC")
    out["hdl_cholesterol"] = first_available(df, ["LBDHDD", "LBDHDL"])
    out["diabetes_status"] = derive_diabetes_status(df)

    diabetic = out[(out["diabetes_status"] == 1) & (out["age"] >= 18)].copy()
    if diabetic.empty:
        demo = create_demo_nhanes_like_data()
        return RiskDatasetResult(demo, make_data_dictionary(demo), missing, used_demo_data=True)

    risk_factors = pd.DataFrame(index=diabetic.index)
    risk_factors["age_65_plus"] = diabetic["age"] >= 65
    risk_factors["duration_10_plus"] = diabetic["diabetes_duration_years"] >= 10
    risk_factors["hba1c_high"] = diabetic["hba1c"] >= 8.0
    risk_factors["bmi_obese"] = diabetic["bmi"] >= 30
    risk_factors["smoker"] = diabetic["smoker"] == 1
    risk_factors["egfr_low"] = diabetic["egfr"] < 60
    risk_factors["systolic_bp_high"] = diabetic["systolic_bp"] >= 140
    diabetic["proxy_risk_score"] = risk_factors.sum(axis=1, min_count=1)
    diabetic["diabetic_foot_proxy_high_risk"] = (diabetic["proxy_risk_score"] >= 3).astype(int)
    diabetic["data_origin"] = "nhanes_public_proxy_label"
    diabetic = diabetic.dropna(subset=["age", "sex"])
    return RiskDatasetResult(diabetic, make_data_dictionary(diabetic), missing, used_demo_data=False)


def make_data_dictionary(df: pd.DataFrame) -> pd.DataFrame:
    descriptions = {
        "diabetic_foot_proxy_high_risk": "Proxy label based on risk factors; not a clinical diagnosis.",
        "proxy_risk_score": "Count of selected risk-factor flags.",
        "data_origin": "Source marker; demo data is synthetic and only for software testing.",
    }
    rows = []
    for col in df.columns:
        rows.append(
            {
                "variable": col,
                "description": descriptions.get(col, EXPECTED_VARIABLES.get(col, "Derived analysis variable")),
                "dtype": str(df[col].dtype),
                "missing_count": int(df[col].isna().sum()),
            }
        )
    return pd.DataFrame(rows)


def write_missing_variables_report(missing: list[str], output_path: str | Path, used_demo_data: bool) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# NHANES Missing Variables Report",
        "",
        "This report records variables expected by the demo pipeline but not found in the downloaded/prepared NHANES modules.",
        "",
        f"- Used synthetic demo fallback: `{used_demo_data}`",
        "",
        "## Missing variables",
    ]
    if missing:
        lines.extend([f"- `{var}`: {EXPECTED_VARIABLES.get(var, '')}" for var in missing])
    else:
        lines.append("- None detected among expected variables.")
    lines.extend(
        [
            "",
            "## Interpretation",
            "The high-risk outcome is a proxy label derived from available risk factors. It is not a diabetic foot diagnosis label.",
        ]
    )
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
