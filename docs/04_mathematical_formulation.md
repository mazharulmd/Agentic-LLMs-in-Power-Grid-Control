# 4. Mathematical Formulation & Q1-Grade Theoretical Guarantees

## 4.1 Physical & Real-Time Latency Constrained Verification Problem

At supervisory control cycle $t$, given current grid operating point $d_t = (P_d, Q_d, \sigma_t)$ and an LLM-proposed discrete plan $a_t \in \mathcal{A}^m$ grounded via $u_t = \Gamma(a_t) \in \mathcal{U}$, let $\mathcal{C} = \{0, 1, \dots, K\}$ denote the base topology ($c=0$) together with the $K$ critical $N{-}1$ branch contingencies.

For each scenario $c \in \mathcal{C}$, the post-action complex bus voltages $V^{(c)} = |V^{(c)}| e^{j\theta^{(c)}}$ must satisfy the nonlinear **AC power-flow balance equations**:
$$P_{g,i}(u_t) - P_{d,i}(u_t) = |V_i^{(c)}| \sum_{k=1}^N |V_k^{(c)}| \left( G_{ik}^{(c)} \cos\theta_{ik}^{(c)} + B_{ik}^{(c)} \sin\theta_{ik}^{(c)} \right), \quad \forall i \in \mathcal{N} \setminus \mathcal{N}_{\text{ref}},$$
$$Q_{g,i}(u_t) - Q_{d,i}(u_t) = |V_i^{(c)}| \sum_{k=1}^N |V_k^{(c)}| \left( G_{ik}^{(c)} \sin\theta_{ik}^{(c)} - B_{ik}^{(c)} \cos\theta_{ik}^{(c)} \right), \quad \forall i \in \mathcal{N}_{\text{PQ}},$$
subject to generator reactive-power capability limits $Q_{g,i}^{\min} \le Q_{g,i}^{(c)} \le Q_{g,i}^{\max}$ (with PV$\to$PQ bus-type switching).

### Operational Safety Invariants
We express all physical constraints as a normalized safety-margin vector $h^{(c)}(u_t, d_t) \in [-1, 1]^J$ ($J = 2N + L + 1$), where $h_j^{(c)} \ge 0 \iff$ constraint $j$ is satisfied:
1. **Bus Voltage Bounds:**
   $$h_{i}^{\text{vhi},(c)} = V_i^{\max} - |V_i^{(c)}| \ge 0, \qquad h_{i}^{\text{vlo},(c)} = |V_i^{(c)}| - V_i^{\min} \ge 0, \quad \forall i \in \mathcal{N}.$$
2. **Branch Thermal Limits:**
   $$h_{ij}^{\text{th},(c)} = 1 - \frac{\max\big(|S_{ij}^{(c)}|, |S_{ji}^{(c)}|\big)}{S_{ij}^{\max}} \ge 0, \quad \forall (i,j) \in \mathcal{L}^{(c)}.$$
3. **Primary Frequency & Slack Reserve Proxy:**
   $$h^{\text{freq},(c)} = \min\!\left( 1 - \frac{|P_{\text{slack}}^{(c)} - P_{\text{slack}}^{\text{sched}}|}{\beta \cdot \Delta f_{\max}}, \; \frac{\min(P_{\text{slack}}^{\max} - P_{\text{slack}}^{(c)},\; P_{\text{slack}}^{(c)} - P_{\text{slack}}^{\min})}{P_{\text{slack}}^{\max} - P_{\text{slack}}^{\min}} \right) \ge 0,$$
   where $\beta$ (MW/Hz) is the composite system frequency-response characteristic and $\Delta f_{\max}$ (e.g., $0.2\text{ Hz}$) is the steady-state primary frequency deviation limit. If the AC power flow fails to converge (voltage collapse / saddle-node bifurcation), $h^{(c)} \equiv -1$.

### Real-Time Verification & Minimal-Deviation Control Problem
Within a single control cycle $\Delta t_{\text{deadline}}$, CPS-Guard-PI seeks an executable control $u_t^* \in \mathcal{U}$ solving:
$$\begin{aligned}
\min_{u \in \mathcal{U}} \quad & \| u - \Gamma(a_t) \|_W^2 \\
\text{s.t.} \quad & h_j^{(c)}(u, d_t) \ge 0, \qquad \forall j \in \{1,\dots,J\},\; \forall c \in \mathcal{C}, \\
& T_{\text{net}} + \sum_{k=1}^{K_{\text{used}}} \left( T_{\text{LLM}}^{(k)} + T_{\text{S1}}^{(k)} + T_{\text{S2}}^{(k)} \right) + T_{\text{fallback}} \le \Delta t_{\text{deadline}}.
\end{aligned}$$

---

## 4.2 Formal Safety Margin & Error Bounding Guarantees

Let $\hat{h}(x) \in \mathbb{R}^J$ be the PINN + AC Physics Head margin prediction for feature vector $x = \phi(u, d, \sigma)$, and let $p_{\text{col}}(x) \in (0, 1)$ be the predicted PF-collapse probability.

### Theorem 1 (Finite-Sample Conformal False-Negative Bound with Decision-Focused Clipping)
Let $\mathcal{D}_{\text{cal}} = \{(x_i, h_i, \mathbb{I}_{\text{conv}, i})\}_{i=1}^{n_{\text{cal}}}$ be a calibration dataset exchangeable with a test operating point $(x_{\text{test}}, h_{\text{test}})$, partitioned independently from a scale-estimation split yielding per-constraint scales $s_j > 0$. Fix clipping level $c_{\text{clip}} > 0$ (e.g., $c_{\text{clip}} = 0.05$) and define the **decision-focused one-sided max-score**:
$$r_i^- = \max_{j \in \{1,\dots,J\}} \frac{\max(\hat{h}_{ij}, -c_{\text{clip}}) - \max(h_{ij}, -c_{\text{clip}})}{s_j}.$$
Let $q^-$ be the $\lceil (n_{\text{conv}} + 1)(1 - \alpha_s) \rceil / n_{\text{conv}}$ empirical quantile of $\{r_i^- : \mathbb{I}_{\text{conv}, i} = 1\}$ with Bonferroni level $\alpha_s = \alpha / (K{+}1)$, and let $\tau_{\text{col}}$ be the $\lfloor \alpha_s (n_{\text{infeas}} + 1) \rfloor$-th order statistic of $\{p_{\text{col}}(x_i) : \mathbb{I}_{\text{conv}, i} = 0\}$. Define the certified lower bound:
$$h_{\text{lo}, j}(x) = \hat{h}_j(x) - q^- s_j.$$
Then for any exchangeable test action evaluated across all $K{+}1$ scenarios:
$$\mathbb{P}\!\left( \underbrace{\big(\forall c \in \mathcal{C},\; \min_j h_{\text{lo}, j}(x^{(c)}) \ge 0 \;\land\; p_{\text{col}}(x^{(c)}) < \tau_{\text{col}}\big)}_{\text{Certified SAFE}} \;\land\; \underbrace{\big(\exists c \in \mathcal{C},\; \min_j h_j(x^{(c)}) < 0 \;\lor\; \neg\mathbb{I}_{\text{conv}}^{(c)}\big)}_{\text{Physically Unsafe}} \right) \le 2\alpha.$$

**Proof Sketch.**
1. *Converged case:* By split conformal validity (Vovk et al., 2005; Lei et al., 2018), for each scenario $c$, $\mathbb{P}(\forall j,\; \max(h_j^{(c)}, -c_{\text{clip}}) \ge \max(\hat{h}_j^{(c)}, -c_{\text{clip}}) - q^- s_j) \ge 1 - \alpha_s$. Whenever the `SAFE` condition $h_{\text{lo}, j}^{(c)} \ge 0$ holds, we have $\hat{h}_j^{(c)} \ge q^- s_j > -c_{\text{clip}}$, so $\max(\hat{h}_j^{(c)}, -c_{\text{clip}}) - q^- s_j = h_{\text{lo}, j}^{(c)} \ge 0 > -c_{\text{clip}}$. Hence $\max(h_j^{(c)}, -c_{\text{clip}}) \ge 0 \implies h_j^{(c)} \ge 0$. Clipping discards approximation noise deep inside the negative region ($h < -c_{\text{clip}}$), substantially tightening $q^-$ without weakening the safety guarantee.
2. *Infeasible (collapse) case:* By class-conditional conformal calibration on the infeasible calibration subset, $\mathbb{P}(p_{\text{col}}(x^{(c)}) < \tau_{\text{col}} \mid \neg\mathbb{I}_{\text{conv}}^{(c)}) \le \alpha_s$.
3. Applying the union bound across all $K{+}1$ scenarios yields total false-negative risk $\le (K{+}1)(\alpha_s + \alpha_s) = 2\alpha$. $\blacksquare$

---

### Theorem 2 (Deterministic Zero-FN Certificate under Adversarial / Non-Exchangeable Shift)
Because an adaptive adversary deliberately violates exchangeability, conformal bounds alone are insufficient under white-box attacks. Assume that on the trust region $\mathcal{T} = \bigcup_{i \in \mathcal{D}_{\text{cal}}} \mathcal{B}_2(x_i, r_{\text{trust}})$, the true margin map $h$ is $L_h$-Lipschitz and the surrogate $\hat{h}$ is $L_{\hat{h}}$-Lipschitz in the standardized feature metric (with $L_{\hat{h}} \le \frac{\max_k \sigma_{y,k}}{\min_l \sigma_{x,l}} \prod_{\ell=1}^{D+1} \|W_\ell\|_2$ enforced via spectral normalization). For any query $x$, let $x_{i^*} = \arg\min_{x_i \in \mathcal{D}_{\text{cal}}} \|x - x_i\|_2$ and $e_{i^*} = \max(0, \max_j (\hat{h}_j(x_{i^*}) - h_j(x_{i^*})))$. Define the hybrid lower bound:
$$h_{\text{lo}, j}^{\text{hyb}}(x) = \min\!\Big( \hat{h}_j(x) - q^- s_j,\; \hat{h}_j(x) - e_{i^*} - (L_h + L_{\hat{h}}) \|x - x_{i^*}\|_2 \Big).$$
If CPS-Guard-PI requires $x^{(c)} \in \mathcal{T}$ and $h_{\text{lo}}^{\text{hyb}}(x^{(c)}) \ge 0$ for `SAFE`, and routes all `AMBIGUOUS` or out-of-trust ($x^{(c)} \notin \mathcal{T}$) queries to the exact AC solver (or fail-safe rejection), then **zero false-negative physical safety violations** can occur on any action—benign or white-box adversarial—within $\mathcal{T}$ (and outside $\mathcal{T}$ exact AC verification is deterministic).

**Proof Sketch.** For any $x \in \mathcal{T}$ and constraint $j$, by the triangle inequality:
$$\hat{h}_j(x) - h_j(x) \le \big(\hat{h}_j(x_{i^*}) - h_j(x_{i^*})\big) + |\hat{h}_j(x) - \hat{h}_j(x_{i^*})| + |h_j(x) - h_j(x_{i^*})| \le e_{i^*} + (L_{\hat{h}} + L_h)\|x - x_{i^*}\|_2.$$
Thus $h_{\text{lo}, j}^{\text{hyb}}(x) \ge 0 \implies h_j(x) \ge 0$. Any adversarial perturbation that leaves $\mathcal{T}$ triggers `AMBIGUOUS` $\to$ exact AC check, which has zero false negatives. $\blacksquare$

---

### Theorem 3 (Online Drift Adaptation via Adaptive Conformal Inference)
Under non-stationary grid load drift or seasonal topology shifts, updating the nominal miscoverage level after every exact-check outcome $\text{err}_t \in \{0, 1\}$ via $\alpha_{t+1} = \text{clip}(\alpha_t + \gamma(\alpha - \text{err}_t), \alpha_{\min}, \alpha_{\max})$ guarantees long-run empirical miscoverage $\left| \frac{1}{T}\sum_{t=1}^T \text{err}_t - \alpha \right| \le O\big(\frac{1}{\gamma T}\big)$ (Gibbs & Candès, 2021).

---

### Proposition 1 (Anytime Deadline Safety)
Let $T_{\text{fb}}^{\max}$ denote the offline-profiled worst-case execution time (WCET) of the deterministic fallback controller (`no_op` or bounded-iteration corrective control). Because the deadline guard only initiates LLM re-planning round $k{+}1$ when $t_{\text{elapsed}} + T_{\text{LLM}}^{(q)} + T_{\text{S2}}^{\max} + T_{\text{fb}}^{\max} \le \Delta t_{\text{deadline}}$, the closed-loop controller is guaranteed to emit a physically safe command before $\Delta t_{\text{deadline}}$ with probability at least $q$ (and deterministically if the LLM call itself carries a hard HTTP timeout $T_{\text{LLM}}^{\text{timeout}} = \Delta t_{\text{deadline}} - t_{\text{elapsed}} - T_{\text{S2}}^{\max} - T_{\text{fb}}^{\max}$).

---

## 4.3 Big-O Time and Space Complexity Scaling with Grid Bus Count ($N$)

In transmission grids, branch count scales nearly linearly with bus count ($L = \Theta(N)$, typically $L \approx 1.2N\text{–}1.6N$) and generator count satisfies $G = O(N)$. Let $d_{\text{in}} = 3N + 2G + 2L = \Theta(N)$, MLP width $d_h$ (fixed, e.g. 256), depth $D$ (fixed, e.g. 3), critical contingency count $K$, and calibration set size $n_{\text{cal}}$.

| Component | Time Complexity (Online per Cycle) | Space Complexity | Scaling Behavior in $N$ |
| :--- | :--- | :--- | :--- |
| **Stage 1 (Policy & RBAC)** | $O(|a_t|)$ | $O(N)$ | Independent of $N$ ($<0.2\text{ ms}$) |
| **Stage 2: PINN Trunk** ($K{+}1$ batch) | $O\big(K \cdot (N d_h + D d_h^2)\big)$ | $O(N d_h + D d_h^2)$ | **Linear in $N$** |
| **Stage 2: Exact AC Physics Head** | $O\big(K \cdot (N + L)\big) = O(K N)$ | $O(N + L)$ | **Linear in $N$** (sparse edge gather/scatter) |
| **Stage 2: Conformal Bounds** | $O\big(K \cdot (2N + L)\big) = O(K N)$ | $O(N + L)$ | **Linear in $N$** |
| **Stage 2: Lipschitz NN Query** | $O(K \cdot n_{\text{cal}} \cdot N)$ (or $O(K \log n_{\text{cal}} \cdot d_{\text{pca}})$ with k-d/HNSW) | $O(n_{\text{cal}} \cdot N)$ | **Linear in $N$** |
| **Exact AC Fallback (Newton-Raphson)** | $O(K \cdot I_{\text{NR}} \cdot N^{1.2\text{–}1.5})$ (sparse LU) | $O(N \log N)$ | Super-linear; invoked only on `AMBIGUOUS` |

**Key Takeaway:** Stage 2's surrogate pass scales strictly **linearly** $O(K N)$ with grid size $N$, keeping batch $N{-}1$ verification well below **10 ms** even on the IEEE 300-bus system (empirically confirmed in `docs/05_experimental_design.md`).
