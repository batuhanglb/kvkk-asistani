"""Evaluate saved rankings, keeping test queries separate from weight selection."""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean

from hybridrag import CFG, DATA, Chunk, chunks
from hybridrag.index import signature

from .judgments import complete, read_grades
from .metrics import bootstrap
from .plots import plot
from .pool import RESULTS, make_pool, queries
from .scoring import aggregate, latency, score_at


def save(folder: Path, name: str, rows: list[dict]) -> None:
    """Publish a complete CSV, keeping the previous one until writing finishes."""
    dest = folder / name
    temp = dest.with_suffix(".tmp")
    with temp.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    temp.replace(dest)


def load_runs(file: str, qs: list[dict]) -> dict:
    """Reject stale corpus and changed questions, including split changes."""
    db = json.loads((RESULTS / file).read_text("utf8"))
    if (
        db["signature"] != signature()
        or set(db["runs"]) != {q["query_id"] for q in qs}
        or db.get("queries", qs) != qs
    ):
        raise ValueError("Dizin veya sorular değişmiş. Deneyi yenileyin.")
    return db["runs"]


def target_score(ids: list[str], docs: dict[str, Chunk], gold: str) -> dict:
    """A second passage from the same article earns no extra credit."""
    first = next((c for c in ids if docs[c].doc_type == "kanun" and docs[c].ref_no == gold), None)
    return score_at(ids, {first or "__missing__": 1})


def run(human: bool = False, law: bool = False) -> None:
    """Summarize the fixed test set. Do not mix law-only and human judgments."""
    if law and human:
        raise ValueError("Ayrı deney ayarları seçin.")
    qs = queries()
    test = [q for q in qs if q["split"] == "test"]
    dev = [q for q in qs if q["split"] == "dev"]
    runs = load_runs("law_runs.json" if law else "runs.json", qs)
    if not law:
        extra = load_runs("balanced_runs.json", qs)
        for key in runs:
            runs[key].update(extra[key])
    docs = {d.chunk_id: d for d in chunks()}
    folder = RESULTS / ("law" if law else "human" if human else "target")
    if human:
        grades = read_grades(DATA / "qrels.tsv", set(runs), set(docs))
        pool = json.loads((DATA / "pool.json").read_text("utf8"))
        required = {
            (q, c) for q, methods in runs.items() for row in methods.values() for c in row["ids"]
        }
        qrels = complete(grades, required.union(map(tuple, pool)), set(runs))

    def score(q: dict, key: str) -> dict:
        qid = q["query_id"]
        ids = runs[qid][key]["ids"]
        if human:
            return score_at(ids, qrels[qid])
        return target_score(ids, docs, q["target"])

    folder.mkdir(exist_ok=True)
    tuning = [
        {"alpha": a, "dev": mean(score(q, f"weighted:{a}")["NDCG@10"] for q in dev)}
        for a in CFG["alphas"]
    ]
    save(folder, "alpha.csv", tuning)
    alpha = max(tuning, key=lambda r: (r["dev"], -abs(r["alpha"] - 0.5)))["alpha"]
    chosen = f"weighted:{alpha}"
    methods = {
        "bm25": "BM25",
        "dense": "Dense",
        "rrf": "RRF",
        chosen: f"Ağırlıklı ({alpha})",
        "rrf+": "RRF + CE",
        chosen + "+": "Ağırlıklı + CE",
    }
    pairs = [
        ("rrf", "bm25"),
        ("rrf", "dense"),
        (chosen, "bm25"),
        (chosen, "dense"),
        ("rrf+", "rrf"),
        (chosen + "+", chosen),
    ]
    if not law:
        methods.update({"balanced": "Dengeli", "balanced+": "Dengeli + CE"})
        pairs.extend([("balanced", chosen), ("balanced+", "balanced"), ("balanced+", chosen + "+")])
    rows = []
    detail = []
    scores = {}
    for key, name in methods.items():
        vals = [score(q, key) for q in test]
        scores[key] = [v["NDCG@10"] for v in vals]
        r = {"Yöntem": name}
        for g in ["synonym", "no_overlap", "direct"]:
            r[g] = mean(v["NDCG@10"] for q, v in zip(test, vals) if q["category"] == g)
        times = []
        for q, v in zip(test, vals):
            res = runs[q["query_id"]][key]
            times.append(res["ms"]["Arama"])
            detail.append(
                {
                    "id": q["query_id"],
                    "method": name,
                    "category": q["category"],
                    **{
                        {"MAP@10": "AP@10", "Macro-F1@10": "F1@10", "MRR@10": "RR@10"}.get(
                            metric, metric
                        ): value
                        for metric, value in v.items()
                    },
                    "ms": times[-1],
                    "first": res["ids"][0] if res["ids"] else "",
                }
            )
        rows.append(r | aggregate(vals) | latency(times))
    ci = []
    for a, b in pairs:
        d, lo, hi = bootstrap(scores[a], scores[b])
        ci.append({"A": methods[a], "B": methods[b], "delta": d, "lower": lo, "upper": hi})
    save(folder, "detail.csv", detail)
    save(folder, "bootstrap.csv", ci)
    title = "İnsan değerlendirmesi" if human else "Yalnızca kanun" if law else "Tüm kaynaklar"
    plot(folder, rows, ci, title)
    save(folder, "summary.csv", rows)
    from tabulate import tabulate

    print(tabulate(rows, headers="keys", floatfmt=".4f"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--human", action="store_true")
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("--law", action="store_true")
    a = parser.parse_args()
    try:
        if not a.reuse and not a.human:
            make_pool(a.law)
            if not a.law:
                from .balanced import run_balanced

                run_balanced()
        run(a.human, a.law)
    except (OSError, ValueError, KeyError) as err:
        parser.error(str(err))
