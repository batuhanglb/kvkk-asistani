"""Offline release checks. Inspect the Git index without printing matched secrets."""

import re
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = (
    "README.md",
    "requirements.txt",
    ".env.example",
    ".gitignore",
    "config.yaml",
    "pyproject.toml",
    "start.py",
    "scripts/prepare.py",
    "scripts/models.lock.json",
    "data/queries.jsonl",
    "data/manifest.json",
    "app/frontend/dist/ui.js",
    "app/frontend/dist/ui.css",
    "app/frontend/dist/latin.woff2",
    "app/frontend/dist/latin-ext.woff2",
    "benchmarks/target/summary.csv",
    "benchmarks/law/summary.csv",
)
PRIVATE = (
    ".env",
    ".env.local",
    ".streamlit/secrets.toml",
    "models/test.bin",
    "data/raw/sample.pdf",
    "data/chunks.jsonl",
    "data/index/docs.faiss",
    "data/other.json",
    "data/pool.json",
    "data/qrels.tsv",
    "results/target/summary.csv",
    "results/rag.json",
    ".venv/Scripts/python.exe",
    "app/frontend/node_modules/lib/x.js",
    "work/log.txt",
    "__pycache__/x.pyc",
    ".pytest_cache/test",
    "credentials.json",
)
SENSITIVE = re.compile(
    rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    rb"(?:gh[pousr]_[A-Za-z0-9]{32,}|github_pat_[A-Za-z0-9_]{40,}|sk-[A-Za-z0-9_-]{32,}|AKIA[A-Z0-9]{16})|"
    rb"""(?im:^\s*(?:api_key|password|secret|access_token)\s*[:=]\s*["']?[a-z0-9._/+~-]{12,})"""
)
LOCAL = re.compile(
    rb"(?i)(?:\b[A-Z]:[\\/](?:users|documents|program files|desktop)[\\/]|/(?:home|Users)/[\w.-]+/)"
)


def git(*args: str, data: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", *args], cwd=ROOT, input=data, stdout=subprocess.PIPE, check=True
    ).stdout


def inspect(path: str, content: bytes) -> list[str]:
    """Return only paths and error classes. Never log secret material."""
    issues = []
    parts = PurePosixPath(path).parts
    if len(content) > 2_000_000:
        issues.append("2 MB üzerinde")
    if {
        ".venv",
        "venv",
        "node_modules",
        "__pycache__",
        ".pytest_cache",
        ".ruff_cache",
        "models",
        "work",
    }.intersection(parts):
        issues.append("yerel klasör")
    if (
        path.startswith(("data/raw/", "data/index/"))
        or path in PRIVATE
        or (parts[-1].startswith(".env") and parts[-1] != ".env.example")
    ):
        issues.append("özel dosya")
    if b"\0" not in content:
        if SENSITIVE.search(content):
            issues.append("olası anahtar")
        if LOCAL.search(content):
            issues.append("yerel mutlak yol")
    return [f"{path} — {issue}" for issue in issues]


def main() -> None:
    paths = set(git("ls-files", "-z").decode().strip("\0").split("\0"))
    errors = [f"Eksik: {p}" for p in REQUIRED if p not in paths]
    ignored = set(
        git("check-ignore", "--no-index", "--stdin", data=("\n".join(PRIVATE) + "\n").encode())
        .decode()
        .splitlines()
    )
    errors.extend(f"Git dışında tutulmalı: {p}" for p in PRIVATE if p not in ignored)
    for p in sorted(paths):
        errors.extend(inspect(p, git("show", ":" + p)))
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Depo denetimi geçti. {len(paths)} dosya, {len(PRIVATE)} dışlama kuralı örneği.")


if __name__ == "__main__":
    main()
