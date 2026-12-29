"""Audit citation format and prepare a separate human review sheet."""

import csv
import json
import re
import statistics

from hybridrag import ROOT, chunks
from hybridrag.generate import NO

r = ROOT / "results"


def run():
    rows = json.loads((r / "rag.json").read_text("utf8"))
    docs = {c.chunk_id: c for c in chunks()}
    valid = 0
    for row in rows:
        refs = [int(x) for x in re.findall(r"\[(\d+)\]", row["answer"])]
        row["sources"] = " | ".join(
            f"[{n}] {docs[c].ref_no} • {docs[c].heading[:52]}" for n, c in enumerate(row["ids"], 1)
        )
        row["valid"] = bool(refs) and all(1 <= x <= len(row["ids"]) for x in refs)
        valid += int(row["valid"])
    print("Geçerli numara:", valid, "Çekimser:", sum(x["answer"] == NO for x in rows))
    print("Medyan ms:", statistics.median(x["generation"] for x in rows if x["answer"] != NO))
    with (r / "atif-kontrol.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    review = r / "insan-kontrol.csv"
    if not review.exists():
        with review.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Soru", "Yanıt doğru mu?", "Atıflar destekliyor mu?", "Açıklama"])
            for x in rows:
                w.writerow([x["question"], "", "", ""])


if __name__ == "__main__":
    run()
