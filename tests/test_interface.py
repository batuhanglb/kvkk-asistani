"""Verify view boundary behavior without modifying the live judgment file."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from app import interface as ui
from hybridrag import Chunk, SearchResult


def example():
    return Chunk(
        "test-1",
        "kanun",
        "Deneme",
        "Madde 1",
        "Başlık",
        "Metin",
        "01.01.2025",
        "https://www.kvkk.gov.tr/",
    )


def test_request_and_citation_boundary(monkeypatch):
    doc = example()
    calls = []

    def retrieve(q, k, **options):
        calls.append((q, k, options))
        return [SearchResult(doc.chunk_id, 0.75, 1, "rrf")], {"Arama": 3.2}

    pipeline = SimpleNamespace(retrieve=retrieve, docs={doc.chunk_id: doc})
    monkeypatch.setattr(ui, "engine", lambda: pipeline)
    monkeypatch.setattr(ui, "statute", lambda: pipeline)
    state = {}
    options = dict(law=True, mode="weighted", rerank=True, alpha=0.6, hints=True)
    result = ui.dispatch(dict(action="search", q="  e-posta  ", id="x", options=options), state)
    assert result["hits"][0]["source_url"] == doc.source_url
    assert calls[0] == ("e-posta", 5, dict(mode="weighted", rerank=True, alpha=0.6, hints=True))
    with pytest.raises(ValueError):
        ui.dispatch(dict(action="generate", id="old"), state)

    def generate(q, docs):
        assert q == "e-posta" and docs == [doc]
        return "Deneme [1]."

    monkeypatch.setattr(ui, "answer", generate)
    answer = ui.dispatch(dict(action="generate", id="x", q="different", docs=[]), state)
    assert answer["answer"] == "Deneme [1]."
    assert not answer["abstained"]
    assert len(ui.dispatch(dict(action="compare", q="soru"), state)["groups"]) == 3
    assert [c[2]["mode"] for c in calls[1:]] == ["bm25", "dense", "rrf"]


def test_isolated_review_edits(monkeypatch, tmp_path: Path):
    file = tmp_path / "test.tsv"
    doc = example()
    (tmp_path / "pool.json").touch()
    (tmp_path / "chunks.jsonl").touch()
    monkeypatch.setattr(ui, "DATA", tmp_path)
    monkeypatch.setattr(
        ui, "review_source", lambda *_: ({"test-1": doc}, [["Q", "test-1"]], {"Q": "Örnek?"})
    )
    assert ui.review_data(None, file)["done"] == 0
    event = dict(action="grade", q="Q", c="test-1", grade=1)
    assert ui.review_data(event, file)["done"] == 1
    assert ui.review_data(dict(event, action="select"), file)["current"]["grade"] == 1
    ui.review_data(dict(event, grade=2), file)
    with pytest.raises(ValueError):
        ui.review_data(dict(event, grade=4), file)
    assert file.read_text("utf8") == "Q\ttest-1\t2\n"


def test_experiment_is_optional(monkeypatch, tmp_path):
    monkeypatch.setattr(ui, "ROOT", tmp_path)
    assert ui.experiments() == {}
    target = tmp_path / "results" / "target"
    target.mkdir(parents=True)
    (target / "summary.csv").write_text("a,b\n1,2\n", "utf8")
    assert ui.experiments() == {}


def test_review_conflict_and_completion(monkeypatch, tmp_path: Path):
    from eval import run_eval

    (tmp_path / "pool.json").touch()
    (tmp_path / "chunks.jsonl").touch()
    monkeypatch.setattr(ui, "DATA", tmp_path)
    doc = example()
    monkeypatch.setattr(
        ui,
        "review_source",
        lambda *_: ({"test-1": doc}, [["Q", "test-1"], ["R", "test-1"]], {"Q": "Bir", "R": "İki"}),
    )
    path = tmp_path / "qrels.tsv"
    assert ui.review_data(dict(action="skip", q="Q", c="test-1"), path)["current"]["q"] == "R"
    assert ui.review_data(dict(action="resume", q="R"), path)["current"]["q"] == "R"
    event = dict(action="grade", q="Q", c="test-1", grade=2, previous=None)
    assert ui.review_data(event, path)["progress"]["Q"] == [1, 1]
    with pytest.raises(ValueError):
        ui.review_data(event, path)
    with pytest.raises(ValueError):
        ui.review_data(dict(action="evaluate"), path)
    ui.review_data(dict(event, q="R"), path)
    calls = []
    monkeypatch.setattr(run_eval, "run", lambda human: calls.append(human))
    assert ui.review_data(dict(action="evaluate"), path)["computed"]
    assert calls == [True]
