from src.data.feature_engineering import create_demo_nhanes_like_data
from src.models.risk_model import predict_risk_from_inputs, train_pipeline


def test_train_pipeline_predicts_probability():
    df = create_demo_nhanes_like_data(n=80)
    model = train_pipeline(df)
    prob = model.predict_proba(df.head(2))[:, 1]
    assert len(prob) == 2


def test_rule_prediction_returns_level():
    prediction = predict_risk_from_inputs({"age": 70, "hba1c": 8.8, "bmi": 31, "smoker": 1})
    assert prediction.level in {"低风险提示", "中风险提示", "高风险提示"}
    assert prediction.risk_factors
