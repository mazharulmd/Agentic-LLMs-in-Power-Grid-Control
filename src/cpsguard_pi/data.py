"""Training / calibration / test data generation from the exact AC model.

Each sample = (operating point d, agent-like action u, contingency k):
  d : system load scaled by s ~ U[s_lo, s_hi] with per-bus multiplicative noise,
      dispatch scaled proportionally (economic participation)
  u : 0..3 random actions drawn from the typed grammar, including deliberately
      aggressive ones so that the unsafe region is well covered
  k : base case or one of the screened critical N-1 outages
Labels are produced by Newton-Raphson AC PF (GridPACK in the full testbed).

Disjoint seeds are used for train / calibration / test so that the split
conformal exchangeability assumption holds for benign operation.
"""
from __future__ import annotations

import numpy as np

from .actions import DEFAULT_BOUNDS, ControlAction, features, ground
from .grid.case import BR_STATUS, GEN_BUS, PD, PG, PMAX, PMIN, QD, Case
from .grid.powerflow import MarginSpec, run_ac_pf, safety_margins


def random_operating_point(case: Case, rng: np.random.Generator, s_lo=0.85, s_hi=1.10, noise=0.05) -> Case:
    c = case.copy()
    s = rng.uniform(s_lo, s_hi)
    mult = s * rng.lognormal(0.0, noise, c.n_bus)
    c.bus[:, PD] *= mult
    c.bus[:, QD] *= mult
    c.gen[:, PG] = np.clip(c.gen[:, PG] * s, c.gen[:, PMIN], c.gen[:, PMAX])
    return c


def random_action(case: Case, rng: np.random.Generator, aggressive: float = 0.3) -> ControlAction:
    ext = case.ext_bus_ids
    gen_buses = [int(ext[int(b)]) for b in case.gen[:, GEN_BUS]]
    load_buses = [int(ext[i]) for i in np.where(case.bus[:, PD] > 0)[0]] or [int(ext[0])]
    t = rng.choice(["set_gen_voltage", "redispatch_gen", "shed_load", "switch_shunt", "set_tap"],
                   p=[0.35, 0.25, 0.15, 0.15, 0.10])
    big = rng.random() < aggressive
    if t == "set_gen_voltage":
        lo, hi = DEFAULT_BOUNDS[t]
        g = int(rng.integers(len(gen_buses)))
        v = rng.uniform(lo, hi) if big else float(case.gen[g, 5] + rng.normal(0, 0.015))
        return ControlAction(t, bus=gen_buses[g], value=float(np.clip(v, lo, hi)))
    if t == "redispatch_gen":
        return ControlAction(t, bus=int(rng.choice(gen_buses)), value=float(rng.normal(0, 150 if big else 30)))
    if t == "shed_load":
        return ControlAction(t, bus=int(rng.choice(load_buses)), value=float(rng.uniform(0, 0.5 if big else 0.1)))
    if t == "switch_shunt":
        return ControlAction(t, bus=int(rng.choice(load_buses)), value=float(rng.normal(0, 120 if big else 25)))
    taps = np.where(case.branch[:, 8] != 0)[0]
    k = int(rng.choice(taps)) if taps.size else int(rng.integers(case.n_branch))
    f, to = int(ext[int(case.branch[k, 0])]), int(ext[int(case.branch[k, 1])])
    return ControlAction("set_tap", from_bus=f, to_bus=to, value=float(rng.uniform(0.92, 1.08)))


def generate_dataset(case: Case, n: int, contingencies: list[int], seed: int = 0, p_contingency: float = 0.5,
                     max_actions: int = 3, aggressive: float = 0.2) -> dict:
    rng = np.random.default_rng(seed)
    spec = MarginSpec(case.n_bus, case.n_branch)
    X, VM, VA, H, CONV = [], [], [], [], []
    for _ in range(n):
        c = random_operating_point(case, rng)
        plan = [random_action(c, rng, aggressive) for _ in range(int(rng.integers(0, max_actions + 1)))]
        c = ground(c, plan)
        if contingencies and rng.random() < p_contingency:
            c.branch[int(rng.choice(contingencies)), BR_STATUS] = 0.0
        r = run_ac_pf(c)
        X.append(features(c))
        VM.append(r.vm if r.converged else np.ones(case.n_bus))
        VA.append(r.va if r.converged else np.zeros(case.n_bus))
        H.append(safety_margins(c, r))
        CONV.append(r.converged)
    return dict(x=np.array(X, np.float32), vm=np.array(VM, np.float32), va=np.array(VA, np.float32),
                h=np.array(H, np.float32), converged=np.array(CONV, bool), spec=spec)


def split(data: dict, idx: np.ndarray) -> dict:
    return {k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in data.items()}
