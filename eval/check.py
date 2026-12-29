import json

from hybridrag import DATA, chunks
from hybridrag.preprocess import tokens


def check():
    docs = chunks()
    for q in map(json.loads, (DATA / "queries.jsonl").read_text("utf8").splitlines()):
        if q["category"] != "no_overlap":
            continue
        target = " ".join(
            c.passage for c in docs if c.doc_type == "kanun" and c.ref_no == q["target"]
        )
        assert target
        common = set(tokens(q["text"])) & set(tokens(target))
        print(q["query_id"], sorted(common))
        assert not common, "Hedef maddeyle kök kesişimi var."


if __name__ == "__main__":
    check()
