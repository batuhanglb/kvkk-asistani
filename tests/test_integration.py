"""Checks on the real local neural models and persisted FAISS index."""

import pytest

from eval.check import check
from hybridrag import INDEX
from hybridrag.pipeline import Pipeline


@pytest.mark.skipif(not (INDEX / "signature").exists(), reason="Yerel modeller gerekli")
def test_real_search():
    from hybridrag.dense import Dense

    check()
    p = Pipeline()
    q = "Patronum maillerimi okuyabilir mi?"
    a = p.dense.search(q, 5)
    b = Dense.load().search(q, 5)
    assert [h.chunk_id for h in a] == [h.chunk_id for h in b]
    hits, t = p.retrieve(q, 5, "rrf", True, hints=True)
    assert any(p.docs[h.chunk_id].ref_no == "2026/2035" for h in hits)
    assert {"BM25", "Dense", "Cross-Encoder", "Arama"} <= t.keys()
    mixed = p.search("İlgili kişinin hakları nelerdir?", 10, mode="balanced", rerank=True)
    assert len({x.chunk_id for x in mixed}) == 10
    assert [p.docs[x.chunk_id].doc_type == "kanun" for x in mixed] == [True, False] * 5
    law = p.law_only()
    hits = law.search("İlgili kişinin hakları nelerdir?", 5, mode="weighted", rerank=True)
    assert all(law.docs[h.chunk_id].doc_type == "kanun" for h in hits)
    assert any(law.docs[h.chunk_id].ref_no == "Madde 11" for h in hits)
