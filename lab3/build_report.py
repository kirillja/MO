"""Воспроизводимое построение отчёта из аналитического решения и вывода солвера."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Image
import matplotlib
from main import run, variant_two

BASE = Path(__file__).resolve().parent
FONT = Path(matplotlib.get_data_path()) / "fonts/ttf"
pdfmetrics.registerFont(TTFont("DejaVu", str(FONT / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuBold", str(FONT / "DejaVuSans-Bold.ttf")))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle("BodyRu", fontName="DejaVu", fontSize=10, leading=15, spaceAfter=8))
styles.add(ParagraphStyle("HeadRu", fontName="DejaVuBold", fontSize=15, leading=20, spaceAfter=14))
styles.add(ParagraphStyle("TitleRu", fontName="DejaVuBold", fontSize=21, leading=29, alignment=TA_CENTER, spaceAfter=20))
styles.add(ParagraphStyle("FormulaRu", fontName="DejaVu", fontSize=11, leading=17, leftIndent=12, spaceAfter=10))
styles.add(ParagraphStyle("SmallRu", fontName="DejaVu", fontSize=8, leading=12, spaceAfter=8))
story = []


def p(text, style="BodyRu"):
    story.append(Paragraph(escape(text).replace("\n", "<br/>"), styles[style]))


def page(title):
    story.append(PageBreak())
    p(title, "HeadRu")


def footer(canvas, doc):
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(20*mm, 12*mm, "Кудрявцев Кирилл · Методы оптимизации · Вариант 2")
    canvas.drawRightString(190*mm, 12*mm, str(doc.page))


if __name__ == "__main__":
    candidates = run(BASE)
    variables, _, _ = variant_two()
    story.append(Spacer(1, 32*mm))
    p("Лабораторная работа №3", "TitleRu")
    p("Метод множителей Лагранжа", "TitleRu")
    p("Дисциплина: Методы оптимизации")
    p("Студент: Кудрявцев Кирилл")
    p("Поток: 1.1")
    p("Номер в списке потока: 14")
    p("Вариант: 2 (14 mod 12 = 2)")
    p("Дата: 14 октября 2026 года")
    story.append(Spacer(1, 18*mm))
    p("Цель работы", "HeadRu")
    p("Освоить построение функции Лагранжа, найти все допустимые стационарные точки, установить тип и глобальность экстремумов и проверить аналитическое решение программно.")
    p("Индивидуальное задание", "HeadRu")
    p("Найти условные минимум и максимум функции f(x, y) = xy при ограничении x² + y² = 8. Переменные x и y действительные. Задача взята из таблицы вариантов в lagrange-lecture.html преподавателя.")
    page("1. Постановка и теория")
    p("Допустимое множество D = {(x, y) ∈ ℝ² : x² + y² = 8} - окружность радиуса 2√2. Оно непустое: например, (2√2, 0) ∈ D. Множество замкнуто и ограничено, поэтому компактно. Функция xy непрерывна; по теореме Вейерштрасса глобальные минимум и максимум существуют.")
    p("Запишем ограничение в требуемой форме:")
    p("h(x, y) = x² + y² - 8 = 0.", "FormulaRu")
    p("Имеем две переменные и одно ограничение. Функции f и h гладкие. Градиент ограничения ∇h = (2x, 2y) обращается в ноль только в начале координат, которое не принадлежит D. Следовательно, все допустимые точки регулярны; нерегулярных допустимых точек нет.")
    p("В регулярной точке условного экстремума ∇f + λ∇h = 0. Это необходимое условие: оно даёт кандидатов, а характер и глобальность требуют отдельного доказательства.")
    p("Выбираю знак «плюс» перед множителем:")
    p("L(x, y, λ) = xy + λ(x² + y² - 8).", "FormulaRu")
    p("Частные производные:")
    p("∂L/∂x = y + 2λx;\n∂L/∂y = x + 2λy;\n∂L/∂λ = x² + y² - 8.", "FormulaRu")
    p("Полная система Лагранжа:")
    p("y + 2λx = 0;\nx + 2λy = 0;\nx² + y² = 8.", "FormulaRu")
    page("2. Аналитическое решение системы")
    p("Сначала проверю возможность нулевых координат. Если x = 0, то первое уравнение даёт y = 0. Это противоречит ограничению. Аналогично y = 0 невозможно. Значит, в каждом решении x ≠ 0 и y ≠ 0.")
    p("Умножу первое уравнение на x, второе на y и вычту:")
    p("xy + 2λx² = 0;\nxy + 2λy² = 0;\n2λ(x² - y²) = 0.", "FormulaRu")
    p("Если λ = 0, первые два уравнения снова дают x = y = 0, что недопустимо. Следовательно, λ ≠ 0 и x² = y². Возможны ровно две ветви: y = x и y = -x. Ни одна ветвь не потеряна при делении.")
    p("Ветвь I: y = x", "HeadRu")
    p("Из ограничения 2x² = 8 получаю x = ±2. Первое уравнение имеет вид x(1 + 2λ) = 0. Так как x ≠ 0, λ = -1/2. Кандидаты: (2, 2, -1/2) и (-2, -2, -1/2). В обеих точках xy = 4.")
    p("Ветвь II: y = -x", "HeadRu")
    p("Снова 2x² = 8, поэтому x = ±2. Первое уравнение: x(-1 + 2λ) = 0. Отсюда λ = 1/2. Кандидаты: (2, -2, 1/2) и (-2, 2, 1/2). В обеих точках xy = -4.")
    p("Полнота решения", "HeadRu")
    p("Все допустимые точки регулярны. Для любого экстремума система Лагранжа необходима, а её решения исчерпываются двумя разобранными ветвями. Поэтому найденные четыре точки содержат все возможные глобальные экстремумы.")
    page("3. Допустимость, тип и глобальность")
    p("Во всех четырёх точках x² + y² - 8 = 4 + 4 - 8 = 0. При подстановке соответствующего λ обе производные также равны нулю. Полные невязки системы: (0, 0, 0).")
    p("Глобальные оценки", "HeadRu")
    p("Из неотрицательности квадратов:")
    p("(x - y)² = 8 - 2xy ≥ 0  ⇒  xy ≤ 4;\n(x + y)² = 8 + 2xy ≥ 0  ⇒  xy ≥ -4.", "FormulaRu")
    p("Верхняя граница достигается тогда и только тогда, когда x = y: в точках (2, 2) и (-2, -2). Нижняя граница достигается тогда и только тогда, когда x = -y: в точках (2, -2) и (-2, 2). Таким образом, f_max = 4 и f_min = -4. Это доказательство действует на всём допустимом множестве, а не только в стационарных точках.")
    p("Дополнительная проверка второго порядка", "HeadRu")
    p("Гессиан Лагранжиана по исходным переменным:")
    p("H = [[2λ, 1], [1, 2λ]].", "FormulaRu")
    p("Касательные направления v удовлетворяют xv₁ + yv₂ = 0. При y = x, λ = -1/2 можно взять v = (t, -t): vᵀHv = -4t² < 0 при t ≠ 0. Это строгие условные локальные максимумы. При y = -x, λ = 1/2 берём v = (t, t): vᵀHv = 4t² > 0. Это строгие условные локальные минимумы.")
    p("Каждый экстремум строгий локально на окружности, но глобальный экстремум не единственен: для каждого типа есть две точки.")
    p("Смысл множителя", "HeadRu")
    p("Для семейства x² + y² = c, c > 0, имеем V_max(c) = c/2 и V_min(c) = -c/2. При соглашении L = f + λ(x² + y² - c) производная V'(c) = -λ. Поэтому увеличение c на Δc меняет максимум на Δc/2, а минимум на -Δc/2.")
    page("4. Программная проверка и сопоставление")
    p("В main.py функция solve_lagrange получает целевую функцию, ограничения и переменные. Она автоматически строит L, вычисляет производные через SymPy, решает полную систему через sympy.solve, проверяет действительность решений, все невязки, ранг Якоби и Гессиан на касательном пространстве. Готовый оптимизатор не используется; корни и значения функции не записаны заранее в программе.")
    p("Для данного варианта полнота корней подтверждена аналитическим разбором двух ветвей. Для произвольных функций символический солвер не гарантирует универсального решения; нерегулярные точки нужно исследовать отдельно.")
    rows = [["Точка (x; y)", "λ", "f, вручную", "f, SymPy", "Тип"]]
    for c in candidates:
        sol = c["solution"]
        x, y = (sol[v] for v in variables)
        lam = next(val for var, val in sol.items() if var not in variables)
        rows.append([f"({x}; {y})", str(lam), "4" if x == y else "-4", str(c["value"]),
                     "max" if "максимум" in c["kind"] else "min"])
    table = Table(rows, colWidths=[100, 60, 100, 100, 80])
    table.setStyle(TableStyle([("FONTNAME", (0,0), (-1,-1), "DejaVu"),
                              ("FONTNAME", (0,0), (-1,0), "DejaVuBold"),
                              ("FONTSIZE", (0,0), (-1,-1), 9),
                              ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e2e8f0")),
                              ("GRID", (0,0), (-1,-1), .5, colors.HexColor("#94a3b8")),
                              ("TOPPADDING", (0,0), (-1,-1), 9),
                              ("BOTTOMPADDING", (0,0), (-1,-1), 9)]))
    story.append(table)
    story.append(Spacer(1, 12))
    p("Для каждого кандидата ранг Якоби ограничения равен 1. Редуцированный Гессиан равен [-4] в максимумах и [4] в минимумах при выбранном SymPy базисе касательной. Результаты записаны в results.json. Ручное решение и солвер дают одни и те же координаты, множители и значения цели.")
    p("В test_solver.py проверяются полный набор четырёх корней, значения функции, нулевые невязки, регулярность и классификация. Отдельная задача с двумя равенствами проверяет, что программа использует отдельный множитель для каждого ограничения.")
    p("Запуск", "HeadRu")
    p("python -m pip install -r requirements.txt\npython main.py\npython test_solver.py\npython build_report.py", "FormulaRu")
    p("Для интерактивного запуска приложен lab3.ipynb: он содержит алгоритм, выполненные ячейки и графики; его можно открыть в Google Colab.")
    page("5. Визуализация")
    story.append(Image(str(BASE / "plots/constraint_and_extrema.png"), width=143*mm, height=123*mm))
    p("Рисунок 1. Окружность ограничения, линии уровня xy и все четыре точки экстремума.", "SmallRu")
    story.append(Image(str(BASE / "plots/objective_on_circle.png"), width=166*mm, height=83*mm))
    p("Рисунок 2. Параметризация x = 2√2 cos θ, y = 2√2 sin θ даёт f(θ) = 4 sin(2θ). Значения лежат между -4 и 4.", "SmallRu")
    page("6. Вывод и исходный код")
    p("Я решил задачу условной оптимизации варианта 2 методом множителей Лагранжа. Нашёл все четыре стационарные точки и проверил их допустимость. Глобальный максимум 4 достигается в (2, 2) и (-2, -2), глобальный минимум -4 - в (2, -2) и (-2, 2). Аналитическое решение полностью совпало с программным. Применимость метода обеспечена гладкостью функций и ненулевым градиентом ограничения на окружности; глобальность доказана отдельными оценками.")
    p("Ключевой фрагмент программы", "HeadRu")
    p("lagrangian = objective + sum(\n    lam * g for lam, g in zip(multipliers, constraints))\nequations = [sp.diff(lagrangian, v) for v in variables]\nequations += list(constraints)\nunknowns = tuple(variables) + tuple(multipliers)\nsolutions = sp.solve(equations, unknowns, dict=True)", "FormulaRu")
    p("Проверка кандидата выполняется подстановкой во все уравнения системы: residuals = [sp.simplify(eq.subs(sol)) for eq in equations]. Полный воспроизводимый код приложен в main.py; скрипт build_report.py строит этот отчёт, используя результаты реального запуска.")
    p("Материалы преподавателя", "HeadRu")
    p("Источник задания: a-smetanin/itmo-mo, Практика 3, lagrange-lecture.html, таблица вариантов. Методические указания к лабораторной работе.pdf использованы для структуры отчёта и теории.", "SmallRu")
    p("https://github.com/a-smetanin/itmo-mo/tree/master/Практика%203", "SmallRu")
    doc = SimpleDocTemplate(str(BASE / "report.pdf"), pagesize=(210*mm, 297*mm),
                            rightMargin=20*mm, leftMargin=20*mm, topMargin=18*mm,
                            bottomMargin=22*mm, title="Лабораторная №3 - Метод Лагранжа - Вариант 2",
                            author="Кудрявцев Кирилл")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("PDF создан:", BASE / "report.pdf")
