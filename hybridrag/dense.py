"""Normalized E5 embeddings and exact FAISS inner products."""

import hashlib
import json
import warnings

import faiss
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

from . import CFG, INDEX, ROOT, SearchResult

torch.set_num_threads(CFG["threads"])


def encoder():
    model = SentenceTransformer(str(ROOT / CFG["embedding"]), device="cpu", local_files_only=True)
    model.max_seq_length = CFG["max_length"]
    return model


class Dense:
    def __init__(self, model, index, ids):
        self.model, self.index, self.ids = model, index, ids

    @classmethod
    def build(cls, docs):
        model = encoder()
        ids = [c.chunk_id for c in docs]
        passages = ["passage: " + c.passage for c in docs]
        lens = [
            len(a) for a in model.tokenizer(passages, truncation=False, verbose=False)["input_ids"]
        ]
        n = sum(length > model.max_seq_length for length in lens)
        if n:
            warnings.warn(
                f"{n} parça {model.max_seq_length} token sınırını aştı. Vektör için sonları kısaltıldı."
            )
        keys = [
            hashlib.sha256(
                (CFG["embedding_id"] + str(model.max_seq_length) + s).encode()
            ).hexdigest()
            for s in passages
        ]
        cache = INDEX / "cache.npz"
        vectors = {}
        if cache.exists():
            with np.load(cache, allow_pickle=False) as old:
                vectors.update(zip(old["keys"], old["vec"]))
        todo = sorted([i for i, key in enumerate(keys) if key not in vectors], key=lens.__getitem__)
        for start in range(0, len(todo), 96):
            ix = todo[start : start + 96]
            emb = model.encode(
                [passages[i] for i in ix],
                normalize_embeddings=True,
                batch_size=CFG["batch_size"],
                show_progress_bar=False,
            )
            vectors.update((keys[i], e) for i, e in zip(ix, emb))
            print("Vektörler", start + len(ix), "/", len(todo), flush=True)
            np.savez(cache, keys=list(vectors), vec=list(vectors.values()))
        x = np.stack([vectors[key] for key in keys]).astype("float32")
        index = faiss.IndexFlatIP(x.shape[1])
        index.add(x)
        (INDEX / "docs.faiss").write_bytes(faiss.serialize_index(index).tobytes())
        (INDEX / "ids.json").write_text(json.dumps(ids), "utf8")
        (INDEX / "limits.json").write_text(
            json.dumps({"truncated": n, "max_length": model.max_seq_length}), "utf8"
        )
        return cls(model, index, ids)

    @classmethod
    def load(cls):
        index = faiss.deserialize_index(
            np.frombuffer((INDEX / "docs.faiss").read_bytes(), dtype=np.uint8)
        )
        ids = json.loads((INDEX / "ids.json").read_text("utf8"))
        if len(ids) != index.ntotal or len(set(ids)) != len(ids):
            raise ValueError("FAISS satırları ile parça kimlikleri uyuşmuyor. İndeksi yenileyin.")
        return cls(encoder(), index, ids)

    def search(self, query: str, k: int = 10) -> list[SearchResult]:
        x = self.model.encode(
            ["query: " + query], normalize_embeddings=True, show_progress_bar=False
        )
        scores, indices = self.index.search(x, min(k, len(self.ids)))
        return [
            SearchResult(self.ids[i], float(s), r, "dense")
            for r, (i, s) in enumerate(zip(indices[0], scores[0]), 1)
        ]
