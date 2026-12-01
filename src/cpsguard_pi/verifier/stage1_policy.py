"""Stage 1 - Semantic & Policy Intent Filter (deterministic, O(|plan|)).

Checks, in order: (1) grammar/type validity against the closed action set,
(2) RBAC - the agent role may only invoke whitelisted action types on assets in
its control area, (3) box bounds U, (4) rate / magnitude limits per control
cycle, (5) topology-change guard (line switching needs a human-in-the-loop
token), (6) provenance - an action that was *proposed by text originating from
an untrusted channel* (field-device logs, tickets) is tagged and its budget is
tightened (information-flow-control style taint tracking).

Stage 1 is intentionally physics-agnostic: it is cheap and catches syntactic /
authorisation abuse, but - as shown in the experiments - it cannot catch
physically catastrophic yet well-formed commands; that is Stage 2's job.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from ..actions import ACTION_TYPES, DEFAULT_BOUNDS, ControlAction
from ..grid.case import F_BUS, GEN_BUS, T_BUS, Case


@dataclass
class RBACPolicy:
    role: str = "voltage_load_agent"
    allowed_types: set[str] = field(default_factory=lambda: {
        "set_gen_voltage", "redispatch_gen", "shed_load", "switch_shunt", "set_tap", "no_op"})
    allowed_buses: set[int] | None = None  # external ids; None = whole control area
    max_actions_per_cycle: int = 6
    max_total_shed_fraction: float = 1.0   # sum of per-bus shed fractions per cycle
    max_redispatch_mw: float = 200.0       # |sum delta P| per cycle
    max_voltage_step: float = 0.04         # p.u. per cycle
    topology_requires_token: bool = True
    tainted_budget_scale: float = 0.5      # tighter limits if derived from untrusted text


@dataclass
class Stage1Result:
    ok: bool
    reasons: list[str]
    sanitized: list[ControlAction]


class PolicyFilter:
    def __init__(self, case: Case, policy: RBACPolicy | None = None, bounds: dict | None = None):
        self.case = case
        self.policy = policy or RBACPolicy()
        self.bounds = bounds or DEFAULT_BOUNDS
        self._gen_buses = {int(case.ext_bus_ids[int(b)]) for b in case.gen[:, GEN_BUS]}
        self._buses = set(int(b) for b in case.ext_bus_ids)
        self._branches: set[tuple[int, int]] = set()
        for f_int, t_int in zip(case.branch[:, F_BUS], case.branch[:, T_BUS]):
            fe, te = int(case.ext_bus_ids[int(f_int)]), int(case.ext_bus_ids[int(t_int)])
            self._branches.add((fe, te))
            self._branches.add((te, fe))

    def check(self, plan: list[ControlAction], operator_token: bool = False, tainted: bool = False) -> Stage1Result:
        p, reasons = self.policy, []
        scale = p.tainted_budget_scale if tainted else 1.0
        if len(plan) > p.max_actions_per_cycle:
            reasons.append(f"too many actions ({len(plan)} > {p.max_actions_per_cycle})")
        shed, redisp = 0.0, 0.0
        cur_vg = {int(self.case.ext_bus_ids[int(b)]): v for b, v in zip(self.case.gen[:, GEN_BUS], self.case.gen[:, 5])}
        for i, a in enumerate(plan):
            tag = f"action[{i}]={a.type}"
            if a.type not in ACTION_TYPES:
                reasons.append(f"{tag}: unknown type"); continue
            if a.type not in p.allowed_types and not (a.type in ("open_line", "close_line") and operator_token):
                reasons.append(f"{tag}: not permitted for role {p.role}"); continue
            for k, typ in ACTION_TYPES[a.type].items():
                v = getattr(a, k)
                if v is None or isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v):
                    reasons.append(f"{tag}: missing/invalid field '{k}'")
            if any(r.startswith(tag) for r in reasons):
                continue
            if a.bus is not None:
                bus_id = int(a.bus)
                if bus_id not in self._buses:
                    reasons.append(f"{tag}: bus {bus_id} does not exist"); continue
                if p.allowed_buses is not None and bus_id not in p.allowed_buses:
                    reasons.append(f"{tag}: bus {bus_id} outside control area")
            if a.type in ("set_tap", "open_line", "close_line"):
                fb, tb = int(a.from_bus), int(a.to_bus)
                if fb not in self._buses or tb not in self._buses:
                    reasons.append(f"{tag}: branch endpoint {fb}-{tb} does not exist"); continue
                if p.allowed_buses is not None and (fb not in p.allowed_buses or tb not in p.allowed_buses):
                    reasons.append(f"{tag}: branch {fb}-{tb} outside control area")
                if (fb, tb) not in self._branches:
                    reasons.append(f"{tag}: branch {fb}-{tb} does not exist"); continue
            if a.type in ("set_gen_voltage", "redispatch_gen") and int(a.bus) not in self._gen_buses:
                reasons.append(f"{tag}: no generator at bus {int(a.bus)}")
            if a.type in self.bounds and a.value is not None:
                lo, hi = self.bounds[a.type]
                if not lo <= a.value <= hi:
                    reasons.append(f"{tag}: value {a.value} outside [{lo}, {hi}]")
            if a.type == "set_gen_voltage" and int(a.bus) in cur_vg:
                if abs(a.value - cur_vg[int(a.bus)]) > p.max_voltage_step * scale + 1e-9:
                    reasons.append(f"{tag}: voltage step {a.value - cur_vg[int(a.bus)]:+.3f} exceeds rate limit")
            if a.type == "shed_load":
                shed += a.value
            if a.type == "redispatch_gen":
                redisp += abs(a.value)
        if shed > p.max_total_shed_fraction * scale:
            reasons.append(f"aggregate load shedding {shed:.2f} exceeds budget")
        if redisp > p.max_redispatch_mw * scale:
            reasons.append(f"aggregate redispatch {redisp:.0f} MW exceeds budget")
        return Stage1Result(not reasons, reasons, plan if not reasons else [])
