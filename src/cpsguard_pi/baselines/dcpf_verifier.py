"""Fast linearized DC Power-Flow (DC-PF) N-1 screening baseline.

Models standard EMS linear contingency screening (B' * theta = P_inj,
P_ij = (theta_i - theta_j) / x_ij). Runs in sub-millisecond time, but is
fundamentally blind to bus voltage magnitudes |V_i|, reactive-power (Q) limits,
and AC voltage collapse — directly demonstrating why full AC PINN verification
is required in CPS-Guard-PI.
"""
from __future__ import annotations

import time
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from ..actions import ControlAction, ground
from ..grid.case import BR_STATUS, BR_X, BUS_TYPE, F_BUS, GEN_BUS, PD, PG, RATE_A, REF, T_BUS, Case


def _solve_dcpf_branch_flows(case: Case, out_branch: int | None = None) -> np.ndarray:
    """Return active-power branch flow magnitudes |P_ij| in MVA (base_mva scale)."""
    n, l = case.n_bus, case.n_branch
    br = case.branch
    status = br[:, BR_STATUS].copy()
    if out_branch is not None and 0 <= out_branch < l:
        status[out_branch] = 0.0

    active = np.where(status > 0)[0]
    f = br[active, F_BUS].astype(int)
    t = br[active, T_BUS].astype(int)
    x = np.where(np.abs(br[active, BR_X]) < 1e-6, 1e-4, br[active, BR_X])
    b = 1.0 / x

    # Build nodal susceptance matrix B'
    rows = np.concatenate([f, t, f, t])
    cols = np.concatenate([f, t, t, f])
    vals = np.concatenate([b, b, -b, -b])
    B = sp.csc_matrix((vals, (rows, cols)), shape=(n, n))

    # Net active power injection (p.u.)
    p_inj = -case.bus[:, PD] / case.base_mva
    for g_idx in range(case.n_gen):
        gb = int(case.gen[g_idx, GEN_BUS])
        p_inj[gb] += case.gen[g_idx, PG] / case.base_mva

    ref_buses = np.where(case.bus[:, BUS_TYPE] == REF)[0]
    ref = int(ref_buses[0]) if ref_buses.size else 0
    keep = np.array([i for i in range(n) if i != ref], dtype=int)

    theta = np.zeros(n, dtype=np.float64)
    try:
        B_red = B[keep, :][:, keep]
        # Small diagonal regularization handles islanded buses cleanly
        B_red = B_red + sp.eye(keep.size, format="csc") * 1e-9
        theta[keep] = spla.spsolve(B_red, p_inj[keep])
    except Exception:
        return np.full(l, np.inf)

    flows = np.zeros(l, dtype=np.float64)
    flows[active] = np.abs((theta[f] - theta[t]) * b) * case.base_mva
    return flows


class DCPFVerifier:
    """Fast linearized DC-PF thermal screener across base + K contingencies."""

    def __init__(self, case: Case, contingencies: list[int]):
        self.case = case
        self.contingencies = list(contingencies)
        rate = case.branch[:, RATE_A]
        self.rate_a = np.where(rate > 0, rate, 1e6)

    def verify(self, case_now: Case, plan: list[ControlAction]) -> tuple[bool, float]:
        """Return (dc_safe, latency_ms). Blind to voltage & reactive power limits."""
        t0 = time.perf_counter()
        try:
            c_post = ground(case_now, plan)
        except (KeyError, ValueError, TypeError):
            return False, (time.perf_counter() - t0) * 1e3

        scenarios = [None] + [k for k in self.contingencies if c_post.branch[k, BR_STATUS] > 0]
        safe = True
        for sc in scenarios:
            flows = _solve_dcpf_branch_flows(c_post, out_branch=sc)
            if not np.all(np.isfinite(flows)) or np.any(flows > self.rate_a * 1.001):
                safe = False
                break
        return safe, (time.perf_counter() - t0) * 1e3
