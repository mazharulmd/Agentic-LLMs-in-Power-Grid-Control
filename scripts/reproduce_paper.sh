#!/usr/bin/env bash
set -euo pipefail

# One-command reproduction of core benchmarks, Round-2..5 referee suites, figures, and EPSR manuscript
PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments \
    --case case39 --n-train 1200 --n-cal 600 --k-cont 5 --epochs 90 --n-trials 15 \
    --pareto --scalability --out results/case39.json

PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments \
    --case case118 --n-train 900 --n-cal 450 --k-cont 5 --epochs 80 --n-trials 12 \
    --out results/case118.json

PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r2
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r3
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r4
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r5 --part 1
PYTHONPATH=src python3 -m cpsguard_pi.eval.eval_referee_r5 --part 2

PYTHONPATH=src python3 -m cpsguard_pi.eval.plot_figures \
    --inputs results/case39.json results/case118.json --out-dir paper/figures
PYTHONPATH=src python3 -m cpsguard_pi.eval.plot_method_figures
PYTHONPATH=src python3 -m cpsguard_pi.eval.plot_graphical_abstract

make -C paper_epsr
echo "All CPS-Guard-PI results, figures, and EPSR manuscript compiled and audited."
