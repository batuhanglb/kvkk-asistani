"""Download public material serially, with a local cache and TLS verification."""

import subprocess
import time
from pathlib import Path

from bs4 import BeautifulSoup

ROOT = "https://www.kvkk.gov.tr/"


def get(url, name):
    file = Path("data/raw") / name
    file.parent.mkdir(parents=True, exist_ok=True)
    if not file.is_file() or not file.stat().st_size:
        time.sleep(1.25)
        tmp = file.with_suffix(".part")
        subprocess.run(
            [
                "curl",
                "--proto",
                "=https",
                "-fsSL",
                "--max-time",
                "45",
                "--retry",
                "2",
                "--retry-all-errors",
                "--proto-redir",
                "=https",
                url,
                "-o",
                str(tmp),
            ],
            check=True,
        )
        if not tmp.stat().st_size:
            raise ValueError("Boş dosya")
        tmp.replace(file)
    return file


def soup(name):
    return BeautifulSoup((Path("data/raw") / name).read_bytes(), "html.parser")


if __name__ == "__main__":
    for url in [
        "5406/kurul-karar-ozetleri",
        "2030/rehberler",
        "5257/yonetmelikler",
        "5258/tebligler",
        "7201/ilke-kararlari",
    ]:
        get(ROOT + "Icerik/" + url, url[:4] + ".html")
    get("https://www.mevzuat.gov.tr/mevzuatmetin/1.5.6698.pdf", "6698.pdf")
