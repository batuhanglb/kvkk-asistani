"""Source-aware fusion for statute-oriented legal search."""

from itertools import zip_longest

from . import SearchResult


def interleave(
    statutes: list[SearchResult], evidence: list[SearchResult], k: int
) -> list[SearchResult]:
    """Alternate two rankings, preserving rank order and skipping duplicate IDs."""
    result = []
    seen = set()
    for pair in zip_longest(statutes, evidence):
        for hit in pair:
            if hit is None or hit.chunk_id in seen:
                continue
            seen.add(hit.chunk_id)
            rank = len(result) + 1
            result.append(SearchResult(hit.chunk_id, 1 / rank, rank, "balanced"))
            if rank == k:
                return result
    return result
