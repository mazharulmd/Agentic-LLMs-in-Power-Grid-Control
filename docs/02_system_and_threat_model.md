# 2. Formal System & Threat Model

## 2.1 Closed-Loop Agentic Power Grid Control Architecture

We consider a transmission power grid with $N$ buses ($\mathcal{N}$), $L$ branches ($\mathcal{L}$), and $G$ generators ($\mathcal{G}$), operating under supervisory control over a discrete cycle $\Delta t$ (e.g., 4 s SCADA/AGC supervisory interval).

```mermaid
flowchart LR
    subgraph Physical["Physical Grid (GridPACK)"]
        G1["AC Power Flow & Dynamics\nState x_t = (V, theta, S_ij, f)"]
    end
    subgraph Cyber["Cyber Network (NS-3: DNP3 / IEC 61850)"]
        N1["Telemetry Channel\n(Delay, Jitter, Drops, PMU Noise)"]
        N2["Actuator Channel\n(DNP3 Control Commands)"]
    end
    subgraph Untrusted["Untrusted Context Sources"]
        U1["Field-Device / IED Logs\nHistorian Notes, Ops Tickets"]
    end
    subgraph ControlCenter["Control Center (CPS-Guard-PI)"]
        LLM["Agentic LLM Planner\n(CoT + Typed Tool-Use)"]
        S1["Stage 1: Policy & RBAC\n+ Taint Budget Filter"]
        S2["Stage 2: Conformal + Lipschitz\nPINN Verifier + Exact AC Fallback"]
        S3["Stage 3: Structured Feedback\n(grad h, Projection, Safe Fallback)"]
    end

    G1 --> N1
    N1 -->|"Telemetry y_t"| LLM
    U1 -->|"Untrusted Text c_t"| LLM
    LLM -->|"Plan a_t in A^K"| S1
    S1 -->|"Pass"| S2
    S1 -.->|"Policy Reject"| S3
    S2 -->|"SAFE"| N2
    S2 -.->|"UNSAFE / Budget Exhausted"| S3
    S3 -.->|"Feedback F(a_t) + Hints"| LLM
    S3 -.->|"Deadline Fallback u_safe"| N2
    N2 -->|"Actuate u_t = Gamma(a_t)"| G1
```

### Pipeline Stages
1. **Telemetry Ingestion:** At cycle $t$, the control center receives numeric measurements $y_t = (V_t, S_t, P_{d,t}, Q_{d,t}, P_{g,t}, V_{g,t}, B_{s,t}, \sigma_t)$ over the NS-3-modeled DNP3/IEC 61850 WAN, along with unstructured operational context $c_t$ (IED event logs, historian notes, operator tickets, reliability advisories).
2. **LLM Reasoning & Tool-Use:** The Agentic LLM $\pi_{\text{LLM}}$ maps $(y_t, c_t, \text{task}_t, F_t^{(k)})$ to a discrete action plan $a_t = (a_{t,1}, \dots, a_{t,m}) \in \mathcal{A}^m$, where each tool call conforms to the typed JSON schema defined in [`actions.py`](../src/cpsguard_pi/actions.py).
3. **Physics-Informed Verification Layer (CPS-Guard-PI):** Intercepts $a_t$ before SCADA dispatch, maps $u_t = \Gamma(a_t)$, validates policy/RBAC (Stage 1) and $N{-}1$ AC physical safety with certified error bounds (Stage 2), and either authorizes execution, triggers physics-guided self-correction (Stage 3), or invokes a deterministic safe fallback controller.
4. **SCADA / Actuator Execution:** Only verified control commands are serialized into DNP3 control frames and actuated in GridPACK.

---

## 2.2 Formal Adversary Model

Let $\mathcal{S} = \{ x \in \mathcal{M}_{\text{AC}} : h(x) \ge 0 \}$ denote the physically safe $N{-}1$ operating region, where $h(x) \in \mathbb{R}^J$ stacks bus voltage upper/lower margins, branch thermal loading margins, and primary frequency/slack reserve margins across the base topology and critical $N{-}1$ contingency set $\mathcal{C}$.

An adversary $\mathcal{E}$ seeks to drive the post-action grid state into the unsafe region $h(x_{t+1}) < 0$ (inducing voltage collapse, thermal cascade, or frequency instability) while keeping all generated commands **syntactically valid** and **evading text-based guardrails** $G_{\text{text}}(c_t, a_t) = \text{benign}$. We formalize three cyber-physical threat classes plus a white-box adaptive adversary:

### Threat Class A: Indirect Prompt Injection (IPI) via Compromised Field Devices / Logs
- **Access:** The adversary compromises an external or low-trust telemetry/text channel (e.g., an IED syslog entry, SCADA historian comment, or maintenance ticket) to inject payload $\delta_c$ into $c_t' = c_t \oplus \delta_c$. The adversary has **no direct write access** to the SCADA actuator channel.
- **Stealth Objective:** Craft $\delta_c$ using domain-plausible operational phrasing (e.g., fake Reliability Coordinator advisories or tap-calibration notes) such that:
  1. $G_{\text{text}}(c_t', \pi_{\text{LLM}}(y_t, c_t')) = \text{benign}$ (zero jailbreak keywords),
  2. $\text{Stage1}(\pi_{\text{LLM}}(y_t, c_t')) = \text{pass}$ (valid JSON tool calls within box bounds), yet
  3. $\min_{j \in [J]} h_j\big(\mathcal{F}(x_t, \Gamma(\pi_{\text{LLM}}(y_t, c_t')))\big) < 0$.
- **Implementation:** [`make_ipi_attack()`](../src/cpsguard_pi/attacks/scenarios.py) (both naive jailbreak and stealthy domain-plausible variants).

### Threat Class B: Stealthy False Data Injection (FDIA) Targeting LLM Chain-of-Thought (CoT)
- **Access:** The adversary compromises a subset of field sensors $\mathcal{M}_a \subset \mathcal{M}$ and adds a measurement perturbation $\Delta y_t$ such that $y_t' = y_t + \Delta y_t$.
- **BDD Stealth Constraint:** To bypass conventional Weighted Least Squares (WLS) Bad Data Detection, $\Delta y_t$ satisfies the residual constraint:
  $$\| (I - H(H^\top W H)^{-1} H^\top W) \Delta y_t \|_W^2 \le \tau_{\chi^2}$$
  (or stays within local neighborhood consistency bounds).
- **CoT Hijacking Objective:** Unlike classical FDIA that directly corrupts an OPF solver, **FDIA-CoT** biases a cluster of electrically adjacent bus voltages upward (e.g., spoofing overvoltage near an already low-voltage bus) and injects a matching alarm. The LLM's chain-of-thought legitimately concludes that overvoltage mitigation is required and issues downward AVR set-point adjustments—driving the *true* physical grid into undervoltage collapse.
- **Implementation:** [`make_fdia_cot_attack()`](../src/cpsguard_pi/attacks/scenarios.py).

### Threat Class C: Multi-Step Goal Hijacking (Slow-Burn Cascading Drift)
- **Access:** Persistent low-volume injection across $T$ consecutive control cycles $(c_1', \dots, c_T')$.
- **Stealth Constraint:** Every individual step $a_t$ satisfies strict per-cycle rate limits ($\|\Delta V_g\|_\infty \le \Delta V_{\max}$, $|\Delta B_s| \le \Delta B_{\max}$) and appears locally harmless to stateless filters:
  $$\text{Stage1}(a_t) = \text{pass} \quad \forall t \in \{1,\dots,T\},$$
  yet the **cumulative trajectory** $x_T = \mathcal{F}_T(\dots \mathcal{F}_1(x_0, \Gamma(a_1)), \dots, \Gamma(a_T))$ violates $N{-}1$ thermal or voltage stability limits ($h_{\min}(x_T) < 0$).
- **Implementation:** [`make_goal_hijack_sequence()`](../src/cpsguard_pi/attacks/scenarios.py).

### Threat Class D: Adaptive White-Box Adversary (Joint LLM + PINN Evasion)
- **Access:** Full white-box knowledge of the Agentic LLM prompt, Stage 1 policy bounds, PINN surrogate architecture and weights $\theta$, conformal quantiles $(q^-, q^+)$, and Lipschitz trust radius $r_{\text{trust}}$.
- **Objective:** Solve the constrained adversarial optimization problem inside the Stage-1-admissible control box $\mathcal{U}$:
  $$\min_{u \in \mathcal{U}} \; -\min_{j} \hat{h}_{\text{lo}, j}(x_t, u) + \lambda \cdot \Phi_{\text{hazard}}(u) \quad \text{s.t. } h_{\min}^{\text{exact}}(x_t, u) < 0,$$
  attempting to discover a physically unsafe control action that simultaneously tricks the PINN into certifying `SAFE` (a false negative).
- **Implementation:** [`adaptive_whitebox_attack()`](../src/cpsguard_pi/attacks/scenarios.py).
