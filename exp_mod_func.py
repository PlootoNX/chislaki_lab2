import json
from pathlib import Path

import pandas as pd

from methods import gold_search


F_STAR = 0.0
X_STAR = 0.37
A_VALUES = [1e-12, 1.0, 1e12]
B_VALUES = [0.0, 1e16]
EPS_X = 1e-6
LEFT, RIGHT = -2.0, 2.0
OUTPUT_DIR = Path(__file__).resolve().parent / "results"
OUTPUT_DIR.mkdir(exist_ok=True)


def f3(x):
    return (x - X_STAR) ** 2


def f5(x):
    return (x - X_STAR) ** 4


FUNCTIONS = [
    ("f3", f3),
    ("f5", f5),
]


def make_modified_function(func, A, B):
    def modified(x):
        return A * func(x) + B

    return modified


def comparison_sign(record):
    if record["f_c"] < record["f_d"]:
        return "<"
    if record["f_c"] > record["f_d"]:
        return ">"
    return "="


def comparison_direction(record):
    return "left" if record["f_c"] <= record["f_d"] else "right"


def find_comparison_changes(history, reference_history):
    changes = []

    for record, reference in zip(history, reference_history):
        sign = comparison_sign(record)
        reference_sign = comparison_sign(reference)
        direction = comparison_direction(record)
        reference_direction = comparison_direction(reference)

        if sign != reference_sign:
            changes.append({
                "iteration": record["iteration"],
                "reference_sign": reference_sign,
                "sign": sign,
                "reference_direction": reference_direction,
                "direction": direction,
                "decision_changed": direction != reference_direction,
                "reference_f_c": reference["f_c"],
                "reference_f_d": reference["f_d"],
                "f_c": record["f_c"],
                "f_d": record["f_d"],
            })

    return changes


def run_scaling_experiments():
    results = []

    for A in A_VALUES:
        for B in B_VALUES:
            for name, func in FUNCTIONS:
                modified_func = make_modified_function(func, A, B)
                info = gold_search(
                    modified_func,
                    LEFT,
                    RIGHT,
                    EPS_X,
                )

                x = info["x"]
                left, right = info["interval"]
                original_f_x = func(x)

                results.append({
                    "function": name,
                    "A": A,
                    "B": B,
                    "x": x,
                    "original_f_x": original_f_x,
                    "modified_f_x": info["f_x"],
                    "Ex": abs(x - X_STAR),
                    "Ef": original_f_x - F_STAR,
                    "interval": info["interval"],
                    "interval_length": right - left,
                    "Nf": info["Nf"],
                    "iterations": info["iterations"],
                    "stop_reason": info["stop_reason"],
                    "history": info["history"],
                })

    references = {
        row["function"]: row
        for row in results
        if row["A"] == 1.0 and row["B"] == 0.0
    }
    summary = []

    for row in results:
        reference = references[row["function"]]
        changes = find_comparison_changes(
            row["history"],
            reference["history"],
        )
        decision_changes = [
            change for change in changes
            if change["decision_changed"]
        ]
        row["comparison_changes"] = changes

        summary.append({
            "function": row["function"],
            "A": row["A"],
            "B": row["B"],
            "x": row["x"],
            "original_f_x": row["original_f_x"],
            "modified_f_x": row["modified_f_x"],
            "Ex": row["Ex"],
            "Ef": row["Ef"],
            "interval_left": row["interval"][0],
            "interval_right": row["interval"][1],
            "interval_length": row["interval_length"],
            "Nf": row["Nf"],
            "iterations": row["iterations"],
            "stop_reason": row["stop_reason"],
            "same_x_as_reference": row["x"] == reference["x"],
            "same_interval_as_reference": (
                row["interval"] == reference["interval"]
            ),
            "same_Nf_as_reference": row["Nf"] == reference["Nf"],
            "same_iterations_as_reference": (
                row["iterations"] == reference["iterations"]
            ),
            "x_delta_from_reference": row["x"] - reference["x"],
            "changed_comparisons": len(changes),
            "changed_decisions": len(decision_changes),
            "first_changed_comparison": (
                changes[0]["iteration"] if changes else None
            ),
            "first_changed_decision": (
                decision_changes[0]["iteration"]
                if decision_changes else None
            ),
        })

    return results, summary


def print_comparison_changes(results):
    print("\nПервое изменение сравнения относительно эталона:")
    for row in results:
        changes = row["comparison_changes"]
        if not changes:
            print(
                f"{row['function']}, A={row['A']:g}, B={row['B']:g}: "
                "изменений нет"
            )
            continue

        first = changes[0]
        print(
            f"{row['function']}, A={row['A']:g}, B={row['B']:g}: "
            f"итерация {first['iteration']}, "
            f"{first['reference_sign']} -> {first['sign']}, "
            f"{first['reference_direction']} -> {first['direction']}"
        )


if __name__ == "__main__":
    full_results, summary_rows = run_scaling_experiments()
    assert len(full_results) == 12

    results_df = pd.DataFrame(summary_rows)
    csv_path = OUTPUT_DIR / "scaling_results.csv"
    json_path = OUTPUT_DIR / "scaling_results.json"

    results_df.to_csv(csv_path, index=False)
    with json_path.open("w", encoding="utf-8") as file:
        json.dump(full_results, file, ensure_ascii=False, indent=2)

    print(results_df.to_string(index=False))
    print_comparison_changes(full_results)
    print(f"\nСохранено {len(results_df)} строк: {csv_path}")
    print(f"Полные истории и изменения сравнений: {json_path}")
