"""Turkish figures for the two evaluation scopes. All inputs are measured."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(folder: Path, rows: list[dict], ci: list[dict], title: str) -> None:
    """Draw category, uncertainty and latency plots from the same summary rows."""

    def finish(fig, name):
        fig.tight_layout(pad=1.6)
        fig.savefig(folder / name, dpi=165)
        plt.close(fig)

    names = [r["Yöntem"].replace("0.", "0,") for r in rows]
    colors = ["#2559cb", "#008574", "#d08528"]
    with plt.rc_context(
        {
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titleweight": "bold",
            "font.size": 10,
        }
    ):
        pos = np.arange(len(rows))
        fig, ax = plt.subplots(figsize=(10, 5.8))
        for i, (cat, label) in enumerate(
            zip(["synonym", "no_overlap", "direct"], ["Eş anlamlı", "Ortak kök yok", "Doğrudan"])
        ):
            ax.barh(
                pos + (i - 1) * 0.24, [r[cat] for r in rows], 0.22, label=label, color=colors[i]
            )
        ax.set_yticks(pos, names)
        ax.invert_yaxis()
        ax.set_xlim(0, 1.02)
        ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.085))
        ax.set_title(title + "  /  NDCG@10", loc="left", pad=16)
        finish(fig, "ndcg.png")
        fig, ax = plt.subplots(figsize=(10, 5.6))
        ax.axvline(0, c="#7b8494", ls="--", lw=1)
        for i, r in enumerate(ci):
            ax.hlines(i, r["lower"], r["upper"], color=colors[0], lw=2)
            ax.plot(r["delta"], i, "o", c=colors[0])
        ax.set_yticks(range(len(ci)), [(r["A"] + "  −  " + r["B"]).replace("0.", "0,") for r in ci])
        ax.invert_yaxis()
        ax.set_title("NDCG@10 farkı ve %95 güven aralığı", loc="left", pad=18)
        ax.set_xlabel("Eşleştirilmiş bootstrap, 24 test sorusu")
        finish(fig, "farklar.png")
        fig, ax = plt.subplots(figsize=(10, 5.6))
        for i, (key, label) in enumerate([("p50", "Medyan"), ("p95", "95. yüzdelik")]):
            ax.barh(
                pos + (i - 0.5) * 0.34, [r[key] for r in rows], 0.3, label=label, color=colors[i]
            )
        ax.set_yticks(pos, names)
        ax.invert_yaxis()
        ax.legend(frameon=False)
        ax.set_title("Arama süresi (ms), yanıt üretimi hariç", loc="left", pad=14)
        finish(fig, "sureler.png")
