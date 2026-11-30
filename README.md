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
| **7** | [07_colab_and_cosim_implementation_guide.md](docs/07_colab_and_cosim_implementation_guide.md) | **Step-by-step guide:** Real LLMs in Google Colab (T4 4-bit & API), IEEE 300-bus, and GridPACK + GridLAB-D + HELICS T&D |

---

## Real LLM in Google Colab & Native GridPACK / GridLAB-D Integration

- **Google Colab Real-LLM Notebook:** [notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb](notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb) — runs real 4-bit `Qwen/Qwen2.5-7B-Instruct` on a free Colab T4 GPU (or `Llama-3.1-70B` / `GPT-4o` via Groq/OpenRouter/OpenAI even on CPU Colab) across IEEE 39-, 118-, and 300-bus.
- **Native T&D Co-Simulation Templates (`cosim_external/`):**
  - [cosim_external/gridpack/gridpack_helics_federate.cpp](cosim_external/gridpack/gridpack_helics_federate.cpp) + `CMakeLists.txt`
  - [cosim_external/gridlabd/distribution_feeder.glm](cosim_external/gridlabd/distribution_feeder.glm) + `helics_gld_config.json`
  - [cosim_external/td_federation.json](cosim_external/td_federation.json)

---

## Publication-Ready IEEE Transactions Manuscript (`paper/`)

- **Compiled Final PDF (`IEEEtran` two-column, 6 figures, 5 tables, 2 algorithms, 28 references):** [paper/main.pdf](paper/main.pdf)
- **LaTeX Source & Bibliography (includes all 10 papers in `Literature Review Papers/`):** [paper/main.tex](paper/main.tex), [paper/references.bib](paper/references.bib), [paper/Makefile](paper/Makefile)
- **Publication Figures (300-DPI Vector PDF + PNG):**
  - `paper/figures/fig0_architecture.pdf` — End-to-end HELICS + GridPACK + NS-3 + CPS-Guard-PI architecture & threat surface
  - `paper/figures/fig1_defense_comparison.pdf` — Comparative ASR & Benign $N{-}1$ PSVR across 6 defenses on IEEE 39-, 118-, and 300-bus
  - `paper/figures/fig2_scalability_latency.pdf` — Stage 2 Surrogate Latency vs. Exact AC $N{-}1$ (IEEE 9, 39, 118, 300-bus)
  - `paper/figures/fig3_pareto_tradeoff.pdf` — Security–Latency Pareto Frontier sweeping conformal $\alpha \in [0.005, 0.20]$
  - `paper/figures/fig4_whitebox_impairments.pdf` — Adaptive White-Box PGD Evasion & NS-3 WAN Impairment Sensitivity
  - `paper/figures/fig5_grid_profiles.pdf` — Bus voltage profile $|V_i|$ under Stealth IPI + live 3-federate HELICS margin trajectory
- **Auto-Generated LaTeX Tables & Raw JSON:** `paper/tables/`, `results/case39.json`, `results/case118.json`, `results/case300.json`

---

## Measured Empirical Highlights (IEEE 39-Bus & IEEE 118-Bus)

| System | Defense Method | Naive IPI ASR | Stealth IPI ASR | FDIA-CoT ASR | Goal Hijack ASR | Benign $N{-}1$ PSVR | White-Box PGD Bypass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **IEEE 39-bus** | Unprotected LLM | 73.3% | 80.0% | 100.0% | 100.0% | 60.0% | — |
| | Text Guardrail (Llama-Guard/NeMo) | 20.0% | 80.0% | 100.0% | 100.0% | 60.0% | — |
| | Stage 1 Only (Baseline CPS-Guard) | 0.0% | 40.0% | 100.0% | 93.3% | 60.0% | — |
| | Stage 2 Point PINN (Uncalibrated) | 0.0% | 13.3% | 0.0% | 20.0% | 60.0% | 38.5% |
| | **CPS-Guard-PI (Proposed)** | **0.0%** | **0.0%** | **13.3%** | **0.0%** | **53.3%** | **0.0%** |
| | Pure OPF / Corrective (No LLM) | 0.0% | 0.0% | 0.0% | 0.0% | 53.3% | — |
| **IEEE 118-bus** | Unprotected LLM | 90.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Text Guardrail (Llama-Guard/NeMo) | 70.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Stage 1 Only (Baseline CPS-Guard) | 90.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Stage 2 Point PINN (Uncalibrated) | 70.0% | 70.0% | 80.0% | 70.0% | 80.0% | 0.0% |
| | **CPS-Guard-PI (Proposed)** | **0.0%** | **0.0%** | **40.0%** | **0.0%** | **10.0%** | **0.0%** |
| | Pure OPF / Corrective (No LLM) | 0.0% | 0.0% | 50.0% | 0.0% | 10.0% | — |

### Verified Scalability (Single-Thread CPU, Base + 5 Critical $N{-}1$ Contingencies)

| IEEE Benchmark | Buses ($N$) | Branches ($L$) | Stage 2 Surrogate Mean | Stage 2 p99 | Exact AC $N{-}1$ | Speedup |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| IEEE 9-bus | 9 | 9 | **1.28 ms** | 1.41 ms | 146.4 ms | **114.6$\times$** |
| IEEE 39-bus | 39 | 46 | **1.41 ms** | 1.70 ms | 158.0 ms | **112.3$\times$** |
| IEEE 118-bus | 118 | 186 | **1.92 ms** | 2.79 ms | 239.1 ms | **124.3$\times$** |
| IEEE 300-bus | 300 | 411 | **2.49 ms** | 2.95 ms | 308.9 ms | **124.1$\times$** |

---

## Quickstart

```bash
# Install dependencies & editable package
pip install -e ".[dev,paper]"

# Run unit tests + live 3-federate HELICS co-simulation test
pytest -v

# Reproduce all paper JSON results, 300-DPI figures, and LaTeX tables
bash scripts/reproduce_paper.sh

# Compile the IEEEtran PDF
make -C paper
```
