"""Power-system case container and MATPOWER loader.

The verification layer is backend-agnostic: in the full testbed the physical
ground truth is produced by GridPACK through HELICS, but every algorithm in this
package only needs the bus/branch/generator data described here (MATPOWER v2
format, which GridPACK also ingests via its PTI/MATPOWER parsers).

Columns follow the MATPOWER manual (0-indexed here):
  bus:    BUS_I TYPE PD QD GS BS AREA VM VA BASE_KV ZONE VMAX VMIN
  gen:    GEN_BUS PG QG QMAX QMIN VG MBASE STATUS PMAX PMIN
  branch: F_BUS T_BUS BR_R BR_X BR_B RATE_A RATE_B RATE_C TAP SHIFT STATUS ...
"""
from __future__ import annotations

import copy
import os
import re
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# bus columns
BUS_I, BUS_TYPE, PD, QD, GS, BS, AREA, VM, VA, BASE_KV, ZONE, VMAX, VMIN = range(13)
PQ, PV, REF, NONE = 1, 2, 3, 4
# gen columns
GEN_BUS, PG, QG, QMAX, QMIN, VG, MBASE, GEN_STATUS, PMAX, PMIN = range(10)
# branch columns
F_BUS, T_BUS, BR_R, BR_X, BR_B, RATE_A, RATE_B, RATE_C, TAP, SHIFT, BR_STATUS = range(11)

MATPOWER_URL = "https://raw.githubusercontent.com/MATPOWER/matpower/master/data/{name}.m"
DATA_DIR = Path(os.environ.get("CPSGUARD_DATA", Path(__file__).resolve().parents[3] / "data" / "cases"))


@dataclass
class Case:
    """Internal (consecutively indexed) power-system case."""

    name: str
    base_mva: float
    bus: np.ndarray
    gen: np.ndarray
    branch: np.ndarray
    # Synthetic thermal ratings are flagged so that experiments can report them.
    synthetic_rating: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=bool))
    ext_bus_ids: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=int))
    harmonized: dict = field(default_factory=dict)

    @property
    def n_bus(self) -> int:
        return self.bus.shape[0]

    @property
    def n_gen(self) -> int:
        return self.gen.shape[0]

    @property
    def n_branch(self) -> int:
        return self.branch.shape[0]

    def copy(self) -> "Case":
        return copy.deepcopy(self)

    def ext2int_bus(self, ext_id: int) -> int:
        idx = np.where(self.ext_bus_ids == ext_id)[0]
        if idx.size == 0:
            raise KeyError(f"bus {ext_id} not in case {self.name}")
        return int(idx[0])


# --------------------------------------------------------------------------- #
# Embedded IEEE 9-bus (WSCC) case — used by unit tests and quick demos so that
# the repository works fully offline.
# --------------------------------------------------------------------------- #
_CASE9 = dict(
    base_mva=100.0,
    bus=[
        [1, 3, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [2, 2, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [3, 2, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [4, 1, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [5, 1, 90, 30, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [6, 1, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [7, 1, 100, 35, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [8, 1, 0, 0, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
        [9, 1, 125, 50, 0, 0, 1, 1, 0, 345, 1, 1.1, 0.9],
    ],
    gen=[
        [1, 72.3, 27.03, 300, -300, 1.04, 100, 1, 250, 10],
        [2, 163, 6.54, 300, -300, 1.025, 100, 1, 300, 10],
        [3, 85, -10.95, 300, -300, 1.025, 100, 1, 270, 10],
    ],
    branch=[
        [1, 4, 0, 0.0576, 0, 250, 250, 250, 0, 0, 1],
        [4, 5, 0.017, 0.092, 0.158, 250, 250, 250, 0, 0, 1],
        [5, 6, 0.039, 0.17, 0.358, 150, 150, 150, 0, 0, 1],
        [3, 6, 0, 0.0586, 0, 300, 300, 300, 0, 0, 1],
        [6, 7, 0.0119, 0.1008, 0.209, 150, 150, 150, 0, 0, 1],
        [7, 8, 0.0085, 0.072, 0.149, 250, 250, 250, 0, 0, 1],
        [8, 2, 0, 0.0625, 0, 250, 250, 250, 0, 0, 1],
        [8, 9, 0.032, 0.161, 0.306, 250, 250, 250, 0, 0, 1],
        [9, 4, 0.01, 0.085, 0.176, 250, 250, 250, 0, 0, 1],
    ],
)


def _parse_matrix(text: str, key: str) -> np.ndarray:
    m = re.search(rf"mpc\.{key}\s*=\s*\[(.*?)\];", text, re.S)
    if m is None:
        raise ValueError(f"mpc.{key} not found")
    rows = []
    for line in m.group(1).splitlines():
        line = line.split("%")[0].strip().rstrip(";").strip()
        if line:
            rows.append([float(v) for v in line.replace(";", " ").split()])
    width = max(len(r) for r in rows)
    return np.array([r + [0.0] * (width - len(r)) for r in rows])


def parse_matpower(text: str, name: str = "case") -> Case:
    base = float(re.search(r"mpc\.baseMVA\s*=\s*([\d.]+)", text).group(1))
    return _build_case(name, base, _parse_matrix(text, "bus"), _parse_matrix(text, "gen"),
                       _parse_matrix(text, "branch"))


def _build_case(name, base_mva, bus, gen, branch, rating_factor: float = 1.25) -> Case:
    bus = np.asarray(bus, float)[:, :13].copy()
    gen = np.asarray(gen, float)[:, :10].copy()
    branch = np.asarray(branch, float)
    if branch.shape[1] < 11:
        branch = np.hstack([branch, np.ones((branch.shape[0], 11 - branch.shape[1]))])
    branch = branch[:, :11].copy()
    # drop out-of-service elements, renumber buses consecutively
    gen = gen[gen[:, GEN_STATUS] > 0]
    branch = branch[branch[:, BR_STATUS] > 0]
    ext = bus[:, BUS_I].astype(int)
    lookup = {e: i for i, e in enumerate(ext)}
    bus[:, BUS_I] = np.arange(len(ext))
    gen[:, GEN_BUS] = [lookup[int(b)] for b in gen[:, GEN_BUS]]
    branch[:, F_BUS] = [lookup[int(b)] for b in branch[:, F_BUS]]
    branch[:, T_BUS] = [lookup[int(b)] for b in branch[:, T_BUS]]
    case = Case(name, float(base_mva), bus, gen, branch,
                synthetic_rating=np.zeros(branch.shape[0], bool), ext_bus_ids=ext)
    _assign_missing_ratings(case, rating_factor)
    _harmonize_envelope(case)
    return case


def _harmonize_envelope(case: Case, v_pad: float = 0.01, p_pad: float = 1.10) -> None:
    """Several published MATPOWER base cases violate their own limits (e.g. case39
    slack above PMAX, case300 buses outside [0.94, 1.06]).  So that the *base*
    operating point is feasible and every violation is attributable to an agent
    action or attack, we relax only the violated limits to the base value +/- a
    pad.  The relaxed limits are logged in ``case.harmonized`` for reporting."""
    from .powerflow import bus_types, run_ac_pf  # local import to avoid a cycle

    res = run_ac_pf(case)
    case.harmonized = {"v_hi": [], "v_lo": [], "slack_pmax": False}
    if not res.converged:
        return
    hi = res.vm > case.bus[:, VMAX] - v_pad
    lo = res.vm < case.bus[:, VMIN] + v_pad
    case.bus[hi, VMAX] = res.vm[hi] + v_pad
    case.bus[lo, VMIN] = res.vm[lo] - v_pad
    case.harmonized["v_hi"] = np.where(hi)[0].tolist()
    case.harmonized["v_lo"] = np.where(lo)[0].tolist()
    ref, _, _ = bus_types(case)
    sg = np.isin(case.gen[:, GEN_BUS].astype(int), ref)
    p = res.pg_slack * case.base_mva
    case.gen[sg, PG] = p / max(sg.sum(), 1)  # schedule slack at its solved base output
    if p > case.gen[sg, PMAX].sum():
        case.gen[sg, PMAX] *= p_pad * p / case.gen[sg, PMAX].sum()
        case.harmonized["slack_pmax"] = True


def _assign_missing_ratings(case: Case, factor: float) -> None:
    """MATPOWER case118 (and parts of case300) carry RATE_A = 0 (unlimited).

    Following common practice in the security-constrained OPF literature we
    assign synthetic ratings = max(factor * |S_base|, 50 MVA) from the base-case
    AC flow and flag them in ``case.synthetic_rating`` for transparent reporting.
    """
    missing = case.branch[:, RATE_A] <= 0
    if not missing.any():
        return
    from .powerflow import run_ac_pf  # local import to avoid a cycle

    res = run_ac_pf(case, enforce_q_limits=False)
    smax = np.maximum(np.abs(res.sf), np.abs(res.st)) * case.base_mva if res.converged else np.zeros(case.n_branch)
    case.branch[missing, RATE_A] = np.maximum(factor * smax[missing], 50.0)
    case.synthetic_rating = missing


def load_case(name: str, download: bool = True) -> Case:
    """Load ``case9`` (embedded) or any MATPOWER case (e.g. case39/case118/case300)."""
    name = name.lower()
    if name == "case9":
        return _build_case("case9", _CASE9["base_mva"], _CASE9["bus"], _CASE9["gen"], _CASE9["branch"])
    path = DATA_DIR / f"{name}.m"
    if not path.exists():
        if not download:
            raise FileNotFoundError(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MATPOWER_URL.format(name=name), path)
    return parse_matpower(path.read_text(), name)
