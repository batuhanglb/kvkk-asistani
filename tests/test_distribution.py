"""Portable checkout tests without network access."""

import json
from pathlib import Path

import pytest

from app import interface
from hybridrag import ROOT, settings
from hybridrag.ingest import build
from scripts.check_repo import inspect
from scripts.restore import check


def test_distribution_assets():
    for asset in ("ui.js", "ui.css", "latin.woff2", "latin-ext.woff2", "LICENSES.txt"):
        assert (ROOT / "app/frontend/dist" / asset).stat().st_size > 0
    rows = json.loads((ROOT / "data/manifest.json").read_text("utf8"))
    assert len({r[0] for r in rows}) == len(rows)
    assert all(Path(r[0]).name == r[0] and check(r[-1]) for r in rows)


def test_immutable_manifest(tmp_path, monkeypatch):
    monkeypatch.setattr("hybridrag.ingest.DATA", tmp_path)
    monkeypatch.setattr("hybridrag.ingest.RAW", tmp_path / "raw")
    path = tmp_path / "manifest.json"
    doc = json.dumps([["missing.pdf", "kanun", "Deneme", "", "https://www.kvkk.gov.tr/"]])
    path.write_text(doc, "utf8")
    with pytest.raises(FileNotFoundError):
        build()
    assert path.read_text("utf8") == doc


def test_checkout_benchmarks(tmp_path, monkeypatch):
    monkeypatch.setattr(interface, "ROOT", tmp_path)
    path = tmp_path / "benchmarks/target"
    path.mkdir(parents=True)
    (path / "summary.csv").write_bytes((ROOT / "benchmarks/target/summary.csv").read_bytes())
    assert len(interface.experiments()["target"]["rows"]) == 8


def test_repo_filter():
    assert inspect("data/qrels.tsv", b"")
    assert inspect("notes.py", b"sk-" + b"q" * 42)
    assert inspect("app/x.py", b"C:" + b"/" + "Users/example/file".encode())
    assert not inspect("scripts/prepare.py", b"data/queries.jsonl")


def test_environment(monkeypatch):
    monkeypatch.setenv("KVKK_WEB_PORT", "8515")
    with pytest.raises(ValueError):
        settings()
    monkeypatch.setenv("KVKK_WEB_PORT", "xyz")
    with pytest.raises(ValueError):
        settings()


def test_local_gpu_fallback(monkeypatch):
    from threading import Event
    from types import SimpleNamespace

    from hybridrag import generate

    monkeypatch.setattr(generate, "_use_cpu", Event())
    attempts = []

    def post(url, json, timeout):
        attempts.append(json["options"].get("num_gpu"))
        return SimpleNamespace(
            status_code=500 if len(attempts) == 1 else 200,
            text="CUDA error",
            raise_for_status=lambda: None,
        )

    for _ in range(2):
        generate._request(
            SimpleNamespace(post=post), dict(url="local", timeout=1), dict(options={})
        )
    assert attempts == [None, 0, 0]
