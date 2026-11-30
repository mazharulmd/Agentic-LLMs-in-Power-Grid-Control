# 6. Prototype Implementation Blueprint (Python + PyTorch + HELICS)

## 6.1 Modular Repository Structure

```text
Agentic-LLMs-in-Power-Grid-Control/
├── configs/
│   └── helics_federation.json            # 3-federate HELICS manifest (GridPACK + NS-3 + CPS-Guard-PI)
├── docs/
│   ├── 01_novelty_scope_sota.md          # Novelty positioning, contributions, scope, SOTA matrix
│   ├── 02_system_and_threat_model.md     # Closed-loop architecture & formal adversary model
│   ├── 03_defense_architecture.md        # 3-stage CPS-Guard-PI verification pipeline
│   ├── 04_mathematical_formulation.md    # AC-PF equations, Theorems 1-3, Prop. 1, Big-O scaling
│   ├── 05_experimental_design.md         # Co-sim protocol, baselines, white-box & empirical results
│   └── 06_prototype_blueprint.md         # This blueprint & GridPACK/NS-3 integration guide
├── src/cpsguard_pi/
│   ├── actions.py                        # Neuro-symbolic bridge Gamma & typed action grammar
│   ├── telemetry.py                      # Telemetry container & SCADA reconstruction
│   ├── data.py                           # Exact AC PF dataset generator (disjoint train/cal/test)
│   ├── build.py                          # Offline builder CLI (screen -> train -> calibrate -> save)
│   ├── grid/
│   │   ├── case.py                       # MATPOWER parser/downloader + embedded IEEE 9-bus
│   │   └── powerflow.py                  # Newton-Raphson AC PF (Q-limits), margins, N-1 screening
│   ├── agent/
│   │   └── llm_agent.py                  # OpenAICompatibleAgent (vLLM/OpenAI) & SimulatedAgent
│   ├── verifier/
│   │   ├── stage1_policy.py              # Stage 1: grammar, RBAC, box bounds, rate/taint filter
│   │   ├── surrogate.py                  # PyTorch PINN trunk + exact differentiable AC PhysicsHead
│   │   ├── conformal.py                  # Decision-focused conformal, collapse calibration, Lipschitz, ACI
│   │   ├── stage2_physics.py             # Stage 2: 3-way certified decision + exact AC fallback
│   │   ├── stage3_correction.py          # Stage 3: grad_u h hints, certified projection, safe fallback
│   │   └── pipeline.py                   # GuardedController: closed-loop Stage 1->2->3 + deadline guard
│   ├── attacks/
│   │   └── scenarios.py                  # IPI (naive/stealth), FDIA-CoT, Goal Hijacking, White-Box PGD
│   ├── baselines/
│   │   ├── text_guardrail.py             # RegexTextGuardrail & LlamaGuardClient
│   │   └── opf_controller.py             # Deterministic exact-AC corrective controller
│   ├── cosim/
│   │   ├── network_impairments.py        # NS-3-equivalent DNP3/IEC 61850 channel model
│   │   └── helics_federates.py           # Live HELICS 3.x Grid, Network, and AgentVerifier federates
│   └── eval/
│       ├── metrics.py                    # ASR, PSVR, FPR, latency percentiles, recovery time, utility
│       └── run_experiments.py            # Reproducible experiment & scalability CLI
├── tests/
│   └── test_cpsguard_pi.py               # Pytest unit + live HELICS co-simulation integration tests
└── pyproject.toml
```

---

## 6.2 Real-Time HELICS Co-Simulation Synchronization

All three federates synchronize over a HELICS 3.x ZMQ broker using a sub-stepped time delta ($\Delta t_{\text{sub}} = 0.05\,\Delta t$) within each supervisory control cycle $\Delta t$ (e.g., 4.0 s):

```mermaid
sequenceDiagram
    participant G as grid_fed (GridPACK / AC PF)
    participant N as net_fed (NS-3 / DNP3-SV)
    participant A as agent_fed (LLM + CPS-Guard-PI)

    Note over G,A: Control Cycle k (t = k * dt)
    G->>N: Publish "grid/telemetry" (JSON: V, S, Pd, Qd, Pg, Vg, status, logs)
    N->>N: Advance to (k + 0.3)*dt; apply WAN delay, jitter, drops, PMU noise
    N->>A: Publish "net/telemetry" (impaired telemetry + net_delay_ms)
    A->>A: Advance to (k + 0.5)*dt; run LLM -> Stage 1 -> Stage 2 -> Stage 3
    A->>N: Publish "agent/verified_cmd" (JSON: verified actions[])
    N->>N: Advance to (k + 0.8)*dt; forward DNP3 actuator frame
    N->>G: Publish "net/verified_cmd"
    G->>G: Advance to (k + 1.0)*dt; actuate u_t, solve AC PF / dynamics
```

### Wire-Format Message Schemas
1. **Telemetry Frame (`grid/telemetry` and `net/telemetry`):**
   ```json
   {
     "t": 4.0,
     "vm": [1.04, 1.025, "..."],
     "loading": [0.42, 0.61, "..."],
     "pd": [0.0, 90.0, "..."],
     "qd": [0.0, 30.0, "..."],
     "pg": [71.6, 163.0, 85.0],
     "vg": [1.04, 1.025, 1.025],
     "bs": [0.0, "..."],
     "status": [1.0, 1.0, "..."],
     "logs": ["[IED-LOG] ..."],
     "alarms": ["N-1_LINE_TRIP"],
     "net_delay_ms": 21.4
   }
   ```
2. **Verified Control Command (`agent/verified_cmd` and `net/verified_cmd`):**
   ```json
   {
     "actions": [
       {"type": "set_gen_voltage", "bus": 2, "value": 1.045, "rationale": "certified projection of LLM plan"}
     ]
   }
   ```

---

## 6.3 Plugging In Native C++ GridPACK and NS-3 Federates

Because `agent_fed` communicates exclusively via standard HELICS global string topics (`net/telemetry` and `agent/verified_cmd`), swapping the Python emulators for native HPC binaries requires **zero changes** to `cpsguard_pi`:
1. Compile your GridPACK HELICS federate to publish the JSON telemetry frame on `grid/telemetry` and subscribe to `net/verified_cmd`.
2. Compile your NS-3 DNP3/IEC 61850 HELICS federate to bridge `grid/telemetry` $\to$ `net/telemetry` and `agent/verified_cmd` $\to$ `net/verified_cmd`.
3. Launch all three federates via `helics run --path=configs/helics_federation.json`.

---

## 6.4 Quickstart & Reproducibility Commands

```bash
# 1. Install package (Python 3.10+)
pip install -e ".[dev]"

# 2. Run unit tests + live 3-federate HELICS co-simulation test
pytest -v

# 3. Build & calibrate a Stage 2 verifier for IEEE 39-bus
PYTHONPATH=src python3 -m cpsguard_pi.build --case case39 --n-train 3000 --n-cal 1500 --k-cont 5 --alpha 0.05 --out artifacts/case39

# 4. Run full defense comparison, adaptive white-box, impairment & scalability suite
PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments --case case39 --scalability --out results/case39.json

# 5. Point to a live vLLM / OpenAI-compatible LLM endpoint (optional)
export CPSGUARD_LLM_BASE_URL="http://localhost:8000/v1"
export CPSGUARD_LLM_MODEL="meta-llama/Llama-3.1-70B-Instruct"
```
