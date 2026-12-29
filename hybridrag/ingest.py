"""Turn the local snapshot into stable article, section and decision passages."""

import json
import re
from collections import Counter
from dataclasses import asdict
from pathlib import Path

import pymupdf
from bs4 import BeautifulSoup

from . import DATA, Chunk

RAW = DATA / "raw"


def clean(text: str) -> str:
    return " ".join(text.replace("\xad", "").replace("\u200b", "").replace("\ufeff", "").split())


def split(text: str, limit: int = 180) -> list[str]:
    """Prefer sentence and clause boundaries; never drop an overlong clause."""
    words = text.split()
    parts = []
    while len(words) > limit:
        cut = next((i for i in range(limit, limit // 2, -1) if words[i - 1][-1] in ".!?;:"), limit)
        parts.append(" ".join(words[:cut]))
        words = words[cut:]
    if words:
        if parts and len(words) < 30:
            parts[-1] += " " + " ".join(words)
        else:
            parts.append(" ".join(words))
    return parts


def article_lines(text: str):
    lines = [clean(line) for line in text.splitlines() if clean(line)]
    starts = []
    for i, line in enumerate(lines):
        m = re.match(r"^((?:GEÇİCİ |EK )?MADDE)\s*(\d+)\s*[-–—.]", line)
        if not m:
            continue
        ref = m[1].replace("GEÇİCİ", "Geçici").replace("MADDE", "Madde") + " " + m[2]
        h = (
            i - 1
            if i and len(lines[i - 1]) < 145 and not lines[i - 1].endswith((".", ";", ":"))
            else i
        )
        starts.append((h, i, ref))
    for j, (h, i, ref) in enumerate(starts):
        end = starts[j + 1][0] if j + 1 < len(starts) else len(lines)
        body = lines[i:end]
        for pos, row in enumerate(body):
            if row.endswith(" BÖLÜM"):
                body = body[:pos]
                break
        yield ref, lines[h] if h != i else ref, clean(" ".join(body))


def pdftext(page) -> str:
    return re.sub(r"(?<=\w)-\s*\n\s*(?=[a-zçğıöşü])", "", page.get_text())


def guide(doc, title):
    """Identify prominent sections within pages, preserving PDF page references."""
    heading = title
    for p, page in enumerate(doc, 1):
        lines = [clean(s) for s in pdftext(page).splitlines()]
        lines = [
            s
            for s in lines
            if s
            and not re.fullmatch(r"[\d |./-]+", s)
            and not re.search(r"\d+\s*\||\|\s*\d+", s)
            and s.casefold() != title.casefold()
        ]
        if (
            len(" ".join(lines).split()) < 32
            or "...." in " ".join(lines)
            or (p < 6 and any("ISBN" in s or "İÇİNDEKİLER" in s or "Yayın" in s for s in lines))
        ):
            continue
        if any(
            x in " ".join(lines)
            for x in ("bireysel kullanım dışında", "Nasuh Akar Mah.", "ISBN", "İÇİNDEKİLER")
        ):
            continue
        buf = []
        for s in lines:
            if len(s) < 95 and (
                s.isupper()
                and len(s) > 6
                or re.match(r"^\d+(?:\.\d+)*[.)]\s+[A-ZÇİĞŞÜÖ]", s)
                and not s.endswith(".")
            ):
                if buf:
                    yield f"PDF s. {p}", heading, clean(" ".join(buf))
                    heading = s
                else:
                    heading = (
                        s
                        if heading == title or not heading.isupper() or len(heading) > 80
                        else heading + " " + s
                    )
                buf = []
            else:
                buf.append(s)
        if buf:
            yield f"PDF s. {p}", heading, clean(" ".join(buf))


def html(path: Path) -> str:
    soup = BeautifulSoup(path.read_bytes(), "html.parser")
    root = soup.select_one(".news__detail-article") or soup.body
    if not root:
        return ""
    if soup.select_one("p.Metin"):
        return "\n".join(clean(p.get_text()) for p in root.select("p") if clean(p.get_text()))
    for tag in root.select("table,h1,h2,h3,script,style"):
        if tag.name != "table" or "Karar No" in tag.get_text(" ", strip=True):
            tag.decompose()
    for node in root.select("br,p,li,div"):
        node.insert_after("\n")
    return "\n".join(clean(line) for line in root.get_text().splitlines() if clean(line))


def parse(row):
    name, kind, title, date, url = row
    title = clean(title.removeprefix("Yeni - "))
    f = RAW / name
    if not f.exists():
        return
    if f.suffix == ".pdf":
        with pymupdf.open(f) as doc:
            if kind == "rehber":
                d = doc.metadata.get("creationDate", "")[2:10]
                date = f"{d[6:]}.{d[4:6]}.{d[:4]} (PDF)" if len(d) == 8 else "Tarihsiz"
                sections = list(guide(doc, title))
            else:
                text = "\n".join(pdftext(p) for p in doc if kind != "kanun" or p.number < 19)
                sections = list(article_lines(text))
    else:
        text = html(f)
        if (
            not date
            and kind in ("ilke", "karar")
            and not re.search(r"\d{1,2}[./-]\d{1,2}[./-]20\d\d", title)
        ):
            found = re.search(
                r"Yayınlanma Tarihi:\s*([^,]{5,24}),",
                BeautifulSoup(f.read_bytes(), "html.parser").get_text(" ", strip=True),
            )
            if found:
                date = found[1] + " (yayın)"
        if kind in ["yonetmelik", "teblig"]:
            sections = list(article_lines(text))
        else:
            no = re.findall(r"\b20\d\d\s*/\s*\d{1,5}\b", title)
            dt = re.search(r"\d{1,2}[./-]\d{1,2}[./-]20\d\d", title)
            if dt:
                date = dt[0].replace("/", ".").replace("-", ".")
            ref = (
                no[-1].replace(" ", "") if no else url.rstrip("/").split("/")[-1].replace("-", "/")
            )
            head = re.split(
                r"(?i)hakkında kişisel verileri koruma kurul|kişisel verileri koruma kurulunun| • ",
                title,
            )[0].strip(' “"”')
            sections = [(ref, head or title, text)]
    for i, (ref, head, body) in enumerate(sections):
        if kind == "rehber" and len(body.split()) < 12:
            continue
        if not body:
            continue
        if kind == "kanun":
            head = re.sub(r"(?<=[a-zçğıöşü])\d+$", "", head)
        link = url + ("#page=" + ref.split()[-1] if kind == "rehber" else "")
        for j, part in enumerate(
            split(body, 360 if kind in ("kanun", "teblig", "yonetmelik") else 155)
        ):
            yield Chunk(
                f"{f.stem}-{i:03}-{j:02}", kind, title, ref, head, part, date or "Tarihsiz", link
            )


def build():
    """Index the immutable download list plus explicitly imported local additions."""
    rows = json.loads((DATA / "manifest.json").read_text("utf8"))
    extra = DATA / "other.json"
    if extra.is_file():
        rows.extend(json.loads(extra.read_text("utf8")))
    missing = [row[0] for row in rows if not (RAW / row[0]).is_file()]
    if missing:
        raise FileNotFoundError(
            "Önce python -m scripts.restore çalıştırın. Eksik dosya: " + ", ".join(missing)
        )
    items = []
    seen = set()
    refs = set()
    used = []
    for row in rows:
        if row[-1] in seen:
            continue
        parts = list(parse(row))
        if not parts:
            raise ValueError(
                f"{row[0]} ayrıştırılamadı. İndirilen dosyanın içeriğini kontrol edin."
            )
        if row[1] in ("ilke", "karar"):
            k = (row[1], parts[0].ref_no)
            if k in refs:
                continue
            refs.add(k)
        seen.add(row[-1])
        used.append(row)
        items.extend(parts)
    assert len({s.chunk_id for s in items}) == len(items)
    assert len({s.ref_no for s in items if s.doc_type == "kanun"}) == 36
    assert all(len(c.text.split()) <= 400 for c in items)
    (DATA / "chunks.jsonl").write_text(
        "".join(json.dumps(asdict(c), ensure_ascii=False) + "\n" for c in items), "utf8"
    )
    (DATA / "indexed.json").write_text(json.dumps(used, ensure_ascii=False, indent=2), "utf8")
    print(len(used), Counter(r[1] for r in used), len(items), Counter(c.doc_type for c in items))


if __name__ == "__main__":
    build()
