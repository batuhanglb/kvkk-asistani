"""Graded gain with zero gain for unjudged IDs."""

from math import log2

import numpy as np

from hybridrag import CFG


def dcg(values: list, k: int = 10) -> float:
    return sum((2**rel - 1) / log2(pos + 2) for pos, rel in enumerate(values[:k]))


def metrics(ids: list, qrels: dict, k: int = 10) -> tuple[float, float, float]:
    grades = [qrels.get(i, 0) for i in ids[:k]]
    ideal = dcg(sorted(qrels.values(), reverse=True), k)
    n = sum(rel > 0 for rel in qrels.values())
    rr = next((1 / rank for rank, g in enumerate(grades, 1) if g > 0), 0.0)
    return (
        dcg(grades, k) / ideal if ideal else 0.0,
        sum(v > 0 for v in grades) / n if n else 0.0,
        rr,
    )


def bootstrap(a: list[float], b: list[float]) -> list[float]:
    """Resample paired differences, preserving the query alignment."""
    if len(a) != len(b) or len(a) == 0:
        raise ValueError("Eşleştirilmiş ölçüler eksik.")
    diff = np.subtract(a, b)
    rng = np.random.default_rng(CFG["seed"])
    values = rng.choice(diff, (CFG["bootstrap"], len(diff))).mean(axis=1)
    return [float(diff.mean()), *np.percentile(values, [2.5, 97.5]).tolist()]
