from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.feature_engineering import build_risk_features, write_missing_variables_report
from src.data.nhanes_loader import ensure_dir, load_csv_if_exists, load_yaml, merge_on_seqn


def load_prepared_cycles(processed_csv_dir: Path) -> pd.DataFrame:
    cycle_frames = []
    for cycle_dir in sorted(processed_csv_dir.glob("*")):
        if not cycle_dir.is_dir():
            continue
        frames = {}
        for csv_path in sorted(cycle_dir.glob("*.csv")):
            frame = load_csv_if_exists(csv_path)
            if frame is not None and not frame.empty:
                frames[csv_path.stem] = frame
        merged = merge_on_seqn(frames)
        if not merged.empty:
            merged["nhanes_cycle"] = cycle_dir.name
            cycle_frames.append(merged)
    return pd.concat(cycle_frames, ignore_index=True, sort=False) if cycle_frames else pd.DataFrame()


def main() -> int:
    """Build processed/nhanes_risk_dataset.csv from prepared NHANES CSV files."""
    try:
        settings = load_yaml(PROJECT_ROOT / "config/settings.yaml")
        processed_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["processed"])
        report_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["reports"])
        prepared = load_prepared_cycles(processed_dir / "nhanes_csv")
        result = build_risk_features(prepared)

        dataset_path = processed_dir / "nhanes_risk_dataset.csv"
        dictionary_path = processed_dir / "nhanes_data_dictionary.csv"
        result.dataset.to_csv(dataset_path, index=False)
        result.data_dictionary.to_csv(dictionary_path, index=False)
        write_missing_variables_report(result.missing_variables, report_dir / "missing_variables_report.md", result.used_demo_data)

        print(f"风险数据集已生成: {dataset_path} ({len(result.dataset)} rows)")
        if result.used_demo_data:
            print("注意：当前使用 synthetic demo fallback，不是 NHANES 真实样本。")
        return 0
    except Exception as exc:
        print(f"风险数据集构建异常: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
