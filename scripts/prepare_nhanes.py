from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.nhanes_loader import convert_xpt_to_csv, ensure_dir, load_yaml


def main() -> int:
    """Convert downloaded NHANES XPT files to CSV."""
    try:
        settings = load_yaml(PROJECT_ROOT / "config/settings.yaml")
        raw_dir = PROJECT_ROOT / settings["paths"]["raw_nhanes"]
        processed_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["processed"] / "nhanes_csv")
        report_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["reports"])

        xpt_files = sorted(raw_dir.glob("*/*.XPT"))
        if not xpt_files:
            note = report_dir / "nhanes_prepare_notes.md"
            note.write_text(
                "# NHANES Prepare Notes\n\nNo XPT files found. Run `python scripts/download_nhanes.py` first, or place XPT files under `data/raw/nhanes/<cycle>/`.\n",
                encoding="utf-8",
            )
            print("未发现 XPT 文件；已写入说明，后续 build_risk_dataset.py 会生成 demo fallback。")
            return 0

        rows = []
        for xpt_path in xpt_files:
            cycle = xpt_path.parent.name
            csv_path = processed_dir / cycle / f"{xpt_path.stem}.csv"
            result = convert_xpt_to_csv(xpt_path, csv_path)
            rows.append(result)
            print(f"[{result['status']}] {xpt_path.name} -> {csv_path}")
        pd.DataFrame(rows).to_csv(report_dir / "nhanes_prepare_report.csv", index=False)
        return 0
    except Exception as exc:
        print(f"准备脚本异常: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
