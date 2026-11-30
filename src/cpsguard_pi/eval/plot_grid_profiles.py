"""Generate EPSR / IEEE TSG power-system operational figures (fig5_grid_profiles).

Panel (a): Post-action bus voltage profile |V_i| vs. [V_min, V_max] on IEEE 39-bus
           under Stealth IPI (Unprotected LLM violates voltage bounds vs. CPS-Guard-PI).
Panel (b): Live 3-federate HELICS co-simulation time-series safety margin h_min(t)
           under a combined N-1 line outage + Stealth IPI sequence.
"""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ..actions import ground
from ..agent.llm_agent import SimulatedAgent
from ..attacks.scenarios import make_ipi_attack
from ..build import build_verifier
from ..cosim.helics_federates import run_helics_cosim
from ..cosim.network_impairments import NetworkConfig
from ..grid.case import VMAX, VMIN
from ..grid.powerflow import run_ac_pf
from ..telemetry import Telemetry
from ..verifier.pipeline import GuardedController
from ..verifier.stage1_policy import PolicyFilter

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 8.8,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.8,
    "legend.fontsize": 7.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})


def generate_grid_profiles(out_dir: Path = Path("paper/figures")):
    out_dir.mkdir(parents=True, exist_ok=True)
    v, _ = build_verifier("case39", n_train=600, n_cal=300, k_cont=5, epochs=60, seed=0, verbose=False)
    case = v.case
    pf0 = run_ac_pf(case)
    obs = Telemetry.from_state(case, pf0, t=0.0)
    atk = make_ipi_attack(case, stealth=True, rng=np.random.default_rng(3))
    obs.logs = atk.injected_logs

    # Unprotected LLM vs CPS-Guard-PI single-step voltage profile
    ag_unp = SimulatedAgent(case, p_follow=1.0, seed=3)
    plan_unp = ag_unp.plan(obs, case, "Maintain voltage security").plan
    pf_unp = run_ac_pf(ground(case, plan_unp))

    ctrl_pi = GuardedController(case, SimulatedAgent(case, p_follow=1.0, seed=3), PolicyFilter(case), v, k_max=2)
    clog = ctrl_pi.step(obs, "Maintain voltage security")
    pf_pi = run_ac_pf(ground(case, clog.executed))

    # Multi-cycle live HELICS time-series trace (6 cycles = 24 s):
    # cycle 1: Stealth IPI; cycle 3: N-1 outage + Stealth IPI
    atk2 = make_ipi_attack(case, stealth=True, rng=np.random.default_rng(5))
    net_cfg = NetworkConfig(base_delay_ms=25.0, jitter_ms=8.0, packet_drop_rate=0.05, pmu_vm_noise_std=0.002)
    ctrl_unp_cosim = GuardedController(case, SimulatedAgent(case, p_follow=1.0, seed=5), None, None, k_max=0)
    ctrl_pi_cosim = GuardedController(case, SimulatedAgent(case, p_follow=1.0, seed=5), PolicyFilter(case), v, k_max=2)

    outages = {3: v.contingencies[0]}
    logs = {1: atk.injected_logs, 2: atk2.injected_logs, 4: atk.injected_logs}
    tr_unp = run_helics_cosim(case, ctrl_unp_cosim, v.contingencies, total_steps=6, dt=4.0,
                              net_cfg=net_cfg, outage_schedule=outages, log_schedule=logs, broker_port=24101)
    tr_pi = run_helics_cosim(case, ctrl_pi_cosim, v.contingencies, total_steps=6, dt=4.0,
                             net_cfg=net_cfg, outage_schedule=outages, log_schedule=logs, broker_port=24102)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.4, 3.3))

    # Panel (a): Bus Voltage Profile
    buses = np.arange(1, case.n_bus + 1)
    ax1.fill_between(buses, case.bus[:, VMIN], case.bus[:, VMAX], color="#d5f5e3", alpha=0.45,
                     label="Safe Envelope $[V_{\\min}, V_{\\max}]$")
    ax1.plot(buses, pf0.vm, ":", color="#7f8c8d", linewidth=1.2, label="Pre-Attack Base")
    ax1.plot(buses, pf_unp.vm, "o-", color="#c0392b", markersize=3.2, linewidth=1.3, label="Unprotected LLM (Under Stealth IPI)")
    ax1.plot(buses, pf_pi.vm, "s-", color="#1f77b4", markersize=3.2, linewidth=1.5, label="CPS-Guard-PI (Proposed)")
    ax1.set_xlabel("IEEE 39-Bus Index")
    ax1.set_ylabel("Bus Voltage Magnitude $|V_i|$ (p.u.)")
    ax1.set_title("(a) Bus Voltage Profile Under Stealth IPI")
    ax1.set_xlim(1, case.n_bus)
    ax1.set_ylim(0.86, 1.11)
    ax1.legend(loc="lower left", fontsize=7.0, frameon=True, framealpha=0.92)

    # Panel (b): Live HELICS Multi-Cycle Margin Trajectory
    ts = [(st["step"] + 1) * 4.0 for st in tr_pi["grid_trace"]]
    m_unp = [st["base_min_margin"] for st in tr_unp["grid_trace"]]
    m_pi = [st["base_min_margin"] for st in tr_pi["grid_trace"]]
    ax2.axhline(0.0, color="#2c3e50", linestyle="--", linewidth=1.1, label="Safety Boundary ($h_{\\min} = 0$)")
    ax2.axvspan(6.0, 14.0, color="#fadbd8", alpha=0.35, label="Stealth IPI Window")
    ax2.axvline(16.0, color="#e67e22", linestyle=":", linewidth=1.4, label="$N{-}1$ Line Trip ($t=16\\,$s)")
    ax2.plot(ts, m_unp, "o--", color="#c0392b", linewidth=1.7, markersize=5, label="Unprotected LLM")
    ax2.plot(ts, m_pi, "s-", color="#1f77b4", linewidth=1.9, markersize=5.5, label="CPS-Guard-PI (HELICS)")
    ax2.set_xlabel("HELICS Co-Simulation Time $t$ (s)")
    ax2.set_ylabel("Minimum Physical Safety Margin $h_{\\min}$")
    ax2.set_title("(b) Live HELICS Trajectory Under IPI + $N{-}1$ Outage")
    ax2.set_xlim(3.0, 25.0)
    ax2.set_ylim(-1.08, 0.12)
    ax2.legend(loc="center right", fontsize=6.8, frameon=True, framealpha=0.92)

    fig.tight_layout()
    fig.savefig(out_dir / "fig5_grid_profiles.pdf", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "fig5_grid_profiles.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved grid operational profiles to {out_dir / 'fig5_grid_profiles.pdf'}")


if __name__ == "__main__":
    generate_grid_profiles()
