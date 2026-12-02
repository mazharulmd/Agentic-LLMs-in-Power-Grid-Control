"""Error-bounded surrogate verification: split conformal + Lipschitz certificates.

Notation (see docs/04): h in R^J true margins, h_hat surrogate margins, s_j > 0
per-constraint scales fitted on a *separate* scale split.

(1) Simultaneous one-sided split conformal (max-score, decision-focused clipping):
        r_i^- = max_j ( max(h_hat_ij, -c) - max(h_ij, -c) ) / s_j   (over-estimation of safety)
        q^-   = Quantile( {r_i^-}, ceil((n+1)(1-alpha))/n )
    Lower confidence bound  h_lo = h_hat - q^- s   satisfies, for an exchangeable
    test point,  P( max(h,-c) >= h_lo  for all j ) >= 1 - alpha   (Vovk et al.; Lei et al.).
    Since the SAFE event requires h_lo >= 0 > -c, it implies h >= 0: clipping
    discards errors between two deeply-negative margins (irrelevant to the
    accept decision) and tightens q^- without weakening the guarantee.
    The symmetric score r^+ gives the upper bound h_hi used for certified rejection.

(2) Collapse (PF infeasibility) detector calibrated with class-conditional
    conformal:  tau = alpha_c-quantile of p_collapse over *infeasible* calibration
    samples, hence  P(p_collapse < tau | infeasible) <= alpha_c.

(3) Deterministic Lipschitz certificate (adversarial / non-exchangeable inputs):
    for any x in the trust region and its nearest calibration point x_c,
        |h_j(x) - h_hat_j(x)| <= e_j(x_c) + (L_h + L_hat) ||x - x_c||
    where e_j(x_c) is the observed error at x_c.  Points with
    ||x - x_c|| > r_trust are declared out-of-distribution -> exact AC check.

(4) Adaptive conformal inference (ACI, Gibbs & Candes 2021) for online drift:
    alpha_{t+1} = alpha_t + gamma (alpha - err_t), using exact-check outcomes.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


def pairwise_dist(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    d2 = (a ** 2).sum(1)[:, None] - 2 * a @ b.T + (b ** 2).sum(1)[None, :]
    return np.sqrt(np.maximum(d2, 0.0))


def conformal_quantile(scores: np.ndarray, alpha: float) -> float:
    n = len(scores)
    k = math.ceil((n + 1) * (1 - alpha))
    if k > n:
        return float("inf")  # not enough calibration data for this alpha
    return float(np.sort(scores)[k - 1])


@dataclass
class ConformalCalibrator:
    alpha: float = 0.01
    alpha_collapse: float = 0.01
    scale: np.ndarray | None = None
    q_lo: float = float("inf")
    q_hi: float = float("inf")
    tau_collapse: float = 0.0
    n_cal: int = 0
    clip: float = 0.05
    history: list = field(default_factory=list)

    def fit(self, h_hat: np.ndarray, h: np.ndarray, converged: np.ndarray, p_collapse: np.ndarray,
            rng: np.random.Generator | None = None, scale_frac: float = 0.3) -> "ConformalCalibrator":
        rng = rng or np.random.default_rng(0)
        conv_idx = np.where(converged)[0]
        rng.shuffle(conv_idx)
        n_s = max(int(scale_frac * len(conv_idx)), 1)
        s_idx, q_idx = conv_idx[:n_s], conv_idx[n_s:]
        c = self.clip
        hc, hhc = np.maximum(h, -c), np.maximum(h_hat, -c)        # decision-focused clipping (lower score)
        err = hhc[s_idx] - hc[s_idx]
        self.scale = np.maximum(np.quantile(np.abs(err), 0.9, axis=0), 5e-3).astype(np.float32)
        r_lo = ((hhc[q_idx] - hc[q_idx]) / self.scale).max(1)
        hu, hhu = np.minimum(h, c), np.minimum(h_hat, c)          # symmetric clipping (upper score)
        r_hi = ((hu[q_idx] - hhu[q_idx]) / self.scale).max(1)
        self.q_lo = max(0.0, conformal_quantile(r_lo, self.alpha))
        self.q_hi = max(0.0, conformal_quantile(r_hi, self.alpha))
        self.n_cal = len(q_idx)
        infeas = np.where(~converged)[0]
        if len(infeas) > 0:
            # largest tau with at most floor(alpha_c (n+1)) - 1 infeasible points below it
            k = math.floor(self.alpha_collapse * (len(infeas) + 1))
            ps = np.sort(p_collapse[infeas])
            self.tau_collapse = float(ps[k - 1]) if k >= 1 else float(min(ps[0], 0.5)) * 0.999
        else:
            self.tau_collapse = 0.5
        return self

    def bounds(self, h_hat: np.ndarray, alpha_split: int = 1):
        """Return (h_lo, h_hi). ``alpha_split`` > 1 is unused here; Bonferroni over
        K+1 contingency scenarios is applied by calibrating with alpha/(K+1)."""
        return h_hat - self.q_lo * self.scale, h_hat + self.q_hi * self.scale

    def aci_update(self, violated: bool, gamma: float = 0.005, target: float | None = None):
        """Online adaptive update after an exact check (err_t = 1 if bound was violated)."""
        target = self.alpha if target is None else target
        self.history.append(int(violated))
        self.alpha = float(np.clip(self.alpha + gamma * (target - float(violated)), 1e-4, 0.5))


@dataclass
class LipschitzCertificate:
    """Deterministic error certificate around calibration points (trust region)."""

    x_cal: np.ndarray            # normalised calibration features (n, d)
    err_cal: np.ndarray          # max_j (h_hat - h) at calibration points (n,) (>=0 part)
    lip_total: float             # L_h + L_hat in normalised-feature metric (per unit margin)
    r_trust: float               # trust radius

    @staticmethod
    def build(x_cal_norm: np.ndarray, h_hat: np.ndarray, h: np.ndarray, lip_hat: float, lip_h: float,
              r_quantile: float = 0.95) -> "LipschitzCertificate":
        err = np.maximum((h_hat - h).max(1), 0.0)
        # trust radius = typical nearest-neighbour spacing of the calibration cloud
        sub = x_cal_norm[: min(len(x_cal_norm), 1500)]
        d = pairwise_dist(sub, sub)
        np.fill_diagonal(d, np.inf)
        r = float(np.quantile(d.min(1), r_quantile))
        return LipschitzCertificate(x_cal_norm.astype(np.float32), err.astype(np.float32), lip_hat + lip_h, r)

    def query(self, x_norm: np.ndarray):
        """Return (in_trust (B,), deterministic error bound (B,), nn distance (B,))."""
        d2 = (x_norm ** 2).sum(1)[:, None] - 2 * x_norm @ self.x_cal.T + (self.x_cal ** 2).sum(1)[None, :]
        d2 = np.maximum(d2, 0.0)
        i = d2.argmin(1)
        dist = np.sqrt(d2[np.arange(len(i)), i])
        bound = self.err_cal[i] + self.lip_total * dist
        return dist <= self.r_trust, bound, dist


def estimate_lipschitz(x_norm: np.ndarray, h: np.ndarray, k: int = 5, safety: float = 2.0, max_n: int = 1500) -> float:
    """Empirical local Lipschitz constant of the *true* margin map (Assumption A3),
    estimated from k-NN pairs and inflated by a safety factor."""
    x, y = x_norm[:max_n], h[:max_n]
    d = pairwise_dist(x, x)
    np.fill_diagonal(d, np.inf)
    nn = np.argsort(d, 1)[:, :k]
    ratios = np.abs(y[:, None, :] - y[nn]).max(-1) / np.take_along_axis(d, nn, 1)
    return float(safety * np.quantile(ratios[np.isfinite(ratios)], 0.99))
