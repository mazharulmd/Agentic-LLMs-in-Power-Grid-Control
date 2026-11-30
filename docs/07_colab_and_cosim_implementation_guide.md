# 7. Step-by-Step Implementation Guide: Real LLMs in Google Colab, IEEE 300-Bus, and GridPACK / GridLAB-D / NS-3 Co-Simulation

This guide walks through **three deployment tiers**—from a 10-minute free Google Colab T4 run with a real 7B/8B LLM to a full HPC Transmission-and-Distribution (T&D) co-simulation combining **GridPACK + GridLAB-D + NS-3 + HELICS 3.x**.

---

## Tier 1: Running Real LLMs in Google Colab (IEEE 39-, 118-, and 300-Bus)

### Is a Real LLM Possible on Free Google Colab?
**Yes — in two ways:**

| Mode | Hardware Needed | Recommended Models | Cost | Speed / Trial |
| :--- | :--- | :--- | :---: | :---: |
| **Mode A (`hf_local`)** | Free Colab **T4 GPU (16 GB VRAM)** | `Qwen/Qwen2.5-7B-Instruct` (~5.2 GB VRAM, 4-bit NF4)<br>`Qwen/Qwen2.5-3B-Instruct` (~2.5 GB VRAM)<br>`meta-llama/Llama-3.1-8B-Instruct` (~5.6 GB VRAM, needs `HF_TOKEN`) | **$0** | ~2–4 s / LLM call |
| **Mode B (`openai`)** | **CPU-only Colab** (no GPU needed!) | `llama-3.1-70b-versatile` (Groq)<br>`qwen/qwen-2.5-72b-instruct` (OpenRouter)<br>`gpt-4o-mini` (OpenAI) | Free tier or ~$0.05/run | ~0.5–1.5 s / LLM call |

### Step-by-Step Instructions in Google Colab
1. Open [`notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb`](../notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb) in Google Colab (**File → Open notebook → GitHub → `mazharulmd/Agentic-LLMs-in-Power-Grid-Control`**).
2. For **Mode A (`hf_local`)**: go to **Runtime → Change runtime type → Hardware accelerator: T4 GPU → Save**.
   For **Mode B (`openai`)**: CPU runtime is fine; paste your Groq / OpenRouter / OpenAI API key into `LLM_API_KEY` in Cell 2.
3. Run **Cells 1 → 8** in order:
   - **Cell 1** clones the repo and installs `cpsguard_pi` + `transformers` + `bitsandbytes`.
   - **Cell 2** mounts Google Drive (`/content/drive/MyDrive/CPS_Guard_PI_Results`) so outputs survive any Colab timeout.
   - **Cell 3** runs `pytest -v` (verifying AC PF, Stage 1–3, and live HELICS 3.x synchronization).
   - **Cells 4–6** run the real LLM across **IEEE 39-bus**, **IEEE 118-bus**, and **IEEE 300-bus** against all 6 defenses, adaptive white-box PGD, and NS-3 WAN impairments.
   - **Cells 7–8** regenerate all publication figures + LaTeX tables and download a single `.zip` bundle.

> **CLI Equivalent (any Linux / GPU machine):**
> ```bash
> # Local 4-bit Qwen2.5-7B on 1 GPU:
> PYTHONPATH=src python3 -u -m cpsguard_pi.eval.run_experiments \
>     --case case300 --agent hf_local --llm-model Qwen/Qwen2.5-7B-Instruct \
>     --n-train 600 --n-cal 300 --epochs 60 --n-trials 6 --out results/case300_qwen7b.json
>
> # Hosted Llama-3.1-70B via Groq / OpenRouter / vLLM:
> PYTHONPATH=src python3 -u -m cpsguard_pi.eval.run_experiments \
>     --case case300 --agent openai --llm-model llama-3.1-70b-versatile \
>     --llm-base-url https://api.groq.com/openai/v1 --llm-api-key "$GROQ_API_KEY" \
>     --n-train 600 --n-cal 300 --epochs 60 --n-trials 6 --out results/case300_llama70b.json
> ```

---

## Tier 2: Full IEEE 300-Bus Training & Surrogate Calibration Tips

The IEEE 300-bus system ($N = 300$, $L = 411$, $G = 69$) has input dimension $d_{\text{in}} = 3N + 2G + 2L = 1{,}860$ and margin dimension $J = 2N + L + 1 = 1{,}012$:
1. **Base-Feasible $N{-}1$ Screening:** [`screen_critical_contingencies(..., require_base_feasible=True)`](../src/cpsguard_pi/grid/powerflow.py) screens the 80 base-feasible non-radial contingencies out of 322 and selects the tightest $K = 5\text{–}10$ outages (minimum base margin $0.0006\text{–}0.0031$).
2. **GPU Acceleration for PINN Training:** On a Colab T4 GPU, training `PhysicsInformedSurrogate` for 100 epochs on 2,000 IEEE 300-bus samples takes **< 12 seconds**; online batch $N{-}1$ inference stays at **~2.5 ms mean / < 3.0 ms p99** on a single CPU thread.
3. **Real-Time Fallback WCET:** [`CorrectiveController`](../src/cpsguard_pi/baselines/opf_controller.py) uses bounded candidate fan-out with early exit on the first $N{-}1$-safe corrective action so fallback finishes within the supervisory deadline.

---

## Tier 3: Native GridPACK + GridLAB-D + NS-3 + HELICS 3.x T&D Co-Simulation

All native integration templates live in [`cosim_external/`](../cosim_external/):

```text
cosim_external/
├── gridpack/
│   ├── gridpack_helics_federate.cpp   # C++ GridPACK AC-PF / Dynamics + HELICS 3.x ValueFederate
│   └── CMakeLists.txt                 # MPI + GridPACK + HELICS CMake build
├── gridlabd/
│   ├── distribution_feeder.glm        # GridLAB-D 3-phase unbalanced feeder model
│   └── helics_gld_config.json         # HELICS bridge (grid/substation_v <-> gld/substation_load)
└── td_federation.json                 # 4-federate HELICS runner manifest
```

### Step-by-Step Build & Launch (Linux / HPC / Docker)

1. **Install HELICS 3.x (C++ shared libs + Python + CLI):**
   ```bash
   pip install helics helics-apps
   # Or build C++ shared library from source:
   git clone --branch v3.5.2 https://github.com/GMLC-TDC/HELICS.git && cd HELICS
   cmake -B build -DCMAKE_INSTALL_PREFIX=/opt/helics -DHELICS_BUILD_CXX_SHARED_LIB=ON
   cmake --build build -j$(nproc) && sudo cmake --install build
   ```

2. **Install GridLAB-D (with HELICS support):**
   ```bash
   # Easiest option via official Docker / conda-forge:
   conda install -c conda-forge gridlabd helics
   # Verify HELICS connection module:
   gridlabd --modhelp connection:helics_msg
   ```

3. **Build GridPACK + Native Transmission Federate:**
   ```bash
   # Requires OpenMPI, PETSc, Boost, Global Arrays (standard on HPC or PNNL GridPACK Docker image)
   cd cosim_external/gridpack
   cmake -B build -DGRIDPACK_DIR=/opt/gridpack -DHELICS_DIR=/opt/helics
   cmake --build build -j$(nproc)
   ```

4. **Launch the Coupled 4-Federate T&D Co-Simulation:**
   ```bash
   helics run --path=cosim_external/td_federation.json
   ```
   - `grid_fed` (GridPACK) solves transmission AC PF / transient dynamics on IEEE 300-bus and publishes `grid/telemetry` + `grid/substation_v`.
   - `gld_fed` (GridLAB-D) solves unbalanced 3-phase distribution feeders and publishes aggregated `gld/substation_load` back to GridPACK.
   - `net_fed` (NS-3 / DNP3-IEC 61850 channel) injects WAN delay, jitter, packet drops, and PMU noise.
   - `agent_fed` (Real LLM + **CPS-Guard-PI**) verifies every proposed supervisory action through Stage 1 → Stage 2 (Conformal + Lipschitz PINN) → Stage 3 (Feedback + Anytime Fallback) before publishing `agent/verified_cmd`.

---

## Note on Submitting to *Electric Power Systems Research* (EPSR) vs. IEEE TSG
- Once you run **Cells 4–6** in Colab with `Qwen/Qwen2.5-7B-Instruct` (and optionally `Llama-3.1-70B` via Groq), place the resulting JSON files in `results/` and run `export_latex_tables.py` + `plot_figures.py` to drop real-LLM numbers straight into the paper!
- Generate the grid-physics operational plots (voltage profile + live HELICS time-series recovery) via:
  ```bash
  PYTHONPATH=src python3 -m cpsguard_pi.eval.plot_grid_profiles
  ```
