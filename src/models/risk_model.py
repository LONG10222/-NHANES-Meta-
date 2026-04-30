from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


FEATURE_COLUMNS = [
    "age",
    "sex",
    "diabetes_duration_years",
    "hba1c",
    "fasting_glucose",
    "bmi",
    "systolic_bp",
    "smoker",
    "egfr",
    "total_cholesterol",
    "hdl_cholesterol",
]
TARGET_COLUMN = "diabetic_foot_proxy_high_risk"


@dataclass
class RiskPrediction:
    probability: float
    level: str
    risk_factors: list[str]
    recommendation: str


def make_model(model_name: str = "logistic_regression", random_state: int = 42) -> Pipeline:
    numeric_transformer = Pipeline([("imputer", SimpleImputer(strategy="median")), ("scaler", StandardScaler())])
    preprocessor = ColumnTransformer([("num", numeric_transformer, FEATURE_COLUMNS)], remainder="drop")
    if model_name == "random_forest":
        estimator = RandomForestClassifier(n_estimators=250, max_depth=5, random_state=random_state, class_weight="balanced")
    else:
        estimator = LogisticRegression(max_iter=1000, solver="liblinear", class_weight="balanced", random_state=random_state)
    return Pipeline([("preprocessor", preprocessor), ("model", estimator)])


def train_pipeline(df: pd.DataFrame, model_name: str = "logistic_regression", random_state: int = 42) -> Pipeline:
    missing = [col for col in FEATURE_COLUMNS + [TARGET_COLUMN] if col not in df.columns]
    if missing:
        raise ValueError(f"训练数据缺少必要字段: {missing}")
    model = make_model(model_name=model_name, random_state=random_state)
    model.fit(df[FEATURE_COLUMNS], df[TARGET_COLUMN].astype(int))
    return model


def predict_risk_from_inputs(inputs: dict, model: Pipeline | None = None) -> RiskPrediction:
    row = pd.DataFrame([{col: inputs.get(col, np.nan) for col in FEATURE_COLUMNS}])
    if model is not None:
        probability = float(model.predict_proba(row)[0, 1])
    else:
        probability = rule_based_probability(inputs)
    level = probability_to_level(probability)
    factors = explain_rule_factors(inputs)
    recommendation = make_recommendation(level, factors)
    return RiskPrediction(probability=probability, level=level, risk_factors=factors, recommendation=recommendation)


def probability_to_level(probability: float) -> str:
    if probability >= 0.66:
        return "高风险提示"
    if probability >= 0.33:
        return "中风险提示"
    return "低风险提示"


def rule_based_probability(inputs: dict) -> float:
    factors = explain_rule_factors(inputs)
    return min(0.12 + 0.13 * len(factors), 0.92)


def explain_rule_factors(inputs: dict) -> list[str]:
    checks = [
        ("年龄较高", float(inputs.get("age", 0) or 0) >= 65),
        ("糖尿病病程较长", float(inputs.get("diabetes_duration_years", 0) or 0) >= 10),
        ("HbA1c 控制不佳", float(inputs.get("hba1c", 0) or 0) >= 8),
        ("BMI 偏高", float(inputs.get("bmi", 0) or 0) >= 30),
        ("有吸烟史", int(inputs.get("smoker", 0) or 0) == 1),
        ("血压偏高或有高血压", float(inputs.get("systolic_bp", 0) or 0) >= 140),
        ("肾功能指标需关注", float(inputs.get("egfr", 999) or 999) < 60),
        ("存在足部异常自述", int(inputs.get("foot_abnormality", 0) or 0) == 1),
    ]
    return [label for label, ok in checks if ok]


def make_recommendation(level: str, factors: list[str]) -> str:
    base = "本结果仅为健康宣教和课程展示用途，不能替代医生诊断。"
    if level == "高风险提示":
        return base + " 建议尽快进行专业足部评估；若有破溃、感染、发热、疼痛加重、颜色发黑或麻木加重，应及时就医。"
    if level == "中风险提示":
        return base + " 建议加强每日足部检查、血糖血压管理和鞋袜保护，并在随访时主动告知医护人员相关风险因素。"
    return base + " 建议保持规律足部自查和糖尿病管理，如出现异常变化请及时咨询医护人员。"


def feature_importance(model: Pipeline) -> pd.DataFrame:
    estimator = model.named_steps["model"]
    if hasattr(estimator, "feature_importances_"):
        values = estimator.feature_importances_
    elif hasattr(estimator, "coef_"):
        values = np.abs(estimator.coef_[0])
    else:
        values = np.zeros(len(FEATURE_COLUMNS))
    return pd.DataFrame({"feature": FEATURE_COLUMNS, "importance": values}).sort_values("importance", ascending=False)
