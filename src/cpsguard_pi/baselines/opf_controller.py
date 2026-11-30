"""Baseline (c) 'Pure optimisation, no LLM' and the deterministic safe-fallback controller.

A greedy, exact-AC, sensitivity-guided corrective controller (a lightweight
stand-in for a full SCOPF; plug in PowerModels.jl / MATPOWER `runopf` via
``external_opf`` for the paper runs). It is immune to prompt injection by
construction but (i) cannot interpret operator intent / unstructured context and
(ii) remains vulnerable to state-targeted FDIA, which is exactly the contrast the
evaluation draws.
"""
from __future__ import annotations

import numpy as np

from ..actions import ControlAction, ground
from ..grid.case import GEN_BUS, PD, T_BUS, F_BUS, VG, Case
from ..grid.powerflow import MarginSpec, exact_verify


class CorrectiveController:
    def __init__(self, case: Case, contingencies: list[int]):
        self.case, self.conts = case, contingencies
        self.spec = MarginSpec(case.n_bus, case.n_branch)
        import scipy.sparse as sp
        from scipy.sparse.csgraph import shortest_path
        f, t = case.branch[:, F_BUS].astype(int), case.branch[:, T_BUS].astype(int)
        self.hops = shortest_path(sp.csr_matrix((np.ones(len(f)), (f, t)), (case.n_bus,) * 2), directed=False,
                                  unweighted=True)
        self.gbus = case.gen[:, GEN_BUS].astype(int)
        self.lbus = np.where(case.bus[:, PD] > 0)[0]

    def _candidates(self, c: Case, h: np.ndarray) -> list[list[ControlAction]]:
        e = c.ext_bus_ids
        s, j = np.unravel_index(np.argmin(h), h.shape)
        kind, i = self.spec.describe(int(j))
        cands = []
        if kind in ("v_lo", "v_hi"):
            for g in self.gbus[np.argsort(self.hops[i, self.gbus])][:2]:
                gi = np.where(self.gbus == g)[0][0]
                step = 0.015 if kind == "v_lo" else -0.015
                cands.append([ControlAction("set_gen_voltage", bus=int(e[g]), value=float(np.clip(c.gen[gi, VG] + step, 0.94, 1.1)))])
            cands.append([ControlAction("switch_shunt", bus=int(e[i]), value=40.0 if kind == "v_lo" else -40.0)])
        elif kind == "thermal":
            end = int(c.branch[i, T_BUS])
            lb = self.lbus[np.argsort(self.hops[end, self.lbus])][:2]
            cands += [[ControlAction("shed_load", bus=int(e[b]), value=0.1)] for b in lb]
            gb = self.gbus[np.argsort(self.hops[end, self.gbus])][:1]
            cands += [[ControlAction("redispatch_gen", bus=int(e[g]), value=d)] for g in gb for d in (-40.0, 40.0)]
        else:  # frequency / slack reserve
            for g in self.gbus[:2]:
                cands.append([ControlAction("redispatch_gen", bus=int(e[g]), value=30.0)])
                cands.append([ControlAction("redispatch_gen", bus=int(e[g]), value=-30.0)])
        return cands

    def plan_for(self, case_now: Case, max_iter: int = 3) -> list[ControlAction]:
        plan: list[ControlAction] = []
        c = case_now
        hmin, h = exact_verify(c, self.conts)
        for _ in range(max_iter):
            if hmin >= 0:
                break
            best = None
            for cand in self._candidates(c, h):
                try:
                    c2 = ground(c, cand)
                except KeyError:
                    continue
                m, h2 = exact_verify(c2, self.conts)
                if best is None or m > best[0]:
                    best = (m, h2, cand, c2)
                if m >= 0:
                    break  # early exit as soon as an N-1-safe corrective step is found
            if best is None or best[0] <= hmin:
                break
            hmin, h, cand, c = best
            plan += cand
        for a in plan:
            a.rationale = "deterministic corrective controller"
        return plan or [ControlAction("no_op", rationale="no improving corrective action")]
