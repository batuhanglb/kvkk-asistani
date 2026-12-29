"""Prepare a clean checkout or repair a partial installation from the project root."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search-only", action="store_true", help="Skip Ollama and Qwen downloads")
    args = parser.parse_args()
    if sys.platform != "win32" and not args.search_only:
        parser.error(
            "Yerleşik Ollama paketi Windows x64 içindir. Arama için --search-only kullanın."
        )
    tasks = [
        ("scripts.restore", []),
        ("scripts.models_setup", ["--search-only"] if args.search_only else []),
        ("hybridrag.index", []),
    ]
    for i, (module, flags) in enumerate(tasks, 1):
        print(f"[{i}/{len(tasks)}] {module}", flush=True)
        completed = subprocess.run([sys.executable, "-m", module, *flags], cwd=ROOT)
        if completed.returncode:
            raise SystemExit(f"{module} başarısız. Sorunu giderip aynı komutu tekrar çalıştırın.")
    print("Hazır. Uygulamayı python start.py ile açabilirsiniz.")


if __name__ == "__main__":
    main()
