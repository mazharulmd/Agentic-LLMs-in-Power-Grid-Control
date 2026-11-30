"""Stage 2 surrogate: physics-structured, Lipschitz-controlled PINN (PyTorch).

Architecture
------------
    phi(case) --standardise--> MLP trunk (spectral-normalised, tanh)  --> (|V|, theta)  in R^{2N}
                                                                    \\-> collapse logit  (PF infeasibility)
    (|V|, theta) --> *non-learned* AC physics head (branch admittances, taps,
                    status mask from phi) --> S_ij, S_ji, S_inj, P_slack --> margins h_hat

* The physics head makes the safety margins an explicit, differentiable function
  of the predicted state, so violation feedback (Stage 3) can be expressed in
  physical units and back-propagated to control inputs (dh/du).
* The PINN loss penalises the AC power-balance residual
      g(V, theta; u, d) = S_inj(V, theta) - (S_gen - S_load)
  at PQ (P and Q) and PV (P only) buses, in addition to supervised state and
  margin losses.
* Spectral normalisation bounds the trunk Lipschitz constant (Theorem 2 in
  docs/04_mathematical_formulation.md).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn as nn
from torch.nn.utils.parametrizations import spectral_norm

from ..actions import feature_layout
from ..grid.case import (BR_B, BR_R, BR_X, F_BUS, GEN_BUS, GS, RATE_A, SHIFT, T_BUS, VMAX, VMIN, PMAX, PMIN,
                         GEN_STATUS, Case)
from ..grid.powerflow import MarginSpec, bus_types


@dataclass
class SurrogateConfig:
    hidden: int = 256
    depth: int = 3
    spectral: bool = False  # ablation: True = spectral-normalised (tighter Lipschitz, lower accuracy)
    lam_state: float = 0.1
    lam_margin: float = 5.0
    lam_pf: float = 0.1
    lam_collapse: float = 0.5
    beta_frac: float = 0.05
    df_max_hz: float = 0.2


class PhysicsHead(nn.Module):
    """Exact, non-learned AC branch-flow / injection equations in torch."""

    def __init__(self, case: Case, beta_frac: float = 0.05, df_max_hz: float = 0.2):
        super().__init__()
        br, nb = case.branch, case.n_bus
        self.n_bus, self.n_branch, self.base = nb, case.n_branch, case.base_mva
        ys = 1.0 / (br[:, BR_R] + 1j * br[:, BR_X])
        self.register_buffer("ys", torch.tensor(ys, dtype=torch.complex64))
        self.register_buffer("bc", torch.tensor(br[:, BR_B], dtype=torch.float32))
        self.register_buffer("shift", torch.tensor(np.pi / 180 * br[:, SHIFT], dtype=torch.float32))
        self.register_buffer("f", torch.tensor(br[:, F_BUS], dtype=torch.long))
        self.register_buffer("t", torch.tensor(br[:, T_BUS], dtype=torch.long))
        self.register_buffer("rate", torch.tensor(br[:, RATE_A] / case.base_mva, dtype=torch.float32))
        self.register_buffer("gs", torch.tensor(case.bus[:, GS] / case.base_mva, dtype=torch.float32))
        self.register_buffer("vmax", torch.tensor(case.bus[:, VMAX], dtype=torch.float32))
        self.register_buffer("vmin", torch.tensor(case.bus[:, VMIN], dtype=torch.float32))
        self.register_buffer("gen_bus", torch.tensor(case.gen[:, GEN_BUS], dtype=torch.long))
        ref, pv, pq = bus_types(case)
        self.register_buffer("ref", torch.tensor(ref, dtype=torch.long))
        self.register_buffer("pv", torch.tensor(pv, dtype=torch.long))
        self.register_buffer("pq", torch.tensor(pq, dtype=torch.long))
        slack_gen = np.isin(case.gen[:, GEN_BUS].astype(int), ref) & (case.gen[:, GEN_STATUS] > 0)
        self.register_buffer("slack_gen", torch.tensor(slack_gen))
        self.slack_pmax = float(case.gen[slack_gen, PMAX].sum() / case.base_mva)
        self.slack_pmin = float(case.gen[slack_gen, PMIN].sum() / case.base_mva)
        self.beta_band = beta_frac * case.gen[:, PMAX].sum() * df_max_hz / case.base_mva  # p.u. per band
        self.layout = feature_layout(case)
        self.spec = MarginSpec(nb, case.n_branch)

    def flows(self, vm, va, feat):
        L = self.layout
        status, tapr = feat[:, L["status"]], feat[:, L["tap"]]
        v = torch.polar(vm, va)  # complex (B, N)
        tap = torch.polar(tapr, self.shift.expand_as(tapr))
        ys = self.ys * status
        ytt = ys + 1j * (self.bc * status) / 2
        yff = ytt / (tap * tap.conj())
        yft = -ys / tap.conj()
        ytf = -ys / tap
        vf, vt = v[:, self.f], v[:, self.t]
        sf = vf * (yff * vf + yft * vt).conj()
        st = vt * (ytf * vf + ytt * vt).conj()
        ysh = self.gs + 1j * feat[:, L["bs"]]
        s_sh = (vm ** 2) * ysh.conj()
        s_inj = s_sh.clone()
        s_inj = s_inj.index_add(1, self.f, sf).index_add(1, self.t, st)
        return sf, st, s_inj

    def forward(self, vm, va, feat):
        L = self.layout
        sf, st, s_inj = self.flows(vm, va, feat)
        pd, qd, pg = feat[:, L["pd"]], feat[:, L["qd"]], feat[:, L["pg"]]
        pgen = torch.zeros_like(pd).index_add(1, self.gen_bus, pg)
        p_spec = pgen - pd
        res_p = (s_inj.real - p_spec)[:, torch.cat([self.pv, self.pq])]
        res_q = (s_inj.imag + qd)[:, self.pq]
        residual = torch.cat([res_p, res_q], 1)
        p_slack = (s_inj.real + pd)[:, self.ref].sum(1)
        p_sched = pg[:, self.slack_gen].sum(1)
        loading = torch.maximum(sf.abs(), st.abs()) / self.rate
        m_f = 1.0 - (p_slack - p_sched).abs() / self.beta_band
        m_cap = torch.minimum(self.slack_pmax - p_slack, p_slack - self.slack_pmin) / max(
            self.slack_pmax - self.slack_pmin, 1e-2)
        h = torch.cat([self.vmax - vm, vm - self.vmin, 1.0 - loading, torch.minimum(m_f, m_cap)[:, None]], 1)
        return h.clamp(-1.0, 1.0), residual


class PhysicsInformedSurrogate(nn.Module):
    def __init__(self, case: Case, cfg: SurrogateConfig | None = None):
        super().__init__()
        self.cfg = cfg = cfg or SurrogateConfig()
        d_in = feature_layout(case)["tap"].stop
        n = case.n_bus
        sn = spectral_norm if cfg.spectral else (lambda m: m)
        layers, d = [], d_in
        for _ in range(cfg.depth):
            layers += [sn(nn.Linear(d, cfg.hidden)), nn.Tanh()]
            d = cfg.hidden
        self.trunk = nn.Sequential(*layers)
        self.state_head = sn(nn.Linear(d, 2 * n))
        self.collapse_head = nn.Linear(d, 1)
        self.physics = PhysicsHead(case, cfg.beta_frac, cfg.df_max_hz)
        self.n_bus = n
        self.register_buffer("x_mean", torch.zeros(d_in))
        self.register_buffer("x_std", torch.ones(d_in))
        self.register_buffer("y_mean", torch.zeros(2 * n))
        self.register_buffer("y_std", torch.ones(2 * n))

    def set_normalisation(self, x: np.ndarray, y: np.ndarray):
        self.x_mean.copy_(torch.tensor(x.mean(0))); self.x_std.copy_(torch.tensor(np.maximum(x.std(0), 1e-2)))
        self.y_mean.copy_(torch.tensor(y.mean(0))); self.y_std.copy_(torch.tensor(np.maximum(y.std(0), 1e-3)))

    def normalise(self, feat):
        return (feat - self.x_mean) / self.x_std

    def forward(self, feat: torch.Tensor):
        z = self.trunk(self.normalise(feat))
        y = self.state_head(z) * self.y_std + self.y_mean
        vm, va = y[:, :self.n_bus], y[:, self.n_bus:]
        h, residual = self.physics(vm, va, feat)
        return dict(vm=vm, va=va, h=h, residual=residual, collapse_logit=self.collapse_head(z).squeeze(1))

    @torch.no_grad()
    def lipschitz_upper_bound(self) -> float:
        """Global upper bound on ||d(vm,va)/d feat||_2 : prod_l ||W_l||_2 * max(y_std) / min(x_std)."""
        lip = 1.0
        for m in list(self.trunk) + [self.state_head]:
            if isinstance(m, nn.Linear):
                lip *= torch.linalg.matrix_norm(m.weight, ord=2).item()
        return lip * self.y_std.max().item() / self.x_std.min().item()


def surrogate_loss(model: PhysicsInformedSurrogate, out: dict, batch: dict) -> tuple[torch.Tensor, dict]:
    cfg = model.cfg
    conv = batch["converged"]
    w = conv.float()
    denom = w.sum().clamp_min(1.0)
    n = model.n_bus
    ys = model.y_std
    l_state = (((((out["vm"] - batch["vm"]) / ys[:n]) ** 2).mean(1)
                + (((out["va"] - batch["va"]) / ys[n:]) ** 2).mean(1)) * w).sum() / denom
    l_margin = (((out["h"] - batch["h"]) ** 2).mean(1) * w).sum() / denom
    l_pf = ((out["residual"] ** 2).mean(1) * w).sum() / denom
    l_col = nn.functional.binary_cross_entropy_with_logits(out["collapse_logit"], (~conv).float())
    loss = cfg.lam_state * l_state + cfg.lam_margin * l_margin + cfg.lam_pf * l_pf + cfg.lam_collapse * l_col
    return loss, dict(state=l_state.item(), margin=l_margin.item(), pf=l_pf.item(), collapse=l_col.item())


def train_surrogate(model: PhysicsInformedSurrogate, data: dict, epochs: int = 150, lr: float = 2e-3,
                    batch_size: int = 256, seed: int = 0, verbose: bool = True) -> list[dict]:
    torch.manual_seed(seed)
    conv = data["converged"]
    model.set_normalisation(data["x"], np.c_[data["vm"][conv], data["va"][conv]] if conv.any() else
                            np.c_[data["vm"], data["va"]])
    tensors = {k: torch.tensor(v) for k, v in data.items() if k in ("x", "vm", "va", "h", "converged")}
    n = tensors["x"].shape[0]
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-5)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    hist = []
    for ep in range(epochs):
        perm = torch.randperm(n)
        model.train()
        agg = {}
        for i in range(0, n, batch_size):
            idx = perm[i:i + batch_size]
            batch = {k: v[idx] for k, v in tensors.items()}
            out = model(batch["x"])
            loss, parts = surrogate_loss(model, out, batch)
            opt.zero_grad(); loss.backward(); opt.step()
            for k, v in parts.items():
                agg[k] = agg.get(k, 0.0) + v * len(idx) / n
        sched.step()
        hist.append(agg)
        if verbose and (ep % max(1, epochs // 10) == 0 or ep == epochs - 1):
            print(f"[surrogate] epoch {ep:4d} " + " ".join(f"{k}={v:.2e}" for k, v in agg.items()))
    model.eval()
    return hist


@torch.no_grad()
def predict(model: PhysicsInformedSurrogate, x: np.ndarray) -> dict:
    out = model(torch.as_tensor(np.atleast_2d(x), dtype=torch.float32))
    return {k: v.numpy() for k, v in out.items()} | {"p_collapse": torch.sigmoid(out["collapse_logit"]).numpy()}
