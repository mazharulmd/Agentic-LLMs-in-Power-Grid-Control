"""Stage 2 - Fast physics-informed surrogate verifier with error-bounded decisions.

Three-way decision on the batch of K+1 scenarios {base, critical N-1 outages}:

  SAFE      : all certified lower bounds >= 0, every scenario inside the trust
              region, no PF-collapse alarm                       -> execute
  UNSAFE    : some certified upper bound < 0                     -> reject + feedback
  AMBIGUOUS : otherwise                                          -> exact AC check
              (GridPACK / Newton-Raphson) if the latency budget allows, else
              fail-safe rejection.

Hence an unsafe action can only be executed through the SAFE branch, whose
false-negative probability is bounded by alpha (conformal) or zero under the
Lipschitz assumption (deterministic certificate) - see Theorem 1-3 in docs/04.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import Enum

import numpy as np
import torch

from ..actions import ControlAction, features, ground
from ..grid.case import BR_STATUS, Case
from ..grid.powerflow import MarginSpec, exact_verify
from .conformal import ConformalCalibrator, LipschitzCertificate
from .surrogate import PhysicsInformedSurrogate


class Decision(str, Enum):
    SAFE = "SAFE"
    UNSAFE = "UNSAFE"
    AMBIGUOUS = "AMBIGUOUS"


@dataclass
class Violation:
    scenario: str
    kind: str
    element: str
    value: float
    limit: float
    margin: float

    def to_dict(self):
        return self.__dict__


@dataclass
class Stage2Result:
    decision: Decision
    final_safe: bool
    used_exact: bool
    min_lower_bound: float
    min_point_estimate: float
    violations: list[Violation] = field(default_factory=list)
    latency_ms: float = 0.0
    surrogate_ms: float = 0.0
    exact_ms: float = 0.0
    in_trust: bool = True
    reason: str = ""


class PhysicsVerifier:
    def __init__(self, case: Case, model: PhysicsInformedSurrogate, calib: ConformalCalibrator,
                 cert: LipschitzCertificate | None, contingencies: list[int], mode: str = "hybrid",
                 telemetry_margin: float = 0.0, exact_fallback: bool = True, exact_budget_ms: float = 200.0):
        assert mode in ("conformal", "lipschitz", "hybrid", "point")
        self.case, self.model, self.calib, self.cert = case, model.eval(), calib, cert
        self.contingencies = list(contingencies)
        self.mode, self.telemetry_margin = mode, telemetry_margin
        self.exact_fallback, self.exact_budget_ms = exact_fallback, exact_budget_ms
        self.spec = MarginSpec(case.n_bus, case.n_branch)
        torch.set_num_threads(1)  # deterministic, low-jitter CPU latency

    # ------------------------------------------------------------------ #
    def scenario_batch(self, c: Case) -> tuple[np.ndarray, list[str]]:
        base = features(c)
        lay_status = slice(3 * c.n_bus + 2 * c.n_gen, 3 * c.n_bus + 2 * c.n_gen + c.n_branch)
        xs, names = [base], ["base"]
        for k in self.contingencies:
            if c.branch[k, BR_STATUS] == 0:
                continue
            x = base.copy(); x[lay_status.start + k] = 0.0
            xs.append(x); names.append(f"N-1 outage {self.branch_name(k)}")
        return np.stack(xs), names

    def branch_name(self, k: int) -> str:
        e = self.case.ext_bus_ids
        return f"{e[int(self.case.branch[k, 0])]}-{e[int(self.case.branch[k, 1])]}"

    def describe(self, h: np.ndarray, names: list[str], c: Case, top: int = 8) -> list[Violation]:
        out = []
        for s, j in zip(*np.where(h < 0)):
            kind, i = self.spec.describe(int(j))
            if kind == "v_hi":
                el, lim = f"bus {c.ext_bus_ids[i]}", float(c.bus[i, 11]); val = lim - h[s, j]
            elif kind == "v_lo":
                el, lim = f"bus {c.ext_bus_ids[i]}", float(c.bus[i, 12]); val = lim + h[s, j]
            elif kind == "thermal":
                el, lim = f"line {self.branch_name(i)}", 100.0; val = 100.0 * (1 - h[s, j])
            else:
                el, lim, val = "system frequency/slack reserve", 0.0, float(h[s, j])
            out.append(Violation(names[s], kind, el, float(val), lim, float(h[s, j])))
        out.sort(key=lambda v: v.margin)
        return out[:top]

    # ------------------------------------------------------------------ #
    def verify(self, case_now: Case, plan: list[ControlAction], budget_ms: float | None = None) -> Stage2Result:
        t0 = time.perf_counter()
        c = ground(case_now, plan)
        x, names = self.scenario_batch(c)
        with torch.no_grad():
            out = self.model(torch.from_numpy(x))
        h_hat = out["h"].numpy()
        p_col = torch.sigmoid(out["collapse_logit"]).numpy()
        lo, hi = self.calib.bounds(h_hat)
        in_trust = np.ones(len(x), bool)
        if self.mode == "point":
            lo, hi = h_hat, h_hat
        if self.mode in ("lipschitz", "hybrid") and self.cert is not None:
            xn = self.model.normalise(torch.from_numpy(x)).numpy()
            in_trust, bound, _ = self.cert.query(xn)
            lo_l = h_hat - bound[:, None]
            lo = lo_l if self.mode == "lipschitz" else np.minimum(lo, lo_l)
        if self.telemetry_margin > 0.0:
            lo = lo.copy()
            lo[:, :2 * self.case.n_bus] -= self.telemetry_margin
        collapse = p_col >= self.calib.tau_collapse if self.mode != "point" else p_col >= 0.5
        t_sur = (time.perf_counter() - t0) * 1e3
        if lo.min() >= 0 and in_trust.all() and not collapse.any():
            dec = Decision.SAFE
        elif (hi.min(1) < 0).any() and not collapse.any() or (self.mode == "point" and (lo.min() < 0 or collapse.any())):
            dec = Decision.UNSAFE
        else:
            dec = Decision.AMBIGUOUS
        res = Stage2Result(dec, dec == Decision.SAFE, False, float(lo.min()), float(h_hat.min()),
                           surrogate_ms=t_sur, in_trust=bool(in_trust.all()), reason="surrogate")
        if dec == Decision.UNSAFE:
            res.violations = self.describe(h_hat, names, c)
        elif dec == Decision.AMBIGUOUS:
            budget = self.exact_budget_ms if budget_ms is None else budget_ms
            if self.exact_fallback and budget > 0:
                t1 = time.perf_counter()
                hmin, h_ex = exact_verify(c, [k for k in self.contingencies if c.branch[k, BR_STATUS] > 0])
                res.exact_ms = (time.perf_counter() - t1) * 1e3
                res.used_exact, res.final_safe = True, hmin >= 0
                res.reason = "exact AC check (ambiguous band / out-of-trust / collapse alarm)"
                if not res.final_safe:
                    res.violations = self.describe(h_ex, names, c)
            else:
                res.reason = "ambiguous and no latency budget -> fail-safe reject"
                res.violations = self.describe(np.minimum(lo, h_hat), names, c)
        res.latency_ms = (time.perf_counter() - t0) * 1e3
        return res

    # ------------------------------------------------------------------ #
    def margin_gradient(self, case_now: Case, plan: list[ControlAction]) -> np.ndarray:
        """d(min soft-margin)/d(features) - used by Stage 3 to rank corrective controls."""
        c = ground(case_now, plan)
        x, _ = self.scenario_batch(c)
        xt = torch.from_numpy(x).requires_grad_(True)
        h = self.model(xt)["h"]
        lo = h - torch.as_tensor(self.calib.q_lo * self.calib.scale)
        soft_min = -torch.logsumexp((-lo / 0.01).reshape(-1), dim=0) * 0.01
        soft_min.backward()
        return xt.grad.sum(0).numpy()
