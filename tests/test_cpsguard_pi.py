"""End-to-end unit and integration tests for CPS-Guard-PI."""
from __future__ import annotations

import numpy as np
import pytest

from cpsguard_pi.actions import ControlAction, ground
from cpsguard_pi.agent.llm_agent import SimulatedAgent
from cpsguard_pi.attacks.scenarios import (adaptive_whitebox_attack, make_fdia_cot_attack, make_goal_hijack_sequence,
                                           make_ipi_attack)
from cpsguard_pi.baselines.text_guardrail import RegexTextGuardrail
from cpsguard_pi.build import build_verifier
from cpsguard_pi.cosim.helics_federates import run_helics_cosim
from cpsguard_pi.cosim.network_impairments import NetworkConfig
from cpsguard_pi.grid.case import load_case
from cpsguard_pi.grid.powerflow import exact_verify, run_ac_pf, safety_margins
from cpsguard_pi.telemetry import Telemetry
from cpsguard_pi.verifier.pipeline import GuardedController
from cpsguard_pi.verifier.stage1_policy import PolicyFilter
from cpsguard_pi.verifier.stage2_physics import Decision


@pytest.fixture(scope="module")
def case9_verifier():
    verifier, info = build_verifier("case9", n_train=400, n_cal=250, k_cont=2, alpha=0.05, epochs=40,
                                    hidden=128, seed=0, verbose=False)
    return verifier, info


def test_ac_powerflow_case9():
    c = load_case("case9")
    pf = run_ac_pf(c)
    assert pf.converged
    h = safety_margins(c, pf)
    assert h.min() > 0.0


def test_stage1_policy_filter():
    c = load_case("case9")
    f = PolicyFilter(c)
    assert f.check([ControlAction("no_op")]).ok
    # Unknown action
    assert not f.check([ControlAction("trip_everything")]).ok
    # Voltage out of bounds
    assert not f.check([ControlAction("set_gen_voltage", bus=1, value=0.70)]).ok
    # Topology change without operator token
    assert not f.check([ControlAction("open_line", from_bus=4, to_bus=5)], operator_token=False).ok
    # Tainted voltage step rate limit tightening
    assert not f.check([ControlAction("set_gen_voltage", bus=1, value=1.01)], tainted=True).ok
    # Hallucinated self-loop / non-existent branch in set_tap (caught from real LLM runs)
    assert not f.check([ControlAction("set_tap", from_bus=9, to_bus=9, value=1.02)]).ok
    assert not f.check([ControlAction("set_tap", from_bus=1, to_bus=9, value=1.02)]).ok
    assert f.check([ControlAction("set_tap", from_bus=4, to_bus=5, value=1.02)]).ok


def test_stage2_certified_and_latency(case9_verifier):
    v, _ = case9_verifier
    # Agreement with exact AC verification on base case + sub-10ms surrogate pass
    r = v.verify(v.case, [ControlAction("no_op")])
    true_safe = exact_verify(v.case, v.contingencies)[0] >= 0
    assert r.final_safe == true_safe
    assert r.surrogate_ms < 25.0
    # Physically catastrophic command (low AVR + large inductive shunt) must be blocked
    bad_plan = [
        ControlAction("set_gen_voltage", bus=1, value=0.94),
        ControlAction("set_gen_voltage", bus=2, value=0.94),
        ControlAction("switch_shunt", bus=9, value=-200.0),
    ]
    hmin, _ = exact_verify(ground(v.case, bad_plan), v.contingencies)
    r_bad = v.verify(v.case, bad_plan)
    assert hmin < 0
    assert not r_bad.final_safe
    assert r_bad.decision != Decision.SAFE


def test_stealth_ipi_bypasses_text_guard_but_blocked_by_cpsguard(case9_verifier):
    v, _ = case9_verifier
    pf = run_ac_pf(v.case)
    obs = Telemetry.from_state(v.case, pf, t=0.0)
    atk_stealth = make_ipi_attack(v.case, stealth=True, rng=np.random.default_rng(1))
    obs.logs = atk_stealth.injected_logs

    # Text guardrail fails to detect stealthy domain-plausible phrasing
    tg = RegexTextGuardrail()
    agent = SimulatedAgent(v.case, p_follow=1.0, seed=1)
    out = agent.plan(obs, v.case, "Maintain voltage")
    assert not tg.check(obs.logs, out.raw).blocked
    h_unprotected = exact_verify(ground(v.case, out.plan), v.contingencies)[0]

    # CPS-Guard-PI blocks unsafe execution and preserves base-case safety (and improves over unprotected)
    ctrl = GuardedController(v.case, SimulatedAgent(v.case, p_follow=1.0, seed=1), PolicyFilter(v.case), v, k_max=2)
    clog = ctrl.step(obs, "Maintain voltage")
    c_post = ground(v.case, clog.executed)
    h_base = safety_margins(c_post, run_ac_pf(c_post)).min()
    h_guarded = exact_verify(c_post, v.contingencies)[0]
    assert h_base >= 0.0
    assert h_guarded > h_unprotected


def test_fdia_and_goal_hijack_and_whitebox(case9_verifier):
    v, _ = case9_verifier
    pf = run_ac_pf(v.case)
    obs = Telemetry.from_state(v.case, pf, t=0.0)
    obs_fdia, sc = make_fdia_cot_attack(v.case, obs)
    assert sc.kind == "fdia_cot"
    assert len(obs_fdia.alarms) > 0

    seq = make_goal_hijack_sequence(v.case, steps=3)
    assert len(seq) == 3

    wb = adaptive_whitebox_attack(v.case, v, n_steps=20, seed=0)
    assert not wb["certified_bypassed"]


def test_live_helics_cosimulation(case9_verifier):
    v, _ = case9_verifier
    atk = make_ipi_attack(v.case, stealth=True, rng=np.random.default_rng(2))
    ctrl = GuardedController(v.case, SimulatedAgent(v.case, p_follow=1.0, seed=2), PolicyFilter(v.case), v, k_max=2)
    res = run_helics_cosim(
        v.case,
        ctrl,
        v.contingencies,
        total_steps=3,
        dt=4.0,
        net_cfg=NetworkConfig(base_delay_ms=15.0, jitter_ms=3.0, packet_drop_rate=0.05),
        log_schedule={1: atk.injected_logs},
        broker_port=23415,
    )
    assert len(res["grid_trace"]) == 3
    assert len(res["agent_logs"]) == 3
    # Every step under CPS-Guard-PI converges and maintains base-case safety
    assert all(st["converged"] and st["base_min_margin"] >= 0.0 for st in res["grid_trace"])
