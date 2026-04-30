from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.nhanes_loader import build_nhanes_url, download_file, ensure_dir, load_yaml


def main() -> int:
    """Download public NHANES XPT files listed in config/data_sources.yaml."""
    try:
        settings = load_yaml(PROJECT_ROOT / "config/settings.yaml")
        sources = load_yaml(PROJECT_ROOT / "config/data_sources.yaml")
        raw_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["raw_nhanes"])
        report_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["reports"])

        nhanes = sources["nhanes"]
        rows = []
        for cycle in nhanes["default_cycles"]:
            cycle_dir = ensure_dir(raw_dir / cycle["label"])
            for module_name, module in nhanes["modules"].items():
                file_name = module["file_pattern"].format(suffix=cycle["suffix"])
                url = build_nhanes_url(nhanes["base_url"], cycle.get("public_year", cycle["label"]), file_name)
                result = download_file(url, cycle_dir / file_name)
                result.update({"cycle": cycle["label"], "module": module_name, "required": module.get("required", False)})
                rows.append(result)
                print(f"[{result['status']}] {cycle['label']} {module_name}: {file_name}")

        report = pd.DataFrame(rows)
        report.to_csv(report_dir / "nhanes_download_report.csv", index=False)
        failures = report[report["status"] == "failed"]
        if not failures.empty:
            (report_dir / "nhanes_download_notes.md").write_text(
                "# NHANES Download Notes\n\n"
                "Some files failed to download. The downstream demo pipeline can still run with available files or synthetic demo fallback.\n\n"
                + "```csv\n"
                + failures[["cycle", "module", "url", "message"]].to_csv(index=False)
                + "```\n"
                + "\n",
                encoding="utf-8",
            )
        return 0
    except Exception as exc:
        print(f"下载脚本异常: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
