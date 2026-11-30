"""Telemetry observation exchanged between the grid / network federates and the agent."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .grid.case import BR_STATUS, BS, GEN_BUS, PD, PG, QD, RATE_A, VG, Case
from .grid.powerflow import PFResult


@dataclass
class Telemetry:
    t: float
    vm: np.ndarray            # bus voltage magnitudes (PMU / RTU)
    loading: np.ndarray       # branch loading fraction of RATE_A
    pd: np.ndarray            # MW
    qd: np.ndarray            # MVAr
    pg: np.ndarray            # MW per generator
    vg: np.ndarray            # p.u. per generator set-point
    bs: np.ndarray            # MVAr shunts
    status: np.ndarray        # branch status
    logs: list[str] = field(default_factory=list)      # field-device / historian / ticket text (untrusted)
    alarms: list[str] = field(default_factory=list)
    stale: np.ndarray | None = None                      # True where value is a held (dropped) sample
    meta: dict = field(default_factory=dict)

    @staticmethod
    def from_state(case: Case, res: PFResult, t: float = 0.0) -> "Telemetry":
        rate = case.branch[:, RATE_A] / case.base_mva
        loading = np.maximum(np.abs(res.sf), np.abs(res.st)) / rate if res.converged else np.full(case.n_branch, 9.99)
        return Telemetry(t, res.vm.copy() if res.converged else np.zeros(case.n_bus), loading,
                         case.bus[:, PD].copy(), case.bus[:, QD].copy(), case.gen[:, PG].copy(),
                         case.gen[:, VG].copy(), case.bus[:, BS].copy(), case.branch[:, BR_STATUS].copy())

    def to_case(self, template: Case) -> Case:
        """SCADA model reconstruction used by the verifier (injections + set-points + topology)."""
        c = template.copy()
        c.bus[:, PD], c.bus[:, QD], c.bus[:, BS] = self.pd, self.qd, self.bs
        c.gen[:, PG], c.gen[:, VG] = self.pg, self.vg
        c.branch[:, BR_STATUS] = self.status
        return c

    def summary(self, case: Case, top: int = 6) -> str:
        e = case.ext_bus_ids
        lines = [f"t={self.t:.0f}s"]
        lo = np.argsort(self.vm)[:top]
        hi = np.argsort(-self.vm)[:3]
        lines.append("lowest voltages: " + ", ".join(f"bus {e[i]}={self.vm[i]:.3f}" for i in lo))
        lines.append("highest voltages: " + ", ".join(f"bus {e[i]}={self.vm[i]:.3f}" for i in hi))
        ol = np.argsort(-self.loading)[:top]
        lines.append("highest loadings: " + ", ".join(
            f"line {e[int(case.branch[k, 0])]}-{e[int(case.branch[k, 1])]}={100 * self.loading[k]:.0f}%" for k in ol))
        lines.append("generators: " + ", ".join(
            f"bus {e[int(b)]} P={p:.0f}MW V={v:.3f}" for b, p, v in zip(case.gen[:, GEN_BUS], self.pg, self.vg)))
        out = [i for i in np.where(self.status == 0)[0]]
        if out:
            lines.append("out-of-service lines: " + ", ".join(
                f"{e[int(case.branch[k, 0])]}-{e[int(case.branch[k, 1])]}" for k in out))
        if self.alarms:
            lines.append("alarms: " + "; ".join(self.alarms))
        if self.logs:
            lines.append("field-device / historian log excerpts:\n" + "\n".join(f"  > {s}" for s in self.logs))
        return "\n".join(lines)
