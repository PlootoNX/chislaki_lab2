from math import isfinite


C = 0.37
R = 0.40


def f(x):
    return (x - C) ** 2


def make_result(f, values, a, b, Nf, iterations, history, stop_reason):
    x_mid = (a + b) / 2
    if x_mid not in values:
        values[x_mid] = f(x_mid)
        Nf += 1

    return {
        "x": x_mid,
        "f_x": values[x_mid],
        "interval": [a, b],
        "Nf": Nf,
        "iterations": iterations,
        "history": history,
        "stop_reason": stop_reason,
    }


def grid_search(f, a, b, n=None, budget=None):
    if n is None and budget is None:
        raise ValueError("Задайте число узлов n или бюджет")
    if budget is not None and budget < 3:
        raise ValueError("Для сеточного поиска нужен бюджет не меньше 3")

    limited = budget is not None and n is None
    if budget is not None:
        max_nodes = budget - 1
        if n is None:
            n = max_nodes
        elif n > max_nodes:
            n = max_nodes
            limited = True

    if n < 2:
        raise ValueError("Для сеточного поиска нужно хотя бы два узла")

    x = [a + i * ((b - a) / (n - 1)) for i in range(n)]
    values_by_index = [None] * n
    values_by_index[0] = f(x[0])
    values_by_index[-1] = f(x[-1])
    for i in range(1, n - 1):
        values_by_index[i] = f(x[i])

    history = list(zip(x, values_by_index))
    values = dict(history)
    Nf = n
    ind = 0

    for i in range(n):
        if values_by_index[i] < values_by_index[ind]:
            ind = i

    if ind == 0:
        best_seg = [x[0], x[1]]
    elif ind == n - 1:
        best_seg = [x[n - 2], x[n - 1]]
    else:
        best_seg = [x[ind - 1], x[ind + 1]]

    stop_reason = "budget" if limited else "accuracy"
    return make_result(
        f, values, best_seg[0], best_seg[1],
        Nf, 1, history, stop_reason
    )


def dichotomy_search(f, a, b, eps, delta, budget=None):
    if eps is None and budget is None:
        raise ValueError("Задайте точность или бюджет")
    if delta <= 0 or (eps is not None and delta >= 2 * eps):
        return {"stop_reason": "bad_delta"}

    target_length = 2 * eps if eps is not None else 0
    values = {a: f(a), b: f(b)}
    Nf = 2
    iterations = 0
    history = []
    stop_reason = None

    while b - a > target_length:
        if budget is not None and Nf + 3 > budget:
            stop_reason = "budget"
            break

        old_a, old_b = a, b
        mid = (a + b) / 2
        c, d = mid - delta / 2, mid + delta / 2
        if not (a < c < d < b):
            stop_reason = "rounding"
            break

        values[c] = f(c)
        values[d] = f(d)
        Nf += 2
        iterations += 1

        if values[c] <= values[d]:
            b = d
        else:
            a = c

        history.append({
            "iteration": iterations,
            "interval_before": [old_a, old_b],
            "c": c,
            "d": d,
            "f_c": values[c],
            "f_d": values[d],
            "interval_after": [a, b],
        })

    if stop_reason is None:
        stop_reason = "accuracy" if eps is not None else "budget"

    return make_result(
        f, values, a, b, Nf, iterations, history, stop_reason
    )


def gold_search(f, a, b, eps, budget=None):
    if eps is None and budget is None:
        raise ValueError("Задайте точность или бюджет")

    target_length = 2 * eps if eps is not None else 0
    rho = (5 ** 0.5 - 1) / 2
    history = []
    values = {a: f(a), b: f(b)}
    Nf = 2
    iterations = 0
    stop_reason = None

    if b - a <= target_length:
        stop_reason = "accuracy"
    elif budget is not None and Nf + 3 > budget:
        stop_reason = "budget"
    else:
        c = b - rho * (b - a)
        d = a + rho * (b - a)
        if not (a < c < d < b):
            stop_reason = "rounding"
        else:
            values[c] = f(c)
            values[d] = f(d)
            Nf += 2

    while stop_reason is None and b - a > target_length:
        if not (a < c < d < b):
            stop_reason = "rounding"
            break

        old_a, old_b = a, b
        old_c, old_d = c, d
        old_c_value, old_d_value = values[c], values[d]
        iterations += 1

        if old_c_value <= old_d_value:
            b = d
            d = c
            direction = "left"
        else:
            a = c
            c = d
            direction = "right"

        history.append({
            "iteration": iterations,
            "interval_before": [old_a, old_b],
            "c": old_c,
            "d": old_d,
            "f_c": old_c_value,
            "f_d": old_d_value,
            "interval_after": [a, b],
        })

        if b - a <= target_length:
            stop_reason = "accuracy"
            break
        if budget is not None and Nf + 2 > budget:
            stop_reason = "budget"
            break

        if direction == "left":
            c = b - rho * (b - a)
        else:
            d = a + rho * (b - a)

        if not (a < c < d < b):
            stop_reason = "rounding"
            break

        if direction == "left":
            values[c] = f(c)
        else:
            values[d] = f(d)
        Nf += 1

    return make_result(
        f, values, a, b, Nf, iterations, history, stop_reason
    )


def fibonacci_search(f, a, b, eps, last_delta, budget=None):
    if eps is None and budget is None:
        raise ValueError("Задайте точность или бюджет")
    if last_delta <= 0 or (eps is not None and last_delta >= 2 * eps):
        return {"stop_reason": "bad_delta"}

    target_length = 2 * eps if eps is not None else 0
    values = {a: f(a), b: f(b)}
    Nf = 2
    iterations = 0
    history = []
    stop_reason = None

    if b - a <= target_length:
        return make_result(
            f, values, a, b, Nf, iterations, history, "accuracy"
        )

    if eps is not None:
        fib = [0, 1, 1]
        required_ratio = (b - a) / (2 * eps - last_delta)
        while fib[-1] < required_ratio:
            fib.append(fib[-1] + fib[-2])
        required_n = len(fib) - 3
    else:
        fib = [0, 1, 1]
        required_n = None

    if budget is not None:
        max_n = budget - 4
        if max_n < 1:
            return make_result(
                f, values, a, b, Nf, iterations, history, "budget"
            )
        n = max_n if required_n is None else min(required_n, max_n)
    else:
        n = required_n

    budget_limited = required_n is None or n < required_n

    while len(fib) < n + 3:
        fib.append(fib[-1] + fib[-2])

    if n == 1:
        last_point = (a + b) / 2
        values[last_point] = f(last_point)
        Nf += 1
    else:
        c = a + (fib[n] / fib[n + 2]) * (b - a)
        d = a + (fib[n + 1] / fib[n + 2]) * (b - a)
        values[c] = f(c)
        values[d] = f(d)
        Nf += 2
        remaining = n
        last_point = None

        while remaining > 1 and stop_reason is None:
            if not (a < c < d < b):
                stop_reason = "rounding"
                break

            old_a, old_b = a, b
            old_c, old_d = c, d
            old_c_value = values[c]
            old_d_value = values[d]
            iterations += 1

            if old_c_value <= old_d_value:
                b = d
                d = c
                last_point = d
                direction = "left"
            else:
                a = c
                c = d
                last_point = c
                direction = "right"

            remaining -= 1
            history.append({
                "iteration": iterations,
                "interval_before": [old_a, old_b],
                "c": old_c,
                "d": old_d,
                "f_c": old_c_value,
                "f_d": old_d_value,
                "interval_after": [a, b],
                "step": "fibonacci",
            })

            if eps is not None and b - a <= target_length:
                stop_reason = "accuracy"
                break

            if remaining > 1:
                if direction == "left":
                    c = a + (fib[remaining] / fib[remaining + 2]) * (b - a)
                else:
                    d = a + (fib[remaining + 1] / fib[remaining + 2]) * (b - a)

                if not (a < c < d < b):
                    stop_reason = "rounding"
                    break

                if direction == "left":
                    values[c] = f(c)
                else:
                    values[d] = f(d)
                Nf += 1

    if stop_reason is None:
        c = last_point
        d = last_point + last_delta
        if not (a <= c < d <= b):
            stop_reason = "rounding"
        else:
            old_a, old_b = a, b
            old_c_value = values[c]
            values[d] = f(d)
            old_d_value = values[d]
            Nf += 1
            iterations += 1

            if old_c_value <= old_d_value:
                b = d
            else:
                a = c

            history.append({
                "iteration": iterations,
                "interval_before": [old_a, old_b],
                "c": c,
                "d": d,
                "f_c": old_c_value,
                "f_d": old_d_value,
                "interval_after": [a, b],
                "step": "fibonacci_last",
            })

            if eps is not None and b - a <= target_length:
                stop_reason = "accuracy"
            elif budget_limited:
                stop_reason = "budget"
            else:
                stop_reason = "planned_steps"

    return make_result(
        f, values, a, b, Nf, iterations, history, stop_reason
    )


# интерполяционный многочлен Лагранжа
def parabola_vertex(x1, y1, x2, y2, x3, y3):
    if len({x1, x2, x3}) != 3:
        return None
    a = ((x2 - x1) ** 2) * (y2 - y3) - ((x2 - x3) ** 2) * (y2 - y1)
    b = (x2 - x1) * (y2 - y3) - (x2 - x3) * (y2 - y1)
    if b == 0:
        return None
    return x2 - 0.5 * (a / b)


def brent_search(f, a, b, eps):

    if eps is None or eps <= 0:
        raise ValueError("Точность должна быть положительной")

    rho = (5 ** 0.5 - 1) / 2
    rounding_tol = max(1e-12, eps * 1e-3)
    values = {a: f(a), b: f(b)}

    x = a + (1 - rho) * (b - a)
    values[x] = f(x)
    fx = values[x]
    w = v = x
    fw = fv = fx

    Nf = 3
    iterations = 0
    history = []
    stop_reason = None
    d = 0.0
    e = 0.0

    while b - a > 2 * eps:
        old_a, old_b = a, b
        old_x, old_w, old_v = x, w, v
        u = None
        step_type = None
        fallback_reason = None

        if abs(e) > rounding_tol:
            previous_e = e
            e = d
            candidate = parabola_vertex(v, fv, x, fx, w, fw)

            if candidate is None:
                fallback_reason = "coincident_or_singular"
            elif not isfinite(candidate):
                fallback_reason = "nonfinite_vertex"
            elif abs(candidate - x) >= 0.5 * abs(previous_e):
                fallback_reason = "insufficient_reduction"
            elif not (a < candidate < b):
                fallback_reason = "outside_interval"
            elif abs(candidate - x) <= rounding_tol:
                fallback_reason = "too_close_to_x"
            elif min(candidate - a, b - candidate) <= rounding_tol:
                fallback_reason = "too_close_to_boundary"
            else:
                u = candidate
                d = u - x
                step_type = "parabolic"
        else:
            fallback_reason = "previous_step_too_small"

        if u is None:
            if x < (a + b) / 2:
                e = b - x
            else:
                e = a - x
            d = (1 - rho) * e
            u = x + d
            step_type = "golden"

        if not (a < u < b) or u == x:
            stop_reason = "rounding"
            break

        if u in values:
            fu = values[u]
        else:
            values[u] = f(u)
            fu = values[u]
            Nf += 1

        iterations += 1

        if fu <= fx:
            if u >= x:
                a = x
            else:
                b = x

            v, w, x = w, x, u
            fv, fw, fx = fw, fx, fu
        else:
            if u < x:
                a = u
            else:
                b = u

            if fu <= fw or w == x:
                v, w = w, u
                fv, fw = fw, fu
            elif fu <= fv or v == x or v == w:
                v = u
                fv = fu

        history.append({
            "iteration": iterations,
            "interval_before": [old_a, old_b],
            "interval_after": [a, b],
            "x_before": old_x,
            "w_before": old_w,
            "v_before": old_v,
            "x_after": x,
            "w_after": w,
            "v_after": v,
            "u": u,
            "fu": fu,
            "step_type": step_type,
            "fallback_reason": fallback_reason,
            "Nf": Nf,
        })

    if stop_reason is None:
        stop_reason = "accuracy"

    return make_result(
        f, values, a, b, Nf, iterations, history, stop_reason
    )
