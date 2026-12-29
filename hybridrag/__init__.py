"""Shared schema and project paths."""

import json
import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
INDEX = DATA / "index"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf8"))


def settings() -> tuple[int, bool]:
    """Read local ports, model device and browser preference, with shell precedence."""
    values = dotenv_values(ROOT / ".env", encoding="utf-8-sig", interpolate=False)

    def port(key: str, default: int) -> int:
        raw = os.getenv(key, values.get(key, str(default)))
        if not raw or not raw.isascii() or not raw.isdecimal() or not 1024 <= int(raw) <= 65535:
            raise ValueError(f"{key} 1024 ile 65535 arasında olmalı.")
        return int(raw)

    web = port("KVKK_WEB_PORT", 8514)
    model = port("KVKK_OLLAMA_PORT", 11439)
    if len({web, model, 8515}) != 3:
        raise ValueError("Uygulama, model ve puanlama portları farklı olmalı.")
    if "KVKK_OLLAMA_PORT" in os.environ or "KVKK_OLLAMA_PORT" in values:
        CFG["llm"]["url"] = f"http://127.0.0.1:{model}/api/chat"
    show = os.getenv("KVKK_OPEN_BROWSER", values.get("KVKK_OPEN_BROWSER", "1"))
    if show not in ("0", "1"):
        raise ValueError("KVKK_OPEN_BROWSER 0 veya 1 olmalı.")
    device = os.getenv("KVKK_LLM_DEVICE", values.get("KVKK_LLM_DEVICE", "auto"))
    if device not in ("auto", "cpu"):
        raise ValueError("KVKK_LLM_DEVICE auto veya cpu olmalı.")
    CFG["llm"]["device"] = device
    return web, show == "1"


WEB_PORT, OPEN_BROWSER = settings()


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    doc_type: str
    doc_title: str
    ref_no: str
    heading: str
    text: str
    date: str
    source_url: str

    @property
    def label(self) -> str:
        if self.doc_type in ("karar", "ilke"):
            return self.heading[:165]
        return self.doc_title + " " + self.ref_no + " " + self.heading

    @property
    def passage(self) -> str:
        return self.label + "\n" + self.text


@dataclass(frozen=True)
class SearchResult:
    chunk_id: str
    score: float
    rank: int
    method: str


def chunks() -> list[Chunk]:
    return [
        Chunk(**json.loads(row)) for row in (DATA / "chunks.jsonl").read_text("utf8").splitlines()
    ]
