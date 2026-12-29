"""Run a separate all-source experiment without overwriting baseline rankings."""

import json
import random

from hybridrag import CFG, DATA
from hybridrag.index import signature
from hybridrag.pipeline import Pipeline

from .pool import RESULTS, queries


def run_balanced() -> None:
    """Measure both variants on all questions and extend the blind pool."""
    db = json.loads((RESULTS / "runs.json").read_text("utf8"))
    if db["signature"] != signature():
        raise ValueError("Önce temel deneyi çalıştırın.")
    p = Pipeline()
    p.search("kişisel veri", mode="balanced", rerank=True)
    runs = {}
    rng = random.Random(CFG["seed"])
    pool = []
    for q in queries():
        key = q["query_id"]
        runs[key] = {}
        for rr in (False, True):
            hits, ms = p.retrieve(q["text"], 10, "balanced", rr)
            runs[key]["balanced" + ("+" if rr else "")] = dict(
                ids=[h.chunk_id for h in hits], ms=ms
            )
        ids = {cid for row in (db["runs"][key] | runs[key]).values() for cid in row["ids"]}
        ids.update(
            c.chunk_id for c in p.docs.values() if c.doc_type == "kanun" and c.ref_no == q["target"]
        )
        ids = sorted(ids)
        rng.shuffle(ids)
        pool.extend([[key, c] for c in ids])
        print(key, len(pool), ms, flush=True)
    for dest, data in [
        (RESULTS / "balanced_runs.json", dict(signature=signature(), queries=queries(), runs=runs)),
        (DATA / "pool.json", pool),
    ]:
        tmp = dest.with_suffix(".tmp")
        tmp.write_text(json.dumps(data), "utf8")
        tmp.replace(dest)


if __name__ == "__main__":
    run_balanced()
