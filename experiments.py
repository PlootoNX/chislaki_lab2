from collections import defaultdict
from math import ceil

from methods import (
    grid_search, gold_search,
    fibonacci_search, dichotomy_search
)

LIMIT = 100_000
C = 0.37
R = 0.4
mistake_data = {    # f* and X*
    "f1": [-2, [-2]],
    "f2": [-2, [2]],
    "f3": [0, [0.37]],
    "f4": [0, [0.37]],
    "f5": [0, [0.37]],
    "f6": [0, [-0.03, 0.77]],
}

a, b = -2, 2
eps = 1 / 10 ** 6
delta = 1 / 10 ** 8
last_delta = 1 / 10 ** 8
L0 = b - a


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
    return (max(abs(x - C) - R, 0)) ** 2


def interval_lengths(method):
    history = method["history"]
    first_interval = history[0]["interval_before"]
    lengths = [first_interval[1] - first_interval[0]]

    for record in history:
        interval = record["interval_after"]
        lengths.append(interval[1] - interval[0])

    return lengths


def rk_value(method):
    lengths = interval_lengths(method)
    return [
        lengths[k + 1] / lengths[k]
        for k in range(len(lengths) - 1)
    ]


# gold_info = gold_search(f1, a, b, eps)
# fib_info = fibonacci_search(f1, a, b, eps, last_delta)
# dih_info = dichotomy_search(f1, a, b, eps, delta)
# info = [gold_info, fib_info, dih_info]

# gold_rk = rk_value(gold_info)
# fib_rk = rk_value(fib_info)
# dih_rk = rk_value(dih_info)

# print("Количество коэффициентов:")
# print("Золотое сечение:", len(gold_rk))
# print("Фибоначчи:", len(fib_rk))
# print("Дихотомия:", len(dih_rk))


eps_x = [10 ** -2, 10 ** -4, 10 ** -6]
funcs = [
    ("f1", f1), ("f2", f2), ("f3", f3), ("f4", f4), ("f5", f5), ("f6", f6)
]


def mistakes_gold_search():
    data = defaultdict(list)
    for name, func in funcs:
        for eps in eps_x:
            info = gold_search(func, a, b, eps)
            x = info["x"]
            Ef = info["f_x"] - mistake_data[name][0]
            if name != "f6":
                Ex = abs(x - mistake_data[name][1][0])
            else:
                Ex = max(abs(x - C) - R, 0)
            data[name].append([name, eps, Ex, Ef])
    return data


def mistakes_fib_search():
    data = defaultdict(list)
    for name, func in funcs:
        for eps in eps_x:
            last_delta = 0.01 * eps
            info = fibonacci_search(func, a, b, eps, last_delta)
            x = info["x"]
            Ef = info["f_x"] - mistake_data[name][0]
            if name != "f6":
                Ex = abs(x - mistake_data[name][1][0])
            else:
                Ex = max(abs(x - C) - R, 0)
            data[name].append([name, eps, Ex, Ef])
    return data


def mistakes_dih_search():
    data = defaultdict(list)
    for name, func in funcs:
        for eps in eps_x:
            delta = 0.01 * eps
            info = dichotomy_search(func, a, b, eps, delta)
            x = info["x"]
            Ef = info["f_x"] - mistake_data[name][0]
            if name != "f6":
                Ex = abs(x - mistake_data[name][1][0])
            else:
                Ex = max(abs(x - C) - R, 0)
            data[name].append([name, eps, Ex, Ef])
    return data


def mistakes_grid_search():
    data = defaultdict(list)
    for name, func in funcs:
        for eps in eps_x:
            n = ceil((b - a) / eps) + 1
            if n + 1 > LIMIT:
                data[name].append(
                    {
                        "n": n,
                        "data": None,
                        "stop_reason": "limit",
                    }
                )
            else:
                info = grid_search(func, a, b, n)
                x = info["x"]
                Ef = info["f_x"] - mistake_data[name][0]
                if name != "f6":
                    Ex = abs(x - mistake_data[name][1][0])
                else:
                    Ex = max(abs(x - C) - R, 0)

                data[name].append(
                    {
                        "n": n,
                        "Nf": info["Nf"],
                        "data": [name, eps, Ex, Ef],
                        "stop_reason": "accuracy",
                    }
                )
    return data
