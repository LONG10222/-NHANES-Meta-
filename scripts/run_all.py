from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_step(script: str) -> int:
    print(f"\n=== Running {script} ===")
    completed = subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / script)], cwd=PROJECT_ROOT, check=False)
    if completed.returncode != 0:
        print(f"步骤失败: {script}，请查看上方错误信息。", file=sys.stderr)
    return completed.returncode


def main() -> int:
    """Run the complete local demo pipeline."""
    scripts = [
        "download_nhanes.py",
        "prepare_nhanes.py",
        "build_risk_dataset.py",
        "train_risk_model.py",
        "build_knowledge_base.py",
    ]
    codes = [run_step(script) for script in scripts]
    return 1 if any(code != 0 for code in codes) else 0


if __name__ == "__main__":
    raise SystemExit(main())
