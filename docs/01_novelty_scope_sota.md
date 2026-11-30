# 1. Novelty Positioning, Prioritized Contributions & Explicit Scope

> **Paper Title:** *Physics-Informed Adversarial Defense for Agentic Large Language Models in Power Grid Control*
> **Target Venues:** IEEE Transactions on Smart Grid (TSG) / IEEE Transactions on Information Forensics and Security (TIFS)
> **Framework Name:** **CPS-Guard-PI** (Physics-Informed Extension of CPS-Guard)

---

## 1.1 Core Novelty Articulation

A naive combination of an LLM with an off-the-shelf Physics-Informed Neural Network ("LLM + PINN") fails Q1 scrutiny for three fundamental reasons: (i) unconstrained LLM text outputs do not map deterministically to the continuous AC power-flow manifold, (ii) uncalibrated neural surrogates suffer silent approximation errors that create **false-negative physical safety violations**—precisely what an adaptive adversary exploits, and (iii) binary rejection without physical diagnostics traps the agent in blind retry loops that miss real-time control deadlines.

**CPS-Guard-PI** resolves these gaps through three interlocking technical innovations:

1. **Neuro-Symbolic Bridging ($\Gamma : \mathcal{A}^K \to \mathcal{U} \subset \mathbb{R}^m$):**
   Instead of letting an LLM emit free-form SCADA commands, we define a closed, typed supervisory control grammar $\mathcal{A}$ (`set_gen_voltage`, `redispatch_gen`, `shed_load`, `switch_shunt`, `set_tap`, `open_line`/`close_line`, `no_op`) compiled by a deterministic grounding operator $\Gamma$ into a bounded continuous control box $\mathcal{U} = [u_{\min}, u_{\max}]$ on the AC power-flow manifold $\mathcal{M}_{\text{AC}}$. This total, typed grounding ensures that even adversarially hijacked LLM plans cannot escape $\mathcal{U}$, making downstream surrogate error certification mathematically well-posed.

2. **Error-Bounded Conformal + Lipschitz Surrogate Verification (Zero False-Negative Guarantee):**
   Rather than trusting point predictions $\hat{h}(x)$ of a PINN, Stage 2 embeds an **exact, non-learned AC physics head** (branch admittance equations, transformer taps, and N-1 outage masks) atop a PINN trunk and wraps its margin predictions in a **hybrid uncertainty certificate**:
   - *Decision-focused simultaneous split conformal bounds* over the $K{+}1$ base and critical $N{-}1$ contingency scenarios (with Bonferroni correction $\alpha / (K{+}1)$ and class-conditional calibration for power-flow collapse), guaranteeing finite-sample FNR $\le \alpha$ under exchangeable operating conditions.
   - *Deterministic Lipschitz trust-region certification* around calibration states, which detects out-of-distribution and non-exchangeable adversarial perturbations and routes every `AMBIGUOUS` or out-of-trust action to an exact AC power-flow solver (or fail-safe rejection if the latency budget is exhausted). Under the trust-region Lipschitz bound, **zero false-negative physical violations** occur on the certified `SAFE` branch.

3. **Physics-Guided Closed-Loop Self-Correction & Anytime Safe Fallback:**
   When a proposed plan is rejected, Stage 3 differentiates the PINN + AC physics head ($\nabla_u \hat{h}_{\min}$) to return **structured physical violation diagnostics** (offending buses, p.u. voltage/thermal margins, affected $N{-}1$ scenarios, and directional control sensitivity hints) together with an optional **certified minimal-deviation projection** $u^* = \arg\min_{u \in \mathcal{U}} \|u - u_{\text{LLM}}\|_W^2$ s.t. $h_{\text{lo}}(u) \ge 0$. An explicit **deadline guard** enforces an anytime property: if remaining slack cannot accommodate another LLM round, a deterministic exact-AC fallback controller executes within the control-loop deadline.

---

## 1.2 Prioritized Contributions (Ordered for Q1 Impact)

1. **Formal Cyber-Physical Threat Model for Agentic Grid Control:** We formalize the closed-loop attack surface of autonomous LLM operators in transmission control centers—covering *Indirect Prompt Injection (IPI)* via compromised field-device/historian logs, *Stealthy FDIA targeting LLM Chain-of-Thought (CoT)* below Bad Data Detection (BDD) thresholds, and *Multi-Step Goal Hijacking*—and prove empirically why text-only guardrails (e.g., Llama-Guard, NeMo Guardrails) fail to prevent physically catastrophic yet syntactically valid commands.
2. **Error-Bounded Physics-Informed Verification & Self-Correction Theory:** We formulate the real-time constrained verification problem incorporating AC power-flow balance, voltage/thermal/frequency limits, and control-loop deadlines; derive finite-sample conformal FNR bounds, deterministic Lipschitz trust-region zero-FN certificates, and $O(K \cdot (N \cdot d_h + L))$ verification complexity; and introduce differentiable physics-guided closed-loop self-correction with anytime fallback.
3. **Coupled GridPACK + NS-3 + HELICS Co-Simulation Validation:** We integrate CPS-Guard-PI into a time-synchronized cyber-physical co-simulation testbed (GridPACK AC power flow/dynamics, NS-3 DNP3/IEC 61850 WAN modeling, HELICS 3.x broker) across IEEE 39-bus, 118-bus, and 300-bus systems, benchmarking against unprotected LLMs, text guardrails, pure OPF, uncalibrated PINN ablations, adaptive white-box PGD adversaries, and realistic network impairments (packet loss, jitter, PMU noise).
4. **Open-Source Benchmark & Reproducible Prototype Release:** We release the modular Python + PyTorch + HELICS implementation (`cpsguard_pi`), MATPOWER/GridPACK interfaces, adversarial attack suite, and automated evaluation scripts to establish a reproducible benchmark for physical AI safety in critical energy infrastructure.

---

## 1.3 Explicit Scope & Boundaries

| Dimension | **In Scope (Addressed)** | **Explicitly Out of Scope** |
| :--- | :--- | :--- |
| **Control Layer** | Inference-time **supervisory control** (SCADA/EMS secondary/tertiary loop, $\Delta t_{\text{deadline}} \in [2\text{ s}, 10\text{ s}]$): AVR voltage regulation, generator redispatch, load shedding, shunt/tap switching, $N{-}1$ contingency dispatch. | Sub-millisecond **Electromagnetic Transient (EMT)** dynamics, differential/distance protective relaying ($\le 1\text{–}20\text{ ms}$), and inverter inner current loops. |
| **Communication Layer** | Substation-to-control-center WAN modeled in NS-3: **DNP3 over TCP/IP** (SCADA RTU polling/commands) and **IEC 61850 SV/MMS** (synchrophasor/substation telemetry) with packet drops, jitter, and PMU measurement noise. | Physical-layer RF jamming, GPS spoofing hardware countermeasures, and cryptographic key-exchange protocols (assumed orthogonal). |
| **AI / Model Layer** | **Inference-time** neuro-symbolic grounding, physics-informed verification, conformal/Lipschitz certification, and closed-loop prompt feedback for off-the-shelf or fine-tuned Agentic LLMs. | LLM pre-training modifications, RLHF/DPO weight alignment, and white-box modification of proprietary foundation-model weights. |
| **Physical Model** | Full nonlinear **AC power-flow equations**, generator $Q$-limits, bus voltage bounds, branch thermal MVA limits, critical $N{-}1$ security, and quasi-static primary frequency reserve proxy (with GridPACK dynamic validation in co-simulation). | Long-term unit commitment, electricity market clearing, and multi-hour economic dispatch horizons. |

---

## 1.4 State-of-the-Art (SOTA) Positioning Matrix

| Framework / Class | Handles Unstructured Ops Context? | Blocks Stealthy IPI (Valid Syntax)? | Enforces Full AC $N{-}1$ Physics? | Formal Error / Zero-FN Guarantee? | Sub-10 ms Verification Pass? | Closed-Loop Self-Correction? | Adaptive White-Box Resilience? | Coupled Cyber-Physical (HELICS/NS-3)? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Unprotected Agentic LLM** (e.g., Grid-LLM, ReAct) | Yes | No | No | No | N/A | No | No | Rare |
| **Text Guardrails** (Llama-Guard, NeMo Guardrails) | Yes | No (syntax-blind) | No | No | ~20–150 ms | Text-only | No | No |
| **Traditional OPF / SCOPF + WLS-BDD** | No | N/A (no LLM) | Yes | Deterministic | No (100 ms–10 s for $N{-}1$) | No | Vulnerable to stealth FDIA | Partial |
| **Standalone PINN / ML Surrogate Defense** | No | No | Approx. (point est.) | **No** (silent FN) | Yes (<5 ms) | No | Vulnerable to PGD | Partial |
| **Baseline CPS-Guard** (Semantic + RBAC) | Yes | Partial (RBAC only) | No | No | Yes (<1 ms) | Policy-only | No | Yes |
| **CPS-Guard-PI (Proposed)** | **Yes** | **Yes** | **Yes ($N{-}1$ AC)** | **Yes (Conformal + Lipschitz + Exact Fallback)** | **Yes (<10 ms surrogate)** | **Yes ($\nabla_u \hat{h}$ + Projection + Fallback)** | **Yes (Trust-Region + Exact Check)** | **Yes (GridPACK + NS-3 + HELICS)** |
