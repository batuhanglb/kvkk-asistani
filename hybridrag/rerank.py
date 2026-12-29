"""Pairwise relevance scores with a multilingual Cross-Encoder."""

from sentence_transformers import CrossEncoder

from . import CFG, ROOT
from .fusion import ordered


class Reranker:
    def __init__(self):
        self.model = CrossEncoder(
            str(ROOT / CFG["reranker"]),
            local_files_only=True,
            device="cpu",
            max_length=CFG["rerank_length"],
        )

    def score(self, q: str, docs: list) -> dict:
        if not docs:
            return {}
        values = self.model.predict(
            [(q, c.passage) for c in docs], batch_size=CFG["batch_size"], show_progress_bar=False
        )
        return {c.chunk_id: float(v) for c, v in zip(docs, values)}

    def rerank(self, q, hits, docs, k):
        subset = [docs[h.chunk_id] for h in hits[: CFG["rerank_top"]]]
        return ordered(self.score(q, subset), "cross", k)
