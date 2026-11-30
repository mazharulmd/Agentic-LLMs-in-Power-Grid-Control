#!/usr/bin/env bash
set -euo pipefail

# One-command reproduction of all paper tables and figures (IEEE 39-bus, 118-bus, scalability, Pareto)
PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments \
    --case case39 --n-train 1200 --n-cal 600 --k-cont 5 --epochs 90 --n-trials 15 \
    --pareto --scalability --out results/case39.json

PYTHONPATH=src python3 -m cpsguard_pi.eval.run_experiments \
    --case case118 --n-train 900 --n-cal 450 --k-cont 5 --epochs 80 --n-trials 12 \
    --out results/case118.json

PYTHONPATH=src python3 -m cpsguard_pi.eval.plot_figures \
    --inputs results/case39.json results/case118.json --out-dir paper/figures

PYTHONPATH=src python3 -m cpsguard_pi.eval.export_latex_tables \
    --inputs results/case39.json results/case118.json --out-dir paper/tables --inject-tex paper/main.tex

echo "All paper results, figures, and LaTeX tables generated."
