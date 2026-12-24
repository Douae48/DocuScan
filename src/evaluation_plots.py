"""Graphiques du corpus indépendant, à partir des CSV mesurés."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.evaluation import OUTPUT

PURPLE = "#6947ac"
TEAL = "#147970"


def plot_results():
    summary = pd.read_csv(OUTPUT / "metrics.csv", index_col=0)
    confusion = pd.read_csv(OUTPUT / "confusion.csv", index_col=0)
    comparisons = pd.read_csv(OUTPUT / "comparison.csv")
    levels = summary.loc[["S1", "S2", "S3", "S4"]]
    s4 = comparisons[(comparisons.level == "S4") &
                     (comparisons.method != "annotation_humaine")]
    paired = s4.pivot(index="image", columns="method", values="iou").fillna(0)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), layout="constrained")
    ax, rates = axes
    ax.imshow(confusion, cmap="Purples", vmin=0)
    for (i, j), count in np.ndenumerate(confusion.to_numpy()):
        ax.text(j, i, str(count), ha="center", va="center", fontsize=20,
                color="white" if count > confusion.values.max()/2 else "#25213e")
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=confusion.columns,
           yticklabels=confusion.index, xlabel="Prédiction", ylabel="Réalité",
           title="Présence du document · 57 photos")
    x = np.arange(len(levels))
    for offset, values, name, color in [
        (-.19, levels.tp, "Coins détectés", PURPLE),
        (.19, levels.success_rate * levels.n, "Redressements réussis", TEAL)
    ]:
        bars = rates.bar(x+offset, values, width=.38, label=name, color=color)
        rates.bar_label(bars, fmt="%.0f", padding=3)
    rates.set(xticks=x, xticklabels=["S1\nProche", "S2\nOblique", "S3\nDistance", "S4\nDifficile"],
              ylim=(0, 15), yticks=[0, 3, 6, 9, 12], title="Résultats par niveau · 12 photos chacun")
    rates.legend(ncols=2, frameon=False, loc="upper center")
    rates.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT / "detection.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
    y = np.arange(len(paired))
    ax.hlines(y, paired.min(axis=1), paired.max(axis=1), color="#cbc2dd", linewidth=2)
    ax.scatter(paired.automatique, y, color=PURPLE, s=64, label="Automatique")
    ax.scatter(paired.selection_assistee, y, color=TEAL, marker="x", s=58,
               label="Pointage visuel par IA")
    ax.set(yticks=y, yticklabels=paired.index.str[:3], xlim=(0, 1.03),
           xlabel="Intersection sur union (IoU)", title="Localisation sur les 12 vues difficiles (S4)")
    ax.invert_yaxis()
    ax.legend(loc="lower left", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(OUTPUT / "comparison.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    plot_results()
