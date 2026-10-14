"""Лабораторная №3: метод множителей Лагранжа, вариант 2.

Ответы не заданы в коде: система автоматически строится и решается SymPy.
"""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import sympy as sp


def solve_lagrange(objective, constraints, variables):
    """Все действительные решения системы для данных полиномиальных задач.

    Не является универсальным доказательством полноты для произвольных функций.
    Нерегулярные допустимые точки требуют отдельного исследования.
    """
    multipliers = sp.symbols(f"lambda_1:{len(constraints) + 1}", real=True)
    lagrangian = objective + sum(lam * g for lam, g in zip(multipliers, constraints))
    equations = [sp.diff(lagrangian, v) for v in variables] + list(constraints)
    unknowns = tuple(variables) + tuple(multipliers)
    solutions = sp.solve(equations, unknowns, dict=True)
    jacobian = sp.Matrix(constraints).jacobian(variables)
    hessian = sp.hessian(lagrangian, variables)
    candidates = []
    for sol in solutions:
        if any(v not in sol for v in unknowns):
            raise ValueError("Солвер вернул параметрическое решение; нужен отдельный анализ")
        if any(sol[v].is_real is not True for v in unknowns):
            continue
        residuals = [sp.simplify(eq.subs(sol)) for eq in equations]
        if any(r != 0 for r in residuals):
            raise ValueError("Кандидат не удовлетворяет системе")
        j = jacobian.subs(sol)
        rank = j.rank()
        tangent_basis = j.nullspace()
        reduced = None
        kind = "Нужен отдельный анализ"
        if rank == len(constraints) and tangent_basis:
            z = sp.Matrix.hstack(*tangent_basis)
            reduced = sp.simplify(z.T * hessian.subs(sol) * z)
            if reduced.is_positive_definite:
                kind = "Строгий условный локальный минимум"
            elif reduced.is_negative_definite:
                kind = "Строгий условный локальный максимум"
        candidates.append({"solution": sol, "value": sp.simplify(objective.subs(sol)),
                           "residuals": residuals, "rank": rank,
                           "reduced_hessian": reduced, "kind": kind})
    candidates.sort(key=lambda c: tuple(float(c["solution"][v]) for v in variables))
    return lagrangian, equations, candidates


def variant_two():
    x, y = sp.symbols("x y", real=True)
    objective = x * y
    constraints = [x**2 + y**2 - 8]
    return (x, y), objective, constraints


def save_plots(candidates, variables, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    x, y = variables
    grid = np.linspace(-3.4, 3.4, 350)
    xx, yy = np.meshgrid(grid, grid)
    theta = np.linspace(0, 2 * np.pi, 700)
    radius = np.sqrt(8)
    fig, ax = plt.subplots(figsize=(7, 6))
    contour = ax.contour(xx, yy, xx * yy, levels=[-8, -4, -2, 0, 2, 4, 8],
                         colors="gray", alpha=.6)
    ax.clabel(contour, inline=True, fontsize=9)
    ax.plot(radius * np.cos(theta), radius * np.sin(theta), color="#2563eb",
            linewidth=2.3, label="Допустимая окружность")
    for c in candidates:
        px, py = (float(c["solution"][v]) for v in variables)
        color = "#dc2626" if "максимум" in c["kind"] else "#059669"
        ax.scatter(px, py, s=65, color=color, zorder=5)
        ax.annotate(f"({px:g}; {py:g}), f = {float(c['value']):g}", (px, py),
                    xytext=(6, 9), textcoords="offset points", fontsize=9)
    ax.set(xlabel="x", ylabel="y", title="f(x, y) = xy при x² + y² = 8")
    ax.set_aspect("equal")
    ax.grid(alpha=.2)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(output / "constraint_and_extrema.png", dpi=180)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(theta, 4 * np.sin(2 * theta), color="#2563eb", linewidth=2)
    for c in candidates:
        px, py = (float(c["solution"][v]) for v in variables)
        t = np.arctan2(py, px) % (2 * np.pi)
        ax.scatter(t, float(c["value"]), color="#dc2626", s=50, zorder=5)
    ax.set(xlabel="θ, радианы", ylabel="f(θ)",
           title="Целевая функция на окружности: f(θ) = 4 sin(2θ)")
    ax.grid(alpha=.25)
    fig.tight_layout()
    fig.savefig(output / "objective_on_circle.png", dpi=180)
    plt.close(fig)


def run(output):
    variables, objective, constraints = variant_two()
    lagrangian, equations, candidates = solve_lagrange(objective, constraints, variables)
    print("Вариант 2 (номер в потоке 14)")
    print("f =", objective, "; h =", constraints[0])
    print("L =", lagrangian)
    print("Система:")
    for eq in equations:
        print(sp.sstr(eq), "= 0")
    data = []
    for c in candidates:
        print("\n", c["solution"], "f =", c["value"])
        print("Невязки полной системы:", c["residuals"])
        print("Ранг Якоби:", c["rank"], "Редуцированный Гессиан:", c["reduced_hessian"])
        print(c["kind"])
        data.append({"solution": {str(k): str(v) for k, v in c["solution"].items()},
                     "value": str(c["value"]), "residuals": list(map(str, c["residuals"])),
                     "rank": c["rank"], "reduced_hessian": str(c["reduced_hessian"]),
                     "classification": c["kind"]})
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    save_plots(candidates, variables, output / "plots")
    return candidates


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", default=str(Path(__file__).parent))
    run(parser.parse_args().out_dir)
