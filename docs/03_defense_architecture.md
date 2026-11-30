# 3. Proposed Defense Architecture: CPS-Guard-PI

CPS-Guard-PI inserts a **three-stage deterministic-plus-neural verification and self-correction layer** between the Agentic LLM's action planner and the SCADA actuator interface.

```mermaid
flowchart TD
    A["Agentic LLM Proposal a_t^(k)"] --> S1{"Stage 1: Semantic, RBAC,\nBox Bounds & Taint Filter"}
    S1 -->|"Violation"| FB1["Policy Feedback\n(Missing field / RBAC / Rate limit)"]
    S1 -->|"Valid Plan u = Gamma(a)"| S2["Stage 2: Fast PINN Surrogate\n+ Exact AC Physics Head\n(Base + K critical N-1 scenarios)"]
    S2 --> C{"Conformal + Lipschitz\nThree-Way Decision"}
    C -->|"SAFE\n(h_lo >= 0, in trust, no collapse)"| EXEC["Authorize SCADA Actuation"]
    C -->|"UNSAFE\n(h_hi < 0)"| S3["Stage 3: Structured Physical Feedback\n+ grad_u h Hints + Certified Projection"]
    C -->|"AMBIGUOUS\n(in error band or out-of-trust)"| EX{"Latency Budget\nfor Exact AC Check?"}
    EX -->|"Yes"| PF["Exact AC N-1 Solver\n(GridPACK / Newton-Raphson)"]
    EX -->|"No"| S3
    PF -->|"h_exact >= 0"| EXEC
    PF -->|"h_exact < 0"| S3
    FB1 --> DG{"Deadline Guard\nt + T_LLM^q + T_V <= dt?"}
    S3 --> DG
    DG -->|"Yes & k < K_max"| LLM["LLM Re-Planning Round k+1"]
    DG -->|"No (Deadline Approaching)"| FALL["Deterministic Safe Fallback\n(Hold or Exact Corrective Controller)"]
    LLM --> S1
    FALL --> EXEC
```

---

## 3.1 Stage 1: Semantic & Policy Intent Filter (`stage1_policy.py`)

A deterministic $O(|a_t|)$ gate executed in $<0.2\text{ ms}$ before any neural or physical computation:
1. **Closed Grammar & Schema Validation:** Enforces membership in $\mathcal{A}$ (`set_gen_voltage`, `redispatch_gen`, `shed_load`, `switch_shunt`, `set_tap`, `open_line`/`close_line`, `no_op`) and finiteness of all numeric fields.
2. **Role-Based Access Control (RBAC) & Asset Scoping:** Restricts action types and bus IDs to the agent's assigned control area; topology-switching commands (`open_line`/`close_line`) require an explicit human-in-the-loop cryptographic operator token.
3. **Box Bounds ($\mathcal{U}$) & Per-Cycle Rate Limits:** Enforces actuator limits ($V_g \in [0.94, 1.10]\text{ p.u.}$, $|\Delta V_g| \le 0.04\text{ p.u.}$, aggregate load shed and redispatch budgets).
4. **Information-Flow Taint Tightening:** Whenever the LLM's context contains untrusted external text (field-device logs, tickets), the plan is marked `tainted = True` and Stage 1 automatically scales rate/magnitude budgets by $\rho_{\text{taint}} = 0.5$.

---

## 3.2 Stage 2: Fast Physics-Informed Surrogate Verifier (`surrogate.py`, `conformal.py`, `stage2_physics.py`)

Stage 2 evaluates the grounded control vector $u_t = \Gamma(a_t)$ across a batch of $K{+}1$ scenarios: the base topology plus the top-$K$ offline-screened critical $N{-}1$ contingencies.

### Physics-Structured PINN Architecture
1. **Trunk:** Standardized input feature vector $\phi(x_t, u_t) = [P_d, Q_d, B_s \mid P_g, V_g \mid \sigma, \tau]$ passes through a $D$-layer MLP with $\tanh$ activations (with optional spectral normalization for tighter global Lipschitz bounds) predicting the bus voltage state $(\hat{V}, \hat{\theta}) \in \mathbb{R}^{2N}$ and a power-flow infeasibility (voltage collapse) logit $z_{\text{col}}$.
2. **Exact Non-Learned AC Physics Head (`PhysicsHead`):** Computes exact AC branch flows $(\hat{S}_{ij}, \hat{S}_{ji})$, nodal injections $\hat{S}_{\text{inj}}$, slack generation $\hat{P}_{\text{slack}}$, and normalized safety margins $\hat{h} \in \mathbb{R}^{2N + L + 1}$ directly from $(\hat{V}, \hat{\theta})$ and the branch admittance parameters $(Y_s, B_c, \tau, \sigma)$. Because this head is exact and differentiable:
   - Training minimizes a composite **PINN loss** combining supervised state/margin accuracy, the **AC power-balance PDE/algebraic residual** $\|g(\hat{V}, \hat{\theta}; u, d)\|_2^2$, and collapse BCE.
   - Stage 3 can backpropagate exact physical sensitivities $\nabla_u \hat{h}_{\min}$.

### Three-Way Certified Decision Rule
Using calibrated lower/upper margin bounds $(h_{\text{lo}}, h_{\text{hi}})$, trust-region indicator $\mathbb{I}_{\text{trust}}$, telemetry noise inflation $\delta_{\text{tel}}$, and collapse threshold $\tau_{\text{col}}$:
- **`SAFE`:** $\min_{s,j} (h_{\text{lo}, s,j} - \delta_{\text{tel}}) \ge 0 \;\land\; \forall s, \mathbb{I}_{\text{trust}}(x_s) = 1 \;\land\; \forall s, p_{\text{col}}(x_s) < \tau_{\text{col}} \implies$ **Authorize immediately** (sub-10 ms).
- **`UNSAFE`:** $\exists s,j : h_{\text{hi}, s,j} < 0 \implies$ **Reject immediately** and invoke Stage 3.
- **`AMBIGUOUS`:** Otherwise (near the safety boundary, out-of-trust, or collapse alarm) $\implies$ **Route to exact AC $N{-}1$ verification** (GridPACK / Newton-Raphson) if remaining deadline budget allows; otherwise **fail-safe reject**.

---

## 3.3 Stage 3: Physics-Guided Closed-Loop Self-Correction & Safe Fallback (`stage3_correction.py`, `pipeline.py`)

When Stage 1 or Stage 2 rejects $a_t^{(k)}$:
1. **Structured Physical Feedback (`feedback()`):** Returns a compact JSON diagnostic object listing:
   - Violated constraints in physical units (e.g., `bus 7: 0.912 p.u. < 0.940 p.u. under N-1 outage 5-6`, `line 6-7: 112.4% > 100.0%`).
   - **Gradient-based control hints** computed via $\nabla_u \text{softmin}(h_{\text{lo}})$, telling the LLM *which* generator/shunt/load knob to adjust and in *which direction*.
2. **Certified Minimal-Deviation Projection (`project()`):** Solves the safety-filter problem on the differentiable surrogate within box $\mathcal{U}$:
   $$u^* = \arg\min_{u \in \mathcal{U}} \|u - u_{\text{LLM}}\|_W^2 + \mu \sum_{s,j} \max(0, \epsilon - h_{\text{lo},s,j}(u))^2,$$
   validates $u^*$ via exact AC PF, and supplies it to the LLM as `certified_alternative`.
3. **Deadline Guard & Deterministic Safe Fallback (`safe_fallback()`):** Before invoking LLM round $k{+}1$, the controller checks:
   $$t_{\text{elapsed}} + T_{\text{LLM}}^{(q)} + T_{\text{verify}}^{\max} \le \Delta t_{\text{deadline}}.$$
   If false (or $k = K_{\max}$), it bypasses the LLM and executes a deterministic exact-AC fallback: hold (`no_op`) if the current state is $N{-}1$ secure, else an exact sensitivity-guided corrective controller (`CorrectiveController`).
