"""Build both indexes after ingesting local files."""

import hashlib

from . import DATA, INDEX, chunks
from .ingest import build
from .sparse import Sparse


def signature():
    return hashlib.sha256((DATA / "chunks.jsonl").read_bytes()).hexdigest()


if __name__ == "__main__":
    build()
    INDEX.mkdir(exist_ok=True)
    docs = chunks()
    sparse = Sparse.build(docs)
    print("BM25:", [a.chunk_id for a in sparse.search("açık rıza", 3)], flush=True)
    from .dense import Dense

    dense = Dense.build(docs)
    (INDEX / "signature").write_text(signature(), "utf8")
    print("Dense:", [a.chunk_id for a in dense.search("patronum maillerimi okuyabilir mi", 5)])
