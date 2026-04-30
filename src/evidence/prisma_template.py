from __future__ import annotations

from pathlib import Path

from src.evidence.meta_data_schema import prisma_template, rob2_template


def write_prisma_and_rob2_templates(evidence_dir: str | Path) -> None:
    evidence_dir = Path(evidence_dir)
    evidence_dir.mkdir(parents=True, exist_ok=True)
    prisma_template().to_csv(evidence_dir / "prisma_screening_template.csv", index=False)
    rob2_template().to_csv(evidence_dir / "rob2_assessment_template.csv", index=False)


def search_strategy_markdown() -> str:
    return """# Search Strategy for TCM External Therapy and Diabetic Foot Ulcer

## 中文检索式

（糖尿病足 OR 糖尿病足溃疡 OR 糖尿病足创面）
AND
（中医 OR 中药 OR 中医药 OR 中药外敷 OR 中药熏洗 OR 中药足浴 OR 中药换药 OR 针灸 OR 艾灸）
AND
（随机 OR 随机对照 OR RCT）

## English Search Strategy

("diabetic foot" OR "diabetic foot ulcer" OR DFU)
AND
("traditional Chinese medicine" OR "Chinese herbal medicine" OR acupuncture OR moxibustion OR herbal dressing OR herbal fumigation)
AND
(randomized controlled trial OR RCT OR randomized)

## Notes

- NHANES is not used as an efficacy dataset for TCM interventions.
- Meta-analysis data should come from openly published clinical research articles.
- Screening, extraction and risk-of-bias assessment should follow PRISMA 2020, the Cochrane Handbook and RoB 2.
"""
