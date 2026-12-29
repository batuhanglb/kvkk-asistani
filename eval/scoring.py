"""Score the top ten. One row per test query. Macro and micro F1 refer to retrieval."""

from statistics import mean

import numpy as np

from .metrics import metrics


def score_at(ids: list[str], relevance: dict[str, int], k: int = 10) -> dict:
    """Use all known positives as the AP denominator. Pad short lists for P@k."""
    if k < 1:
        raise ValueError("k pozitif olmalı.")
    ids = ids[:k]
    if len(set(ids)) != len(ids):
        raise ValueError("Bir aday birden fazla sırada.")
    ndcg, recall, rr = metrics(ids, relevance, k)
    relevant = sum(g > 0 for g in relevance.values())
    ranks = [r for r, c in enumerate(ids, 1) if relevance.get(c, 0) > 0]
    hits = len(ranks)
    ap = sum(i / r for i, r in enumerate(ranks, 1)) / relevant if relevant else 0.0
    return {
        f"NDCG@{k}": ndcg,
        f"Recall@{k}": recall,
        f"MRR@{k}": rr,
        f"MAP@{k}": ap,
        f"Precision@{k}": hits / k,
        f"Macro-F1@{k}": 2 * hits / (k + relevant),
        "hits": hits,
        "positives": relevant,
    }


def aggregate(rows: list[dict]) -> dict:
    """Mean per-query scores and pooled F1 at the fixed evaluation depth."""
    if not rows:
        raise ValueError("Test kümesi boş.")
    result = {m: mean(r[m] for r in rows) for m in rows[0] if "@" in m}
    result["Micro-F1@10"] = (
        2 * sum(r["hits"] for r in rows) / (10 * len(rows) + sum(r["positives"] for r in rows))
    )
    return result


def latency(times: list[float]) -> dict[str, float]:
    """Summarize observed query times in ms, excluding generation."""
    return {
        "ms": mean(times),
        "p50": float(np.percentile(times, 50)),
        "p95": float(np.percentile(times, 95)),
    }
