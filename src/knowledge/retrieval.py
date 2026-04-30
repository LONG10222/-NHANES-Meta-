from __future__ import annotations

import pandas as pd


def search_knowledge(df: pd.DataFrame, query: str, top_k: int = 5) -> pd.DataFrame:
    query = (query or "").strip().lower()
    if df.empty:
        return df
    if not query:
        return df.head(top_k)
    searchable_cols = ["topic", "question", "answer", "keywords"]
    scored = df.copy()
    def score_row(row) -> int:
        text = " ".join(str(row.get(col, "")).lower() for col in searchable_cols)
        return sum(1 for token in query.replace("；", " ").replace(";", " ").split() if token in text) + int(query in text)
    scored["score"] = scored.apply(score_row, axis=1)
    return scored[scored["score"] > 0].sort_values("score", ascending=False).head(top_k).drop(columns=["score"])
