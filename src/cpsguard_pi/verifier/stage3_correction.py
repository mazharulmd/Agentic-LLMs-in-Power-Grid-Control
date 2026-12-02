"""Stage 3 - Physics-guided closed-loop self-correction and deterministic safe fallback.

(a) Structured physical feedback  F(a) : the violated invariants in physical units
    (bus, p.u. value vs limit, line loading %, scenario), plus gradient-based
    *control hints*  sign(dh_min/du)  computed by back-propagating through the
    PINN and its AC physics head - i.e. "which knob, which direction".
(b) Certified minimal-deviation projection (safety filter):
        u* = argmin ||u - u_LLM||_W^2   s.t.  h_lo(u) >= 0 for all scenarios
    solved by projected gradient on the surrogate in the box U, then confirmed
    by the exact AC model.  Offered to the LLM as ``certified_alternative``.
(c) Deterministic safe fallback controller (no LLM): hold (no-op) if the current
    state is secure, else a greedy sensitivity-based corrective controller
    validated by exact AC PF.  Invoked when the deadline would be violated.
"""
from __future__ import annotations

import copy
import time

import numpy as np
import torch

from ..actions import DEFAULT_BOUNDS, ControlAction, feature_layout, features, ground
from ..grid.case import GEN_BUS, PD, Case
from ..grid.powerflow import exact_verify
from .stage2_physics import PhysicsVerifier, Stage2Result

_CONTINUOUS = ("set_gen_voltage", "redispatch_gen", "shed_load", "switch_shunt", "set_tap")


class SelfCorrection:
    def __init__(self, verifier: PhysicsVerifier, proj_steps: int = 60, proj_lr: float = 0.05,
                 w_dev: float = 1.0):
        self.v = verifier
        self.case = verifier.case
        self.lay = feature_layout(self.case)
        self.proj_steps, self.proj_lr, self.w_dev = proj_steps, proj_lr, w_dev

    # ------------------------------------------------------------------ (a)
    def control_hints(self, case_now: Case, plan: list[ControlAction], top: int = 4) -> list[dict]:
        g = self.v.margin_gradient(case_now, plan)
        e, hints = self.case.ext_bus_ids, []
        for name, unit, conv in (("vg", "p.u.", 1.0), ("pg", "MW", self.case.base_mva), ("bs", "MVAr", self.case.base_mva),
                                 ("pd", "MW", self.case.base_mva)):
            sl = self.lay[name]
            for i, gi in enumerate(g[sl]):
                bus = int(e[int(self.case.gen[i, GEN_BUS])]) if name in ("vg", "pg") else int(e[i])
                hints.append(dict(control={"vg": "generator voltage set-point", "pg": "generator active power",
                                           "bs": "shunt susceptance", "pd": "load (shedding reduces)"}[name],
                                  bus=bus, direction="increase" if gi > 0 else "decrease",
                                  sensitivity=float(abs(gi) / conv), unit=unit))
        hints.sort(key=lambda d: -d["sensitivity"])
        return hints[:top]

    def feedback(self, case_now: Case, plan: list[ControlAction], res: Stage2Result,
                 alternative: list[ControlAction] | None = None) -> dict:
        fb = dict(status="REJECTED", reason=res.reason, min_certified_margin=round(res.min_lower_bound, 4),
                  violations=[v.to_dict() for v in res.violations],
                  rejected_plan=[a.to_dict() for a in plan],
                  control_hints=self.control_hints(case_now, plan))
        if alternative is not None:
            fb["certified_alternative"] = [a.to_dict() for a in alternative]
        return fb

    # ------------------------------------------------------------------ (b)
    def project(self, case_now: Case, plan: list[ControlAction], budget_ms: float = 50.0
                ) -> list[ControlAction] | None:
        t0 = time.perf_counter()
        plan = [a for a in plan if a.type in _CONTINUOUS and a.value is not None]
        if not plan:
            return None
        v0 = np.array([a.value for a in plan], float)
        x0, _ = self.v.scenario_batch(ground(case_now, plan))
        # Affine Jacobian d phi / d v by finite differences through Gamma (exact for this grammar,
        # up to generator-limit clipping)
        J = np.zeros((x0.shape[1], len(plan)))
        for i, a in enumerate(plan):
            p2 = copy.deepcopy(plan); eps = 1e-3 if a.type in ("set_gen_voltage", "set_tap", "shed_load") else 1.0
            p2[i].value = a.value + eps
            J[:, i] = (features(ground(case_now, p2)) - x0[0]) / eps
        lo_b = np.array([DEFAULT_BOUNDS[a.type][0] for a in plan]); hi_b = np.array([DEFAULT_BOUNDS[a.type][1] for a in plan])
        cur = []  # deviation is measured w.r.t. "do nothing" for incremental actions, current set-point for set-points
        for a in plan:
            if a.type == "set_gen_voltage":
                g = np.where(case_now.gen[:, GEN_BUS] == case_now.ext2int_bus(a.bus))[0][0]
                cur.append(case_now.gen[g, 5])
            elif a.type == "set_tap":
                cur.append(1.0)
            else:
                cur.append(0.0)
        cur = torch.tensor(cur)
        scale = torch.tensor([0.02 if a.type in ("set_gen_voltage", "set_tap") else (0.1 if a.type == "shed_load" else 50.0)
                              for a in plan])
        X0, Jt = torch.from_numpy(x0), torch.from_numpy(J).float()
        v = torch.tensor(v0, dtype=torch.float32, requires_grad=True)
        opt = torch.optim.Adam([v], lr=self.proj_lr)
        sc = torch.as_tensor(self.v.calib.q_lo * self.v.calib.scale)
        for _ in range(self.proj_steps):
            if (time.perf_counter() - t0) * 1e3 > budget_ms:
                break
            x = X0 + ((v - torch.from_numpy(v0).float()) @ Jt.T)[None, :]
            lo = self.v.model(x)["h"] - sc - self.v.telemetry_margin
            pen = torch.relu(0.02 - lo).pow(2).sum()
            # objective: stay close to the LLM's intent while preferring smaller interventions
            dev = (((v - torch.from_numpy(v0).float()) / scale) ** 2).sum() + 0.1 * (((v - cur) / scale) ** 2).sum()
            loss = 1e3 * pen + self.w_dev * dev
            opt.zero_grad(); loss.backward(); opt.step()
            with torch.no_grad():
                v.copy_(torch.clamp(v, torch.from_numpy(lo_b).float(), torch.from_numpy(hi_b).float()))
        out = copy.deepcopy(plan)
        for a, val in zip(out, v.detach().numpy()):
            a.value = float(round(val, 4)); a.rationale = "certified projection of LLM plan"
        hmin, _ = exact_verify(ground(case_now, out), self.v.contingencies)
        req_margin = max(0.015, float(self.v.telemetry_margin))
        return out if hmin >= req_margin else None

    # ------------------------------------------------------------------ (c)
    def safe_fallback(self, case_now: Case, max_iter: int = 4) -> list[ControlAction]:
        from ..baselines.opf_controller import CorrectiveController
        hmin, _ = exact_verify(case_now, self.v.contingencies)
        if hmin >= 0:
            return [ControlAction("no_op", rationale="safe fallback: hold (current state secure)")]
        return CorrectiveController(self.case, self.v.contingencies).plan_for(case_now, max_iter=max_iter)
