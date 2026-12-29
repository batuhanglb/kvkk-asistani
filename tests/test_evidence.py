"""Regression tests for stratified retrieval, blind review and benchmark integrity."""

from types import SimpleNamespace

import pytest

from eval.judgments import complete, read_grades
from eval.run_eval import target_score
from eval.scoring import aggregate, latency, score_at
from hybridrag import SearchResult
from hybridrag.balance import interleave


def test_two_positive_retrieval():
    val = score_at(["noise", "a", "b"], {"a": 1, "b": 2})
    assert val["MAP@10"] == pytest.approx((1 / 2 + 2 / 3) / 2)
    assert val["Precision@10"] == 0.2
    assert val["MRR@10"] == 0.5
    assert val["Macro-F1@10"] == pytest.approx(4 / 12)
    other = score_at([], {"a": 1})
    assert aggregate([val, other])["Micro-F1@10"] == pytest.approx(4 / 23)
    assert aggregate([val, other])["Macro-F1@10"] == pytest.approx(2 / 12)


def test_single_article_repetitions():
    docs = {
        k: SimpleNamespace(doc_type=kind, ref_no="Madde 1")
        for k, kind in [("a", "karar"), ("b", "kanun"), ("c", "kanun")]
    }
    score = target_score(["a", "b", "c"], docs, "Madde 1")
    assert score["hits"] == 1
    assert score["MAP@10"] == score["MRR@10"] == 0.5
    assert target_score(["a"], docs, "Madde 1")["NDCG@10"] == 0


def test_invalid_ranking():
    with pytest.raises(ValueError):
        score_at(["x", "x"], {"x": 1})
    with pytest.raises(ValueError):
        score_at([], {}, 0)
    assert latency([1, 3, 5])["p95"] == pytest.approx(4.8)


def test_alternating_order():
    def group(ids):
        return [SearchResult(c, 1, i, "weighted") for i, c in enumerate(ids, 1)]

    hits = interleave(group("abc"), group("xda"), 9)
    assert [h.chunk_id for h in hits] == list("axbdc")
    assert [h.rank for h in hits] == list(range(1, 6))
    assert len(interleave([], group("abc"), 2)) == 2


@pytest.mark.parametrize("raw", ["q\tc\t3", "q\tc\t1\nq\tc\t2", "q\tunknown\t0", "q\tc"])
def test_corrupt_labels(tmp_path, raw):
    path = tmp_path / "synthetic.tsv"
    path.write_text(raw, "utf8")
    with pytest.raises(ValueError):
        read_grades(path, {"q"}, {"c"})


def test_review_gate():
    pool = [["q", "x"]]
    with pytest.raises(ValueError):
        complete({}, pool, {"q"})
    with pytest.raises(ValueError):
        complete({("q", "x"): 0}, pool, {"q"})
    assert complete({("q", "x"): 0, ("q", "y"): 1}, pool, {"q"}) == {"q": {"x": 0, "y": 1}}


def test_bootstrap_requires_pairs():
    from eval.metrics import bootstrap

    with pytest.raises(ValueError):
        bootstrap([0.3, 0.4], [1])
    with pytest.raises(ValueError):
        bootstrap([], [])
