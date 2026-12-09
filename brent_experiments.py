import json
from collections import Counter
from pathlib import Path

import pandas as pd

from methods import brent_search, gold_search


X_STAR = 0.37
F_STAR = 0.0
LEFT, RIGHT = -2.0, 2.0
EPS_VALUES = [1e-4, 1e-6]
OUTPUT_DIR = Path(__file__).resolve().parent / "results"
OUTPUT_DIR.mkdir(exist_ok=True)


def f3(x):
    return (x - X_STAR) ** 2


def f4(x):
    return abs(x - X_STAR)


def f5(x):
    return (x - X_STAR) ** 4


FUNCTIONS = [
    ("f3", f3),
    ("f4", f4),
    ("f5", f5),
]

METHODS = [
    ("golden", gold_search),
    ("brent", brent_search),
]


def run_brent_experiments():
    full_results = []
    summary = []

    for function_name, func in FUNCTIONS:
        for eps in EPS_VALUES:
            reference_Nf = None

            for method_name, method in METHODS:
                info = method(func, LEFT, RIGHT, eps)
                x = info["x"]
                left, right = info["interval"]
                original_f_x = func(x)

                if method_name == "brent":
                    step_counts = Counter(
                        record["step_type"] for record in info["history"]
                    )
                    parabolic_steps = step_counts["parabolic"]
                    golden_steps = step_counts["golden"]
                    fallback_counts = Counter(
                        record["fallback_reason"]
                        for record in info["history"]
                        if record["fallback_reason"] is not None
                    )
                else:
                    parabolic_steps = 0
                    golden_steps = info["iterations"]
                    fallback_counts = Counter()

                if method_name == "golden":
                    reference_Nf = info["Nf"]

                row = {
                    "function": function_name,
                    "method": method_name,
                    "eps": eps,
                    "x": x,
                    "f_x": original_f_x,
                    "Ex": abs(x - X_STAR),
                    "Ef": original_f_x - F_STAR,
                    "interval": info["interval"],
                    "interval_length": right - left,
                    "Nf": info["Nf"],
                    "iterations": info["iterations"],
                    "parabolic_steps": parabolic_steps,
                    "golden_steps": golden_steps,
                    "stop_reason": info["stop_reason"],
                    "accuracy_criterion": "interval_length <= 2*eps",
                    "history": info["history"],
                }
                full_results.append(row)

                summary.append({
                    key: value
                    for key, value in row.items()
                    if key != "history"
                } | {
                    "interval_left": left,
                    "interval_right": right,
                    "Nf_delta_from_golden": (
                        info["Nf"] - reference_Nf
                        if reference_Nf is not None else None
                    ),
                    "fallback_reasons": dict(fallback_counts),
                })

    return full_results, summary


if __name__ == "__main__":
    full_results, summary_rows = run_brent_experiments()
    assert len(full_results) == 12

    for row in full_results:
        assert row["stop_reason"] == "accuracy"
        assert row["interval_length"] <= 2 * row["eps"]
        assert row["Ex"] <= row["eps"]
        assert (
            row["parabolic_steps"] + row["golden_steps"]
            == row["iterations"]
        )

    results_df = pd.DataFrame(summary_rows)
    columns = [
        "function", "method", "eps", "x", "Ex", "Ef",
        "interval_length", "Nf", "iterations",
        "parabolic_steps", "golden_steps", "stop_reason",
    ]

    csv_path = OUTPUT_DIR / "brent_results.csv"
    json_path = OUTPUT_DIR / "brent_results.json"
    results_df.to_csv(csv_path, index=False)
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(full_results, file, ensure_ascii=False, indent=2)

    print(results_df[columns].to_string(index=False))
    print(f"\nСохранено {len(results_df)} строк: {csv_path}")
    print(f"Полные истории запусков: {json_path}")
