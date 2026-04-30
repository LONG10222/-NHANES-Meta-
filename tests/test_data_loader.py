from pathlib import Path

from src.data.feature_engineering import create_demo_nhanes_like_data, build_risk_features


def test_demo_risk_dataset_has_target():
    df = create_demo_nhanes_like_data(n=20)
    assert "diabetic_foot_proxy_high_risk" in df.columns
    assert len(df) == 20


def test_empty_input_uses_demo_fallback():
    result = build_risk_features(create_demo_nhanes_like_data(n=0))
    assert result.used_demo_data is True
    assert not result.dataset.empty
