from math import ceil

from methods import (
    grid_search,
    gold_search,
    fibonacci_search,
    dichotomy_search,
)


EPS = 1e-4
A, B = -2, 2

METHODS = [
    ("Сетка", lambda f, a, b, eps: grid_search(
        f, a, b, ceil((b - a) / eps) + 1
    )),
    ("Дихотомия", lambda f, a, b, eps: dichotomy_search(
        f, a, b, eps, 0.01 * eps
    )),
    ("Золотое сечение", gold_search),
    ("Фибоначчи", lambda f, a, b, eps: fibonacci_search(
        f, a, b, eps, 0.01 * eps
    )),
]


def print_result(method_name, result, Ex, Ef):
    left, right = result["interval"]
    print(
        f"{method_name}: x={result['x']:.12g}, "
        f"Nf={result['Nf']}, L={right - left:.6g}, "
        f"Ex={Ex:.6g}, Ef={Ef:.6g}"
    )


def test_constant():
    print("\nПроверка постоянной функции f0(x) = 1")

    def f0(x):
        return 1

    for method_name, method in METHODS:
        result = method(f0, A, B, EPS)
        x = result["x"]
        Ex = 0 if A <= x <= B else float("inf")
        Ef = result["f_x"] - 1

        assert A <= x <= B, f"{method_name}: точка вне исходного отрезка"
        assert Ex == 0, f"{method_name}: неправильная Ex"
        assert Ef == 0, f"{method_name}: неправильная Ef"
        print_result(method_name, result, Ex, Ef)


def test_boundary_minimum():
    print("\nПроверка граничного минимума f(x) = (x - 2)^2")

    def f(x):
        return (x - 2) ** 2

    for method_name, method in METHODS:
        result = method(f, A, B, EPS)
        x = result["x"]
        left, right = result["interval"]
        Ex = abs(x - 2)
        Ef = result["f_x"]

        assert left <= 2 <= right, (
            f"{method_name}: итоговый интервал не содержит точку 2"
        )
        assert Ex <= EPS, f"{method_name}: Ex={Ex} больше {EPS}"
        assert Ef >= 0, f"{method_name}: Ef не может быть отрицательной"
        print_result(method_name, result, Ex, Ef)


if __name__ == "__main__":
    test_constant()
    test_boundary_minimum()
    print("\nВсе контрольные проверки пройдены")
