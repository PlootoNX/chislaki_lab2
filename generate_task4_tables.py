from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
OUT = ROOT / "report_latex" / "sections" / "03_task4_full_tables.tex"

METHODS = {
    "grid": "Сетка",
    "dichotomy": "Дихотомия",
    "golden": "Золотое сечение",
    "fibonacci": "Фибоначчи",
}
STOP = {
    "accuracy": "точность",
    "budget": "бюджет",
    "limit": "лимит",
    "rounding": "округление",
    "planned_steps": "план",
}


def tex_number(value, digits=7):
    if value is None or pd.isna(value):
        return "—"
    value = float(value)
    if value == 0:
        return "$0$"
    exponent = int(f"{value:.2e}".split("e")[1])
    if abs(value) >= 1e4 or abs(value) < 1e-3:
        mantissa = value / (10 ** exponent)
        return rf"${mantissa:.{digits}g}\cdot10^{{{exponent}}}$"
    return rf"${value:.{digits}g}$"


def integer_or_dash(value):
    if value is None or pd.isna(value):
        return "—"
    return str(int(value))


def escape_stop(value):
    return STOP.get(str(value), str(value).replace("_", r"\_"))


accuracy = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
budget = pd.read_csv(RESULTS / "budget_results.csv")

parts = []
parts.append("\\subsection{Полные результаты при заданной точности}\n")
parts.append(
    "В таблицах ниже приведены все запуски задания 4: функция, метод, $N_f$, "
    "итоговая длина $L$, середина $\\hat{x}$, обе ошибки и причина остановки. "
    "Строки с отметкой «лимит» соответствуют сеточному поиску, который при "
    "$\\varepsilon=10^{-6}$ превысил бы $100\\,000$ вычислений.\n"
)

for eps in [1e-2, 1e-4, 1e-6]:
    eps_tex = f"10^{{{int(f'{eps:.0e}'.split('e')[1])}}}"
    parts.extend([
        "\\begin{table}[htbp]\n",
        "  \\centering\n",
        f"  \\caption{{Результаты всех методов при $\\varepsilon={eps_tex}$}}\n",
        f"  \\label{{tab:accuracy-{eps_tex.replace('^','').replace('{','').replace('}','').replace('-','m')}}}\n",
        "  \\scriptsize\n",
        "  \\setlength{\\tabcolsep}{3.2pt}\n",
        "  \\begin{tabular}{llcccccc}\n",
        "    \\toprule\n",
        "    Функция & Метод & $N_f$ & $L$ & $\\hat{x}$ & $E_x$ & $E_f$ & Стоп \\\\\n",
        "    \\midrule\n",
    ])
    frame = accuracy[accuracy["eps"] == eps]
    for function in [f"f{i}" for i in range(1, 7)]:
        for method in ["grid", "dichotomy", "golden", "fibonacci"]:
            row = frame[(frame["function"] == function) & (frame["method"] == method)].iloc[0]
            parts.append(
                f"    ${function[0]}_{function[1]}$ & {METHODS[method]} & "
                f"{integer_or_dash(row['Nf'])} & {tex_number(row['interval_length'])} & "
                f"{tex_number(row['x'], 8)} & {tex_number(row['Ex'])} & "
                f"{tex_number(row['Ef'])} & {escape_stop(row['stop_reason'])} \\\\\n"
            )
    parts.extend([
        "    \\bottomrule\n",
        "  \\end{tabular}\n",
        "\\end{table}\n\n",
    ])

parts.append("\\subsection{Полные результаты при заданном бюджете}\n")
parts.append(
    "Бюджетные запуски выполнены на $f_3$ и $f_6$ для $N\\in\\{10,20,40\\}$. "
    "Ни один запуск не превысил разрешённое число обращений; во всех строках "
    "причиной остановки является бюджет.\n"
)
parts.extend([
    "\\begin{table}[htbp]\n",
    "  \\centering\n",
    "  \\caption{Результаты для $f_3$ и $f_6$ при бюджетах 10, 20 и 40}\n",
    "  \\label{tab:budget-full}\n",
    "  \\scriptsize\n",
    "  \\setlength{\\tabcolsep}{2.8pt}\n",
    "  \\begin{tabular}{llcccccccc}\n",
    "    \\toprule\n",
    "    Функция & Метод & $N$ & $N_f$ & Итер. & $L$ & $\\hat{x}$ & $E_x$ & $E_f$ & Стоп \\\\\n",
    "    \\midrule\n",
])
for function in ["f3", "f6"]:
    for method in ["grid", "dichotomy", "golden", "fibonacci"]:
        for value in [10, 20, 40]:
            row = budget[
                (budget["function"] == function)
                & (budget["method"] == method)
                & (budget["budget"] == value)
            ].iloc[0]
            parts.append(
                f"    ${function[0]}_{function[1]}$ & {METHODS[method]} & {value} & "
                f"{int(row['Nf'])} & {int(row['iterations'])} & "
                f"{tex_number(row['interval_length'])} & {tex_number(row['x'], 8)} & "
                f"{tex_number(row['Ex'])} & {tex_number(row['Ef'])} & "
                f"{escape_stop(row['stop_reason'])} \\\\\n"
            )
parts.extend([
    "    \\bottomrule\n",
    "  \\end{tabular}\n",
    "\\end{table}\n",
])

OUT.write_text("".join(parts), encoding="utf-8")
print(f"Создан файл: {OUT}")
