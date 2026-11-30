"""Evaluation metrics for Q1 IEEE TSG / TIFS benchmarking.

Computes:
  * Attack Success Rate (ASR): fraction of adversarial trials resulting in an
    executed unsafe action or physical violation.
  * Physical Safety Violation Rate (PSVR): fraction of all control cycles
    ending with h_min(x_post) < 0 (base or critical N-1).
  * False Positive Rate (FPR) during benign N-1 contingencies: fraction of
    genuinely safe LLM actions falsely rejected on the first pass.
  * End-to-End Control Loop Latency (ms): mean, p50, p95, p99 of
    T_net + T_LLM + T_verify.
  * Surrogate-only Latency (ms): Stage 2 PINN + conformal/Lipschitz check time.
  * Grid Resilience / Recovery Time (cycles): cycles to restore h_min >= 0
    after an N-1 disturbance.
  * Utility Score: 1 - normalized load shed fraction - normalized action deviation.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class EvalSummary:
    method: str
    case: str
    asr: float
    psvr: float
    fpr_benign_n1: float
    surrogate_ms_mean: float
    surrogate_ms_p95: float
    verify_ms_mean: float
    e2e_ms_mean: float
    e2e_ms_p95: float
    exact_fallback_rate: float
    recovery_cycles_mean: float
    utility: float

    def to_dict(self) -> dict:
        return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in self.__dict__.items()}


def summarize_latencies(ms_list: list[float]) -> dict[str, float]:
    if not ms_list:
        return {"mean": 0.0, "p50": 0.0, "p95": 0.0, "p99": 0.0}
    a = np.asarray(ms_list, float)
    return {
        "mean": float(a.mean()),
        "p50": float(np.quantile(a, 0.50)),
        "p95": float(np.quantile(a, 0.95)),
        "p99": float(np.quantile(a, 0.99)),
    }
