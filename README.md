# Physics-Informed Adversarial Defense for Agentic Large Language Models in Power Grid Control (**CPS-Guard-PI**)

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-PINN%20Surrogate-ee4c2c.svg)](https://pytorch.org/)
[![HELICS 3.6](https://img.shields.io/badge/HELICS-3.6%20Co--Simulation-2e8b57.svg)](https://helics.org/)
[![Target Journal: EPSR](https://img.shields.io/badge/Elsevier-Electric%20Power%20Systems%20Research-007398.svg)](https://www.sciencedirect.com/journal/electric-power-systems-research)

**Authors:** Md Mazharul Islam (First Author, Corresponding Author & Research Supervisor), Md Rakib Hossain, and Sazzad Hossain  
**Affiliation:** Department of Electrical and Computer Engineering, North South University, Bashundhara, Dhaka 1229, Bangladesh.

A reproducible Python, PyTorch, and HELICS 3.6 research framework and submission package targeting **Electric Power Systems Research (EPSR, Elsevier)**.

---

## Overview & Three-Stage Architecture

Deploying agentic Large Language Models (LLMs) inside steady-state transmission supervisory control exposes control loops to indirect prompt injection (IPI), false-data injection targeting chain-of-thought reasoning (FDIA-CoT), multi-step goal hijacking, and adaptive denial-of-service. Text-only guardrails cannot detect syntactically valid tool calls that trigger voltage collapse or thermal overloads.

**CPS-Guard-PI** wraps an agentic LLM supervisor inside a coupled **AC Power Flow + WAN Impairment + HELICS 3.6** co-simulation loop with three sequential defense stages:

1. **Stage 1 (Semantic, RBAC, Box-Bound & Taint Filter):** Deterministic $O(|a_t|)$ grounding from discrete typed tool calls to bounded continuous controls with information-flow taint tightening.
2. **Stage 2 (AC State-Consistency Check + Conformal Fast-Reject PINN Prefilter + Exact AC $N{-}1$ Authorization):** Checks telemetry against AC power-flow residuals, screens clearly unsafe candidates in under 3.0 ms (isolated batch p99) via a physics-informed neural prefilter with symmetric split conformal bounds, and routes every authorized stressed-state action through exact AC base plus top-5 $N{-}1$ contingency verification (`0.0%` fast-accept rate on stressed operating points).
3. **Stage 3 (Multi-Round Physics-Guided Self-Correction & Conditional Deadline Fallback):** Returns physical violation diagnostics and control sensitivity hints for LLM revision while enforcing a per-grid deadline guard ($T_{\text{fb}}^{\max} = 1{,}136\text{ ms}$ on IEEE 39-bus) before invoking a deterministic safe fallback.

---

## EPSR Manuscript & Submission Package (`paper_epsr/`)

- **Overleaf Upload Archive (21 files):** [paper_epsr/CPS_Guard_PI_EPSR_Overleaf.zip](paper_epsr/CPS_Guard_PI_EPSR_Overleaf.zip)
- **Compiled EPSR Manuscript (main paper only, 6,834 words, 8 figures, 9 tables, 2 algorithms, 27 references):** [paper_epsr/manuscript.pdf](paper_epsr/manuscript.pdf)
- **LaTeX Source & Bibliography:** [paper_epsr/manuscript.tex](paper_epsr/manuscript.tex), [paper_epsr/references.bib](paper_epsr/references.bib), [paper_epsr/epsr.sty](paper_epsr/epsr.sty)
- **Separate Submission Files (`paper_epsr/submission_files/`):**
  - Cover Letter: [cover_letter.pdf](paper_epsr/submission_files/cover_letter.pdf), [cover_letter.tex](paper_epsr/submission_files/cover_letter.tex), [cover_letter.txt](paper_epsr/submission_files/cover_letter.txt)
  - Highlights (separate standalone PDF + TXT, 5 bullets all <= 85 chars): [highlights.pdf](paper_epsr/submission_files/highlights.pdf), [highlights.txt](paper_epsr/submission_files/highlights.txt)
  - Graphical Abstract (separate standalone PDF + PNG, `2000x1000 px`): [graphical_abstract.pdf](paper_epsr/submission_files/graphical_abstract.pdf), [graphical_abstract.png](paper_epsr/submission_files/graphical_abstract.png)
  - Vector Figures (`Figure_1.pdf` through `Figure_8.pdf` + 300-DPI PNGs)
  - Compliance Checklist & Auditor: [epsr_submission_checklist.md](paper_epsr/submission_files/epsr_submission_checklist.md), [paper_epsr/audit_epsr.py](paper_epsr/audit_epsr.py)

---

## Key Empirical Findings (Reproducible JSON Artifacts in `results/`)

### Large-Scale Security, Residual-Aware FDIA & Threat E (`results/referee_r5.json`)

| Benchmark & Experiment | Sample Size | Unprotected / Baseline | CPS-Guard-PI (Full) | Notes / 95% Wilson CI |
| :--- | :---: | :---: | :---: | :--- |
| **IEEE 39-bus Stealth IPI** | $n = 100$ | 80.0% (pilot) | **0/100 (0.0%)** | CI `[0.0, 3.7]%`; 80.0% fast-rejected (<3 ms p99) |
| **IEEE 39-bus Goal Hijacking** | $n = 100$ | 100.0% (pilot) | **0/100 (0.0%)** | CI `[0.0, 3.7]%` |
| **IEEE 39-bus Heuristic FDIA-CoT** | $n = 100$ | 100.0% (pilot) | **0/100 (0.0%)** | CI `[0.0, 3.7]%`; 100.0% flagged by AC check |
| **IEEE 39-bus Residual-Aware Stealth FDIA** | $n = 100$ | 74/100 (74.0%) | **6/100 (6.0%)** | CI `[2.8, 12.5]%` (12.3x cut; No-Stage-3: 3/100) |
| **IEEE 39-bus Adaptive Threat E DoS (4 s)** | $n = 100$ | 94.0% `AMBIGUOUS` | **0/100 overruns** | Mean `1,545.7 ms`, max `3,311.9 ms`, `0/100` PSVR |
| **IEEE 118-bus Stealth IPI** | $n = 40$ | 90.0% (pilot) | **0/40 (0.0%)** | CI `[0.0, 8.8]%`; `0.0%` benign FPR |

### Advisory Utility Attribution on IEEE 39-Bus ($n = 100$, Holm-Bonferroni McNemar, all `0.0%` PSVR)

| Variant | Benign Advisory Completion | 95% Wilson CI | $p_{\text{Holm}}$ vs. Full |
| :--- | :---: | :---: | :---: |
| `No-Stage-3` (Reject-only) | 29/100 (29.0%) | `[21.0, 38.5]%` | `< 1e-4` |
| **CPS-Guard-PI (Full, 4 s, fast LLM)** | **52/100 (52.0%)** | `[42.3, 61.5]%` | reference |
| `Stage 1 + Exact AC + Plain Retry` | 71/100 (71.0%) | `[61.5, 79.0]%` | `2e-5` |
| `Exact-AC Diagnostics (No PINN)` | 75/100 (75.0%) | `[65.7, 82.5]%` | `< 1e-4` |

### Real Open-Weight LLM Validation (`results/real_llm_colab/`)

Executed in Google Colab ([notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb](notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb)) on an NVIDIA L4 GPU across three 4-bit model families (`Qwen/Qwen2.5-7B-Instruct` on IEEE 39-bus, 118-bus, and 300-bus; `Meta-Llama-3.1-8B-Instruct` and `DeepSeek-R1-Distill-Qwen-7B` on IEEE 39-bus). All runs confirm zero physical constraint violations on Stealth IPI under CPS-Guard-PI while quantifying real 7B-8B inference latencies relative to a 4 s SCADA control cycle.

---

## Repository Structure

- `src/cpsguard_pi/`: Core Stage 1/2/3 verifier (`verifier/pipeline.py`), AC power-flow solver, PINN + conformal gate, attacks, HELICS co-simulation federates, and evaluation scripts (`eval_referee_r2.py` through `eval_referee_r5.py`).
- `results/`: All raw experimental JSON outputs (`case39.json`, `case118.json`, `case300.json`, `reviewer_enrichment.json`, `referee_r2.json` through `referee_r5.json`, and `real_llm_colab/`).
- `paper_epsr/`: Complete EPSR LaTeX manuscript, figures, submission files, compliance auditor, and Overleaf ZIP.
- `notebooks/`: Google Colab notebook for real 4-bit open-weight LLM evaluation.
- `cosim_external/`: External GridPACK / GridLAB-D / HELICS co-simulation templates.
- `tests/`: Unit tests and live 3-federate HELICS co-simulation verification.

---

## Quickstart & Reproduction

```bash
# Install package and dependencies
pip install -e ".[dev,paper]"

# Run unit tests and live 3-federate HELICS co-simulation test
PYTHONPATH=src pytest -v

# Reproduce Round-5 large-scale experiments (results/referee_r5.json)
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r5 --part 1
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r5 --part 2

# Compile the EPSR manuscript, cover letter, and run EPSR compliance audit
make -C paper_epsr
```
