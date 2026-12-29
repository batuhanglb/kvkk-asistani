"""Rank and score fusion without scale assumptions across engines."""

from . import CFG, SearchResult


def ordered(scores: dict, method: str, k: int) -> list[SearchResult]:
    keys = sorted(scores, key=lambda key: (-scores[key], key))
    return [SearchResult(key, float(scores[key]), i, method) for i, key in enumerate(keys[:k], 1)]


def rrf(
    a: list[SearchResult], b: list[SearchResult], k: int = 10, c: int = CFG["rrf_k"]
) -> list[SearchResult]:
    """Sum 1/(c+rank) for each observed rank, starting at one."""
    scores = {}
    for hit in [*a, *b]:
        scores[hit.chunk_id] = scores.get(hit.chunk_id, 0) + 1 / (c + hit.rank)
    return ordered(scores, "rrf", k)


def weighted(
    a: list[SearchResult], b: list[SearchResult], k: int = 10, alpha: float = CFG["alpha"]
) -> list[SearchResult]:
    """Min-max normalize each list, then weight dense by alpha and sparse by 1-alpha."""
    if not 0 <= alpha <= 1:
        raise ValueError("α 0 ile 1 arasında olmalı.")
    scores = {}
    for hits, w in ((a, 1 - alpha), (b, alpha)):
        if not hits or not w:
            continue
        lo = min(x.score for x in hits)
        hi = max(x.score for x in hits)
        for x in hits:
            value = (x.score - lo) / (hi - lo) if hi != lo else 1.0
            scores[x.chunk_id] = scores.get(x.chunk_id, 0) + w * value
    return ordered(scores, "weighted", k)
