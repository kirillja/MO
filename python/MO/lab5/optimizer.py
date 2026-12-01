"""Вариант 14: рой частиц с выбором лидера по критерию Метрополиса."""
from __future__ import annotations

import numpy as np

DEFAULTS = dict(
    mode="hybrid",
    pop_size=40,
    inertia=0.72,
    cognitive=1.49,
    social=1.49,
    speed_limit=0.20,
    anneal_share=0.80,
    cooling=1e-6,
    sa_step=0.18,
)


class Budget:
    """Учёт вычислений, лучшей точки и истории. Используйте self.eval вместо f."""

    def __init__(self, f, bounds, max_nfe, constraints=None, penalty=1e6):
        self.f, self.max_nfe = f, max_nfe
        self.lo = np.array([b[0] for b in bounds], dtype=float)
        self.hi = np.array([b[1] for b in bounds], dtype=float)
        self.constraints = list(constraints or [])
        self.penalty = penalty
        self.nfe = 0
        self.best_x, self.best_f = None, np.inf
        self.history, self.switches, self.snapshots, self.path = [], [], [], []

    @property
    def left(self) -> int:
        return self.max_nfe - self.nfe

    def clip(self, x):
        return np.clip(x, self.lo, self.hi)

    def violation(self, x):
        return sum(max(0.0, g(x)) for g in self.constraints)

    def eval(self, x) -> float:
        """Значение со штрафом за нарушение ограничений; inf, если бюджет исчерпан."""
        if self.nfe >= self.max_nfe:
            return np.inf
        x = self.clip(np.asarray(x, dtype=float))
        self.nfe += 1
        fx = float(self.f(x))
        v = self.violation(x)
        val = fx + self.penalty * v
        if v == 0 and fx < self.best_f:
            self.best_f, self.best_x = fx, x.copy()
            self.path.append(x.copy())
        self.history.append(self.best_f)
        return val

    def stage(self, name):
        self.switches.append((self.nfe, name))

    def snap(self, name, points):
        self.snapshots.append((self.nfe, name, np.array(points, dtype=float).copy()))

    def result(self):
        x = self.best_x if self.best_x is not None else (self.lo + self.hi) / 2
        return {"x": x, "f": self.best_f, "nfe": self.nfe, "history": self.history,
                "switches": self.switches, "snapshots": self.snapshots, "path": self.path}


def accept(delta, temperature, rng):
    return delta <= 0 or rng.random() < np.exp(-delta / temperature)


def temperature_scale(values):
    finite = values[np.isfinite(values)]
    if not finite.size:
        return 1.0
    return max(float(np.median(finite) - finite.min()), 1e-12)


def temperature(start, cooling, nfe, first, stop):
    progress = min(1.0, (nfe - first) / max(1, stop - first))
    return start * cooling**progress


def particle_swarm(B, rng, points, values, start_temp, p):
    first = B.nfe
    anneal_until = first
    if p["mode"] == "hybrid":
        anneal_until += int(B.left * p["anneal_share"])
    annealing = first < anneal_until
    B.stage("PSO + отжиг" if annealing else "PSO")
    velocity_limit = p["speed_limit"] * (B.hi - B.lo)
    velocity = rng.uniform(-velocity_limit, velocity_limit, size=points.shape)
    personal = points.copy()
    scores = values.copy()
    leader = points[np.argmin(values)].copy()
    leader_score = values.min()

    while B.left:
        if annealing and B.nfe >= anneal_until:
            B.snap("смена лидера", points)
            B.stage("PSO с лучшим лидером")
            annealing = False
            leader = personal[np.argmin(scores)].copy()

        stop = anneal_until if annealing else B.max_nfe
        count = min(len(points), stop - B.nfe)
        for i in range(count):
            v = (p["inertia"] * velocity[i]
                 + p["cognitive"] * rng.random(points.shape[1]) * (personal[i] - points[i])
                 + p["social"] * rng.random(points.shape[1]) * (leader - points[i]))
            v = np.clip(v, -velocity_limit, velocity_limit)
            point = points[i] + v
            points[i] = B.clip(point)
            velocity[i] = np.where(point == points[i], v, 0)
            values[i] = B.eval(points[i])
            if values[i] < scores[i]:
                personal[i], scores[i] = points[i], values[i]

        if annealing:
            candidate = rng.integers(count)
            temp = temperature(start_temp, p["cooling"], B.nfe, first, anneal_until)
            if accept(values[candidate] - leader_score, temp, rng):
                leader, leader_score = points[candidate].copy(), values[candidate]
        else:
            leader = personal[np.argmin(scores)].copy()

    B.snap("конец поиска", points)


def simulated_annealing(B, rng, points, values, start_temp, p):
    """Самостоятельный отжиг с гауссовым предложением."""
    first = B.nfe
    best = np.argmin(values)
    current, score = points[best].copy(), values[best]
    B.stage("отжиг")
    while B.left:
        temp = temperature(start_temp, p["cooling"], B.nfe, first, B.max_nfe)
        step = p["sa_step"] * (B.hi - B.lo) * np.sqrt(temp / start_temp)
        proposal = B.clip(current + rng.normal(0, step))
        value = B.eval(proposal)
        if accept(value - score, temp, rng):
            current, score = proposal, value
    B.snap("конец поиска", [current])


def optimize(f, bounds, max_nfe=10_000, seed=None, constraints=None, **params):
    p = {**DEFAULTS, **params}
    if p["mode"] not in ("hybrid", "pso", "sa"):
        raise ValueError("mode должен быть hybrid, pso или sa")
    rng = np.random.default_rng(seed)
    B = Budget(f, bounds, max_nfe, constraints)
    if max_nfe <= 0:
        return B.result()

    size = min(p["pop_size"], max_nfe)
    points = rng.uniform(B.lo, B.hi, size=(size, len(B.lo)))
    B.snap("начальный рой", points)
    values = np.array([B.eval(point) for point in points])
    start_temp = temperature_scale(values)
    if p["mode"] == "sa":
        simulated_annealing(B, rng, points, values, start_temp, p)
    else:
        particle_swarm(B, rng, points, values, start_temp, p)
    return B.result()
