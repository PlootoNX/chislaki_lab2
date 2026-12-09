import json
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

RHO = (5 ** 0.5 - 1) / 2
C = 0.37
R = 0.4
COLORS = {
    "grid": "#6b7280",
    "dichotomy": "#dc2626",
    "golden": "#2563eb",
    "fibonacci": "#16a34a",
    "brent": "#7c3aed",
}
LABELS = {
    "grid": "Сетка",
    "dichotomy": "Дихотомия",
    "golden": "Золотое сечение",
    "fibonacci": "Фибоначчи",
    "brent": "Брент",
}
MARKERS = {
    "grid": "s",
    "dichotomy": "D",
    "golden": "o",
    "fibonacci": "^",
    "brent": "v",
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "legend.fontsize": 8,
    "figure.titlesize": 15,
})


def save(fig, name):
    fig.savefig(PLOTS / name, dpi=180, bbox_inches="tight")
    plt.close(fig)


def method_plot(ax, frame, x, y, methods=None, zero_floor=None):
    for method in methods or ["grid", "dichotomy", "golden", "fibonacci"]:
        data = frame[frame["method"] == method].dropna(subset=[x, y])
        if data.empty:
            continue
        data = data.sort_values(x)
        y_values = data[y].to_numpy(copy=True)
        zero_mask = y_values <= 0
        if zero_floor is not None:
            y_values[zero_mask] = zero_floor
        ax.plot(
            data[x], y_values,
            label=LABELS[method], color=COLORS[method],
            marker=MARKERS[method], markersize=4, linewidth=1.5,
        )
        if zero_floor is not None and zero_mask.any():
            ax.scatter(
                data[x].to_numpy()[zero_mask], y_values[zero_mask],
                marker=MARKERS[method], s=45, facecolors="white",
                edgecolors=COLORS[method], linewidths=1.4, zorder=5,
            )


def plot_task3():
    with (RESULTS / "task3_results.json").open(encoding="utf-8") as file:
        results = json.load(file)

    order = ["golden", "dichotomy", "fibonacci"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.4), sharey=True)
    for ax, method in zip(axes, order):
        lengths = results[method]["lengths"]
        ax.plot(
            range(len(lengths)), lengths, color=COLORS[method],
            marker="o", markersize=3, linewidth=1.6,
        )
        ax.set_yscale("log")
        ax.set_title(LABELS[method])
        ax.set_xlabel("Номер итерации k")
        ax.grid(True, which="both", alpha=0.25)
    axes[0].set_ylabel("Длина интервала $L_k$")
    fig.suptitle("Сокращение интервала неопределённости")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "task3_lengths.png")

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))
    golden = np.array(results["golden"]["ratios"])
    dichotomy = np.array(results["dichotomy"]["ratios"])
    fibonacci = np.array(results["fibonacci"]["ratios"])

    axes[0].plot(golden, color=COLORS["golden"], marker="o", markersize=3)
    axes[0].axhline(RHO, color="#374151", linestyle="--", label=r"$\rho\approx0.618034$")
    axes[0].set_ylim(0.60, 0.64)
    axes[0].legend(loc="lower right")

    axes[1].plot(dichotomy, color=COLORS["dichotomy"], marker="o", markersize=3)
    axes[1].axhline(0.5, color="#374151", linestyle="--", label="Предел 0.5")
    axes[1].set_ylim(dichotomy.min() - 0.0001, dichotomy.max() + 0.0001)
    axes[1].legend(loc="lower right")

    axes[2].plot(fibonacci[:-1], color=COLORS["fibonacci"], marker="o", markersize=3,
                 label="Обычные шаги")
    axes[2].scatter(len(fibonacci) - 1, fibonacci[-1], s=140, marker="*",
                    color=COLORS["fibonacci"], edgecolor="black", linewidth=0.4,
                    label="Последний шаг", zorder=4)
    axes[2].axhline(RHO, color="#374151", linestyle=":", label=r"$\rho$")
    axes[2].axhline(0.5, color="#6b7280", linestyle="--", label="0.5")
    axes[2].set_ylim(0.48, 0.68)
    axes[2].legend(loc="upper left")

    for ax, method in zip(axes, order):
        ax.set_title(LABELS[method])
        ax.set_xlabel("Номер коэффициента k")
        ax.grid(True, alpha=0.25)
    axes[0].set_ylabel("$r_k=L_{k+1}/L_k$")
    fig.suptitle("Коэффициенты сокращения интервала")
    fig.text(0.5, 0.01, "У панелей разные вертикальные шкалы", ha="center", color="#4b5563")
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    save(fig, "task3_ratios.png")


def plot_task4_accuracy():
    df = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
    actual = df[df["stop_reason"] != "limit"].copy()
    functions = [f"f{i}" for i in range(1, 7)]

    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    for ax, name in zip(axes.flat, functions):
        frame = actual[actual["function"] == name]
        method_plot(ax, frame, "eps", "Nf")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.invert_xaxis()
        ax.set_title(name)
        ax.set_xlabel(r"Точность $\varepsilon$ (точность растёт вправо)")
        ax.set_ylabel("$N_f$")
        ax.grid(True, which="both", alpha=0.25)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4)
    fig.suptitle("Затраты в зависимости от требуемой точности")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    save(fig, "task4_nf_vs_eps.png")

    fig, axes = plt.subplots(2, 3, figsize=(14, 8))
    for ax, name in zip(axes.flat, functions):
        frame = actual[actual["function"] == name]
        method_plot(ax, frame, "Nf", "interval_length")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_title(name)
        ax.set_xlabel("$N_f$")
        ax.set_ylabel("Итоговая длина")
        ax.grid(True, which="both", alpha=0.25)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4)
    fig.suptitle("Итоговая длина интервала в зависимости от затрат")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    save(fig, "task4_length_vs_cost.png")

    for error, title in [
        ("Ex", "Ошибка по аргументу в зависимости от затрат"),
        ("Ef", "Ошибка по значению в зависимости от затрат"),
    ]:
        fig, axes = plt.subplots(2, 3, figsize=(14, 8))
        for ax, name in zip(axes.flat, functions):
            frame = actual[actual["function"] == name]
            positive = frame.loc[frame[error] > 0, error]
            zero_floor = positive.min() * 0.1 if not positive.empty else 1e-12
            method_plot(ax, frame, "Nf", error, zero_floor=zero_floor)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_title(name)
            ax.set_xlabel("$N_f$")
            ax.set_ylabel(f"${error}$")
            ax.grid(True, which="both", alpha=0.25)
        handles, labels = axes[0, 0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=4)
        fig.suptitle(title)
        fig.tight_layout(rect=(0, 0.06, 1, 0.95))
        save(fig, f"task4_{error.lower()}_vs_cost.png")


def plot_budget_errors():
    df = pd.read_csv(RESULTS / "budget_results.csv")
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    for row, function in enumerate(["f3", "f6"]):
        for col, error in enumerate(["Ex", "Ef"]):
            ax = axes[row, col]
            frame = df[df["function"] == function]
            positive = frame.loc[frame[error] > 0, error]
            zero_floor = positive.min() * 0.1 if not positive.empty else 1e-12
            method_plot(ax, frame, "Nf", error, zero_floor=zero_floor)
            ax.set_yscale("log")
            ax.set_xticks([10, 20, 40])
            ax.set_title(f"{function}: ${error}$")
            ax.set_xlabel("Фактические затраты $N_f$")
            ax.set_ylabel(f"${error}$")
            ax.grid(True, which="both", alpha=0.25)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=4)
    fig.suptitle("Ошибки при заранее заданном бюджете")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    save(fig, "task4_budget_errors.png")


def g(x):
    return np.minimum((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


def plot_nonunimodal():
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    for ax, (left, right) in zip(axes, [(-2, 2), (0.5, 2)]):
        x = np.linspace(left, right, 1200)
        ax.plot(x, g(x), color="#2563eb", linewidth=2)
        ax.scatter([1.2], [0], color="#dc2626", s=55, zorder=4, label="Глобальный минимум")
        ax.set_xlabel("x")
        ax.set_ylabel("g(x)")
        ax.grid(True, alpha=0.25)
        ax.set_title(f"Отрезок [{left}, {right}]")
    axes[0].scatter([-0.8], [0.15], color="#7c3aed", s=55, zorder=4, label="Локальный минимум")
    axes[0].axvline(0.1625, color="#6b7280", linestyle="--", linewidth=1, label="Переключение формул")
    axes[0].legend(loc="upper center")
    axes[1].legend(loc="upper center")
    fig.suptitle("Функция без унимодальности и унимодальный подотрезок")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "task5_nonunimodal.png")


def plot_scaling():
    df = pd.read_csv(RESULTS / "scaling_results.csv")
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    A_values = [1e-12, 1.0, 1e12]
    width = 0.34
    positions = np.arange(3)

    for ax, function in zip(axes, ["f3", "f5"]):
        frame = df[df["function"] == function]
        for offset, B, color, label in [
            (-width / 2, 0.0, "#2563eb", "B=0"),
            (width / 2, 1e16, "#dc2626", r"$B=10^{16}$"),
        ]:
            values = [
                frame[(frame["A"] == A) & (frame["B"] == B)]["Ex"].iloc[0]
                for A in A_values
            ]
            bars = ax.bar(positions + offset, values, width, color=color, label=label)
            ax.bar_label(bars, fmt="%.1e", fontsize=7, padding=2)
        ax.set_yscale("log")
        ax.set_xticks(positions, [r"$10^{-12}$", "1", r"$10^{12}$"])
        ax.set_xlabel("A")
        ax.set_ylabel("$E_x$ по исходной функции")
        ax.set_title(function)
        ax.grid(True, axis="y", which="both", alpha=0.25)
        ax.legend()
    fig.suptitle("Влияние масштабирования на ошибку золотого сечения")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "task6_scaling_errors.png")


def plot_brent():
    df = pd.read_csv(RESULTS / "brent_results.csv")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8))
    functions = ["f3", "f4", "f5"]
    positions = np.arange(3)
    width = 0.35

    for ax, eps in zip(axes, [1e-4, 1e-6]):
        frame = df[df["eps"] == eps]
        golden = [frame[(frame["function"] == f) & (frame["method"] == "golden")]["Nf"].iloc[0] for f in functions]
        brent = [frame[(frame["function"] == f) & (frame["method"] == "brent")]["Nf"].iloc[0] for f in functions]
        bars1 = ax.bar(positions - width / 2, golden, width, color=COLORS["golden"], label="Золотое сечение")
        bars2 = ax.bar(positions + width / 2, brent, width, color=COLORS["brent"], label="Брент")
        ax.bar_label(bars1, padding=2, fontsize=9)
        ax.bar_label(bars2, padding=2, fontsize=9)
        ax.set_xticks(positions, functions)
        ax.set_ylabel("$N_f$")
        ax.set_title(rf"$\varepsilon={eps:g}$")
        ax.set_ylim(0, max(golden) * 1.18)
        ax.grid(True, axis="y", alpha=0.25)
        ax.legend()
    fig.suptitle("Затраты метода Брента и золотого сечения")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    save(fig, "task7_brent_costs.png")


if __name__ == "__main__":
    plot_task3()
    plot_task4_accuracy()
    plot_budget_errors()
    plot_nonunimodal()
    plot_scaling()
    plot_brent()
    print("Графики для полного отчёта сохранены в plots")
