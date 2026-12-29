"""Server-side adapters for grounded search, experiment charts and single-reviewer grading."""

import csv
import json
import logging
import math
from base64 import b64encode
from dataclasses import asdict
from pathlib import Path
from threading import RLock

import streamlit as st

from eval.judgments import read_grades
from eval.pool import queries
from hybridrag import CFG, DATA, ROOT, chunks
from hybridrag.generate import NO, answer
from hybridrag.pipeline import Pipeline, expand, timed, validate

STATIC = Path(__file__).parent / "frontend" / "dist"
log = logging.getLogger(__name__)


@st.cache_resource(show_spinner=False)
def engine() -> Pipeline:
    return Pipeline()


@st.cache_resource(show_spinner=False)
def statute() -> Pipeline:
    return engine().law_only()


@st.cache_data(show_spinner=False)
def library(stamp: int) -> dict:
    """List only indexed documents. Keep full text in Python until requested."""
    docs = {}
    all_chunks = chunks()
    for c in all_chunks:
        key = c.source_url.partition("#")[0]
        if key not in docs:
            docs[key] = dict(
                kind=c.doc_type,
                title=c.doc_title,
                date=c.date,
                url=key,
                ref=c.ref_no if c.doc_type in ("karar", "ilke") else "",
                count=0,
            )
        docs[key]["count"] += 1
    return dict(count=len(all_chunks), documents=list(docs.values()))


def experiments() -> dict:
    out = {}
    for name in ["target", "law", "human"]:
        path = ROOT / "results" / name / "summary.csv"
        if name == "human" and path.is_file():
            inputs = [
                DATA / "qrels.tsv",
                DATA / "pool.json",
                DATA / "queries.jsonl",
                ROOT / "results" / "balanced_runs.json",
            ]
            if any(
                not f.is_file() or f.stat().st_mtime_ns > path.stat().st_mtime_ns for f in inputs
            ):
                continue
        if name != "human" and not path.is_file():
            path = ROOT / "benchmarks" / name / "summary.csv"
        if not path.is_file():
            continue
        try:
            content = path.read_text("utf-8-sig")
            rows = list(csv.DictReader(content.splitlines()))
            fields = ["synonym", "no_overlap", "direct", "NDCG@10", "Recall@10", "MRR@10", "ms"]
            if rows and all(
                r["Yöntem"] and all(math.isfinite(float(r[k])) for k in fields) for r in rows
            ):
                intervals = path.with_name("bootstrap.csv")
                ci = intervals.read_text("utf-8-sig") if intervals.exists() else ""
                if any(
                    not math.isfinite(float(r[k]))
                    for r in csv.DictReader(ci.splitlines())
                    for k in ("lower", "upper", "delta")
                ):
                    continue
                out[name] = dict(
                    rows=rows,
                    csv=content,
                    intervals=list(csv.DictReader(ci.splitlines())),
                    intervalCsv=ci,
                )
        except (OSError, ValueError, KeyError, TypeError, csv.Error):
            log.warning("Unreadable experiment output: %s", name)
    return out


def retrieve(p: Pipeline, question: str, **options) -> dict:
    hits, ms = p.retrieve(question, 5, **options)
    items = [asdict(p.docs[hit.chunk_id]) | asdict(hit) for hit in hits]
    return dict(hits=items, ms=ms)


def dispatch(event: dict, state) -> dict:
    """Only a server-side result can become a prompt for the local model."""
    action = event["action"]
    if action == "generate":
        prior = state.get("grounding")
        if not prior or event.get("id") != prior["id"]:
            raise ValueError("Bu arama artık etkin değil. Soruyu yeniden arayın.")
        docs = [engine().docs[key] for key in prior["keys"]]
        content, elapsed = timed(answer, prior["q"], docs)
        return dict(answer=content, elapsed=elapsed, abstained=content == NO)
    q = validate(str(event.get("q", "")))
    if action == "compare":
        return dict(groups=[retrieve(engine(), q, mode=m) for m in ["bm25", "dense", "rrf"]])
    if action != "search":
        raise ValueError("Geçersiz işlem.")
    opts = event["options"]
    hints = bool(opts["hints"])
    result = retrieve(
        statute() if opts["law"] else engine(),
        q,
        mode=opts["mode"],
        rerank=bool(opts["rerank"]),
        alpha=float(opts["alpha"]),
        hints=hints,
    )
    state["grounding"] = dict(id=event["id"], q=q, keys=[h["chunk_id"] for h in result["hits"]])
    return result | dict(added=expand(q)[len(q) :].strip() if hints else "")


@st.cache_resource(show_spinner=False)
def review_source(stamp: int, pool_stamp: int):
    return (
        {d.chunk_id: d for d in chunks()},
        json.loads((DATA / "pool.json").read_text("utf8")),
        {q["query_id"]: q["text"] for q in queries()},
    )


@st.cache_resource(show_spinner=False)
def review_lock():
    """Serialize local review edits across browser tabs."""
    return RLock()


def review_data(event: dict | None, file: Path = DATA / "qrels.tsv") -> dict:
    with review_lock():
        return _review_data(event, file)


def _review_data(event: dict | None, file: Path = DATA / "qrels.tsv") -> dict:
    """Preserve the original single-reviewer TSV format and atomic save."""
    if not (DATA / "pool.json").is_file():
        return dict(error="Aday havuzu hazır değil. Önce scripts/windows/DENEY.cmd çalıştırın.")
    docs, pool, qq = review_source(
        (DATA / "chunks.jsonl").stat().st_mtime_ns, (DATA / "pool.json").stat().st_mtime_ns
    )
    graded = read_grades(file, set(qq), set(docs))
    if event and event["action"] == "grade" and "previous" in event:
        if graded.get((event["q"], event["c"])) != event["previous"]:
            raise ValueError("Puan başka bir sekmede değişti. Sayfayı yenileyin.")
    if event and event["action"] == "grade":
        q, c, grade = event["q"], event["c"], event["grade"]
        if q not in qq or c not in docs or type(grade) is not int or grade not in (0, 1, 2):
            raise ValueError("Soru, kaynak veya puan geçersiz.")
        graded[q, c] = grade
        tmp = file.with_suffix(".tmp")
        tmp.write_text("".join(f"{q}\t{c}\t{g}\n" for (q, c), g in graded.items()), "utf8")
        tmp.replace(file)
    left = [(q, c) for q, c in pool if (q, c) not in graded]
    selected = left[0] if left else None
    if event and event["action"] == "skip" and len(left) > 1:
        current = event["q"], event["c"]
        if current in left:
            selected = left[(left.index(current) + 1) % len(left)]
    counts = {qid: [0, 0] for qid in qq}
    for qid, cid in pool:
        counts[qid][1] += 1
        counts[qid][0] += int((qid, cid) in graded)
    if event and event["action"] == "resume":
        selected = next((pair for pair in left if pair[0] == event["q"]), selected)
    if event and event["action"] == "grade":
        selected = next((pair for pair in left if pair[0] == event["q"]), selected)
    if event and event["action"] == "select":
        selected = event["q"], event["c"]
    result = dict(
        total=len(pool),
        done=len(pool) - len(left),
        questions=qq,
        progress=counts,
        missingPositive=sorted(set(qq) - {qid for (qid, cid), g in graded.items() if g > 0}),
        choices=[[k, v.label[:95]] for k, v in docs.items()],
    )
    if selected:
        q, c = selected
        result["current"] = dict(q=q, doc=asdict(docs[c]), grade=graded.get((q, c)))
    if event and event["action"] == "evaluate":
        if left or result["missingPositive"] or file != DATA / "qrels.tsv":
            raise ValueError("Değerlendirme için önce tüm adayları puanlayın.")
        from eval.run_eval import run as evaluate

        evaluate(human=True)
        result["computed"] = True
    return result


@st.cache_data(show_spinner=False)
def assets(assets_version: int) -> tuple[str, str, str]:
    fonts = ""
    for suffix, ranges in [
        ("latin", "U+0000-00FF,U+2000-206F,U+20AC,U+2122,U+2190-21FF"),
        ("latin-ext", "U+0100-024F,U+1E00-1EFF,U+20A0-20AB,U+20AD-20C0"),
    ]:
        raw = b64encode((STATIC / f"{suffix}.woff2").read_bytes()).decode()
        fonts += (
            f'@font-face{{font-family:InterKV;src:url(data:font/woff2;base64,{raw}) format("woff2");'
            f"font-weight:100 900;font-display:swap;unicode-range:{ranges};}}"
        )
    return fonts, (STATIC / "ui.css").read_text("utf8"), (STATIC / "ui.js").read_text("utf8")


def receive() -> None:
    st.session_state["next_event"] = st.session_state["kvkk"].get("event")


def run(review: bool = False) -> None:
    st.set_page_config(
        page_title="KVKK Asistanı" if not review else "KVKK • Kör puanlama",
        page_icon=":material/account_balance:",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    fonts, css, js = assets(max((STATIC / name).stat().st_mtime_ns for name in ("ui.js", "ui.css")))
    st.html(
        "<style>"
        + fonts
        + """
    header[data-testid="stHeader"], #MainMenu, footer {display:none}
    [data-testid="stMainBlockContainer"] {padding:0;max-width:none}
    [data-testid="stVerticalBlock"] {gap:0}
    [data-testid="stElementContainer"]:has([data-testid="stHtml"]) {display:none}
    [data-stale="true"],[data-stale="true"] * {opacity:1!important;filter:none!important}
    body,.stApp {background:white}
    </style>"""
    )
    component = st.components.v2.component("kvkk_portal", css=css, js=js)
    state = st.session_state
    event = state.pop("next_event", None)
    data = dict(review=review, alpha=CFG["alpha"])
    try:
        if review:
            data["label"] = review_data(event)
        else:
            data["experiments"] = experiments()
            data.update(library((DATA / "chunks.jsonl").stat().st_mtime_ns))
            if event:
                data["result"] = dispatch(event, state)
    except (RuntimeError, ValueError) as err:
        data["error"] = (
            str(err)
            if isinstance(err, ValueError) or str(err).startswith("Yerel model")
            else "Model yüklenemedi. Yerel model dosyalarını kontrol edin."
        )
    except (OSError, KeyError, TypeError, IndexError, ImportError) as err:
        log.warning("UI request failed: %s", type(err).__name__)
        data["error"] = (
            "Puanlama verileri okunamadı veya kaydedilemedi. Dosya erişimini kontrol edin."
            if review
            else "Yerel dizin yüklenemedi. scripts/windows/INDEKSLE.cmd çalıştırıp tekrar deneyin."
        )
    if event:
        data.update(action=event.get("action"), id=event.get("id"))
    component(key="kvkk", data=data, on_event_change=receive)
