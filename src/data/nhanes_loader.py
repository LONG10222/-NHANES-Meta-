from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import urlretrieve

import pandas as pd
import yaml


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML file with a clear error message."""
    try:
        with Path(path).open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"配置文件不存在: {path}") from exc
    except yaml.YAMLError as exc:
        raise ValueError(f"YAML 解析失败: {path}") from exc


def ensure_dir(path: str | Path) -> Path:
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def build_nhanes_url(base_url: str, cycle_label: str, file_name: str) -> str:
    """Build the current CDC public data-file URL.

    CDC's browser pages live under `/Nchs/Nhanes/<cycle>/`, but direct XPT
    downloads are served from `/Nchs/Data/Nhanes/Public/<year>/DataFiles/`.
    """
    public_year = cycle_label[:4]
    return f"{base_url.rstrip('/')}/{public_year}/DataFiles/{file_name}"


def is_probably_xpt(path: str | Path) -> bool:
    path = Path(path)
    try:
        sample = path.read_bytes()[:256]
    except OSError:
        return False
    return b"HEADER RECORD" in sample and b"<html" not in sample.lower()


def download_file(url: str, destination: str | Path, overwrite: bool = False) -> dict[str, str]:
    """Download one public NHANES file; return a status row instead of raising on network failures."""
    destination = Path(destination)
    ensure_dir(destination.parent)
    if destination.exists() and not overwrite and is_probably_xpt(destination):
        return {"url": url, "path": str(destination), "status": "exists", "message": ""}
    if destination.exists() and not is_probably_xpt(destination):
        destination.unlink(missing_ok=True)
    try:
        urlretrieve(url, destination)
        if not is_probably_xpt(destination):
            destination.unlink(missing_ok=True)
            return {"url": url, "path": str(destination), "status": "failed", "message": "Downloaded content did not look like an XPT file."}
        return {"url": url, "path": str(destination), "status": "downloaded", "message": ""}
    except (URLError, OSError, ValueError) as exc:
        return {"url": url, "path": str(destination), "status": "failed", "message": str(exc)}


def read_xpt(path: str | Path) -> pd.DataFrame:
    """Read an NHANES XPT file with pandas."""
    path = Path(path)
    try:
        return pd.read_sas(path, format="xport", encoding="utf-8")
    except Exception as exc:
        raise RuntimeError(f"读取 XPT 失败: {path}") from exc


def convert_xpt_to_csv(xpt_path: str | Path, csv_path: str | Path) -> dict[str, str | int]:
    """Convert XPT to CSV and report status without stopping the whole pipeline."""
    xpt_path = Path(xpt_path)
    csv_path = Path(csv_path)
    ensure_dir(csv_path.parent)
    try:
        df = read_xpt(xpt_path)
        df.to_csv(csv_path, index=False)
        return {"xpt_path": str(xpt_path), "csv_path": str(csv_path), "rows": len(df), "status": "converted", "message": ""}
    except Exception as exc:
        return {"xpt_path": str(xpt_path), "csv_path": str(csv_path), "rows": 0, "status": "failed", "message": str(exc)}


def load_csv_if_exists(path: str | Path) -> pd.DataFrame | None:
    try:
        path = Path(path)
        if not path.exists():
            return None
        return pd.read_csv(path)
    except Exception:
        return None


def merge_on_seqn(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Outer-merge NHANES modules by SEQN."""
    merged: pd.DataFrame | None = None
    for module_name, frame in frames.items():
        if "SEQN" not in frame.columns:
            continue
        frame = frame.copy()
        duplicate_cols = [col for col in frame.columns if col != "SEQN" and merged is not None and col in merged.columns]
        if duplicate_cols:
            frame = frame.drop(columns=duplicate_cols)
        frame["source_modules"] = module_name
        if merged is None:
            merged = frame
        else:
            merged = merged.merge(frame.drop(columns=["source_modules"], errors="ignore"), on="SEQN", how="outer")
    return merged if merged is not None else pd.DataFrame()
