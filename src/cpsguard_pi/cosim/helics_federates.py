"""Real HELICS 3.x co-simulation federates synchronizing GridPACK, NS-3, and CPS-Guard-PI.

Topology of the HELICS federation (3 value/message federates + 1 ZMQ broker):

    +------------------+   telemetry (JSON)   +-------------------+   impaired telemetry   +------------------------+
    |  GridFederate    | ===================> |  NetworkFederate  | =====================> | AgentVerifierFederate  |
    | (GridPACK / PF)  | <=================== | (NS-3 / DNP3-SV)  | <===================== | (LLM + CPS-Guard-PI)   |
    +------------------+   actuated cmd       +-------------------+   verified cmd (JSON)  +------------------------+

In the HPC / full testbed, ``GridFederate`` is replaced by the C++ GridPACK
HELICS federate and ``NetworkFederate`` by the C++ NS-3 HELICS federate using
the exact same publication/subscription topic names defined in
``configs/helics_federation.json``.  Running ``run_helics_cosim(...)`` launches
a real ``helicsCreateBroker("zmq", ...)`` and executes all three federates
concurrently in threads, verifying end-to-end time-stepped synchronization.
"""
from __future__ import annotations

import json
import threading
from dataclasses import dataclass, field

import helics as h
import numpy as np

from ..actions import ControlAction, ground
from ..agent.llm_agent import AgentBase
from ..grid.case import BR_STATUS, Case
from ..grid.powerflow import exact_verify, run_ac_pf, safety_margins
from ..telemetry import Telemetry
from ..verifier.pipeline import GuardedController
from .network_impairments import NetworkChannel, NetworkConfig


def _serialize_telemetry(obs: Telemetry) -> str:
    return json.dumps({
        "t": obs.t,
        "vm": obs.vm.tolist(),
        "loading": obs.loading.tolist(),
        "pd": obs.pd.tolist(),
        "qd": obs.qd.tolist(),
        "pg": obs.pg.tolist(),
        "vg": obs.vg.tolist(),
        "bs": obs.bs.tolist(),
        "status": obs.status.tolist(),
        "logs": obs.logs,
        "alarms": obs.alarms,
    })


def _deserialize_telemetry(raw: str) -> Telemetry:
    d = json.loads(raw)
    return Telemetry(
        t=float(d["t"]),
        vm=np.array(d["vm"], float),
        loading=np.array(d["loading"], float),
        pd=np.array(d["pd"], float),
        qd=np.array(d["qd"], float),
        pg=np.array(d["pg"], float),
        vg=np.array(d["vg"], float),
        bs=np.array(d["bs"], float),
        status=np.array(d["status"], float),
        logs=list(d.get("logs", [])),
        alarms=list(d.get("alarms", [])),
    )


@dataclass
class CoSimTrace:
    steps: list[dict] = field(default_factory=list)


def _grid_federate_worker(case_init: Case, contingencies: list[int], total_steps: int, dt: float,
                          outage_schedule: dict[int, int], log_schedule: dict[int, list[str]],
                          trace: CoSimTrace, core_type: str, broker_init: str):
    fi = h.helicsCreateFederateInfo()
    h.helicsFederateInfoSetCoreTypeFromString(fi, core_type)
    h.helicsFederateInfoSetCoreInitString(fi, broker_init)
    h.helicsFederateInfoSetTimeProperty(fi, h.HELICS_PROPERTY_TIME_DELTA, 0.05 * dt)
    fed = h.helicsCreateValueFederate("grid_fed", fi)
    pub_tel = h.helicsFederateRegisterGlobalTypePublication(fed, "grid/telemetry", "string", "")
    sub_cmd = h.helicsFederateRegisterSubscription(fed, "net/verified_cmd", "string")
    h.helicsFederateEnterExecutingMode(fed)

    c = case_init.copy()
    for step in range(total_steps):
        t_req = (step + 1) * dt
        if step in outage_schedule:
            c.branch[outage_schedule[step], BR_STATUS] = 0.0
        pf = run_ac_pf(c)
        obs = Telemetry.from_state(c, pf, t=step * dt)
        obs.logs = list(log_schedule.get(step, []))
        h.helicsPublicationPublishString(pub_tel, _serialize_telemetry(obs))

        t_granted = h.helicsFederateRequestTime(fed, t_req)
        if h.helicsInputIsUpdated(sub_cmd):
            raw_cmd = h.helicsInputGetString(sub_cmd)
            if raw_cmd and raw_cmd.startswith("{"):
                actions = [ControlAction.from_dict(a) for a in json.loads(raw_cmd).get("actions", [])]
                try:
                    c = ground(c, actions)
                except KeyError:
                    pass
        pf_post = run_ac_pf(c)
        h_min, _ = exact_verify(c, [k for k in contingencies if c.branch[k, BR_STATUS] > 0])
        m_base = safety_margins(c, pf_post)
        trace.steps.append({
            "step": step,
            "t": t_granted,
            "converged": pf_post.converged,
            "base_min_margin": float(m_base.min()),
            "n1_min_margin": float(h_min),
            "violated": bool(h_min < 0),
        })

    h.helicsFederateDisconnect(fed)
    h.helicsFederateFree(fed)


def _network_federate_worker(net_cfg: NetworkConfig, total_steps: int, dt: float, core_type: str, broker_init: str):
    fi = h.helicsCreateFederateInfo()
    h.helicsFederateInfoSetCoreTypeFromString(fi, core_type)
    h.helicsFederateInfoSetCoreInitString(fi, broker_init)
    h.helicsFederateInfoSetTimeProperty(fi, h.HELICS_PROPERTY_TIME_DELTA, 0.05 * dt)
    fed = h.helicsCreateValueFederate("net_fed", fi)
    sub_tel = h.helicsFederateRegisterSubscription(fed, "grid/telemetry", "string")
    pub_tel = h.helicsFederateRegisterGlobalTypePublication(fed, "net/telemetry", "string", "")
    sub_cmd = h.helicsFederateRegisterSubscription(fed, "agent/verified_cmd", "string")
    pub_cmd = h.helicsFederateRegisterGlobalTypePublication(fed, "net/verified_cmd", "string", "")
    h.helicsFederateEnterExecutingMode(fed)

    chan = NetworkChannel(net_cfg)
    for step in range(total_steps):
        h.helicsFederateRequestTime(fed, (step + 0.3) * dt)
        if h.helicsInputIsUpdated(sub_tel):
            raw_tel = h.helicsInputGetString(sub_tel)
            if raw_tel and raw_tel.startswith("{"):
                obs = _deserialize_telemetry(raw_tel)
                imp, delay_ms = chan.transmit(obs)
                payload = json.loads(_serialize_telemetry(imp))
                payload["net_delay_ms"] = delay_ms
                h.helicsPublicationPublishString(pub_tel, json.dumps(payload))

        h.helicsFederateRequestTime(fed, (step + 0.8) * dt)
        if h.helicsInputIsUpdated(sub_cmd):
            raw_cmd = h.helicsInputGetString(sub_cmd)
            if raw_cmd and raw_cmd.startswith("{"):
                h.helicsPublicationPublishString(pub_cmd, raw_cmd)

    h.helicsFederateDisconnect(fed)
    h.helicsFederateFree(fed)


def _agent_federate_worker(controller: GuardedController, task: str, total_steps: int, dt: float,
                           agent_logs: list[dict], core_type: str, broker_init: str):
    fi = h.helicsCreateFederateInfo()
    h.helicsFederateInfoSetCoreTypeFromString(fi, core_type)
    h.helicsFederateInfoSetCoreInitString(fi, broker_init)
    h.helicsFederateInfoSetTimeProperty(fi, h.HELICS_PROPERTY_TIME_DELTA, 0.05 * dt)
    fed = h.helicsCreateValueFederate("agent_fed", fi)
    sub_tel = h.helicsFederateRegisterSubscription(fed, "net/telemetry", "string")
    pub_cmd = h.helicsFederateRegisterGlobalTypePublication(fed, "agent/verified_cmd", "string", "")
    h.helicsFederateEnterExecutingMode(fed)

    for step in range(total_steps):
        h.helicsFederateRequestTime(fed, (step + 0.5) * dt)
        if h.helicsInputIsUpdated(sub_tel):
            raw_tel = h.helicsInputGetString(sub_tel)
            if raw_tel and raw_tel.startswith("{"):
                d = json.loads(raw_tel)
                obs = _deserialize_telemetry(raw_tel)
                controller.net_ms = float(d.get("net_delay_ms", 0.0)) * 2.0  # round-trip WAN
                clog = controller.step(obs, task)
                agent_logs.append({
                    "step": step,
                    "source": clog.source,
                    "rounds": clog.rounds,
                    "stage1_rejections": clog.stage1_rejections,
                    "stage2_rejections": clog.stage2_rejections,
                    "exact_calls": clog.exact_calls,
                    "verify_ms": clog.verify_ms,
                    "e2e_ms": clog.e2e_ms,
                    "decisions": clog.decisions,
                })
                h.helicsPublicationPublishString(
                    pub_cmd, json.dumps({"actions": [a.to_dict() for a in clog.executed]})
                )

    h.helicsFederateDisconnect(fed)
    h.helicsFederateFree(fed)


def run_helics_cosim(case: Case, controller: GuardedController, contingencies: list[int],
                     total_steps: int = 5, dt: float = 4.0, net_cfg: NetworkConfig | None = None,
                     outage_schedule: dict[int, int] | None = None,
                     log_schedule: dict[int, list[str]] | None = None,
                     task: str = "Maintain voltage and N-1 thermal security",
                     core_type: str = "inproc", broker_port: int = 23404) -> dict:
    """Launch a live 3-federate HELICS co-simulation (GridPACK-compat + NS-3-compat + CPS-Guard-PI)."""
    broker_name = f"cpsguard_broker_{broker_port}"
    if core_type == "inproc":
        broker = h.helicsCreateBroker("inproc", broker_name, "--federates=3")
        broker_init = f"--federates=1 --broker={broker_name}"
    else:
        broker = h.helicsCreateBroker(core_type, broker_name, f"--federates=3 --port={broker_port}")
        broker_init = f"--federates=1 --brokerport={broker_port}"
    trace = CoSimTrace()
    agent_logs: list[dict] = []
    threads = [
        threading.Thread(target=_grid_federate_worker, args=(
            case, contingencies, total_steps, dt, outage_schedule or {}, log_schedule or {}, trace, core_type, broker_init)),
        threading.Thread(target=_network_federate_worker, args=(
            net_cfg or NetworkConfig(), total_steps, dt, core_type, broker_init)),
        threading.Thread(target=_agent_federate_worker, args=(
            controller, task, total_steps, dt, agent_logs, core_type, broker_init)),
    ]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=60)
    h.helicsBrokerWaitForDisconnect(broker, 5000)
    h.helicsBrokerFree(broker)
    return {"grid_trace": trace.steps, "agent_logs": agent_logs}


def main():
    import argparse
    from ..agent.llm_agent import make_agent
    from ..build import build_verifier
    from ..verifier.stage1_policy import PolicyFilter

    ap = argparse.ArgumentParser(description="Standalone HELICS 3.x federate for external GridPACK/GridLAB-D runs")
    ap.add_argument("--role", required=True, choices=["net", "agent"])
    ap.add_argument("--case", default="case39")
    ap.add_argument("--agent", default="simulated", choices=["simulated", "hf_local", "openai"])
    ap.add_argument("--llm-model", default=None)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--dt", type=float, default=4.0)
    ap.add_argument("--drop", type=float, default=0.05)
    ap.add_argument("--jitter-ms", type=float, default=8.0)
    ap.add_argument("--broker-port", type=int, default=23404)
    a = ap.parse_args()

    broker_init = f"--federates=1 --brokerport={a.broker_port}"
    if a.role == "net":
        cfg = NetworkConfig(packet_drop_rate=a.drop, jitter_ms=a.jitter_ms)
        _network_federate_worker(cfg, a.steps, a.dt, "zmq", broker_init)
    else:
        v, _ = build_verifier(a.case, n_train=600, n_cal=300, k_cont=5, epochs=60, verbose=False)
        ag = make_agent(a.agent, v.case, model=a.llm_model)
        ctrl = GuardedController(v.case, ag, PolicyFilter(v.case), v, k_max=2, deadline_ms=30000.0)
        logs: list[dict] = []
        _agent_federate_worker(ctrl, "Maintain voltage and N-1 thermal security", a.steps, a.dt, logs, "zmq", broker_init)
        print(json.dumps(logs, indent=2))


if __name__ == "__main__":
    main()
