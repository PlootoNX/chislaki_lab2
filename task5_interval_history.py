import json
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "results" / "nonunimodal_results.json"
OUT = ROOT / "plots" / "task5_interval_history.png"

with DATA.open(encoding="utf-8") as file:
    results = json.load(file)

selected = [
    item for item in results
    if item["segment"] == [-2, 2] and item["method"] in {"golden", "fibonacci", "dichotomy"}
]
titles = {
    "golden": "Золотое сечение",
    "fibonacci": "Фибоначчи",
    "dichotomy": "Дихотомия",
}
colors = {
    "golden": "#0072B2",
    "fibonacci": "#009E73",
    "dichotomy": "#D55E00",
}

fig, axes = plt.subplots(3, 2, figsize=(13, 10.8))
for row, item in enumerate(selected):
    method = item["method"]
    history = item["history"]
    iterations = [0] + [record["iteration"] for record in history]
    left = [history[0]["interval_before"][0]] + [record["interval_after"][0] for record in history]
    right = [history[0]["interval_before"][1]] + [record["interval_after"][1] for record in history]
    lengths = [right[i] - left[i] for i in range(len(left))]

    ax = axes[row, 0]
    ax.plot(iterations, left, "o-", color=colors[method], lw=1.8, ms=3.5, label="левый конец")
    ax.plot(iterations, right, "s-", color="#6C757D", lw=1.8, ms=3.5, label="правый конец")
    ax.axhline(1.2, color="#C00000", ls="--", lw=1.2, label="глобальный минимум")
    ax.axhline(-0.8, color="#7030A0", ls=":", lw=1.4, label="локальный минимум")
    ax.set_title(f"{titles[method]}: границы интервала")
    ax.set_xlabel("Итерация")
    ax.set_ylabel("Координата")
    ax.grid(True, alpha=0.25)

    ax = axes[row, 1]
    ax.plot(iterations, lengths, "o-", color=colors[method], lw=1.8, ms=3.5)
    ax.set_yscale("log")
    ax.set_title(f"{titles[method]}: длина интервала")
    ax.set_xlabel("Итерация")
    ax.set_ylabel(r"$L_k$")
    ax.grid(True, which="both", alpha=0.25)

handles, labels = axes[0, 0].get_legend_handles_labels()
fig.suptitle("История интервалов на неунимодальном отрезке [-2, 2]", fontsize=15, fontweight="bold")
fig.tight_layout(rect=[0, 0.075, 1, 0.96])
fig.legend(handles, labels, loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, 0.005))
fig.savefig(OUT, dpi=180, bbox_inches="tight")
plt.close(fig)
print(f"Сохранён график: {OUT}")
