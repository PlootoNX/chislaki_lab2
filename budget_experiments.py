from pathlib import Path

import pandas as pd

from methods import (
    grid_search,
    gold_search,
    fibonacci_search,
    dichotomy_search,
)


A, B = -2, 2
C, R = 0.37, 0.4
DELTA = 1e-8
BUDGETS = [10, 20, 40]
OUTPUT_DIR = Path(__file__).resolve().parent / "results"
OUTPUT_DIR.mkdir(exist_ok=True)


def f3(x):
    return (x - C) ** 2


def f6(x):
    return max(abs(x - C) - R, 0) ** 2


FUNCTIONS = [
    ("f3", f3, 0.0),
    ("f6", f6, 0.0),
]

METHODS = [
    ("grid", lambda f, budget: grid_search(f, A, B, budget=budget)),
    ("dichotomy", lambda f, budget: dichotomy_search(
        f, A, B, None, DELTA, budget=budget
    )),
    ("golden", lambda f, budget: gold_search(
        f, A, B, None, budget=budget
    )),
    ("fibonacci", lambda f, budget: fibonacci_search(
        f, A, B, None, DELTA, budget=budget
    )),
]


def error_x(function_name, x):
    if function_name == "f3":
        return abs(x - C)
    return max(abs(x - C) - R, 0)


def run_budget_experiments():
    rows = []

    for function_name, func, f_star in FUNCTIONS:
        for method_name, method in METHODS:
            for budget in BUDGETS:
                result = method(func, budget)
                left, right = result["interval"]
                x = result["x"]
                f_x = result["f_x"]

                assert result["Nf"] <= budget
                assert result["stop_reason"] == "budget"

                rows.append({
                    "function": function_name,
                    "method": method_name,
                    "budget": budget,
                    "Nf": result["Nf"],
                    "iterations": result["iterations"],
                    "interval_left": left,
                    "interval_right": right,
                    "interval_length": right - left,
                    "x": x,
                    "f_x": f_x,
                    "Ex": error_x(function_name, x),
                    "Ef": f_x - f_star,
                    "stop_reason": result["stop_reason"],
                })

    return pd.DataFrame(rows)


if __name__ == "__main__":
    results = run_budget_experiments()
    output_path = OUTPUT_DIR / "budget_results.csv"
    results.to_csv(output_path, index=False)
    print(results.to_string(index=False))
    print(f"\nСохранено {len(results)} строк: {output_path}")
