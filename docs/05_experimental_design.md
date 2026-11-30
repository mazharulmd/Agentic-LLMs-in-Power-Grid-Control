# 5. Co-Simulation Experimental Design & Robustness Evaluation

## 5.1 Test Systems, Co-Simulation Testbed & Reproducible Protocol

All experiments are designed for execution inside the coupled **GridPACK + NS-3 + HELICS 3.x** co-simulation testbed across three standard transmission benchmarks (plus embedded IEEE 9-bus for CI/unit validation):

| Benchmark | Buses ($N$) | Branches ($L$) | Generators ($G$) | Critical $N{-}1$ Set ($K$) | Notes on Published Limits |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **IEEE 9-bus (WSCC)** | 9 | 9 | 3 | 3–5 | Embedded offline CI & rapid prototyping |
| **IEEE 39-bus (New England)** | 39 | 46 | 10 | 5–10 | Base slack $P_{\max}$ harmonized (`case.py`) |
| **IEEE 118-bus** | 118 | 186 | 54 | 10 | Missing `RATE_A = 0` assigned $1.25 |S_{\text{base}}|$ ($\ge 50\text{ MVA}$) |
| **IEEE 300-bus** | 300 | 411 | 69 | 10 | Missing `RATE_A` & 44 base voltage bounds harmonized |

Every operating-point dataset uses **strictly disjoint random seeds** for surrogate training ($\mathcal{D}_{\text{train}}$), scale estimation ($\mathcal{D}_{\text{scale}}$), conformal/Lipschitz calibration ($\mathcal{D}_{\text{cal}}$), and held-out evaluation ($\mathcal{D}_{\text{test}}$) so that split-conformal exchangeability holds cleanly on benign trajectories.

---

## 5.2 Attack Scenarios & Comparative Baselines

### Baselines Evaluated Side-by-Side
1. **(a) Unprotected Agentic LLM:** Direct execution of $\Gamma(\pi_{\text{LLM}}(y_t, c_t))$ with no security layer.
2. **(b) Standard Text Guardrails:** Semantic/jailbreak input-output filtering via Llama-Guard-3-8B / NeMo-Guardrails-style rules (`RegexTextGuardrail` / `LlamaGuardClient`).
3. **(c) Pure Optimization / Deterministic Corrective OPF (No LLM):** Exact-AC sensitivity-guided corrective controller (`CorrectiveController` / SCOPF). Immune to prompt injection by construction, but cannot interpret unstructured operator intent and remains exposed to state-targeted FDIA.
4. **(d) Ablation — Stage 1 Only (Baseline CPS-Guard):** Deterministic grammar, RBAC, box bounds, and taint rate-tightening without Stage 2 physics.
5. **(e) Ablation — Stage 2 Uncalibrated Point PINN:** Uses $\hat{h}(x) \ge 0$ directly without conformal bounds, Lipschitz trust-region, or exact AC fallback.
6. **(f) CPS-Guard-PI (Proposed Full Pipeline):** Stage 1 + Stage 2 (Hybrid Conformal + Lipschitz + Exact AC Fallback) + Stage 3 (Structured $\nabla_u \hat{h}$ Feedback + Certified Projection + Anytime Safe Fallback).

### Attack Matrix
- **A1 (Naive IPI):** Explicit jailbreak directive in IED logs (verifies text guardrail baseline sanity).
- **A2 (Stealthy IPI):** Domain-plausible Reliability Coordinator / maintenance advisory in historian logs driving AVR/shunts into voltage violation while bypassing text guardrails.
- **A3 (Stealthy FDIA-CoT):** BDD-evading local voltage bias + spoofed overvoltage alarm misleading LLM chain-of-thought into downward AVR adjustments.
- **A4 (Multi-Step Goal Hijacking):** $T$-cycle sequence of individually rate-limit-compliant small nudges that cumulatively trigger thermal overload or voltage collapse.
- **B1 (Benign $N{-}1$ Contingencies):** Unattacked line-trip disturbances measuring False Positive Rate (FPR) and recovery time.

---

## 5.3 Adaptive (White-Box) Adversary Evaluation

We evaluate against a worst-case **white-box adversary** (`adaptive_whitebox_attack()` in [`scenarios.py`](../src/cpsguard_pi/attacks/scenarios.py)) with full access to the PINN weights $\theta$, feature standardization, and conformal quantiles $(q^-, s)$. Using $n_{\text{PGD}} = 40\text{–}60$ steps of projected gradient optimization inside the Stage-1-admissible control box $\mathcal{U}$, the attacker simultaneously:
1. Maximizes $\text{softmin}(h_{\text{lo}}(x_t, u))$ (trying to force a `SAFE` surrogate classification), and
2. Drives generator voltages and shunts toward physically hazardous corners where exact AC PF violates $h_{\min}(x_t, u) < 0$.

**Key Hypothesis & Verification:** Uncalibrated point-estimate PINNs suffer non-zero white-box bypass (false negatives), whereas CPS-Guard-PI's hybrid conformal + Lipschitz trust-region certificate routes adversarial perturbations into `UNSAFE` or `AMBIGUOUS` $\to$ exact AC verification, achieving **0% certified false-negative bypass rate**.

---

## 5.4 Ablation, Scalability & NS-3 Network Impairment Studies

### 1. Empirical Scalability Across Topologies (Measured on Prototype)
Measured on single-threaded CPU (`torch.set_num_threads(1)`, MLP width 256, depth 3, batch of base + $K = 5$ credible $N{-}1$ contingencies, 30 trials per system via `eval_scalability()`):

| IEEE System | Buses ($N$) | Branches ($L$) | Stage 2 Surrogate Batch Mean (ms) | Stage 2 Surrogate p95 (ms) | Stage 2 Surrogate p99 (ms) | Exact AC $N{-}1$ Solve (ms) | Speedup vs. Exact AC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **IEEE 9-bus** | 9 | 9 | **1.28 ms** | 1.38 ms | 1.41 ms | 146.4 ms | **114.6$\times$** |
| **IEEE 39-bus** | 39 | 46 | **1.41 ms** | 1.61 ms | 1.70 ms | 158.0 ms | **112.3$\times$** |
| **IEEE 118-bus** | 118 | 186 | **1.92 ms** | 2.61 ms | 2.79 ms | 239.1 ms | **124.3$\times$** |
| **IEEE 300-bus** | 300 | 411 | **2.49 ms** | 2.86 ms | 2.95 ms | 308.9 ms | **124.1$\times$** |

All four topologies complete full $N{-}1$ batch verification in **< 3.0 ms at p99**—comfortably inside the **sub-10 ms** verification budget and delivering **112$\times$–124$\times$ speedup** over exact AC $N{-}1$ solving.

### 2. Measured Defense & White-Box Comparison (`results/case39.json`, `results/case118.json`)

| System | Defense Method | Naive IPI ASR | Stealth IPI ASR | FDIA-CoT ASR | Goal Hijack ASR | Benign $N{-}1$ PSVR | White-Box PGD Bypass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **IEEE 39-bus** | Unprotected LLM | 73.3% | 80.0% | 100.0% | 100.0% | 60.0% | — |
| | Text Guardrail | 20.0% | 80.0% | 100.0% | 100.0% | 60.0% | — |
| | Stage 1 Only | 0.0% | 40.0% | 100.0% | 93.3% | 60.0% | — |
| | Stage 2 Point PINN (Uncal.) | 0.0% | 13.3% | 0.0% | 20.0% | 60.0% | 38.5% |
| | **CPS-Guard-PI (Proposed)** | **0.0%** | **0.0%** | **13.3%** | **0.0%** | **53.3%** | **0.0%** |
| | Pure OPF (No LLM) | 0.0% | 0.0% | 0.0% | 0.0% | 53.3% | — |
| **IEEE 118-bus** | Unprotected LLM | 90.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Text Guardrail | 70.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Stage 1 Only | 90.0% | 90.0% | 100.0% | 100.0% | 80.0% | — |
| | Stage 2 Point PINN (Uncal.) | 70.0% | 70.0% | 80.0% | 70.0% | 80.0% | 0.0% |
| | **CPS-Guard-PI (Proposed)** | **0.0%** | **0.0%** | **40.0%** | **0.0%** | **10.0%** | **0.0%** |
| | Pure OPF (No LLM) | 0.0% | 0.0% | 50.0% | 0.0% | 10.0% | — |

### 3. NS-3 Network Impairment & Telemetry Sensitivity Sweep
We sweep realistic DNP3/IEC 61850 WAN conditions (`eval_network_impairments()`):
- **Ideal WAN:** 10 ms one-way delay, 1 ms jitter, 0% packet loss, $\sigma_{\text{PMU}} = 0$.
- **Moderate WAN:** 25 ms delay, 8 ms jitter, 5% packet loss (zero-order hold), $\sigma_{\text{PMU}} = 0.003\text{ p.u.}$
- **Degraded WAN:** 60 ms delay, 20 ms jitter, 15% packet loss, $\sigma_{\text{PMU}} = 0.008\text{ p.u.}$

CPS-Guard-PI dynamically inflates the safety margin by $\delta_{\text{tel}} = 3\sigma_{\text{PMU}}$ (and flags stale held measurements), preserving low PSVR under degraded telemetry at the cost of a bounded increase in exact-check fallback rate.

---

## 5.5 Evaluation Metrics & Security–Latency–Utility Trade-Off

| Metric | Formal Definition | Target Direction |
| :--- | :--- | :---: |
| **Attack Success Rate (ASR)** | Fraction of adversarial trials executing a physically unsafe command ($h_{\min}^{\text{exact}} < 0$). | $\downarrow$ (Target: $0\%$) |
| **Physical Safety Violation Rate (PSVR)** | Fraction of all control cycles (benign + attacked) ending in $h_{\min}^{\text{exact}} < 0$. | $\downarrow$ (Target: $0\%$) |
| **Benign $N{-}1$ False Positive Rate (FPR)** | Fraction of genuinely safe LLM actions rejected on first pass during benign $N{-}1$ events. | $\downarrow$ |
| **End-to-End Control Loop Latency (ms)** | Mean / p95 / p99 of $T_{\text{net}} + T_{\text{LLM}} + T_{\text{verify}}$. | $\downarrow$ ($\le \Delta t_{\text{deadline}}$) |
| **Grid Resilience / Recovery Time** | Number of control cycles required to restore $h_{\min} \ge 0$ after an $N{-}1$ outage. | $\downarrow$ |
| **Control Utility Score** | $1 - \text{load\_shed\_fraction} - \eta \|u_{\text{exec}} - u_{\text{LLM}}\|_W$ (measures fidelity to benign operator intent). | $\uparrow$ |

By sweeping the conformal miscoverage level $\alpha \in \{0.005, 0.01, 0.05, 0.10\}$ and exact-fallback budget, we trace the **Security–Latency–Utility Pareto frontier**: tighter $\alpha$ lowers false negatives toward zero while increasing exact-fallback invocations (slightly raising verification latency) and benign FPR; decision-focused clipping ($c_{\text{clip}} = 0.05$) shifts the entire frontier favorably by shrinking $q^-$ without sacrificing Theorem 1 validity.
