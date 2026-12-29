"""Run the two retrievers concurrently and expose individual latencies."""

import re
from concurrent.futures import ThreadPoolExecutor
from threading import RLock
from time import perf_counter

from . import CFG, INDEX, SearchResult, chunks
from .fusion import rrf, weighted
from .index import signature
from .preprocess import lower
from .sparse import Sparse


def validate(query: str) -> str:
    q = " ".join(query.split())
    if not q or not any(ch.isalnum() for ch in q):
        raise ValueError("Bir soru yazın.")
    if len(q) > 600:
        raise ValueError("Soru 600 karakteri geçmemeli.")
    return q


def expand(query: str) -> str:
    """Optional Turkish terminology hints, disabled during benchmarking."""
    hints = []
    for pat, term in [
        (
            r"mail|e.?posta.*oku",
            "kurumsal e-posta hesapları iletişim kanallarının denetlenmesi işveren çalışan",
        ),
        ("parmak izi|yüz tanıma", "biyometrik veri"),
        ("mesai|puantaj", "mesai takibi"),
        ("reklam|spam", "reklam SMS izinsiz ileti"),
        ("sild|kaldır", "kişisel verilerin silinmesi yok edilmesi"),
        ("sızıntı|sızdı|çalındı", "kişisel veri ihlali"),
        ("yurtdışı|yurt dışı", "yurt dışına aktarım"),
    ]:
        if re.search(pat, lower(query)):
            hints.append(term)
    return " ".join([query] + hints)


def timed(fn, *args):
    start = perf_counter()
    out = fn(*args)
    return out, round(1000 * (perf_counter() - start), 2)


class Pipeline:
    """Reuse a single pair of indexes and lazily initialize neural reranking."""

    def __init__(self):
        if (
            not (INDEX / "signature").exists()
            or (INDEX / "signature").read_text("utf8") != signature()
        ):
            raise FileNotFoundError(
                "İndeks eksik veya eski. Önce scripts/windows/INDEKSLE.cmd çalıştırın."
            )
        from .dense import Dense

        self.sparse = Sparse.load()
        self.dense = Dense.load()
        self.docs = {d.chunk_id: d for d in chunks()}
        if self.dense.ids != list(self.docs) or self.sparse.ids != list(self.docs):
            raise ValueError("İndeks eşlemesi bozuk.")
        self._reranker = None
        self.lock = RLock()

    def law_only(self) -> "Pipeline":
        """Recompute BM25 statistics and select FAISS rows for the statute."""
        from copy import copy

        import faiss

        from .dense import Dense
        from .preprocess import tokens

        view = copy(self)
        view.docs = {k: d for k, d in self.docs.items() if d.doc_type == "kanun"}
        view.sparse = Sparse({k: tokens(d.passage + " " + d.ref_no) for k, d in view.docs.items()})
        ix = self.dense.index
        sub = faiss.IndexFlatIP(ix.d)
        for i, k in enumerate(self.dense.ids):
            if k in view.docs:
                sub.add(ix.reconstruct(i).reshape(1, -1))
        view.dense = Dense(self.dense.model, sub, list(view.docs))
        view._reranker = self._reranker
        return view

    @property
    def cross(self):
        with self.lock:
            if self._reranker is None:
                from .rerank import Reranker

                self._reranker = Reranker()
            return self._reranker

    def balanced(self, query: str, k: int, rerank: bool) -> tuple[list[SearchResult], dict]:
        """Combine independent statute ranks with non-statute evidence. No target IDs."""
        from .balance import interleave

        with self.lock:
            if not hasattr(self, "_statute"):
                self._statute = self.law_only()
        start = perf_counter()
        n = CFG["rerank_top"]
        law, _ = self._statute.retrieve(query, n, "weighted", False, CFG["balanced_alpha"])
        mixed, _ = self.retrieve(query, CFG["candidates"], "weighted", False, CFG["balanced_alpha"])
        other = [h for h in mixed if self.docs[h.chunk_id].doc_type != "kanun"][:n]
        times = {"Adaylar": round(1000 * (perf_counter() - start), 2)}
        if rerank:
            from .fusion import ordered

            scores, times["Cross-Encoder"] = timed(
                self.cross.score, query, [self.docs[h.chunk_id] for h in law + other]
            )

            def order(group: list[SearchResult]) -> list[SearchResult]:
                return ordered({h.chunk_id: scores[h.chunk_id] for h in group}, "cross", n)

            law, other = order(law), order(other)
        results = interleave(law, other, k)
        times["Arama"] = round(1000 * (perf_counter() - start), 2)
        return results, times

    def retrieve(
        self,
        query: str,
        k: int = 5,
        mode: str = "rrf",
        rerank: bool = False,
        alpha: float = CFG["alpha"],
        hints: bool = False,
    ) -> tuple[list[SearchResult], dict[str, float]]:
        """Return ranked passages with component and end-to-end timings in ms."""
        q = validate(query)
        if hints:
            q = expand(q)
        if mode == "balanced":
            if all(d.doc_type == "kanun" for d in self.docs.values()):
                raise ValueError("Dengeli arama için tüm kaynakları seçin.")
            if not 1 <= k <= CFG["rerank_top"]:
                raise ValueError("Sonuç sayısı aralık dışında")
            return self.balanced(q, k, rerank)
        if mode not in ("bm25", "dense", "rrf", "weighted"):
            raise ValueError("Bilinmeyen yöntem")
        n = CFG["candidates"]
        if not 1 <= k <= (CFG["rerank_top"] if rerank else n):
            raise ValueError("Sonuç sayısı aralık dışında")
        start = perf_counter()
        ms = {}
        with ThreadPoolExecutor(2) as pool:
            if mode != "dense":
                s = pool.submit(timed, self.sparse.search, q, n)
            if mode != "bm25":
                d = pool.submit(timed, self.dense.search, q, n)
            if mode != "dense":
                a, ms["BM25"] = s.result()
            if mode != "bm25":
                b, ms["Dense"] = d.result()
        if mode == "bm25":
            hits = a
        elif mode == "dense":
            hits = b
        elif mode == "rrf":
            hits, ms["RRF"] = timed(rrf, a, b, n)
        else:
            hits, ms["Birleştirme"] = timed(weighted, a, b, n, alpha)
        if rerank:
            hits, ms["Cross-Encoder"] = timed(self.cross.rerank, q, hits, self.docs, k)
        ms["Arama"] = round(1000 * (perf_counter() - start), 2)
        return hits[:k], ms

    def search(self, query: str, k: int = 5, **kwargs) -> list[SearchResult]:
        """Search the index using BM25, dense, RRF, weighted or balanced retrieval."""
        return self.retrieve(query, k, **kwargs)[0]
