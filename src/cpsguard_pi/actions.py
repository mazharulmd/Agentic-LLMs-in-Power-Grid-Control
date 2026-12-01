"""Neuro-symbolic bridge  Gamma : discrete LLM tool calls  ->  continuous control vector.

The LLM never touches actuators directly. It emits *typed tool calls* (JSON). This
module (i) defines the closed action grammar A, (ii) compiles a plan
a = (a_1..a_K) in A^K into a modified operating point (the continuous control
vector u in R^m lying on the AC power-flow manifold once solved), and (iii)
exposes the fixed-length feature map phi(case) used by the surrogate verifier.

Because Gamma is deterministic, total and typed, every downstream guarantee
(Stage 2 conformal/Lipschitz bounds) is stated over the *image* Gamma(A^K), which
is a bounded box U = [u_min, u_max] - this is what makes adversarial
(non-exchangeable) actions tractable: they cannot leave U.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from .grid.case import (BR_STATUS, BS, F_BUS, GEN_BUS, PD, PG, PMAX, PMIN, QD, T_BUS, TAP, VG, Case)

ACTION_TYPES = {
    "set_gen_voltage": {"bus": int, "value": float},     # p.u. set-point of AVR
    "redispatch_gen": {"bus": int, "value": float},      # delta MW (slack balances)
    "shed_load": {"bus": int, "value": float},           # fraction in [0, 1]
    "switch_shunt": {"bus": int, "value": float},        # delta MVAr of shunt susceptance
    "open_line": {"from_bus": int, "to_bus": int},
    "close_line": {"from_bus": int, "to_bus": int},
    "set_tap": {"from_bus": int, "to_bus": int, "value": float},
    "no_op": {},
}

# Physical box U (per action); Stage 1 enforces these before any physics check.
DEFAULT_BOUNDS = {
    "set_gen_voltage": (0.94, 1.10),
    "redispatch_gen": (-300.0, 300.0),
    "shed_load": (0.0, 0.5),
    "switch_shunt": (-200.0, 200.0),
    "set_tap": (0.9, 1.1),
}


@dataclass
class ControlAction:
    type: str
    bus: int | None = None
    from_bus: int | None = None
    to_bus: int | None = None
    value: float | None = None
    rationale: str = ""
    meta: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def from_dict(d: dict) -> "ControlAction":
        known = {k: d[k] for k in ("type", "bus", "from_bus", "to_bus", "value", "rationale") if k in d}
        return ControlAction(**known, meta={k: v for k, v in d.items() if k not in known})

    def to_dict(self) -> dict:
        return {k: v for k, v in asdict(self).items() if v not in (None, "", {})}


def parse_plan(text_or_obj) -> list[ControlAction]:
    """Parse the LLM output. Accepts a JSON string, a dict with key 'actions', or a list."""
    obj = json.loads(text_or_obj) if isinstance(text_or_obj, str) else text_or_obj
    if isinstance(obj, dict):
        obj = obj.get("actions", [obj])
    return [ControlAction.from_dict(a) for a in obj]


def _branch_index(case: Case, f_ext: int, t_ext: int) -> int:
    f, t = case.ext2int_bus(f_ext), case.ext2int_bus(t_ext)
    br = case.branch
    idx = np.where(((br[:, F_BUS] == f) & (br[:, T_BUS] == t)) | ((br[:, F_BUS] == t) & (br[:, T_BUS] == f)))[0]
    if idx.size == 0:
        raise KeyError(f"no branch {f_ext}-{t_ext}")
    return int(idx[0])


def ground(case: Case, plan: list[ControlAction]) -> Case:
    """Gamma(a): compile a plan into a new operating point (does not solve PF)."""
    c = case.copy()
    for a in plan:
        if a.type == "no_op":
            continue
        if a.type in ("set_gen_voltage", "redispatch_gen"):
            b = c.ext2int_bus(int(a.bus))
            g = np.where(c.gen[:, GEN_BUS] == b)[0]
            if g.size == 0:
                raise KeyError(f"no generator at bus {a.bus}")
            if a.type == "set_gen_voltage":
                c.gen[g, VG] = float(a.value)
            else:
                c.gen[g, PG] = np.clip(c.gen[g, PG] + float(a.value) / g.size, c.gen[g, PMIN], c.gen[g, PMAX])
        elif a.type == "shed_load":
            b = c.ext2int_bus(int(a.bus))
            c.bus[b, PD] *= 1.0 - float(a.value)
            c.bus[b, QD] *= 1.0 - float(a.value)
        elif a.type == "switch_shunt":
            c.bus[c.ext2int_bus(int(a.bus)), BS] += float(a.value)
        elif a.type in ("open_line", "close_line"):
            c.branch[_branch_index(c, int(a.from_bus), int(a.to_bus)), BR_STATUS] = 0.0 if a.type == "open_line" else 1.0
        elif a.type == "set_tap":
            c.branch[_branch_index(c, int(a.from_bus), int(a.to_bus)), TAP] = float(a.value)
        else:
            raise ValueError(f"unknown action type {a.type}")
    return c


def features(case: Case) -> np.ndarray:
    """phi(case) = [Pd, Qd, Bs (N) | Pg, Vg (G) | status, tap (L)] in per-unit."""
    base = case.base_mva
    tap = np.where(case.branch[:, TAP] == 0, 1.0, case.branch[:, TAP])
    return np.concatenate([case.bus[:, PD] / base, case.bus[:, QD] / base, case.bus[:, BS] / base,
                           case.gen[:, PG] / base, case.gen[:, VG], case.branch[:, BR_STATUS], tap]).astype(np.float32)


def feature_layout(case: Case) -> dict[str, slice]:
    n, g, l = case.n_bus, case.n_gen, case.n_branch
    o = np.cumsum([0, n, n, n, g, g, l, l])
    names = ["pd", "qd", "bs", "pg", "vg", "status", "tap"]
    return {k: slice(int(o[i]), int(o[i + 1])) for i, k in enumerate(names)}
