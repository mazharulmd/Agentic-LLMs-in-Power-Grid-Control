"""End-to-end offline construction of the Stage 2 verifier for one test system.

    python -m cpsguard_pi.build --case case39 --n-train 4000 --n-cal 2000 --out artifacts/case39

Steps: screen critical N-1 set -> generate disjoint train / calibration data from
exact AC PF -> train PINN -> fit conformal calibrator (alpha / (K+1) Bonferroni
over scenarios) -> build Lipschitz trust-region certificate -> save.
"""
from __future__ import annotations

import argparse
import json
import pickle
import time
from pathlib import Path

import numpy as np
import torch

from .data import generate_dataset
from .grid.case import load_case
from .grid.powerflow import screen_critical_contingencies
from .verifier.conformal import ConformalCalibrator, LipschitzCertificate, estimate_lipschitz
from .verifier.stage2_physics import PhysicsVerifier
from .verifier.surrogate import PhysicsInformedSurrogate, SurrogateConfig, predict, train_surrogate


def build_verifier(case_name: str, n_train: int = 3000, n_cal: int = 1500, k_cont: int = 5, alpha: float = 0.05,
                   epochs: int = 150, hidden: int = 256, seed: int = 0, mode: str = "hybrid", verbose: bool = True):
    t0 = time.time()
    case = load_case(case_name)
    conts = screen_critical_contingencies(case, k_cont)
    if verbose:
        print(f"[build] {case_name}: N={case.n_bus} L={case.n_branch} critical N-1={conts}")
    train = generate_dataset(case, n_train, conts, seed=seed)
    cal = generate_dataset(case, n_cal, conts, seed=seed + 1000)
    if verbose:
        print(f"[build] data generated in {time.time() - t0:.1f}s  (train unsafe={np.mean(train['h'].min(1) < 0):.2f},"
              f" infeasible={np.mean(~train['converged']):.3f})")
    model = PhysicsInformedSurrogate(case, SurrogateConfig(hidden=hidden))
    train_surrogate(model, train, epochs=epochs, seed=seed, verbose=verbose)
    p = predict(model, cal["x"])
    alpha_s = alpha / (k_cont + 1)  # Bonferroni over the K+1 scenarios checked per action
    calib = ConformalCalibrator(alpha=alpha_s, alpha_collapse=alpha_s).fit(p["h"], cal["h"], cal["converged"],
                                                                          p["p_collapse"])
    xn = model.normalise(torch.from_numpy(cal["x"])).detach().numpy()
    conv = cal["converged"]
    lip_h = estimate_lipschitz(xn[conv], cal["h"][conv])
    lip_hat = estimate_lipschitz(xn[conv], p["h"][conv])
    cert = LipschitzCertificate.build(xn[conv], p["h"][conv], cal["h"][conv], lip_hat, lip_h)
    verifier = PhysicsVerifier(case, model, calib, cert, conts, mode=mode)
    info = dict(case=case_name, n_bus=case.n_bus, n_branch=case.n_branch, contingencies=conts, alpha=alpha,
                alpha_scenario=alpha_s, q_lo=calib.q_lo, q_hi=calib.q_hi, tau_collapse=calib.tau_collapse,
                lip_h=lip_h, lip_hat=lip_hat, lip_spectral_bound=model.lipschitz_upper_bound(),
                r_trust=cert.r_trust, build_s=time.time() - t0,
                synthetic_ratings=int(case.synthetic_rating.sum()), harmonized=case.harmonized)
    if verbose:
        print("[build] " + json.dumps({k: v for k, v in info.items() if k != "harmonized"}, default=float))
    return verifier, info


def save(verifier: PhysicsVerifier, info: dict, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    torch.save(verifier.model.state_dict(), out / "surrogate.pt")
    with open(out / "verifier.pkl", "wb") as f:
        pickle.dump(dict(calib=verifier.calib, cert=verifier.cert, contingencies=verifier.contingencies,
                         mode=verifier.mode, hidden=verifier.model.cfg.hidden, case=info["case"]), f)
    (out / "info.json").write_text(json.dumps(info, indent=2, default=float))


def load(out: Path) -> PhysicsVerifier:
    with open(Path(out) / "verifier.pkl", "rb") as f:
        d = pickle.load(f)
    case = load_case(d["case"])
    model = PhysicsInformedSurrogate(case, SurrogateConfig(hidden=d["hidden"]))
    model.load_state_dict(torch.load(Path(out) / "surrogate.pt"))
    return PhysicsVerifier(case, model, d["calib"], d["cert"], d["contingencies"], mode=d["mode"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--case", default="case39")
    ap.add_argument("--n-train", type=int, default=3000)
    ap.add_argument("--n-cal", type=int, default=1500)
    ap.add_argument("--k-cont", type=int, default=5)
    ap.add_argument("--alpha", type=float, default=0.05)
    ap.add_argument("--epochs", type=int, default=150)
    ap.add_argument("--hidden", type=int, default=256)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    v, info = build_verifier(a.case, a.n_train, a.n_cal, a.k_cont, a.alpha, a.epochs, a.hidden, a.seed)
    save(v, info, Path(a.out or f"artifacts/{a.case}"))


if __name__ == "__main__":
    main()
