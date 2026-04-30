from __future__ import annotations

import sys
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from sklearn.model_selection import train_test_split

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.feature_engineering import create_demo_nhanes_like_data
from src.data.nhanes_loader import ensure_dir, load_yaml
from src.models.evaluation import evaluate_binary_classifier, save_json, save_metrics_table
from src.models.risk_model import FEATURE_COLUMNS, TARGET_COLUMN, feature_importance, train_pipeline


def write_model_card(path: Path, metrics: dict, used_demo_data: bool) -> None:
    path.write_text(
        f"""# Model Card: NHANES-Based Diabetic Foot Proxy Risk Model

## Purpose

This model is a non-diagnostic risk提示 prototype for course demonstration, research training and health education.

## Data Source

- Preferred source: public NHANES files from CDC/NCHS.
- Current training used synthetic demo fallback: `{used_demo_data}`.

## Population and Label

The pipeline screens diabetes status by self-reported diagnosis, HbA1c, fasting glucose, insulin use or oral diabetes medication use when variables are available.

The target is `diabetic_foot_proxy_high_risk`, a proxy label based on risk-factor accumulation. It is not a clinical diabetic foot diagnosis.

## Metrics

```json
{metrics}
```

## Limitations and Bias Risk

- NHANES is cross-sectional and not designed as a diabetic foot treatment or diagnosis dataset.
- Some important variables may be absent in selected cycles.
- The proxy label can encode assumptions and should be validated before any real-world use.
- The model must not be used for diagnosis, treatment decisions or medication advice.

## Safety Statement

If foot ulceration, infection, fever, worsening pain, black discoloration or worsening numbness occurs, seek medical care promptly.
""",
        encoding="utf-8",
    )


def main() -> int:
    """Train a lightweight risk提示 model and save metrics/model card."""
    try:
        settings = load_yaml(PROJECT_ROOT / "config/settings.yaml")
        processed_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["processed"])
        model_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["models"])
        report_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["reports"])
        figure_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["figures"])

        dataset_path = processed_dir / "nhanes_risk_dataset.csv"
        used_demo_data = False
        if dataset_path.exists():
            df = pd.read_csv(dataset_path)
            used_demo_data = df.get("data_origin", pd.Series([""])).astype(str).str.contains("demo").any()
        else:
            df = create_demo_nhanes_like_data()
            df.to_csv(dataset_path, index=False)
            used_demo_data = True

        train_df, test_df = train_test_split(
            df,
            test_size=settings["model"]["test_size"],
            random_state=settings["model"]["random_state"],
            stratify=df[TARGET_COLUMN] if df[TARGET_COLUMN].nunique() > 1 else None,
        )
        model = train_pipeline(train_df, model_name=settings["model"]["preferred_model"], random_state=settings["model"]["random_state"])
        y_prob = model.predict_proba(test_df[FEATURE_COLUMNS])[:, 1]
        metrics = evaluate_binary_classifier(test_df[TARGET_COLUMN].astype(int), y_prob)

        joblib.dump(model, model_dir / "nhanes_risk_model.pkl")
        save_json(metrics, report_dir / "model_metrics.json")
        save_metrics_table(metrics, PROJECT_ROOT / "outputs/tables/model_metrics.csv")
        write_model_card(report_dir / "model_card.md", metrics, used_demo_data)

        importance = feature_importance(model)
        importance.to_csv(PROJECT_ROOT / "outputs/tables/feature_importance.csv", index=False)
        plt.figure(figsize=(8, 5))
        sns.barplot(data=importance.head(10), x="importance", y="feature", color="#4C78A8")
        plt.title("Feature Importance")
        plt.tight_layout()
        plt.savefig(figure_dir / "feature_importance.png", dpi=180)
        plt.close()
        print(f"模型已保存: {model_dir / 'nhanes_risk_model.pkl'}")
        print(f"评估指标已保存: {report_dir / 'model_metrics.json'}")
        return 0
    except Exception as exc:
        print(f"模型训练异常: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
