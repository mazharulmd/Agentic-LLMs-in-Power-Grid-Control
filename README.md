# Physics-Informed Adversarial Defense for Agentic Large Language Models in Power Grid Control (**CPS-Guard-PI**)

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-PINN%20Surrogate-ee4c2c.svg)](https://pytorch.org/)
[![HELICS 3.x](https://img.shields.io/badge/HELICS-3.x%20Co--Simulation-2e8b57.svg)](https://helics.org/)

A complete, publication-ready research framework and executable Python + PyTorch + HELICS prototype targeting **IEEE Transactions on Smart Grid (TSG)** and **IEEE Transactions on Information Forensics and Security (TIFS)**.

---

## Motivation & Core Contribution

Deploying Agentic Large Language Models (LLMs) in transmission power-grid control centers exposes supervisory control loops to **indirect prompt injection (IPI)** via compromised field-device/historian logs, **stealthy false data injection (FDIA)** targeting LLM chain-of-thought reasoning, and **multi-step goal hijacking**. Conventional text-based guardrails (e.g., Llama-Guard, NeMo Guardrails) inspect syntax and semantics only—they cannot detect syntactically valid commands that induce voltage collapse or cascading thermal overloads.

**CPS-Guard-PI** extends CPS-Guard and a coupled **GridPACK + NS-3 + HELICS** co-simulation testbed with a real-time **three-stage Physics-Informed Verification & Self-Correction Layer**:
1. **Stage 1 — Semantic, RBAC, Box-Bound & Taint Filter:** Deterministic $O(|a_t|)$ gate with closed typed action grammar ($\Gamma : \mathcal{A}^K \to \mathcal{U}$) and information-flow taint tightening.
2. **Stage 2 — Error-Bounded Conformal + Lipschitz PINN Verifier:** Physics-structured PINN with an exact differentiable AC power-flow head, calibrated via decision-focused simultaneous split conformal prediction + Lipschitz trust-region certificates + exact AC fallback (sub-3.2 ms p99 across IEEE 9–300 bus systems).
3. **Stage 3 — Physics-Guided Closed-Loop Self-Correction & Anytime Safe Fallback:** Returns structured physical violation metrics, $\nabla_u \hat{h}_{\min}$ control sensitivity hints, and a certified minimal-deviation projection to the LLM, guarded by an anytime deadline fallback controller.

---

## Research Framework Documentation (`docs/`)

| Deliverable | Document | Contents |
| :---: | :--- | :--- |
| **1** | [01_novelty_scope_sota.md](docs/01_novelty_scope_sota.md) | Core novelty articulation, 4 prioritized contribution bullets, explicit scope & boundaries, SOTA positioning matrix |
| **2** | [02_system_and_threat_model.md](docs/02_system_and_threat_model.md) | Closed-loop Agentic LLM architecture (Mermaid), formal adversary model (IPI, FDIA-CoT, Goal Hijacking, White-Box) |
| **3** | [03_defense_architecture.md](docs/03_defense_architecture.md) | 3-stage CPS-Guard-PI verification pipeline, exact AC physics head, structured feedback & anytime fallback |
| **4** | [04_mathematical_formulation.md](docs/04_mathematical_formulation.md) | AC-PF & latency optimization formulation, Theorems 1–3 (Conformal, Lipschitz Zero-FN, ACI), Prop. 1, Big-O scaling |
| **5** | [05_experimental_design.md](docs/05_experimental_design.md) | Co-sim protocol on IEEE 39/118/300-bus, baselines, adaptive white-box PGD, NS-3 impairments, measured scalability |
| **6** | [06_prototype_blueprint.md](docs/06_prototype_blueprint.md) | Modular Python + HELICS federate blueprint, sequence diagram, wire schemas, GridPACK/NS-3 integration guide |

---

## Verified Scalability Snapshot (Single-Thread CPU, Base + 5 Critical $N{-}1$ Contingencies)

| IEEE Benchmark | Buses ($N$) | Branches ($L$) | Stage 2 Surrogate Mean | Stage 2 p99 | Exact AC $N{-}1$ | Speedup |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| IEEE 9-bus | 9 | 9 | **1.44 ms** | 2.05 ms | 110.72 ms | **76.9$\times$** |
| IEEE 39-bus | 39 | 46 | **1.38 ms** | 1.72 ms | 179.29 ms | **129.8$\times$** |
| IEEE 118-bus | 118 | 186 | **1.76 ms** | 2.54 ms | 224.10 ms | **127.2$\times$** |
| IEEE 300-bus | 300 | 411 | **2.69 ms** | 3.12 ms | 379.30 ms | **141.2$\times$** |

---

## Quickstart

```bash
# Install dependencies & editable package
pip install -e ".[dev]"

# Run unit tests + live 3-federate HELICS co-simulation test
pytest -v

# Build & calibrate Stage 2 verifier for IEEE 39-bus
PYTHONPATH=src python3 -m cpsguard_pi.build --case case39 --n-train 3000 --n-cal 1500 --k-cont 5 --alpha 0.05

# Run full defense comparison, adaptive white-box, impairment & scalability benchmark
PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments --case case39 --scalability --out results/case39.json
```
