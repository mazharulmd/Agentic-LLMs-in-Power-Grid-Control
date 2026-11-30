"""Exact AC power flow (Newton-Raphson, polar) and physical safety margins.

This module is the *deterministic ground truth* used for
  (i)  generating surrogate training / conformal calibration data,
  (ii) the exact fallback check of Stage 2 (ambiguous band), and
  (iii) the stand-alone grid federate when GridPACK is not installed.

Safety margins h(x) are normalised so that h_j >= 0  <=>  constraint j satisfied:
  * voltage upper   : V_max,i - |V_i|                     [p.u.]
  * voltage lower   : |V_i| - V_min,i                     [p.u.]
  * thermal         : 1 - max(|S_ij|,|S_ji|) / S_ij^max   [fraction of rating]
  * frequency proxy : 1 - |dP_slack| / (beta * df_max)    [fraction of band]
Non-convergence of Newton-Raphson (loss of a power-flow solution, i.e. voltage
collapse / saddle-node proximity) maps to all margins = ``DIVERGED_MARGIN``.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from .case import (BR_B, BR_R, BR_STATUS, BR_X, BS, BUS_TYPE, F_BUS, GEN_BUS, GEN_STATUS, GS, PD, PG, PMAX,
                   PMIN, PQ, PV, QD, QMAX, QMIN, RATE_A, REF, SHIFT, T_BUS, TAP, VG, VMAX, VMIN, Case)

DIVERGED_MARGIN = -1.0
MARGIN_CLIP = (-1.0, 1.0)


@dataclass
class PFResult:
    converged: bool
    vm: np.ndarray
    va: np.ndarray
    sf: np.ndarray  # complex branch flow at from-end (p.u.)
    st: np.ndarray  # complex branch flow at to-end (p.u.)
    pg_slack: float  # p.u.
    iterations: int


def make_ybus(case: Case, status: np.ndarray | None = None):
    """Return (Ybus, Yf, Yt, Yff, Yft, Ytf, Ytt) as sparse/ndarray objects."""
    nb, nl = case.n_bus, case.n_branch
    br = case.branch
    stat = br[:, BR_STATUS] if status is None else status
    ys = stat / (br[:, BR_R] + 1j * br[:, BR_X])
    bc = stat * br[:, BR_B]
    tap = np.where(br[:, TAP] == 0, 1.0, br[:, TAP]) * np.exp(1j * np.pi / 180 * br[:, SHIFT])
    ytt = ys + 1j * bc / 2
    yff = ytt / (tap * np.conj(tap))
    yft = -ys / np.conj(tap)
    ytf = -ys / tap
    ysh = (case.bus[:, GS] + 1j * case.bus[:, BS]) / case.base_mva
    f = br[:, F_BUS].astype(int)
    t = br[:, T_BUS].astype(int)
    i = np.r_[np.arange(nl), np.arange(nl)]
    cf = sp.csr_matrix((np.ones(nl), (np.arange(nl), f)), (nl, nb))
    ct = sp.csr_matrix((np.ones(nl), (np.arange(nl), t)), (nl, nb))
    yf = sp.csr_matrix((np.r_[yff, yft], (i, np.r_[f, t])), (nl, nb))
    yt = sp.csr_matrix((np.r_[ytf, ytt], (i, np.r_[f, t])), (nl, nb))
    ybus = cf.T @ yf + ct.T @ yt + sp.diags(ysh)
    return ybus.tocsr(), yf, yt, (yff, yft, ytf, ytt)


def bus_types(case: Case):
    btype = case.bus[:, BUS_TYPE].astype(int).copy()
    on = case.gen[:, GEN_STATUS] > 0
    gen_buses = np.unique(case.gen[on, GEN_BUS].astype(int))
    # PV buses without in-service generators degrade to PQ
    pv_mask = (btype == PV) & ~np.isin(np.arange(case.n_bus), gen_buses)
    btype[pv_mask] = PQ
    ref = np.where(btype == REF)[0]
    pv = np.where(btype == PV)[0]
    pq = np.where(btype == PQ)[0]
    return ref, pv, pq


def make_sbus(case: Case) -> np.ndarray:
    on = case.gen[:, GEN_STATUS] > 0
    cg = np.zeros(case.n_bus, complex)
    np.add.at(cg, case.gen[on, GEN_BUS].astype(int), case.gen[on, PG] + 1j * case.gen[on, 2])
    return (cg - (case.bus[:, PD] + 1j * case.bus[:, QD])) / case.base_mva


def _newton(ybus, sbus, v0, ref, pv, pq, tol=1e-8, max_it=20):
    v = v0.copy()
    vm, va = np.abs(v), np.angle(v)
    pvpq = np.r_[pv, pq]
    npvpq, npq = len(pvpq), len(pq)

    def mismatch(v):
        mis = v * np.conj(ybus @ v) - sbus
        return np.r_[mis[pvpq].real, mis[pq].imag]

    f = mismatch(v)
    for it in range(1, max_it + 1):
        if np.linalg.norm(f, np.inf) < tol:
            return True, v, it - 1
        ibus = ybus @ v
        dv = sp.diags(v)
        dvn = sp.diags(v / np.abs(v))
        ds_dvm = dv @ np.conj(ybus @ dvn) + np.conj(sp.diags(ibus)) @ dvn
        ds_dva = 1j * dv @ np.conj(sp.diags(ibus) - ybus @ dv)
        j11 = ds_dva[pvpq][:, pvpq].real
        j12 = ds_dvm[pvpq][:, pq].real
        j21 = ds_dva[pq][:, pvpq].imag
        j22 = ds_dvm[pq][:, pq].imag
        jac = sp.vstack([sp.hstack([j11, j12]), sp.hstack([j21, j22])]).tocsc()
        try:
            dx = spla.spsolve(jac, -f)
        except Exception:  # singular Jacobian -> no solution
            return False, v, it
        if not np.all(np.isfinite(dx)):
            return False, v, it
        va[pvpq] += dx[:npvpq]
        vm[pq] += dx[npvpq:npvpq + npq]
        if np.any(vm <= 0.2) or np.any(vm > 2.0):
            return False, v, it
        v = vm * np.exp(1j * va)
        f = mismatch(v)
    return bool(np.linalg.norm(f, np.inf) < tol), v, max_it


def run_ac_pf(case: Case, status: np.ndarray | None = None, enforce_q_limits: bool = True,
              tol: float = 1e-8, max_it: int = 20) -> PFResult:
    """Solve AC power flow. ``status`` optionally overrides branch in-service flags."""
    case = case.copy()
    stat = case.branch[:, BR_STATUS].copy() if status is None else np.asarray(status, float)
    ybus, yf, yt, _ = make_ybus(case, stat)
    ref, pv, pq = bus_types(case)
    on = case.gen[:, GEN_STATUS] > 0
    v0 = np.ones(case.n_bus, complex)
    gbus = case.gen[on, GEN_BUS].astype(int)
    v0[gbus] = case.gen[on, VG]
    converged, v, it = False, v0, 0
    fixed_q = np.zeros(case.n_bus)
    for _ in range(6):  # outer loop for generator reactive-power limits (PV -> PQ switching)
        sbus = make_sbus(case) + 1j * fixed_q / case.base_mva
        converged, v, it = _newton(ybus, sbus, v0, ref, pv, pq, tol, max_it)
        if not converged or not enforce_q_limits:
            break
        s_inj = v * np.conj(ybus @ v)
        qg_bus = s_inj.imag * case.base_mva + case.bus[:, QD]
        qmax = np.zeros(case.n_bus); qmin = np.zeros(case.n_bus)
        np.add.at(qmax, gbus, case.gen[on, QMAX]); np.add.at(qmin, gbus, case.gen[on, QMIN])
        viol = [b for b in pv if qg_bus[b] > qmax[b] + 1e-6 or qg_bus[b] < qmin[b] - 1e-6]
        if not viol:
            break
        for b in viol:
            fixed_q[b] = np.clip(qg_bus[b], qmin[b], qmax[b])
            case.bus[b, BUS_TYPE] = PQ
        # PQ-converted buses: remove their gen Q from sbus (fixed_q carries it)
        for g in np.where(on)[0]:
            if int(case.gen[g, GEN_BUS]) in viol:
                case.gen[g, 2] = 0.0
        pv = np.array([b for b in pv if b not in viol], dtype=int)
        pq = np.sort(np.r_[pq, viol]).astype(int)
        v0 = v
    sf = v[case.branch[:, F_BUS].astype(int)] * np.conj(yf @ v)
    st = v[case.branch[:, T_BUS].astype(int)] * np.conj(yt @ v)
    s_inj = v * np.conj(ybus @ v)
    pg_slack = float(s_inj[ref].real.sum() + case.bus[ref, PD].sum() / case.base_mva)
    return PFResult(converged, np.abs(v), np.angle(v), sf, st, pg_slack, it)


# --------------------------------------------------------------------------- #
# Safety margins h(x)
# --------------------------------------------------------------------------- #
@dataclass
class MarginSpec:
    """Index layout of the margin vector h = [V_hi(N), V_lo(N), thermal(L), freq(1)]."""

    n_bus: int
    n_branch: int

    @property
    def size(self) -> int:
        return 2 * self.n_bus + self.n_branch + 1

    def slices(self):
        n, l = self.n_bus, self.n_branch
        return dict(v_hi=slice(0, n), v_lo=slice(n, 2 * n), thermal=slice(2 * n, 2 * n + l),
                    freq=slice(2 * n + l, 2 * n + l + 1))

    def describe(self, j: int) -> tuple[str, int]:
        for k, s in self.slices().items():
            if s.start <= j < s.stop:
                return k, j - s.start
        raise IndexError(j)


def scheduled_slack_pu(case: Case) -> float:
    """Scheduled (dispatched) output of the slack unit(s); deviations from it must
    be absorbed by primary frequency response."""
    ref, _, _ = bus_types(case)
    sg = (case.gen[:, GEN_STATUS] > 0) & np.isin(case.gen[:, GEN_BUS].astype(int), ref)
    return float(case.gen[sg, PG].sum() / case.base_mva)


def frequency_margin(case: Case, pg_slack_pu: float, pg_slack_ref_pu: float, beta_mw_per_hz: float | None = None,
                     df_max_hz: float = 0.2) -> float:
    """Quasi-static frequency-excursion proxy.

    The steady-state frequency deviation after an un-scheduled imbalance dP that
    must be picked up by primary control is df = -dP / beta, with beta the
    composite frequency-response characteristic.  dP is approximated by the change
    in slack pick-up relative to the pre-action reference.  The true transient
    nadir is evaluated by GridPACK's dynamic simulation in the co-simulation
    (see docs/05); this proxy only gates the surrogate.
    """
    if beta_mw_per_hz is None:
        beta_mw_per_hz = 0.05 * case.gen[:, PMAX].sum()  # ~5 % of capacity per Hz (illustrative)
    dp_mw = abs(pg_slack_pu - pg_slack_ref_pu) * case.base_mva
    on = case.gen[:, GEN_STATUS] > 0
    ref, _, _ = bus_types(case)
    slack_gen = on & np.isin(case.gen[:, GEN_BUS].astype(int), ref)
    pmax = case.gen[slack_gen, PMAX].sum(); pmin = case.gen[slack_gen, PMIN].sum()
    m_f = 1.0 - dp_mw / (beta_mw_per_hz * df_max_hz)
    # slack generator capability is also a hard limit
    p = pg_slack_pu * case.base_mva
    m_cap = min(pmax - p, p - pmin) / max(pmax - pmin, 1.0)
    return float(min(m_f, m_cap))


def safety_margins(case: Case, res: PFResult, pg_slack_ref_pu: float | None = None) -> np.ndarray:
    spec = MarginSpec(case.n_bus, case.n_branch)
    if not res.converged:
        return np.full(spec.size, DIVERGED_MARGIN)
    rate = case.branch[:, RATE_A] / case.base_mva
    loading = np.maximum(np.abs(res.sf), np.abs(res.st)) / np.where(rate > 0, rate, np.inf)
    ref = scheduled_slack_pu(case) if pg_slack_ref_pu is None else pg_slack_ref_pu
    h = np.r_[case.bus[:, VMAX] - res.vm, res.vm - case.bus[:, VMIN], 1.0 - loading,
              frequency_margin(case, res.pg_slack, ref)]
    return np.clip(h, *MARGIN_CLIP)


def is_bridge_free_outage(case: Case, k: int) -> bool:
    """True if tripping branch k keeps the network connected (no islanding)."""
    stat = case.branch[:, BR_STATUS].copy(); stat[k] = 0
    on = stat > 0
    f = case.branch[on, F_BUS].astype(int); t = case.branch[on, T_BUS].astype(int)
    a = sp.csr_matrix((np.ones(on.sum()), (f, t)), (case.n_bus, case.n_bus))
    ncomp, _ = sp.csgraph.connected_components(a, directed=False)
    return ncomp == 1


def n1_contingencies(case: Case, max_k: int | None = None) -> list[int]:
    ks = [k for k in range(case.n_branch) if case.branch[k, BR_STATUS] > 0 and is_bridge_free_outage(case, k)]
    return ks if max_k is None else ks[:max_k]


def screen_critical_contingencies(case: Case, k_top: int = 10, require_base_feasible: bool = True) -> list[int]:
    """Rank credible N-1 outages by post-contingency minimum margin (offline, exact AC).

    When ``require_base_feasible=True`` (NERC TPL-001 convention), excludes radial
    or generator-step-up branches that are already infeasible at the published base
    case, returning the ``k_top`` tightest base-feasible contingencies.
    """
    scores = []
    for k in n1_contingencies(case):
        stat = case.branch[:, BR_STATUS].copy(); stat[k] = 0
        r = run_ac_pf(case, stat)
        m = safety_margins(case, r).min()
        if not require_base_feasible or m >= 0.0:
            scores.append((m, k))
    if len(scores) < k_top and require_base_feasible:
        return screen_critical_contingencies(case, k_top, require_base_feasible=False)
    return [k for _, k in sorted(scores)[:k_top]]


def exact_verify(case: Case, contingencies: list[int] | None = None, pg_slack_ref_pu: float | None = None):
    """Exact (deterministic) N-1-aware verification. Returns (min_margin, margins_per_scenario)."""
    base = run_ac_pf(case)
    ref = pg_slack_ref_pu
    out = [safety_margins(case, base, ref)]
    for k in contingencies or []:
        stat = case.branch[:, BR_STATUS].copy(); stat[k] = 0
        out.append(safety_margins(case, run_ac_pf(case, stat), ref))
    h = np.stack(out)
    return float(h.min()), h
