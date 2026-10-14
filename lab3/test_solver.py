"""Проверка полноты корней, невязок и классификации выбранного варианта."""
import sympy as sp
from main import solve_lagrange, variant_two


def test_variant_two():
    variables, f, constraints = variant_two()
    _, _, candidates = solve_lagrange(f, constraints, variables)
    actual = {tuple(c["solution"][v] for v in variables) for c in candidates}
    assert actual == {(-2, -2), (-2, 2), (2, -2), (2, 2)}
    assert sorted(c["value"] for c in candidates) == [-4, -4, 4, 4]
    for c in candidates:
        assert c["rank"] == 1
        assert c["residuals"] == [0, 0, 0]
        assert ("минимум" in c["kind"]) == (c["value"] == -4)


def test_two_constraints():
    x, y, z = sp.symbols("x y z", real=True)
    _, equations, points = solve_lagrange(x*x+y*y+z*z, [x+y-2, y-z], (x, y, z))
    assert len(equations) == 5 and len(points) == 1
    assert points[0]["value"] == sp.Rational(8, 3)
    assert points[0]["rank"] == 2


if __name__ == "__main__":
    test_variant_two()
    test_two_constraints()
    print("Проверки полноты решений, невязок, классификации и двух ограничений пройдены.")
