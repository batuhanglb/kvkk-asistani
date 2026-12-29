"""Optional audit file for a person to inspect. No automatic correctness labels."""

import json

from hybridrag import ROOT
from hybridrag.generate import answer
from hybridrag.pipeline import Pipeline, timed

QUESTIONS = [
    "Patronum maillerimi okuyabilir mi?",
    "Parmak iziyle mesai takibi yasal mı?",
    "Açık rıza nedir?",
    "Veri sorumlusuna başvuru kaç gün içinde yanıtlanır?",
    "İlgili kişinin hakları nelerdir?",
    "Kişisel veriler ne zaman silinir?",
    "Veri güvenliğine ilişkin yükümlülükler nelerdir?",
    "Aydınlatma yükümlülüğünde hangi bilgiler yer alır?",
    "Özel nitelikli kişisel veriler nelerdir?",
    "Kira artış oranı ne kadar?",
]
if __name__ == "__main__":
    p = Pipeline()
    out = []
    for q in QUESTIONS:
        hits, stages = p.retrieve(q, 5, "rrf", True, hints=True)
        docs = [p.docs[h.chunk_id] for h in hits]
        a, ms = timed(answer, q, docs)
        print(q, ms, a, flush=True)
        out.append(
            dict(
                question=q,
                answer=a,
                search=stages["Arama"],
                generation=ms,
                ids=[h.chunk_id for h in hits],
            )
        )
        (ROOT / "results/rag.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2), "utf8"
        )
