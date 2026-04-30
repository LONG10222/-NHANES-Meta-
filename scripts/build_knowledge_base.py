from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.data.nhanes_loader import ensure_dir, load_yaml
from src.evidence.meta_data_schema import empty_meta_template, rob2_template
from src.evidence.prisma_template import search_strategy_markdown, write_prisma_and_rob2_templates
from src.knowledge.knowledge_base import build_default_knowledge_base


def main() -> int:
    """Create evidence templates, search strategy and guideline knowledge base."""
    try:
        settings = load_yaml(PROJECT_ROOT / "config/settings.yaml")
        evidence_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["evidence"])
        report_dir = ensure_dir(PROJECT_ROOT / settings["paths"]["reports"])

        empty_meta_template().to_csv(evidence_dir / "meta_literature_template.csv", index=False)
        pd.DataFrame(
            [
                {"term_cn": "中药外敷", "term_en": "herbal dressing", "category": "external herbal therapy"},
                {"term_cn": "中药熏洗", "term_en": "herbal fumigation/washing", "category": "external herbal therapy"},
                {"term_cn": "中药足浴", "term_en": "herbal foot bath", "category": "external herbal therapy"},
                {"term_cn": "中药换药", "term_en": "herbal wound dressing change", "category": "external herbal therapy"},
                {"term_cn": "针灸", "term_en": "acupuncture", "category": "acupuncture"},
                {"term_cn": "艾灸", "term_en": "moxibustion", "category": "moxibustion"},
            ]
        ).to_csv(evidence_dir / "tcm_intervention_terms.csv", index=False)
        pd.DataFrame(
            [
                {"outcome_cn": "总有效率", "outcome_en": "total effective rate", "type": "binary"},
                {"outcome_cn": "创面愈合率", "outcome_en": "wound healing rate", "type": "binary/continuous"},
                {"outcome_cn": "创面面积", "outcome_en": "wound area", "type": "continuous"},
                {"outcome_cn": "愈合时间", "outcome_en": "healing time", "type": "continuous"},
                {"outcome_cn": "不良事件", "outcome_en": "adverse events", "type": "safety"},
            ]
        ).to_csv(evidence_dir / "outcome_terms.csv", index=False)
        rob2_template().to_csv(evidence_dir / "rob2_assessment_template.csv", index=False)
        write_prisma_and_rob2_templates(evidence_dir)
        build_default_knowledge_base(evidence_dir / "guideline_knowledge.csv")
        (report_dir / "search_strategy.md").write_text(search_strategy_markdown(), encoding="utf-8")
        print(f"知识库和循证模板已生成: {evidence_dir}")
        return 0
    except Exception as exc:
        print(f"知识库构建异常: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
