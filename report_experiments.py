import json
from math import ceil
from pathlib import Path

import pandas as pd

from methods import (
    grid_search,
    dichotomy_search,
    gold_search,
    fibonacci_search,
)


C = 0.37
R = 0.4
LEFT, RIGHT = -2.0, 2.0
LIMIT = 100_000
EPS_VALUES = [1e-2, 1e-4, 1e-6]
OUTPUT_DIR = Path(__file__).resolve().parent / "results"
OUTPUT_DIR.mkdir(exist_ok=True)


def f1(x):
    return x


def f2(x):
    return -x


def f3(x):
    return (x - C) ** 2


def f4(x):
    return abs(x - C)


def f5(x):
    return (x - C) ** 4


def f6(x):
    return max(abs(x - C) - R, 0) ** 2


FUNCTIONS = [
    ("f1", f1, -2.0),
    ("f2", f2, -2.0),
    ("f3", f3, 0.0),
    ("f4", f4, 0.0),
    ("f5", f5, 0.0),
    ("f6", f6, 0.0),
]


def error_x(function_name, x):
    if function_name == "f6":
        return max(abs(x - C) - R, 0)
    if function_name == "f1":
        return abs(x - LEFT)
    if function_name == "f2":
        return abs(x - RIGHT)
    return abs(x - C)


def interval_lengths(info):
    history = info["history"]
    first_interval = history[0]["interval_before"]
    lengths = [first_interval[1] - first_interval[0]]
    lengths.extend(
        record["interval_after"][1] - record["interval_after"][0]
        for record in history
    )
    return lengths


def run_task3():
    eps = 1e-6
    delta = 1e-8
    infos = {
        "golden": gold_search(f3, LEFT, RIGHT, eps),
        "fibonacci": fibonacci_search(f3, LEFT, RIGHT, eps, delta),
        "dichotomy": dichotomy_search(f3, LEFT, RIGHT, eps, delta),
    }

    results = {}
    for method, info in infos.items():
        lengths = interval_lengths(info)
        ratios = [
            lengths[k + 1] / lengths[k]
            for k in range(len(lengths) - 1)
        ]
        results[method] = {
            "eps": eps,
            "delta": delta,
            "Nf": info["Nf"],
            "iterations": info["iterations"],
            "stop_reason": info["stop_reason"],
            "lengths": lengths,
            "ratios": ratios,
            "history": info["history"],
        }

    output_path = OUTPUT_DIR / "task3_results.json"
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)
    return results


def run_accuracy_experiments():
    rows = []

    for function_name, func, f_star in FUNCTIONS:
        for eps in EPS_VALUES:
            delta = 0.01 * eps
            grid_n = ceil((RIGHT - LEFT) / eps) + 1
            runs = [
                ("grid", grid_n, None),
                ("dichotomy", None, lambda: dichotomy_search(
                    func, LEFT, RIGHT, eps, delta
                )),
                ("golden", None, lambda: gold_search(
                    func, LEFT, RIGHT, eps
                )),
                ("fibonacci", None, lambda: fibonacci_search(
                    func, LEFT, RIGHT, eps, delta
                )),
            ]

            for method, n, run in runs:
                row = {
                    "function": function_name,
                    "method": method,
                    "eps": eps,
                    "delta": delta if method in {"dichotomy", "fibonacci"} else None,
                    "theoretical_nodes": n,
                    "x": None,
                    "f_x": None,
                    "Ex": None,
                    "Ef": None,
                    "interval_left": None,
                    "interval_right": None,
                    "interval_length": None,
                    "Nf": None,
                    "iterations": None,
                    "stop_reason": None,
                }

                if method == "grid":
                    if n + 1 > LIMIT:
                        row["stop_reason"] = "limit"
                        rows.append(row)
                        continue
                    info = grid_search(func, LEFT, RIGHT, n)
                else:
                    info = run()

                x = info["x"]
                left, right = info["interval"]
                f_x = func(x)
                row.update({
                    "x": x,
                    "f_x": f_x,
                    "Ex": error_x(function_name, x),
                    "Ef": f_x - f_star,
                    "interval_left": left,
                    "interval_right": right,
                    "interval_length": right - left,
                    "Nf": info["Nf"],
                    "iterations": info["iterations"],
                    "stop_reason": info["stop_reason"],
                })
                rows.append(row)

    df = pd.DataFrame(rows)
    output_path = OUTPUT_DIR / "task4_accuracy_results.csv"
    df.to_csv(output_path, index=False)
    return df


if __name__ == "__main__":
    task3 = run_task3()
    accuracy = run_accuracy_experiments()

    assert len(accuracy) == 72
    assert (accuracy["stop_reason"] == "limit").sum() == 6
    actual = accuracy[accuracy["stop_reason"] != "limit"]
    assert len(actual) == 66
    length_tolerance = 2 * actual["eps"] * (1 + 1e-12) + 1e-15
    assert (actual["interval_length"] <= length_tolerance).all()
    assert (actual["Ex"] <= actual["eps"] * (1 + 1e-12) + 1e-15).all()
    assert (actual["Nf"] <= LIMIT).all()

    print("Задание 3:")
    for method, result in task3.items():
        print(
            f"{method}: коэффициентов={len(result['ratios'])}, "
            f"последний={result['ratios'][-1]:.12g}"
        )

    print("\nЗадание 4, число запусков по методам:")
    print(accuracy.groupby(["method", "stop_reason"]).size())
    print(f"\nСохранено {len(accuracy)} строк: {OUTPUT_DIR / 'task4_accuracy_results.csv'}")
