import json
from math import ceil
from pathlib import Path

from methods import (
    gold_search,
    grid_search,
    fibonacci_search,
    dichotomy_search,
)


def g(x):
    return min((x - 1.2) ** 2, (x + 0.8) ** 2 + 0.15)


MAIN_SEGMENT = [-2, 2]
UNIMODAL_SEGMENT = [0.5, 2]
G_STAR = 0
X_STAR = 1.2
EPS = 1e-4
DELTA = 1e-6
LAST_DELTA = 1e-6


def run_segment(segment):
    a, b = segment
    n = ceil((b - a) / EPS) + 1

    runs = [
        ("golden", gold_search(g, a, b, EPS)),
        ("fibonacci", fibonacci_search(g, a, b, EPS, LAST_DELTA)),
        ("dichotomy", dichotomy_search(g, a, b, EPS, DELTA)),
        ("grid", grid_search(g, a, b, n)),
    ]

    rows = []
    for method_name, info in runs:
        x = info["x"]
        left, right = info["interval"]
        rows.append({
            "method": method_name,
            "segment": segment.copy(),
            "x": x,
            "f_x": info["f_x"],
            "interval": info["interval"],
            "interval_length": right - left,
            "Nf": info["Nf"],
            "iterations": info["iterations"],
            "Ex": abs(x - X_STAR),
            "Ef": info["f_x"] - G_STAR,
            "stop_reason": info["stop_reason"],
            "history": info["history"],
        })

    return rows


def find_first_exclusion(history, value=X_STAR):
    for record in history:
        left_before, right_before = record["interval_before"]
        left_after, right_after = record["interval_after"]

        was_inside = left_before <= value <= right_before
        is_inside = left_after <= value <= right_after

        if was_inside and not is_inside:
            return record

    return None


def print_results(results):
    for row in results:
        print(
            f"{row['segment']} {row['method']}: "
            f"x={row['x']:.12g}, "
            f"interval={row['interval']}, "
            f"L={row['interval_length']:.6g}, "
            f"Nf={row['Nf']}, Ex={row['Ex']:.6g}, "
            f"Ef={row['Ef']:.6g}, stop={row['stop_reason']}"
        )


if __name__ == "__main__":
    main_results = run_segment(MAIN_SEGMENT)
    unimodal_results = run_segment(UNIMODAL_SEGMENT)

    print("Неунимодальный отрезок:")
    print_results(main_results)
    print("\nУнимодальный отрезок:")
    print_results(unimodal_results)

    print("\nПервое исключение глобального минимума:")
    for row in main_results:
        if row["method"] == "grid":
            continue
        exclusion = find_first_exclusion(row["history"])
        print(row["method"], exclusion)

    output_dir = Path(__file__).resolve().parent / "results"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "nonunimodal_results.json"
    with output_path.open("w", encoding="utf-8") as file:
        json.dump(main_results + unimodal_results, file, ensure_ascii=False, indent=2)

    print(f"\nРезультаты и истории сохранены: {output_path}")
