"""Collect genuine candidate pools and record independently timed runs."""

import json

from hybridrag import CFG, DATA, ROOT
from hybridrag.index import signature
from hybridrag.pipeline import Pipeline

RESULTS = ROOT / "results"


def queries() -> list[dict]:
    return list(map(json.loads, (DATA / "queries.jsonl").read_text("utf8").splitlines()))


def make_pool(law: bool = False) -> None:
    """Collect independent timings for all baseline parameter settings."""
    p = Pipeline()
    if law:
        p = p.law_only()
    p.search("kişisel veri", rerank=True)
    methods = [("bm25", False, None), ("dense", False, None)]
    for rerank in [False, True]:
        methods += [("rrf", rerank, None)] + [("weighted", rerank, a) for a in CFG["alphas"]]
    rows = {}
    for q in queries():
        qid = q["query_id"]
        seen = set()
        result = {}
        for mode, rr, a in methods:
            key = mode + (":" + str(a) if a else "") + ("+" if rr else "")
            hits, ms = p.retrieve(q["text"], 10, mode, rr, a or CFG["alpha"])
            ids = [h.chunk_id for h in hits]
            result[key] = {"ids": ids, "ms": ms}
            seen.update(ids)
        seen.update(
            c.chunk_id for c in p.docs.values() if c.doc_type == "kanun" and c.ref_no == q["target"]
        )
        rows[qid] = result
        print(qid, len(seen), round(result["rrf+"]["ms"]["Arama"]), flush=True)
    path = RESULTS / ("law_runs.json" if law else "runs.json")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(
        json.dumps({"signature": signature(), "queries": queries(), "runs": rows}), "utf8"
    )
    tmp.replace(path)


if __name__ == "__main__":
    make_pool()
    from .balanced import run_balanced

    run_balanced()
