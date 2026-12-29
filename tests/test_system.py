"""Offline regression tests. No real model downloads or external connections."""

from math import log2
from types import SimpleNamespace

import pytest
import requests

from eval.metrics import bootstrap, metrics
from hybridrag import Chunk, SearchResult
from hybridrag.fusion import rrf, weighted
from hybridrag.generate import NO, answer
from hybridrag.ingest import article_lines, split
from hybridrag.pipeline import Pipeline, expand, validate
from hybridrag.preprocess import lower, tokens
from hybridrag.sparse import Sparse


def hit(idx, score, r=1):
    return SearchResult(idx, score, r, "test")


def test_turkish():
    assert lower("IŞIK İZİN") == "ışık izin"
    assert tokens("BİLGİLERİM ve?", "prefix") == ["bilgi"]
    assert tokens("ve için") == []


def test_sections():
    assert [x[0] for x in article_lines("Başlık\nMADDE 1- Test.\nBaşlık\nMADDE 2 – Bilgi.")] == [
        "Madde 1",
        "Madde 2",
    ]
    s = "deneme " * 930
    parts = split(s, 360)
    assert max(len(t.split()) for t in parts) <= 400 and " ".join(parts) == s.strip()


def test_rrf():
    x = rrf([hit("a", 9), hit("b", 8, 2)], [hit("b", 0.2)])
    assert x[0].chunk_id == "b"
    assert x[0].score == pytest.approx(1 / 61 + 1 / 62)


def test_weighted():
    assert weighted([hit("a", 1)], [hit("b", 4)], alpha=0.7)[0].chunk_id == "b"
    assert weighted([], [hit("b", 4)], alpha=0) == []


def test_metrics():
    ndcg, rec, mrr = metrics(["x", "a", "b"], {"a": 2, "b": 1})
    assert ndcg == pytest.approx((3 / log2(3) + 0.5) / (3 + 1 / log2(3)))
    assert rec == 1 and mrr == 0.5
    assert metrics([], {}) == (0, 0, 0)
    assert bootstrap([1], [0]) == [1, 1, 1]


@pytest.mark.parametrize("q", ["", "  ", "?", "x" * 601])
def test_bad_input(q):
    with pytest.raises(ValueError):
        validate(q)


def test_hints():
    assert "kurumsal" in expand("Patronum maillerimi okuyabilir mi?")


def test_no_index(tmp_path, monkeypatch):
    monkeypatch.setattr("hybridrag.pipeline.INDEX", tmp_path)
    with pytest.raises(FileNotFoundError):
        Pipeline()


def client(text):
    return SimpleNamespace(
        post=lambda *args, **kwargs: SimpleNamespace(
            raise_for_status=lambda: None, json=lambda: {"message": {"content": text}}
        )
    )


def test_mini_pipeline():
    docs = [
        Chunk(str(i), "kanun", "Test", str(i), "", s, "2024", "https://www.kvkk.gov.tr/")
        for i, s in enumerate(["açık rıza", "silme", "denetim"])
    ]
    p = Pipeline.__new__(Pipeline)
    p.docs = {c.chunk_id: c for c in docs}
    p.sparse = Sparse({c.chunk_id: tokens(c.text) for c in docs})
    p.dense = SimpleNamespace(search=lambda q, k: [hit("0", 0.9), hit("1", 0.6, 2)])
    for mode in ["bm25", "dense", "rrf", "weighted"]:
        hits = p.search("rıza", mode=mode)
        assert hits[0].chunk_id == "0"
    assert answer("rıza", [p.docs[hits[0].chunk_id]], client("Onay [1].")) == "Onay [1]."
    assert answer("konu", docs, client("Atıfsız")) == NO
    assert answer("konu", docs, client("Başka [6]")) == NO
    assert answer("Kira artış oranı ne kadar?", docs) == NO

    def fail(*a, **k):
        raise requests.ConnectionError()

    with pytest.raises(RuntimeError):
        answer("rıza", docs, SimpleNamespace(post=fail))


def test_snapshot():
    from hybridrag import INDEX, chunks

    if not (INDEX / "signature").exists():
        pytest.skip("Yerel indeks yok")
    import faiss
    import numpy as np

    index = faiss.deserialize_index(
        np.frombuffer((INDEX / "docs.faiss").read_bytes(), dtype=np.uint8)
    )
    assert index.ntotal == len(chunks())
    assert all(
        c.date and c.source_url.startswith("https://") and len(c.text.split()) <= 400
        for c in chunks()
    )
    a = Sparse.load().search("açık rıza", 3)
    assert any(h.chunk_id.startswith("rehber034") for h in a)
