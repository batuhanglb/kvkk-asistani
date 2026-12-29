"""Fetch verified, local model files. No system installation."""

import argparse
import concurrent.futures
import hashlib
import json
import time
import zipfile
from pathlib import Path

import requests


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1048576), b""):
            h.update(b)
    return h.hexdigest()


def download(url, path, sha=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and (not sha or sha256_file(path) == sha):
        return
    tmp = path.with_suffix(path.suffix + ".part")
    for i in range(4):
        try:
            h = hashlib.sha256()
            with requests.get(url, stream=True, timeout=120) as r, tmp.open("wb") as f:
                r.raise_for_status()
                for block in r.iter_content(1024 * 256):
                    f.write(block)
                    h.update(block)
            if sha and h.hexdigest() != sha:
                raise ValueError("Dosya doğrulanamadı")
            tmp.replace(path)
            print(path, flush=True)
            return
        except Exception as e:
            print(str(e)[:130], path, flush=True)
            if i == 3:
                raise
            time.sleep(3)


LOCK = json.loads(Path(__file__).with_name("models.lock.json").read_text("utf8"))


def hf(folder: str) -> None:
    """Pin tokenizer, pooling configuration and weights to one repository revision."""
    spec = LOCK[folder]
    for name, sha in spec["files"].items():
        url = f"https://huggingface.co/{spec['repo']}/resolve/{spec['version']}/{name}"
        download(url, Path("models") / folder / name, sha)


def runtime_ready() -> bool:
    """Verify the executable and its supporting libraries, also on resumed installs."""
    root = Path("models/runtime")
    return all(
        (root / file).is_file() and sha256_file(root / file) == sha
        for file, sha in LOCK["runtime"]["files"].items()
    )


def ollama() -> None:
    if runtime_ready():
        return
    spec = LOCK["runtime"]
    archive = Path("models/ollama.zip")
    download(spec["url"], archive, spec["sha256"])
    with zipfile.ZipFile(archive) as z:
        z.extractall("models/runtime")
    if not runtime_ready():
        raise ValueError("Ollama dosyaları doğrulanamadı.")
    archive.unlink()


def qwen() -> None:
    """Validate all model layers against the pinned registry manifest."""
    spec = LOCK["qwen"]
    dest = Path("models/ollama/manifests/registry.ollama.ai/library/qwen3.5/4b")
    download(spec["url"] + "manifests/4b", dest, spec["sha256"])
    m = json.loads(dest.read_bytes())
    for layer in [m["config"], *m["layers"]]:
        digest = layer["digest"]
        download(
            spec["url"] + "blobs/" + digest,
            Path("models/ollama/blobs") / digest.replace(":", "-"),
            digest[7:],
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--search-only", action="store_true")
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        tasks = [pool.submit(hf, key) for key in ("e5", "cross")]
        if not args.search_only:
            tasks.extend([pool.submit(ollama), pool.submit(qwen)])
        for task in tasks:
            task.result()
    print("Model dosyaları doğrulandı.", flush=True)


if __name__ == "__main__":
    main()
