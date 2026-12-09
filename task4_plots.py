from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PLOTS = ROOT / "plots"
PLOTS.mkdir(exist_ok=True)

COLORS = {
    "grid": "#4b5563",
    "dichotomy": "#d55e00",
    "golden": "#0072b2",
    "fibonacci": "#009e73",
}
LABELS = {
    "grid": "Сетка",
    "dichotomy": "Дихотомия",
    "golden": "Золотое сечение",
    "fibonacci": "Фибоначчи",
}
MARKERS = {
    "grid": "s",
    "dichotomy": "D",
    "golden": "o",
    "fibonacci": "^",
}
SEQUENTIAL = ["dichotomy", "golden", "fibonacci"]
EPS_VALUES = [1e-2, 1e-4, 1e-6]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "legend.fontsize": 10,
    "figure.titlesize": 16,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, name):
    fig.savefig(PLOTS / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_methods(ax, frame, x, y, methods=SEQUENTIAL, zero_floor=None):
    for method in methods:
        data = frame[frame["method"] == method].dropna(subset=[x, y]).sort_values(x)
        if data.empty:
            continue
        values = data[y].to_numpy(copy=True)
        zeros = values <= 0
        if zero_floor is not None:
            values[zeros] = zero_floor
        ax.plot(
            data[x], values,
            color=COLORS[method], marker=MARKERS[method],
            markersize=6, linewidth=2, label=LABELS[method],
        )
        if zero_floor is not None and zeros.any():
            ax.scatter(
                data[x].to_numpy()[zeros], values[zeros],
                s=75, marker=MARKERS[method], facecolors="white",
                edgecolors=COLORS[method], linewidths=1.8, zorder=5,
            )


def common_legend(fig, axes, ncol=3):
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=ncol, frameon=False)


def plot_costs():
    df = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8))

    sequential = df[(df["function"] == "f3") & (df["method"] != "grid")]
    draw_methods(axes[0], sequential, "eps", "Nf")
    axes[0].set_xscale("log")
    axes[0].invert_xaxis()
    axes[0].set_xticks(EPS_VALUES, [r"$10^{-2}$", r"$10^{-4}$", r"$10^{-6}$"])
    axes[0].set_ylim(0, 50)
    axes[0].set_yticks([0, 10, 20, 30, 40, 50])
    axes[0].set_title("Последовательные методы")
    axes[0].set_xlabel(r"Точность $\varepsilon$")
    axes[0].set_ylabel(r"Число обращений $N_f$")
    axes[0].legend(frameon=False, loc="lower right")

    grid = df[df["method"] == "grid"].drop_duplicates("eps").sort_values("eps")
    axes[1].plot(
        grid["eps"], grid["theoretical_nodes"],
        color=COLORS["grid"], marker="s", markersize=6, linewidth=2,
        label="Теоретическое число узлов",
    )
    limit = grid[grid["stop_reason"] == "limit"].iloc[0]
    axes[1].scatter(
        limit["eps"], limit["theoretical_nodes"], s=90,
        facecolors="white", edgecolors="#b91c1c", linewidths=2, zorder=5,
    )
    axes[1].annotate(
        "превышен лимит $10^5$",
        (limit["eps"], limit["theoretical_nodes"]),
        xytext=(30, -35), textcoords="offset points",
        arrowprops={"arrowstyle": "->", "color": "#b91c1c"},
        color="#b91c1c",
    )
    axes[1].set_xscale("log")
    axes[1].set_yscale("log")
    axes[1].invert_xaxis()
    axes[1].set_xticks(EPS_VALUES, [r"$10^{-2}$", r"$10^{-4}$", r"$10^{-6}$"])
    axes[1].set_title("Равномерная сетка")
    axes[1].set_xlabel(r"Точность $\varepsilon$")
    axes[1].set_ylabel("Число узлов")
    axes[1].legend(frameon=False, loc="upper left")

    for ax in axes:
        ax.grid(True, which="major", alpha=0.22)
    fig.suptitle("Затраты в зависимости от требуемой точности")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "task4_nf_vs_eps.png")


def plot_lengths():
    df = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
    df = df[(df["stop_reason"] != "limit") & (df["method"] != "grid")]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), sharey=True)

    for ax, function, title in zip(
        axes, ["f3", "f6"], ["Точечный минимум: $f_3$", "Отрезок минимумов: $f_6$"]
    ):
        frame = df[df["function"] == function]
        draw_methods(ax, frame, "Nf", "interval_length")
        ax.set_yscale("log")
        ax.set_xticks([15, 25, 35, 45])
        ax.set_title(title)
        ax.set_xlabel(r"Число обращений $N_f$")
        ax.grid(True, which="major", alpha=0.22)
    axes[0].set_ylabel("Итоговая длина интервала")
    common_legend(fig, axes)
    fig.suptitle("Сокращение интервала в зависимости от затрат")
    fig.tight_layout(rect=(0, 0.09, 1, 0.93))
    save(fig, "task4_length_vs_cost.png")


def plot_errors():
    df = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
    df = df[(df["stop_reason"] != "limit") & (df["method"] != "grid")]
    functions = ["f3", "f5", "f6"]
    fig, axes = plt.subplots(2, 3, figsize=(13.5, 8))

    for row, error in enumerate(["Ex", "Ef"]):
        for col, function in enumerate(functions):
            ax = axes[row, col]
            frame = df[df["function"] == function]
            positive = frame.loc[frame[error] > 0, error]
            floor = positive.min() * 0.15 if not positive.empty else 1e-12
            draw_methods(ax, frame, "Nf", error, zero_floor=floor)
            ax.set_yscale("log")
            ax.set_xticks([15, 25, 35, 45])
            ax.set_title(f"${function}$: ${error}$")
            ax.set_xlabel(r"$N_f$")
            ax.set_ylabel(f"${error}$")
            ax.grid(True, which="major", alpha=0.22)

    common_legend(fig, axes)
    fig.suptitle("Ошибки последовательных методов в зависимости от затрат")
    fig.text(
        0.5, 0.035, "Полые маркеры — нулевая ошибка (условный нижний уровень шкалы)",
        ha="center", fontsize=10, color="#4b5563",
    )
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    save(fig, "task4_errors_vs_cost.png")


def plot_budget():
    df = pd.read_csv(RESULTS / "budget_results.csv")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))

    for row, function in enumerate(["f3", "f6"]):
        for col, error in enumerate(["Ex", "Ef"]):
            ax = axes[row, col]
            frame = df[df["function"] == function]
            positive = frame.loc[frame[error] > 0, error]
            floor = positive.min() * 0.15 if not positive.empty else 1e-12
            draw_methods(
                ax, frame, "Nf", error,
                methods=["grid"] + SEQUENTIAL, zero_floor=floor,
            )
            ax.set_yscale("log")
            ax.set_xticks([10, 20, 30, 40])
            ax.set_title(f"${function}$: ${error}$")
            ax.set_xlabel(r"Фактические затраты $N_f$")
            ax.set_ylabel(f"${error}$")
            ax.grid(True, which="major", alpha=0.22)

    common_legend(fig, axes, ncol=4)
    fig.suptitle("Ошибки при заранее заданном бюджете")
    fig.text(
        0.5, 0.035, "Полые маркеры — нулевая ошибка (условный нижний уровень шкалы)",
        ha="center", fontsize=10, color="#4b5563",
    )
    fig.tight_layout(rect=(0, 0.11, 1, 0.95))
    save(fig, "task4_budget_errors.png")


if __name__ == "__main__":
    plot_costs()
    plot_lengths()
    plot_errors()
    plot_budget()
    print("Обновлены четыре графика задания 4")
