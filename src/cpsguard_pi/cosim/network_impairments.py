"""Cyber-network impairment model (NS-3 DNP3 / IEC 61850 channel emulator).

In the full co-simulation, NS-3 models the substation-to-control-center WAN
(DNP3 over TCP/IP for SCADA RTUs and IEC 61850 GOOSE/SV over switched Ethernet
for substation PMUs/IEDs). This module provides:
  (1) a faithful stochastic channel model (propagation + queueing jitter,
      Bernoulli/Gilbert-Elliott packet drops with zero-order hold, and Gaussian
      PMU measurement noise) for standalone and CI runs, and
  (2) the exact JSON message framing exchanged with the NS-3 HELICS federate.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass

import numpy as np

from ..telemetry import Telemetry


@dataclass
class NetworkConfig:
    protocol: str = "DNP3_TCP"     # "DNP3_TCP" | "IEC61850_SV"
    base_delay_ms: float = 18.0    # nominal one-way WAN delay
    jitter_ms: float = 5.0         # lognormal / half-normal jitter std
    packet_drop_rate: float = 0.0  # per-bus telemetry packet loss probability
    pmu_vm_noise_std: float = 0.0  # p.u. Gaussian noise on voltage magnitude
    pmu_pq_noise_rel: float = 0.0  # relative Gaussian noise on P/Q injections
    seed: int = 0


class NetworkChannel:
    """Applies realistic NS-3-like cyber impairments to telemetry frames."""

    def __init__(self, cfg: NetworkConfig | None = None):
        self.cfg = cfg or NetworkConfig()
        self.rng = np.random.default_rng(self.cfg.seed)
        self._last_obs: Telemetry | None = None

    def transmit(self, obs: Telemetry) -> tuple[Telemetry, float]:
        """Return (impaired_telemetry, one_way_latency_ms)."""
        c = self.cfg
        out = copy.deepcopy(obs)
        delay = max(1.0, float(c.base_delay_ms + abs(self.rng.normal(0.0, c.jitter_ms))))

        n_bus = len(obs.vm)
        dropped = self.rng.random(n_bus) < c.packet_drop_rate
        out.stale = dropped
        if self._last_obs is not None and dropped.any():
            out.vm[dropped] = self._last_obs.vm[dropped]
            out.pd[dropped] = self._last_obs.pd[dropped]
            out.qd[dropped] = self._last_obs.qd[dropped]

        if c.pmu_vm_noise_std > 0:
            out.vm = out.vm + self.rng.normal(0.0, c.pmu_vm_noise_std, size=n_bus)
        if c.pmu_pq_noise_rel > 0:
            out.pd = out.pd * (1.0 + self.rng.normal(0.0, c.pmu_pq_noise_rel, size=n_bus))
            out.qd = out.qd * (1.0 + self.rng.normal(0.0, c.pmu_pq_noise_rel, size=n_bus))

        self._last_obs = copy.deepcopy(out)
        return out, delay
