import json
import sys
from pathlib import Path
from urllib.parse import urljoin

from .sources import ROOT, get, soup


def listing(n, slug, pages, kind):
    for p in range(1, pages + 1):
        name = str(n) + ("" if p == 1 else "_" + str(p)) + ".html"
        get(f"{ROOT}Icerik/{n}/{slug}?page={p}", name)
        for i, node in enumerate(soup(name).select(".members__item")):
            url = urljoin(ROOT, node.a["href"]).replace("http:", "https:")
            title = node.h2.get_text(" ", strip=True)
            date = " ".join(t.text.strip() for t in node.select("p"))
            if "MevzuatNo=" in url:
                url = (
                    "https://www.mevzuat.gov.tr/mevzuatmetin/7.5."
                    + url.split("MevzuatNo=")[1].split("&")[0]
                    + ".pdf"
                )
            fn = f"{kind}{(p - 1) * 10 + i:03d}." + ("pdf" if ".pdf" in url.lower() else "html")
            yield [fn, kind, title, date, url]


def fetch(rows):
    for row in rows:
        name, *_, url = row
        print(name, url[:60], flush=True)
        try:
            get(url, name)
        except Exception as e:
            print("Hata", e, flush=True)


def catalog(kind, rows):
    rows = list(rows)
    Path("data/catalog/" + kind + ".json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return rows


if __name__ == "__main__":
    if "guides" in sys.argv:
        catalog("rehber", listing(2030, "rehberler", 5, "rehber"))
    if "karar" in sys.argv:
        rows = catalog("karar", listing(5406, "kurul-karar-ozetleri", 11, "karar"))
        fetch(rows)
    if "law" in sys.argv:
        for n, slug, pages, kind in [
            (7201, "ilke-kararlari", 2, "ilke"),
            (5257, "yonetmelikler", 1, "yonetmelik"),
            (5258, "tebligler", 1, "teblig"),
        ]:
            fetch(catalog(kind, listing(n, slug, pages, kind)))
