"""Turkish case folding, stop words and suffix handling."""

import re
import threading
import unicodedata
from functools import lru_cache

import snowballstemmer

from . import CFG

STOP = set(
    "ve veya ile bir da de mi mı mu mü için ne nasıl bu şu o ben bana beni benim biz hangi kadar ki ya var nedir olarak gibi ancak diye en sadece daha ise hem söz konusu her tarafından ilgili ait göre olup olmak neyi".split()
)
local = threading.local()


def lower(s: str) -> str:
    return unicodedata.normalize("NFC", s).translate(str.maketrans("İI", "iı")).lower()


@lru_cache(maxsize=80000)
def stemmer(x: str) -> str:
    if not hasattr(local, "stemmer"):
        local.stemmer = snowballstemmer.stemmer("turkish")
    return local.stemmer.stemWord(x) if len(x) > 3 else x


def tokens(s: str, method: str = CFG["bm25"]["stem"]) -> list[str]:
    return [
        stemmer(t) if method == "snowball" else t[:5]
        for t in re.findall(r"[a-zçğıöşüâîû0-9]+", lower(s))
        if t not in STOP and (len(t) > 1 or t.isdigit())
    ]
