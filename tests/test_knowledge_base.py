from pathlib import Path

from src.knowledge.knowledge_base import build_default_knowledge_base
from src.knowledge.retrieval import search_knowledge


def test_knowledge_search(tmp_path: Path):
    kb_path = tmp_path / "guideline_knowledge.csv"
    df = build_default_knowledge_base(kb_path)
    results = search_knowledge(df, "足部 检查")
    assert not results.empty
    assert "question" in results.columns
