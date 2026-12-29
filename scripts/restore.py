"""Rebuild the selected corpus or fetch a small official-link CSV."""

import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

from .sources import get


def check(url):
    p = urlparse(url)
    return p.scheme == "https" and p.hostname in [
        "www.kvkk.gov.tr",
        "kvkk.gov.tr",
        "ceyhansolsahil.gov.tr",
        "www.resmigazete.gov.tr",
        "www.mevzuat.gov.tr",
    ]


def restore():
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    missing = []
    rows = json.loads(Path("data/manifest.json").read_text("utf8"))
    for pos, (name, kind, title, date, url) in enumerate(rows, 1):
        print(f"[{pos}/{len(rows)}] {name}", flush=True)
        if not check(url) or Path(name).name != name:
            raise ValueError(name)
        try:
            get(url, name)
        except Exception:
            missing.append(name)
    if missing:
        raise SystemExit("Eksik dosyalar, tekrar deneyin: " + ", ".join(missing))


def from_csv(path, limit=15):
    """Accept KVKK Otomat or similarly structured CSVs. Inspect official links only."""
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    extra = Path("data/other.json")
    rows = json.loads(extra.read_text("utf8")) if extra.exists() else []
    seen = {r[-1] for r in rows}
    with open(path, encoding="utf-8-sig", newline="") as f:
        dialect = csv.Sniffer().sniff(f.read(4096), delimiters=",;\t")
        f.seek(0)
        for row in csv.DictReader(f, dialect=dialect):
            fields = [str(x or "").strip() for x in row.values()]
            url = next(
                (
                    x
                    for x in fields
                    if re.match(r"https://(?:www\.)?kvkk\.gov\.tr/Icerik/\d+/", x, re.I)
                ),
                None,
            )
            if not url or url in seen:
                continue
            no = next(
                (x for x in fields if re.fullmatch(r"20\d\d/\d+", x)),
                url.rstrip("/").split("/")[-1],
            )
            dt = next((x for x in fields if re.fullmatch(r"[\d./-]{8,10}", x) and x != no), "")
            title = max(
                (x for x in fields if not x.startswith("http")), key=len, default="Karar özeti"
            )
            name = "csv" + hashlib.sha256(url.encode()).hexdigest()[:12] + ".html"
            get(url, name)
            seen.add(url)
            rows.append([name, "karar", title + " • " + no, dt, url])
            extra.write_text(json.dumps(rows, ensure_ascii=False, indent=2), "utf8")
            limit -= 1
            if limit < 1:
                break


if __name__ == "__main__":
    if len(sys.argv) > 1:
        from_csv(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 15)
    else:
        restore()
