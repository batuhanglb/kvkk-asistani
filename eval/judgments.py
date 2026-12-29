"""Validate independent relevance judgments before computing human scores."""

import csv
from pathlib import Path


def read_grades(path: Path, questions: set[str], documents: set[str]) -> dict[tuple[str, str], int]:
    """Reject unknown, duplicated and out-of-range judgments."""
    grades = {}
    if not path.exists():
        return grades
    with path.open(encoding="utf-8-sig", newline="") as fp:
        for i, row in enumerate(csv.reader(fp, delimiter="\t"), 1):
            if len(row) != 3:
                raise ValueError(f"Puan dosyasında {i}. satır bozuk.")
            q, c, g = row
            if (
                q not in questions
                or c not in documents
                or (q, c) in grades
                or g not in ("0", "1", "2")
            ):
                raise ValueError(f"Puan dosyasında {i}. satır geçersiz veya yineleniyor.")
            grades[q, c] = int(g)
    return grades


def complete(grades: dict, pool: list, questions: set[str]) -> dict:
    """Require coverage and at least one positive per query, including manual additions."""
    missing = sum((q, c) not in grades for q, c in pool)
    if missing:
        raise ValueError(
            f"Kör puanlamada {missing} çift eksik. scripts/windows/ETIKETLE.cmd ile devam edin."
        )
    qrels = {q: {} for q in questions}
    for (q, c), grade in grades.items():
        qrels[q][c] = grade
    empty = [q for q, labels in qrels.items() if not any(labels.values())]
    if empty:
        raise ValueError("İlgili belge bulunmayan soruları inceleyin: " + ", ".join(sorted(empty)))
    return qrels
