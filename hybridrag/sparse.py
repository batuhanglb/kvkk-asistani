"""Persistent token index and exact BM25 scores."""

import json

import numpy as np
from rank_bm25 import BM25Okapi

from . import CFG, INDEX, SearchResult
from .preprocess import tokens


class Sparse:
    def __init__(self, rows):
        self.ids = list(rows)
        self.index = BM25Okapi(list(rows.values()), k1=CFG["bm25"]["k1"], b=CFG["bm25"]["b"])

    @classmethod
    def build(cls, docs):
        rows = {c.chunk_id: tokens(c.passage + " " + c.ref_no) for c in docs}
        (INDEX / "bm25.json").write_text(json.dumps(rows, ensure_ascii=False), "utf8")
        return cls(rows)

    @classmethod
    def load(cls):
        return cls(json.loads((INDEX / "bm25.json").read_text("utf8")))

    def search(self, query: str, k: int = 10) -> list[SearchResult]:
        scores = self.index.get_scores(tokens(query))
        return [
            SearchResult(self.ids[i], float(scores[i]), r, "bm25")
            for r, i in enumerate(np.argsort(-scores, kind="stable")[:k], 1)
            if scores[i] > 0
        ]
