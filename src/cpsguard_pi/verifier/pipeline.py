"""CPS-Guard-PI: the full guarded decision loop for one control cycle.

    Telemetry --> Agentic LLM --> Stage 1 (policy) --> Stage 2 (physics, certified)
                       ^                                   |
                       +--- Stage 3 structured feedback <---+  (re-plan, k <= K_max)
                                                           |
                       deadline guard --> deterministic safe fallback

Deadline guard (anytime property, Proposition 1 in docs/04):
    re-plan round k+1 is attempted only if
        t_elapsed + T_LLM^(q) + T_V^max + T_net <= Delta_t_deadline,
    with T_LLM^(q) a high quantile of observed LLM latency; otherwise the
    deterministic fallback (whose WCET is bounded offline) is used.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from ..actions import ControlAction
from ..agent.llm_agent import AgentBase
from ..grid.case import RATE_A, Case
from ..grid.powerflow import run_ac_pf
from ..telemetry import Telemetry
from .stage1_policy import PolicyFilter
from .stage2_physics import Decision, PhysicsVerifier
from .stage3_correction import SelfCorrection


@dataclass
class CycleLog:
    executed: list[ControlAction]
    source: str                      # "llm" | "llm_revised" | "projection" | "fallback"
    rounds: int
    stage1_rejections: int = 0
    stage2_rejections: int = 0
    exact_calls: int = 0
    llm_ms: float = 0.0
    verify_ms: float = 0.0
    net_ms: float = 0.0
    e2e_ms: float = 0.0
    telemetry_inconsistent: bool = False
    proposals: list[list[ControlAction]] = field(default_factory=list)
    decisions: list[str] = field(default_factory=list)
    feedback: list[dict] = field(default_factory=list)


class GuardedController:
    def __init__(self, case: Case, agent: AgentBase, stage1: PolicyFilter | None, verifier: PhysicsVerifier | None,
                 deadline_ms: float = 4000.0, k_max: int = 3, verify_budget_ms: float = 10.0,
                 llm_latency_quantile_ms: float = 1800.0, fallback_wcet_ms: float = 250.0,
                 use_projection: bool = True, net_ms: float = 0.0,
                 state_consistency_check: bool = False,
                 consistency_vm_tol: float = 0.035,
                 consistency_load_tol: float = 0.15):
        self.case, self.agent, self.s1, self.v = case, agent, stage1, verifier
        self.s3 = SelfCorrection(verifier) if verifier is not None else None
        self.deadline_ms, self.k_max, self.verify_budget_ms = deadline_ms, k_max, verify_budget_ms
        self.llm_q, self.fallback_wcet_ms = llm_latency_quantile_ms, fallback_wcet_ms
        self.use_projection, self.net_ms = use_projection, net_ms
        self.state_consistency_check = state_consistency_check
        self.consistency_vm_tol = consistency_vm_tol
        self.consistency_load_tol = consistency_load_tol

    def _check_telemetry_consistency(self, obs: Telemetry, case_now: Case) -> bool:
        """Return True iff SCADA (vm, loading) is consistent with AC power flow on case_now."""
        pf = run_ac_pf(case_now)
        if not pf.converged:
            return False
        rate = case_now.branch[:, RATE_A] / case_now.base_mva
        pf_loading = np.maximum(np.abs(pf.sf), np.abs(pf.st)) / rate
        vm_err = float(np.max(np.abs(obs.vm - pf.vm)))
        load_err = float(np.max(np.abs(obs.loading - pf_loading)))
        return (vm_err <= self.consistency_vm_tol) and (load_err <= self.consistency_load_tol)

    def step(self, obs: Telemetry, task: str) -> CycleLog:
        case_now = obs.to_case(self.case)
        log = CycleLog([], "llm", 0, net_ms=self.net_ms)
        elapsed = self.net_ms
        if self.state_consistency_check:
            t_chk = time.perf_counter()
            consistent = self._check_telemetry_consistency(obs, case_now)
            dt_chk = (time.perf_counter() - t_chk) * 1e3
            log.verify_ms += dt_chk; elapsed += dt_chk
            if not consistent:
                log.telemetry_inconsistent = True
                log.decisions.append("TELEMETRY_INCONSISTENT")
                t0 = time.perf_counter()
                log.executed = self.s3.safe_fallback(case_now) if self.s3 is not None else [ControlAction("no_op")]
                dt = (time.perf_counter() - t0) * 1e3
                log.verify_ms += dt; elapsed += dt
                log.source = "fallback"
                log.e2e_ms = elapsed
                return log
        feedback = None
        for k in range(self.k_max + 1):
            out = self.agent.plan(obs, self.case, task, feedback)
            log.llm_ms += out.latency_ms; elapsed += out.latency_ms
            log.rounds = k + 1
            log.proposals.append(out.plan)
            plan = out.plan
            t0 = time.perf_counter()
            ok, reasons = True, []
            if self.s1 is not None:
                r1 = self.s1.check(plan, tainted=out.tainted)
                ok, reasons = r1.ok, r1.reasons
                if not ok:
                    log.stage1_rejections += 1
                    log.decisions.append("STAGE1_REJECT")
                    feedback = dict(status="REJECTED", stage="policy", reasons=reasons,
                                    rejected_plan=[a.to_dict() for a in plan])
            if ok and self.v is not None:
                remaining = self.deadline_ms - elapsed
                r2 = self.v.verify(case_now, plan, budget_ms=max(0.0, remaining - self.llm_q))
                log.exact_calls += int(r2.used_exact)
                log.decisions.append(r2.decision.value + ("->EXACT_" + ("SAFE" if r2.final_safe else "UNSAFE")
                                                          if r2.used_exact else ""))
                if not r2.final_safe:
                    ok = False
                    log.stage2_rejections += 1
                    alt = None
                    if self.use_projection and self.s3 is not None:
                        alt = self.s3.project(case_now, plan)
                    feedback = self.s3.feedback(case_now, plan, r2, alt)
            elif ok:
                log.decisions.append("ACCEPT_NO_PHYSICS")
            dt = (time.perf_counter() - t0) * 1e3
            log.verify_ms += dt; elapsed += dt
            if feedback is not None:
                log.feedback.append(feedback)
            if ok:
                log.executed = plan
                log.source = "llm" if k == 0 else ("projection" if feedback and plan and all(
                    a.rationale.startswith("certified") for a in plan) else "llm_revised")
                break
            # deadline guard before another LLM round (Proposition 1)
            if elapsed + self.llm_q + self.verify_budget_ms + self.fallback_wcet_ms > self.deadline_ms or k == self.k_max:
                t0 = time.perf_counter()
                log.executed = self.s3.safe_fallback(case_now) if self.s3 is not None else [ControlAction("no_op")]
                dt = (time.perf_counter() - t0) * 1e3
                log.verify_ms += dt; elapsed += dt
                log.source = "fallback"
                break
        log.e2e_ms = elapsed
        return log
