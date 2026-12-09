import hashlib
import json
import os
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage
from matplotlib.mathtext import math_to_image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
PLOTS = ROOT / "plots"
ASSETS = ROOT / "report_assets"
ASSETS.mkdir(exist_ok=True)
OUTPUT = ROOT / "lab2_full_report.pdf"

regular_font = os.environ.get("DAIMON_CJK_FONT_REGULAR")
bold_font = os.environ.get("DAIMON_CJK_FONT_BOLD")
if not regular_font or not bold_font:
    raise RuntimeError("Не найдены управляемые шрифты с поддержкой кириллицы")

pdfmetrics.registerFont(TTFont("ReportFont", regular_font))
pdfmetrics.registerFont(TTFont("ReportFont-Bold", bold_font))
pdfmetrics.registerFontFamily(
    "ReportFont",
    normal="ReportFont",
    bold="ReportFont-Bold",
    italic="ReportFont",
    boldItalic="ReportFont-Bold",
)

styles = getSampleStyleSheet()
BODY = ParagraphStyle(
    "BodyReport",
    parent=styles["Normal"],
    fontName="ReportFont",
    fontSize=10.5,
    leading=16,
    alignment=TA_JUSTIFY,
    textColor=colors.HexColor("#292d33"),
    spaceAfter=7,
)
H1 = ParagraphStyle(
    "H1",
    parent=styles["Heading1"],
    fontName="ReportFont-Bold",
    fontSize=16,
    leading=21,
    textColor=colors.HexColor("#17365d"),
    spaceBefore=12,
    spaceAfter=10,
    keepWithNext=True,
)
H2 = ParagraphStyle(
    "H2",
    parent=styles["Heading2"],
    fontName="ReportFont-Bold",
    fontSize=12.5,
    leading=17,
    textColor=colors.HexColor("#244f78"),
    spaceBefore=10,
    spaceAfter=7,
    keepWithNext=True,
)
CAPTION = ParagraphStyle(
    "CaptionReport",
    parent=BODY,
    fontSize=9,
    leading=12,
    alignment=TA_CENTER,
    textColor=colors.HexColor("#555c66"),
    spaceBefore=5,
    spaceAfter=9,
)
TABLE_CELL = ParagraphStyle(
    "TableCell",
    parent=BODY,
    fontSize=8,
    leading=10,
    alignment=TA_CENTER,
    spaceAfter=0,
)
TABLE_HEADER = ParagraphStyle(
    "TableHeader",
    parent=TABLE_CELL,
    fontName="ReportFont-Bold",
)
BULLET = ParagraphStyle(
    "BulletReport",
    parent=BODY,
    leftIndent=14,
    firstLineIndent=-10,
    spaceAfter=4,
)
CODE = ParagraphStyle(
    "CodeReport",
    parent=BODY,
    fontSize=8.5,
    leading=12,
    leftIndent=12,
    backColor=colors.HexColor("#f3f4f6"),
    borderPadding=8,
)


class ReportDoc(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in {"H1", "H2"}:
            level = 0 if flowable.style.name == "H1" else 1
            text = flowable.getPlainText()
            key = "heading-" + hashlib.sha1(
                f"{level}:{text}".encode("utf-8")
            ).hexdigest()[:12]
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (level, text, self.page, key))


def header_footer(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFont("ReportFont", 8)
    canvas.setFillColor(colors.HexColor("#66707c"))
    canvas.drawString(2 * cm, height - 1.2 * cm, "Лабораторная работа 2. Поиск минимума без производной")
    canvas.setStrokeColor(colors.HexColor("#a8afb8"))
    canvas.line(2 * cm, height - 1.35 * cm, width - 2 * cm, height - 1.35 * cm)
    canvas.drawCentredString(width / 2, 1.05 * cm, f"Страница {doc.page}")
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setStrokeColor(colors.HexColor("#17365d"))
    canvas.setLineWidth(1.2)
    canvas.line(3 * cm, height - 3 * cm, width - 3 * cm, height - 3 * cm)
    canvas.line(3 * cm, 2.5 * cm, width - 3 * cm, 2.5 * cm)
    canvas.restoreState()


story = []
figure_number = 0
table_number = 0


def clean_text(text):
    import re

    text = str(text).replace("\u0302", "_hat").replace("\u0303", "_tilde")
    superscripts = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "-0123456789")
    text = re.sub(
        r"[⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+",
        lambda match: "^" + match.group().translate(superscripts),
        text,
    )
    subscripts = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
    return re.sub(
        r"[₀₁₂₃₄₅₆₇₈₉]+",
        lambda match: "_" + match.group().translate(subscripts),
        text,
    )


def p(text, style=BODY):
    story.append(Paragraph(clean_text(text), style))


def h1(text):
    story.append(Paragraph(clean_text(text), H1))


def h2(text):
    story.append(Paragraph(clean_text(text), H2))


def bullet(text):
    p("• " + text, BULLET)


def formula(expr, max_width=15.5 * cm):
    digest = hashlib.sha1(expr.encode("utf-8")).hexdigest()[:16]
    path = ASSETS / f"formula_{digest}.png"
    if not path.exists():
        math_to_image(f"${expr}$", str(path), dpi=220, format="png", color="#292d33")
    with PILImage.open(path) as image:
        px_w, px_h = image.size
    width = px_w / 220 * 2.54 * cm
    height = px_h / 220 * 2.54 * cm
    if width > max_width:
        height *= max_width / width
        width = max_width
    img = Image(str(path), width=width, height=height)
    img.hAlign = "CENTER"
    story.append(Spacer(1, 3))
    story.append(img)
    story.append(Spacer(1, 7))


def fmt(value, digits=6):
    if value is None or pd.isna(value):
        return "—"
    if isinstance(value, str):
        return value
    value = float(value)
    if value == 0:
        return "0"
    if abs(value) >= 1e4 or abs(value) < 1e-3:
        return f"{value:.3e}"
    return f"{value:.{digits}g}"


def add_table(caption, headers, rows, widths=None, font_size=8):
    global table_number
    table_number += 1
    cell_style = ParagraphStyle(
        f"TableCell-{table_number}",
        parent=TABLE_CELL,
        fontSize=font_size,
        leading=font_size + 2,
    )
    header_style = ParagraphStyle(
        f"TableHeader-{table_number}",
        parent=cell_style,
        fontName="ReportFont-Bold",
    )
    data = [[Paragraph(clean_text(cell), header_style) for cell in headers]]
    data.extend(
        [Paragraph(clean_text(cell), cell_style) for cell in row]
        for row in rows
    )
    table = Table(data, colWidths=widths, repeatRows=1, hAlign="CENTER")
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 1.2, colors.HexColor("#222222")),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.HexColor("#222222")),
        ("LINEBELOW", (0, -1), (-1, -1), 1.2, colors.HexColor("#222222")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ]))
    p(f'<a name="table-{table_number}"/>Таблица {table_number} — {caption}', CAPTION)
    story.append(table)
    story.append(Spacer(1, 9))


def add_figure(filename, caption, width=16.5 * cm, max_height=17 * cm):
    global figure_number
    figure_number += 1
    path = PLOTS / filename
    with PILImage.open(path) as image:
        px_w, px_h = image.size
    height = width * px_h / px_w
    if height > max_height:
        width *= max_height / height
        height = max_height
    img = Image(str(path), width=width, height=height)
    img.hAlign = "CENTER"
    story.append(img)
    p(f'<a name="figure-{figure_number}"/>Рисунок {figure_number} — {caption}', CAPTION)


METHODS = {
    "grid": "Сетка",
    "dichotomy": "Дихотомия",
    "golden": "Золотое сечение",
    "fibonacci": "Фибоначчи",
    "brent": "Брент",
}
METHOD_ORDER = ["grid", "dichotomy", "golden", "fibonacci", "brent"]

accuracy = pd.read_csv(RESULTS / "task4_accuracy_results.csv")
budget = pd.read_csv(RESULTS / "budget_results.csv")
scaling = pd.read_csv(RESULTS / "scaling_results.csv")
brent = pd.read_csv(RESULTS / "brent_results.csv")
with (RESULTS / "task3_results.json").open(encoding="utf-8") as file:
    task3 = json.load(file)
with (RESULTS / "nonunimodal_results.json").open(encoding="utf-8") as file:
    nonunimodal = json.load(file)
with (RESULTS / "scaling_results.json").open(encoding="utf-8") as file:
    scaling_full = json.load(file)


# Титульный лист.
story.append(Spacer(1, 4.2 * cm))
p("ЛАБОРАТОРНАЯ РАБОТА 2", ParagraphStyle(
    "CoverTitle", parent=H1, fontSize=23, leading=30, alignment=TA_CENTER,
    textColor=colors.HexColor("#17365d"), spaceAfter=18,
))
p("В поисках минимума: кто ищет, тот всегда найдет", ParagraphStyle(
    "CoverSubtitle", parent=BODY, fontName="ReportFont-Bold", fontSize=15,
    leading=22, alignment=TA_CENTER, spaceAfter=12,
))
p("Поиск минимума без производной", ParagraphStyle(
    "CoverSubject", parent=BODY, fontSize=13, leading=20, alignment=TA_CENTER,
))
story.append(Spacer(1, 3.2 * cm))
p("Равномерный сеточный поиск · Дихотомия · Золотое сечение · Фибоначчи · Брент", ParagraphStyle(
    "CoverMethods", parent=BODY, fontSize=10, leading=16, alignment=TA_CENTER,
))
story.append(Spacer(1, 2.2 * cm))
p("Полный отчёт с аналитическими выводами, численными экспериментами и графиками", ParagraphStyle(
    "CoverNote", parent=CAPTION, fontSize=10, leading=15,
))
story.append(PageBreak())

p("Содержание", ParagraphStyle(
    "TOCTitle", parent=H1, fontSize=18, alignment=TA_CENTER,
))
toc = TableOfContents()
toc.levelStyles = [
    ParagraphStyle(
        "TOCLevel0", parent=BODY, fontName="ReportFont-Bold",
        fontSize=10.5, leading=16, leftIndent=0, firstLineIndent=0,
    ),
    ParagraphStyle(
        "TOCLevel1", parent=BODY, fontSize=9.5, leading=14,
        leftIndent=16, firstLineIndent=0,
    ),
]
toc.dotsMinLevel = 0
story.append(toc)
story.append(PageBreak())

h1("Введение")
p("Цель работы — реализовать и сравнить методы минимизации функции одной переменной, не использующие производную. Исследуются точность, число обращений к функции, сокращение интервала неопределённости, поведение при нарушении унимодальности и влияние машинного округления.")
p("Для всех последовательных методов используется единое правило: при f(c) ≤ f(d) сохраняется интервал [a,d], иначе — [c,b]. Итоговой точкой для сеточного поиска, дихотомии, золотого сечения и Фибоначчи является середина последнего интервала. Числом обращений N_f считается только фактическое число вычислений функции; повторно используемые значения не увеличивают счётчик.")
formula(r"E_x=\inf_{x\in X_*}|\hat{x}-x|,\qquad E_f=f(\hat{x})-f_*")
p("Программная реализация выполнена на Python. Для хранения таблиц используется pandas, для графиков — Matplotlib. Встроенные реализации алгоритмов оптимизации не применялись.")

h1("1. Простые свойства унимодальных функций")
h2("1.1. Сохранение интервала, содержащего минимум")
p("Пусть a &lt; c &lt; d &lt; b. Обозначим через X_* множество точек минимума унимодальной функции. Слева от X_* функция строго убывает, на X_* постоянна, справа — строго возрастает.")
p("<b>(a) Если f(c) &lt; f(d), то [a,d] содержит точку минимума.</b> Предположим противное: весь X_* находится правее d. Тогда c и d лежат на участке строгого убывания, поэтому f(c) &gt; f(d), что противоречит условию. Следовательно, хотя бы одна точка X_* не правее d и принадлежит [a,d].")
p("<b>(b) Если f(c) &gt; f(d), то [c,b] содержит точку минимум.</b> Если бы весь X_* находился левее c, обе точки c и d находились бы на участке строгого возрастания и было бы f(c) &lt; f(d). Полученное противоречие доказывает утверждение.")
p("<b>(c) Если f(c)=f(d), то [c,d] содержит точку минимума.</b> Если X_* полностью левее c, то f(c) &lt; f(d); если полностью правее d, то f(c) &gt; f(d). Оба случая невозможны. Значит, X_* пересекается с [c,d].")

h2("1.2. Монотонные функции и оценка середины интервала")
p("У неубывающей функции минимум достигается в левом конце отрезка, у невозрастающей — в правом. Для строго возрастающей и строго убывающей функций эти точки единственны. Если x_* ∈ [a_k,b_k], а итоговая точка — середина интервала, то наибольшее расстояние от середины до любого x_* равно половине длины:")
formula(r"\hat{x}=\frac{a_k+b_k}{2},\qquad E_x\leq\frac{L_k}{2},\qquad L_k=b_k-a_k")

h2("1.3. Почему ошибки и длина интервала не взаимозаменяемы")
p("Пусть x\u0302 отстоит от c на h. Для (x−c)² получаем E_x=h и E_f=h², а для (x−c)⁴ — E_x=h и E_f=h⁴. Например, при h=10⁻³ ошибки по значению равны соответственно 10⁻⁶ и 10⁻¹², хотя ошибка по аргументу остаётся 10⁻³. Поэтому малая E_f не доказывает малую E_x.")
p("Малая длина итогового интервала гарантирует близость к глобальному минимуму только если выполнены предположения метода и интервал действительно содержит точку из X_*. На неунимодальной функции сравнения могут исключить глобальный минимум; далее алгоритм будет законно сужать интервал вокруг локального минимума. Этот случай подтверждается экспериментом раздела 5.")

h1("2. Реализация методов")
p("Реализованы четыре базовых метода и метод Брента. Каждый запуск возвращает найденную точку, значение функции, итоговый интервал, число итераций, N_f, причину остановки и историю. Для последовательных методов сохраняются границы и пробные точки каждой итерации.")
bullet("<b>Сеточный поиск:</b> отрезок разбивается на равные части, выбирается узел с наименьшим значением, итоговый интервал строится по соседним узлам.")
bullet("<b>Дихотомия:</b> вычисляются две точки вокруг середины, отстоящие на δ/2. За итерацию выполняется два новых вычисления функции.")
bullet("<b>Золотое сечение:</b> после начального этапа одна из двух внутренних точек используется повторно, поэтому за итерацию требуется одно новое значение.")
bullet("<b>Фибоначчи:</b> число шагов выбирается заранее по оценке через числа Фибоначчи; последний шаг с last_delta рассматривается отдельно.")
bullet("<b>Брент:</b> вершина интерполяционной параболы принимается только после защитных проверок, иначе выполняется золотое сечение.")
p("Во всех методах сначала вычисляются f(a) и f(b), значения кэшируются по координатам, а финальное f(x\u0302) добавляется только при необходимости. Предусмотрены остановки accuracy, budget, rounding и planned_steps; недопустимый параметр δ возвращает bad_delta. Контрольные проверки на постоянной функции f₀(x)=1 и функции (x−2)² с граничным минимумом пройдены всеми четырьмя базовыми методами.")

h1("3. Как изменяется промежуток неопределённости")
p("Эксперимент проведён на f(x)=(x−0.37)² при [a,b]=[−2,2], ε=10⁻⁶. Для дихотомии и последнего шага Фибоначчи δ=10⁻⁸.")
add_figure("task3_lengths.png", "Длины интервалов для дихотомии, золотого сечения и Фибоначчи")

h2("3.1. Дихотомия")
p("Независимо от выбранной стороны новая длина складывается из половины старого интервала и половины расстояния между пробными точками:")
formula(r"L_{k+1}=\frac{L_k}{2}+\frac{\delta}{2}")
formula(r"L_k=\frac{L_0}{2^k}+\delta\left(1-2^{-k}\right)")
formula(r"r_k=\frac{L_{k+1}}{L_k}=\frac{1}{2}+\frac{\delta}{2L_k}\longrightarrow\frac{1}{2}")
p("На начальных итерациях поправка δ/(2L_k) мала, но не равна нулю. По мере уменьшения L_k до величины порядка δ её влияние растёт, поэтому отношение сначала почти постоянно, а затем заметно отклоняется от 0.5. В эксперименте последний обычный коэффициент равен 0.50130729302.")

h2("3.2. Золотое сечение")
p("Для обычных шагов в точной арифметике коэффициент постоянен:")
formula(r"\rho=\frac{\sqrt{5}-1}{2}\approx0.61803398875,\qquad L_{k+1}=\rho L_k")
p("Все 31 экспериментальных коэффициента совпадают с ρ в пределах машинного округления. Предел отношения равен самому ρ.")

h2("3.3. Фибоначчи")
p("Если до завершения запланировано m обычных шагов, очередной коэффициент выражается отношением соседних чисел Фибоначчи:")
formula(r"r_m=\frac{F_{m+1}}{F_{m+2}},\qquad \lim_{m\to\infty}\frac{F_{m-1}}{F_m}=\frac{1}{\varphi}=\frac{\sqrt{5}-1}{2}=\rho")
p("Таким образом, при больших индексах обычные шаги приближаются к золотому сечению. В конце плана индексы малы, поэтому появляются значения 0.619048, 0.615385, 0.625, 0.6 и 0.666667. Последний специальный шаг не подчиняется этой формуле: в эксперименте его коэффициент равен примерно 0.5.")
add_figure("task3_ratios.png", "Коэффициенты сокращения: постоянные, предельные и последние шаги")
summary3 = []
for method in ["dichotomy", "golden", "fibonacci"]:
    ratios = task3[method]["ratios"]
    summary3.append([
        METHODS[method], len(ratios), fmt(ratios[0], 9),
        fmt(ratios[-2] if len(ratios) > 1 else ratios[-1], 9), fmt(ratios[-1], 9),
    ])
add_table(
    "Сводка коэффициентов сокращения",
    ["Метод", "Число", "Первый", "Предпоследний", "Последний"],
    summary3,
    widths=[4.2 * cm, 2 * cm, 2.7 * cm, 3 * cm, 2.7 * cm],
)

h1("4. Сравнение функций, точности и бюджета")
h2("4.1. Минимумы и монотонность")
function_rows = [
    ["f1=x", "−2", "{−2}", "Строго возрастает"],
    ["f2=−x", "−2", "{2}", "Строго убывает"],
    ["f3=(x−c)²", "0", "{c}", "Убывает до c, затем возрастает"],
    ["f4=|x−c|", "0", "{c}", "Убывает до c, затем возрастает"],
    ["f5=(x−c)⁴", "0", "{c}", "Убывает до c, затем возрастает"],
    ["f6=max{|x−c|−r,0}²", "0", "[c−r,c+r]=[−0.03;0.77]", "Убывает, постоянна на X_*, возрастает"],
]
add_table(
    "Точные минимумы при c=0.37, r=0.4",
    ["Функция", "f_*", "X_*", "Характер монотонности"],
    function_rows,
    widths=[4.2 * cm, 1.5 * cm, 4.5 * cm, 6 * cm],
    font_size=8.5,
)
p("Для f6 расстояние до множества минимумов имеет явный вид:")
formula(r"E_x=\max\{|x-c|-r,0\}")

h2("4.2. Заданная точность")
p("Сравнение выполнено для ε ∈ {10⁻²,10⁻⁴,10⁻⁶}. Для дихотомии и последнего шага Фибоначчи дополнительный параметр равен 0.01ε. Число узлов сетки n=⌈(b−a)/ε⌉+1. При ε=10⁻⁶ получается n=4 000 001; так как это превышает лимит 100 000 вычислений, запуски сетки заменены отметкой limit.")
add_figure("task4_nf_vs_eps.png", "Зависимость числа обращений N_f от требуемой точности", max_height=15.5 * cm)
p("У последовательных методов затраты растут логарифмически по точности. При ε=10⁻⁶ золотое сечение выполняет 35 вычислений, Фибоначчи — 34, дихотомия — 45. Сетка требует миллионы узлов и потому неприменима при таком лимите.")
cost_rows = []
for name in [f"f{i}" for i in range(1, 7)]:
    frame = accuracy[(accuracy["function"] == name) & (accuracy["eps"] == 1e-6)]
    row = [name]
    for method in ["grid", "dichotomy", "golden", "fibonacci"]:
        current = frame[frame["method"] == method].iloc[0]
        row.append("лимит" if current["stop_reason"] == "limit" else str(int(current["Nf"])))
    cost_rows.append(row)
add_table(
    "Затраты N_f при ε=10⁻⁶",
    ["Функция", "Сетка", "Дихотомия", "Золотое сечение", "Фибоначчи"],
    cost_rows,
    widths=[2 * cm, 2.5 * cm, 3 * cm, 3.5 * cm, 3 * cm],
)
add_figure("task4_length_vs_cost.png", "Итоговая длина интервала в зависимости от затрат", max_height=15.5 * cm)

h2("4.3. Ошибки по аргументу и значению")
add_figure("task4_ex_vs_cost.png", "Ошибка E_x в зависимости от затрат; полые маркеры обозначают нули", max_height=15.5 * cm)
add_figure("task4_ef_vs_cost.png", "Ошибка E_f в зависимости от затрат; полые маркеры обозначают нули", max_height=15.5 * cm)
p("Для f1 и f2 ошибки совпадают, поскольку |f(x)−f_*|=E_x. Для f3 ошибка по значению квадратична, а для f5 — четвёртой степени, поэтому очень маленькая E_f может сопровождаться заметно большей E_x. Лучший метод по E_x не обязан быть лучшим по E_f: это видно, например, при сравнении Брента и золотого сечения в разделе 7.")
p("Для f6 проверка ответа отличается принципиально: любая точка отрезка [−0.03;0.77] является точным минимумом. Поэтому E_x и E_f могут быть нулевыми задолго до исчезновения интервала неопределённости. Не стоит выбирать одну границу X_* как единственный эталон.")

h2("4.4. Заданный бюджет")
p("Для f3 и f6 использованы бюджеты N ∈ {10,20,40}. Внутренним шагам доступно не более N−3 новых значений после резервирования двух концов и одного финального вычисления. Все запуски остановлены по бюджету, и фактический N_f ни разу его не превысил.")
add_figure("task4_budget_errors.png", "Ошибки на f3 и f6 при ограниченном бюджете", max_height=16 * cm)
p("Одинаковое число итераций не означает одинаковые затраты: дихотомия при бюджетах 10, 20 и 40 выполняет 3, 8 и 18 итераций и использует 9, 19 и 39 обращений, а золотое сечение и Фибоначчи — 6, 16 и 36 итераций при 10, 20 и 40 обращениях. При известном бюджете заранее ограничивается число внутренних шагов; нельзя начинать шаг, для которого не хватает вычислений.")
p("На f3 увеличение бюджета устойчиво уменьшает ошибки последовательных методов. На f6 ошибка может быть нулевой уже при малом бюджете, если найденная точка попала на плато. При этом итоговый интервал ещё остаётся большим, что ещё раз показывает различие между длиной интервала и фактической ошибкой.")

h1("5. Что происходит без унимодальности")
p("Рассматривается функция")
formula(r"g(x)=\min\left\{(x-1.2)^2,(x+0.8)^2+0.15\right\}")
add_figure("task5_nonunimodal.png", "Графики g(x) на [−2,2] и [0.5,2]")
p("На [−2,2] глобальный минимум равен 0 и достигается при x=1.2. Вторая ветвь даёт локальный минимум 0.15 при x=−0.8. Формулы переключаются при x=0.1625: до этой точки после локального минимума функция возрастает, затем первая ветвь начинает убывать к глобальному минимуму. Следовательно, последовательность «убывание — возрастание» нарушается.")
p("На [0.5,2] точка переключения уже пройдена, поэтому g(x)=(x−1.2)². Этот отрезок унимодален, и глобальный минимум по-прежнему равен 0 при x=1.2.")
nonunimodal_rows = []
for row in nonunimodal:
    nonunimodal_rows.append([
        str(row["segment"]), METHODS[row["method"]], fmt(row["x"], 9),
        fmt(row["f_x"]), row["Nf"], fmt(row["interval_length"]), fmt(row["Ex"]), fmt(row["Ef"]),
    ])
add_table(
    "Результаты на неунимодальном и унимодальном отрезках, ε=10⁻⁴",
    ["Отрезок", "Метод", "x\u0302", "f(x\u0302)", "N_f", "Длина", "E_x", "E_f"],
    nonunimodal_rows,
    widths=[2 * cm, 2.5 * cm, 2.1 * cm, 2 * cm, 1.2 * cm, 1.8 * cm, 2 * cm, 2 * cm],
    font_size=7.5,
)
p("На [−2,2] золотое сечение, Фибоначчи и дихотомия уже на первой итерации исключают точку 1.2 и сходятся к локальному минимуму возле −0.8 с E_f≈0.15. Сеточный поиск находит глобальный минимум, поскольку узел 1.2 входит в использованную равномерную сетку. Это удачное совпадение не делает сетку универсально надёжной при любом расположении минимума между узлами.")
exclusion_rows = []
for row in nonunimodal:
    if row["segment"] != [-2, 2] or row["method"] == "grid":
        continue
    for record in row["history"]:
        before = record["interval_before"]
        after = record["interval_after"]
        if before[0] <= 1.2 <= before[1] and not (after[0] <= 1.2 <= after[1]):
            exclusion_rows.append([
                METHODS[row["method"]], record["iteration"],
                f'[{fmt(record["c"])}, {fmt(record["d"])}]',
                f'{fmt(record["f_c"])} &lt; {fmt(record["f_d"])}',
                f'[{fmt(after[0])}, {fmt(after[1])}]',
            ])
            break
add_table(
    "Первый шаг, исключивший глобальный минимум x=1.2",
    ["Метод", "Итерация", "[c,d]", "Сравнение", "Новый интервал"],
    exclusion_rows,
    widths=[3 * cm, 1.7 * cm, 3.4 * cm, 4.3 * cm, 3.8 * cm],
    font_size=7.5,
)
p("Во всех трёх случаях f(c)&lt;f(d), поэтому сохраняется левый интервал [a,d], не содержащий 1.2. Длина последующего интервала продолжает уменьшаться, однако она характеризует лишь локализацию локального минимума. Удачный запуск на отдельной неунимодальной функции не доказывает глобальную сходимость: доказательство выбора интервала опирается именно на унимодальность.")

h1("6. Масштабирование значений функции")
h2("6.1. Инвариантность в точной арифметике")
p("Для f3 и f5 исследуется f\u0303(x)=A f(x)+B при A&gt;0. Если f(u)&lt;f(v), то A f(u)&lt;A f(v), а после прибавления B неравенство сохраняется. Аналогично сохраняются строгое неравенство в другую сторону и равенство. Следовательно, порядок значений и множество точек минимума не меняются:")
formula(r"\min_x\widetilde{f}(x)=A f_*+B,\qquad \widetilde{X}_*=X_*")
p("Метод сравнений принимает решения только по знаку разности f(c)−f(d). В точной арифметике масштабирование не меняет этот знак, поэтому при одинаковых параметрах и правиле равенства повторяются все интервалы, точки и затраты.")

h2("6.2. Эксперименты и потеря сравнений")
p("Золотое сечение запущено при ε=10⁻⁶ для A ∈ {10⁻¹²,1,10¹²}, B ∈ {0,10¹⁶}. Эталоном служит A=1, B=0. Во всех 12 запусках N_f=35 и выполнена 31 итерация, но при B=10¹⁶ меняются сравнения и итоговые точки.")
scaling_rows = []
for _, row in scaling.iterrows():
    scaling_rows.append([
        row["function"], fmt(row["A"]), fmt(row["B"]), fmt(row["x"], 9),
        fmt(row["Ex"]), fmt(row["Ef"]), fmt(row["interval_length"]),
        int(row["changed_comparisons"]), int(row["changed_decisions"]),
    ])
add_table(
    "Масштабирование: ошибки по исходной функции и изменения сравнений",
    ["Функция", "A", "B", "x\u0302", "E_x", "E_f", "Длина", "Сравнения", "Решения"],
    scaling_rows,
    widths=[1.4 * cm, 1.7 * cm, 1.8 * cm, 2.3 * cm, 2 * cm, 2 * cm, 1.8 * cm, 1.7 * cm, 1.5 * cm],
    font_size=7.2,
)
add_figure("task6_scaling_errors.png", "Ошибка E_x после масштабирования значений f3 и f5")
p("При B=0 точки и интервалы полностью совпали с эталоном. При A=10⁻¹² и B=10¹⁶ уже на первой итерации эталонное сравнение f(c)&gt;f(d) превращается в машинное равенство f\u0303(c)=f\u0303(d)=10¹⁶. По правилу равенства выбирается левый интервал вместо правого; поиск смещается к левому краю, и E_x≈2.37.")
p("При A=1 и B=10¹⁶ обе функции дают x\u0302≈−0.63 и E_x≈1. При A=10¹² различия сохраняются дольше: первое изменение решения у f3 происходит только на итерации 30, а у f5 — на итерации 17. Тем не менее ошибки остаются заметными, особенно E_x≈10⁻³ у f5.")
p("Математическая инвариантность не означает инвариантность машинного счёта. Операция fl(Af+B) округляет результат; при большом B малые различия Af могут полностью исчезнуть. Поэтому точность оценивается по исходной функции f(x\u0302), а не по разности больших смещённых значений. Дополнительная высокоточная проверка не требуется: ложные равенства и изменённые решения видны непосредственно в сохранённой истории.")

h1("7. Реализация метода Брента")
h2("7.1. Параболическая интерполяция")
p("По трём различным точкам (x₁,y₁), (x₂,y₂), (x₃,y₃) строится многочлен P(t)=At²+Bt+C. Выделение полного квадрата даёт вершину t=−B/(2A) без использования производной. После подстановки интерполяционного многочлена Лагранжа получается рабочая формула:")
formula(r"p=x_2-\frac{1}{2}\frac{(x_2-x_1)^2(y_2-y_3)-(x_2-x_3)^2(y_2-y_1)}{(x_2-x_1)(y_2-y_3)-(x_2-x_3)(y_2-y_1)}", max_width=16 * cm)
p("В алгоритме x — лучшая найденная точка, w — вторая по качеству, v — предыдущее значение w. Вершина вычисляется через (v,f(v)), (x,f(x)), (w,f(w)).")

h2("7.2. Условия принятия шага и остановка")
p("Параболический кандидат отклоняется при совпадении точек, нулевом знаменателе, не конечном результате, выходе за [a,b], слишком малом расстоянии до x или границы, а также при недостаточном сокращении по сравнению с предыдущим большим шагом. В этих случаях выполняется золотое сечение. Тип каждого шага и причина отказа записаны в историю.")
p("Использован фактический критерий b−a≤2ε, то есть тот же критерий длины интервала, что и для золотого сечения. Итоговая точка — середина интервала. Поэтому заявленная гарантия E_x≤ε сохраняется при условии, что минимум остаётся внутри интервала.")

h2("7.3. Сравнение с золотым сечением")
brent_rows = []
for function in ["f3", "f4", "f5"]:
    for eps in [1e-4, 1e-6]:
        for method in ["brent", "golden"]:
            row = brent[(brent["function"] == function) & (brent["eps"] == eps) & (brent["method"] == method)].iloc[0]
            brent_rows.append([
                function, METHODS[method], fmt(eps), int(row["Nf"]), int(row["iterations"]),
                int(row["parabolic_steps"]), fmt(row["interval_length"]),
                fmt(row["Ex"]), fmt(row["Ef"]), row["stop_reason"],
            ])
add_table(
    "Метод Брента и золотое сечение на f3, f4, f5",
    ["Функция", "Метод", "ε", "N_f", "Итер.", "Параб.", "Длина", "E_x", "E_f", "Стоп"],
    brent_rows,
    widths=[1.2 * cm, 2.3 * cm, 1.4 * cm, 1 * cm, 1.1 * cm, 1.2 * cm, 1.8 * cm, 1.8 * cm, 1.8 * cm, 1.8 * cm],
    font_size=6.8,
)
add_figure("task7_brent_costs.png", "Сравнение затрат Брента и золотого сечения")
p("Брент не увеличил затраты ни в одном запуске. Для f3 экономия составила одно обращение: парабола быстро находит вершину, но критерий длины требует продолжать сужать интервал. Для f4 экономия равна 3 и 7 обращениям при ε=10⁻⁴ и 10⁻⁶, для f5 — 3 и 10 соответственно.")
p("Меньшие затраты не всегда означают меньшую обе ошибки. Например, на f5 при ε=10⁻⁴ золотое сечение даёт меньшие E_x и E_f, хотя Брент использует меньше вычислений. При ε=10⁻⁶ Брент на f5 получает E_x≈9.71·10⁻¹¹ против 2.41·10⁻⁷ у золотого сечения. Результат зависит не только от числа шагов, но и от расположения последнего интервала.")

h1("Общие выводы")
bullet("Для унимодальных функций правило сравнения гарантирует сохранение хотя бы одной точки глобального минимума в текущем интервале.")
bullet("Золотое сечение имеет постоянный коэффициент ρ≈0.618034; дихотомия стремится к 0.5, но тратит два вычисления за итерацию; обычные шаги Фибоначчи асимптотически приближаются к золотому сечению.")
bullet("При заданной точности последовательные методы существенно экономичнее равномерной сетки. При известном бюджете необходимо планировать не только итерации, но и фактические обращения к функции.")
bullet("Ошибки E_x и E_f следует различать, а для отрезка минимумов использовать расстояние до множества X_*.")
bullet("Без унимодальности малая длина интервала не доказывает нахождение глобального минимума.")
bullet("Положительное масштабирование сохраняет решения в точной арифметике, но большой сдвиг способен уничтожить различия значений в машинном счёте.")
bullet("Брент сочетает быстрые параболические шаги с надёжным золотым сечением и в проведённых опытах не проиграл золотому сечению по N_f.")

story.append(PageBreak())
h1("Приложение А. Полные таблицы заданной точности")
p("Для сетки указано теоретическое число узлов n. Строки limit не содержат численного результата, поскольку запуск превысил бы 100 000 обращений. Остальные обозначения: L — длина итогового интервала, x\u0302 — его середина.")
for eps in [1e-2, 1e-4, 1e-6]:
    rows = []
    frame = accuracy[accuracy["eps"] == eps]
    for function in [f"f{i}" for i in range(1, 7)]:
        for method in ["grid", "dichotomy", "golden", "fibonacci"]:
            row = frame[(frame["function"] == function) & (frame["method"] == method)].iloc[0]
            rows.append([
                function, METHODS[method],
                int(row["theoretical_nodes"]) if method == "grid" else "—",
                int(row["Nf"]) if not pd.isna(row["Nf"]) else "—",
                fmt(row["interval_length"]), fmt(row["x"], 8),
                fmt(row["Ex"]), fmt(row["Ef"]), row["stop_reason"],
            ])
    add_table(
        f"Все методы и функции при ε={eps:g}",
        ["Функция", "Метод", "n", "N_f", "L", "x\u0302", "E_x", "E_f", "Стоп"],
        rows,
        widths=[1.2 * cm, 2.2 * cm, 1.6 * cm, 1.2 * cm, 1.8 * cm, 2 * cm, 1.8 * cm, 1.8 * cm, 1.8 * cm],
        font_size=6.8,
    )
    if eps != 1e-6:
        story.append(PageBreak())

story.append(PageBreak())
h1("Приложение Б. Полные таблицы заданного бюджета")
budget_rows = []
for function in ["f3", "f6"]:
    for method in ["grid", "dichotomy", "golden", "fibonacci"]:
        for budget_value in [10, 20, 40]:
            row = budget[(budget["function"] == function) & (budget["method"] == method) & (budget["budget"] == budget_value)].iloc[0]
            budget_rows.append([
                function, METHODS[method], budget_value, int(row["Nf"]), int(row["iterations"]),
                fmt(row["interval_length"]), fmt(row["x"], 8), fmt(row["Ex"]), fmt(row["Ef"]), row["stop_reason"],
            ])
add_table(
    "Результаты для f3 и f6 при бюджетах 10, 20, 40",
    ["Функция", "Метод", "Бюджет", "N_f", "Итер.", "L", "x\u0302", "E_x", "E_f", "Стоп"],
    budget_rows,
    widths=[1.2 * cm, 2.2 * cm, 1.4 * cm, 1 * cm, 1.1 * cm, 1.8 * cm, 2 * cm, 1.8 * cm, 1.8 * cm, 1.8 * cm],
    font_size=6.8,
)

h1("Приложение В. Воспроизводимость и проверки")
p("Основные программные файлы:")
bullet("methods.py — четыре базовых метода, интерполяционная вершина и метод Брента.")
bullet("report_experiments.py — полные запуски заданий 3 и 4 с сохранением результатов.")
bullet("budget_experiments.py — эксперименты с заданным бюджетом.")
bullet("ex_not_inu.py — неунимодальная функция и поиск первого исключения глобального минимума.")
bullet("exp_mod_func.py — масштабирование и сравнение историй с эталоном.")
bullet("brent_experiments.py — сравнение Брента с золотым сечением.")
bullet("report_plots.py — все графики отчёта; tests.py — контрольные проверки.")
p("Проверено: 72 строки точности (66 запусков и 6 limit), 24 бюджетных запуска, 12 масштабирований и 12 сравнений Брента. Бюджеты не превышены, длины соответствуют критерию, ошибки вычислены по исходным функциям.")


doc = ReportDoc(
    str(OUTPUT),
    pagesize=A4,
    rightMargin=2 * cm,
    leftMargin=2 * cm,
    topMargin=1.8 * cm,
    bottomMargin=1.6 * cm,
    title="Лабораторная работа 2. Поиск минимума без производной",
    author="Отчёт по численным методам",
    subject="Методы одномерной минимизации без производной",
)
doc.multiBuild(story, onFirstPage=cover_page, onLaterPages=header_footer)
print(f"Отчёт сохранён: {OUTPUT}")
