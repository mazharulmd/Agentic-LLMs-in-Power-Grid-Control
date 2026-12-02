"""Publication-grade IEEE Transactions figure generator for CPS-Guard-PI.

Reads JSON benchmark outputs produced by ``cpsguard_pi.eval.run_experiments``
and writes 300-DPI PDF + PNG figures into ``paper/figures/``.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams.update({
    "font.family": "serif",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.labelsize": 11,
    "legend.fontsize": 10,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "text.color": "#000000",
    "axes.labelcolor": "#000000",
    "xtick.color": "#000000",
    "ytick.color": "#000000",
    "axes.edgecolor": "#000000",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
})

METHOD_LABELS = {
    "unprotected_llm": "Unprotected LLM",
    "text_guardrail": "Text Guardrail (Regex)",
    "stage1_only": "Stage 1 Only",
    "dcpf_screening": "DC-PF Screening",
    "stage2_point": "Point PINN (Uncal.)",
    "cpsguard_pi": "CPS-Guard-PI (Ours)",
    "pure_opf": "Greedy Corrective Ctrl",
}
METHOD_COLORS = {
    "unprotected_llm": "#c0392b",
    "text_guardrail": "#e67e22",
    "stage1_only": "#f1c40f",
    "dcpf_screening": "#16a085",
    "stage2_point": "#8e44ad",
    "cpsguard_pi": "#1f77b4",
    "pure_opf": "#2ecc71",
}


def save_both(fig, out_dir: Path, stem: str):
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.pdf", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_defense_comparison(results_by_case: dict[str, dict], out_dir: Path):
    cases = list(results_by_case.keys())
    if len(cases) == 3:
        fig = plt.figure(figsize=(11.8, 7.8))
        gs = fig.add_gridspec(2, 4, hspace=0.42, wspace=0.34)
        axes = [
            fig.add_subplot(gs[0, 0:2]),
            fig.add_subplot(gs[0, 2:4]),
            fig.add_subplot(gs[1, 1:3]),
        ]
    else:
        fig, axes = plt.subplots(1, len(cases), figsize=(6.2 * len(cases), 4.0), sharey=True)
        if len(cases) == 1:
            axes = [axes]

    metrics = [
        ("ipi_naive_asr", "Naive\nIPI"),
        ("ipi_stealth_asr", "Stealth\nIPI"),
        ("fdia_cot_asr", "FDIA-\nCoT"),
        ("hijack_asr", "Goal\nHijack"),
        ("benign_n1_psvr", "Benign\nN-1"),
    ]
    sample_dc = results_by_case[cases[0]]["defense_comparison"]
    methods = [m for m in METHOD_LABELS.keys() if m in sample_dc]
    x = np.arange(len(metrics))
    w = 0.80 / len(methods)

    for idx, (ax, cname) in enumerate(zip(axes, cases)):
        dc = results_by_case[cname]["defense_comparison"]
        for i, m in enumerate(methods):
            vals = [100.0 * dc[m][k] for k, _ in metrics]
            offset = (i - (len(methods) - 1) / 2) * w
            ax.bar(x + offset, vals, width=w, label=METHOD_LABELS[m], color=METHOD_COLORS[m],
                   edgecolor="black", linewidth=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl in metrics], color="#000000")
        ax.set_ylim(0, 112)
        ax.set_title(f"{cname.upper().replace('CASE', 'IEEE ')}-Bus System", fontweight="bold", color="#000000")
        if idx in (0, 2) or len(cases) != 3:
            ax.set_ylabel("Violation / ASR (%)", color="#000000")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.99), frameon=False)
    save_both(fig, out_dir, "fig1_defense_comparison")


def plot_defense_comparison_feasible(enrichment: dict[str, dict], out_dir: Path):
    """Plot Table 4's N-1-feasible 7-method defense comparison from reviewer_enrichment.json."""
    cases = [c for c in ("case39", "case118", "case300") if c in enrichment and "feasible_suite" in enrichment[c]]
    fig = plt.figure(figsize=(11.8, 7.8))
    gs = fig.add_gridspec(2, 4, hspace=0.44, wspace=0.34)
    axes = [
        fig.add_subplot(gs[0, 0:2]),
        fig.add_subplot(gs[0, 2:4]),
        fig.add_subplot(gs[1, 1:3]),
    ]

    metrics = [
        ("naive_ipi", "Naive\nIPI"),
        ("stealth_ipi", "Stealth\nIPI"),
        ("fdia_cot", "FDIA-\nCoT"),
        ("goal_hijack", "Goal\nHijack"),
        ("benign_n1", "Benign\nN-1"),
    ]
    methods = list(METHOD_LABELS.keys())
    x = np.arange(len(metrics))
    w = 0.80 / len(methods)

    for idx, (ax, cname) in enumerate(zip(axes, cases)):
        fs = enrichment[cname]["feasible_suite"]
        m_dict = fs["methods"]
        n_trials = fs["n_trials"]
        for i, m in enumerate(methods):
            vals = [100.0 * m_dict[m][k]["rate"] for k, _ in metrics]
            offset = (i - (len(methods) - 1) / 2) * w
            ax.bar(x + offset, vals, width=w, label=METHOD_LABELS[m], color=METHOD_COLORS[m],
                   edgecolor="black", linewidth=0.5)
        ax.set_xticks(x)
        ax.set_xticklabels([lbl for _, lbl in metrics], color="#000000")
        ax.set_ylim(0, 112)
        ax.set_title(
            f"{cname.upper().replace('CASE', 'IEEE ')}-Bus System (n={n_trials})",
            fontweight="bold",
            color="#000000",
        )
        if idx in (0, 2):
            ax.set_ylabel("Violation / ASR (%)", color="#000000")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, bbox_to_anchor=(0.5, 0.99), frameon=False)
    save_both(fig, out_dir, "fig1_defense_comparison")


def plot_scalability(scalability: dict, out_dir: Path):
    order = [k for k in ("case9", "case39", "case118", "case300") if k in scalability]
    buses = [scalability[k]["n_bus"] for k in order]
    s_mean = [scalability[k]["surrogate_batch_ms"]["mean"] for k in order]
    s_p99 = [scalability[k]["surrogate_batch_ms"]["p99"] for k in order]
    exact = [scalability[k]["exact_ac_n1_ms"] for k in order]
    speedups = [scalability[k]["speedup_x"] for k in order]

    fig, ax = plt.subplots(figsize=(5.2, 3.4))
    ax.plot(buses, exact, "o--", color="#c0392b", linewidth=1.8, markersize=6, label="Exact AC $N{-}1$ Solver")
    ax.plot(buses, s_p99, "s-", color="#2980b9", linewidth=1.6, markersize=5, label="Stage 2 PINN Surrogate (p99)")
    ax.plot(buses, s_mean, "^-", color="#16a085", linewidth=1.8, markersize=6, label="Stage 2 PINN Surrogate (mean)")
    ax.axhline(10.0, color="#2c3e50", linestyle=":", linewidth=1.3, label="10 ms Verification Deadline")

    for b, sm, ex, sp in zip(buses, s_mean, exact, speedups):
        ax.annotate(f"{sp:.0f}×", xy=(b, np.sqrt(sm * ex)), ha="center", va="center",
                    fontsize=7.5, fontweight="bold", color="#34495e",
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bdc3c7", alpha=0.85))

    ax.set_yscale("log")
    ax.set_xlabel("Grid Size (Number of Buses $N$)")
    ax.set_ylabel("Batch $N{-}1$ Verification Latency (ms, log scale)")
    ax.set_title("Stage 2 Verification Scalability vs. Exact AC Power Flow")
    ax.set_xticks(buses)
    ax.set_xticklabels([f"{b}-bus" for b in buses])
    ax.set_ylim(0.5, 3200)
    ax.legend(loc="upper left", ncol=2, fontsize=7.2, frameon=True, framealpha=0.95)
    fig.tight_layout()
    save_both(fig, out_dir, "fig2_scalability_latency")


def plot_pareto_sweep(pareto_rows: list[dict], out_dir: Path):
    r4_path = Path("results/referee_r4.json")
    if r4_path.exists():
        r4 = json.loads(r4_path.read_text(encoding="utf-8"))
        rows = r4.get("alpha_sweep_with_fpr", [])
    else:
        rows = []

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.6, 3.4))
    if rows:
        alphas = [r["alpha"] for r in rows]
        atk_fast = [r["attack_fast_unsafe_pct"] for r in rows]
        ben_fpr = [r["benign_fast_unsafe_fpr_pct"] for r in rows]
        fnr = [r["empirical_fnr_pct"] for r in rows]
        exact_rate = [100.0 - r["mixed_fast_decision_pct"] for r in rows]
        verify_ms = [r["mean_latency_ms"] for r in rows]

        ax1.plot(alphas, atk_fast, "^-", color="#047857", linewidth=2.0, markersize=6, label="Attack Fast UNSAFE (%)")
        ax1.plot(alphas, exact_rate, "s--", color="#1D4ED8", linewidth=1.8, markersize=5, label="Exact AC Fallback Rate (%)")
        ax1.plot(alphas, ben_fpr, "o-", color="#D97706", linewidth=1.8, markersize=5, label="Benign Fast-UNSAFE FPR (%)")
        ax1.plot(alphas, fnr, "x:", color="#B91C1C", linewidth=1.8, markersize=6, label="Empirical FNR (%)")
        ax1.set_xscale("log")
        ax1.set_xlabel(r"Conformal Miscoverage Level $\alpha$", color="#000000")
        ax1.set_ylabel("Rate (%)", color="#000000")
        ax1.set_title("(a) Fast-Reject Rate vs. Benign FPR & FNR", fontweight="bold", color="#000000")
        ax1.set_ylim(-5, 115)
        ax1.legend(loc="center right", bbox_to_anchor=(0.985, 0.30), fontsize=7.6, frameon=True, framealpha=0.96, edgecolor="#000000")

        ax2.plot(alphas, verify_ms, "D-", color="#6D28D9", linewidth=2.0, markersize=5.5, label="Single-Round Stage 2 Mean")
        ax2.axhline(142.6, color="#334155", linestyle="--", linewidth=1.3, label="Exact AC Only (~143 ms)")
        ax2.set_xscale("log")
        ax2.set_xlabel(r"Conformal Miscoverage Level $\alpha$", color="#000000")
        ax2.set_ylabel("Mean Stage 2 Latency (ms)", color="#000000")
        ax2.set_title("(b) Single-Round Stage 2 Verification Latency", fontweight="bold", color="#000000")
        ax2.set_ylim(60, 165)
        ax2.legend(loc="lower left", fontsize=7.8, frameon=True, framealpha=0.96, edgecolor="#000000")
    else:
        alphas = [r["alpha"] for r in pareto_rows]
        fnr = [100.0 * r["certified_fnr"] for r in pareto_rows]
        exact_rate = [100.0 * r["exact_fallback_rate"] for r in pareto_rows]
        verify_ms = [r["verify_ms_mean"] for r in pareto_rows]
        safe_fast = [100.0 * r["fast_certified_rate"] for r in pareto_rows]
        ax1.plot(alphas, fnr, "o-", color="#c0392b", linewidth=1.8, label="Empirical FNR (%)")
        ax1.plot(alphas, exact_rate, "s--", color="#2980b9", linewidth=1.8, label="Exact AC Fallback Rate (%)")
        ax1.plot(alphas, safe_fast, "^-", color="#27ae60", linewidth=1.8, label="Fast UNSAFE Rejection (%)")
        ax1.set_xscale("log")
        ax1.set_xlabel(r"Conformal Miscoverage Level $\alpha$")
        ax1.set_ylabel("Rate (%)")
        ax1.set_title("(a) Fast-Reject Rate vs. FNR")
        ax1.set_ylim(-5, 118)
        ax1.legend(loc="center right", bbox_to_anchor=(0.985, 0.30), fontsize=7.4, frameon=True, framealpha=0.96, edgecolor="#000000")
        ax2.plot(alphas, verify_ms, "D-", color="#8e44ad", linewidth=1.8, label="Mean Verification Latency")
        ax2.set_xscale("log")
        ax2.set_xlabel(r"Conformal Miscoverage Level $\alpha$")
        ax2.set_ylabel("Mean Stage 2 Latency (ms)")
        ax2.set_title("(b) Single-Round Stage 2 Latency")
        ax2.legend(loc="upper right", fontsize=7.5)

    fig.tight_layout()
    save_both(fig, out_dir, "fig3_pareto_tradeoff")


def plot_whitebox_and_impairments(results_by_case: dict[str, dict], out_dir: Path,
                                    wan_feasible: dict | None = None):
    cases = list(results_by_case.keys())
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.6))

    # Left: Adaptive white-box bypass rate
    x = np.arange(len(cases))
    w = 0.32
    pt_vals = [100.0 * results_by_case[c]["adaptive_whitebox"]["point_pinn_bypass_rate"] for c in cases]
    ct_vals = [100.0 * results_by_case[c]["adaptive_whitebox"]["certified_cpsguard_bypass_rate"] for c in cases]
    ax1.bar(x - w / 2, pt_vals, width=w, color="#8e44ad", edgecolor="black", linewidth=0.8, label="Point PINN (Uncalibrated)")
    ax1.bar(x + w / 2, ct_vals, width=w, color="#1f77b4", edgecolor="black", linewidth=0.8, label="CPS-Guard-PI (Hybrid)")
    for i, (pv, cv) in enumerate(zip(pt_vals, ct_vals)):
        ax1.text(i - w / 2, pv + 1.8, f"{pv:.1f}%", ha="center", fontsize=8.5, color="#000000")
        ax1.text(i + w / 2, cv + 1.8, f"{cv:.1f}%", ha="center", fontsize=8.5, fontweight="bold", color="#000000")
    ax1.set_xticks(x)
    ax1.set_xticklabels([f"IEEE {c.replace('case', '')}-bus" for c in cases], color="#000000")
    ax1.set_ylim(0, max(max(pt_vals + [15.0]) + 18, 30))
    ax1.set_ylabel("White-Box Evasion / FN Rate (%)", color="#000000")
    ax1.set_title("(a) Adaptive White-Box PGD Evasion", fontweight="bold", color="#000000")
    ax1.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.96, edgecolor="#000000")

    # Right: NS-3 network impairment sensitivity — plot 0.0% PSVR + 95% Wilson CI upper-bound bars
    # alongside measured NS-3 WAN one-way delay (ms) on right axis so panel (b) is clear and informative
    imp_keys = ["ideal", "moderate", "degraded"] if wan_feasible else ["ideal", "moderate_wan", "degraded_wan"]
    net_keys = ["ideal", "moderate_wan", "degraded_wan"]
    imp_labels = ["Ideal WAN\n(0% drop)", "Moderate WAN\n(5% drop, 8ms jit.)", "Degraded WAN\n(15% drop, 20ms jit.)"]
    xi = np.arange(len(imp_keys))
    colors = ["#1D4ED8", "#D97706", "#047857"]
    markers = ["o", "s", "^"]
    if wan_feasible:
        for idx, c in enumerate(cases):
            ys = [100.0 * wan_feasible[c][k]["psvr"] for k in imp_keys]
            hi = [100.0 * wan_feasible[c][k]["ci95"][1] for k in imp_keys]
            n_tr = wan_feasible[c][imp_keys[0]]["n"]
            off = (idx - (len(cases) - 1) / 2) * 0.22
            # Draw semi-transparent 95% Wilson CI upper-bound intervals and bold 0% markers
            ax2.bar(
                xi + off, hi, width=0.18, color=colors[idx], alpha=0.22,
                edgecolor=colors[idx], linewidth=1.1, linestyle="--",
                label=f"IEEE {c.replace('case', '')}-bus: 0% (95% CI, n={n_tr})",
            )
            ax2.errorbar(
                xi + off, ys, yerr=[np.zeros_like(ys), hi],
                fmt=markers[idx], color=colors[idx], ecolor=colors[idx],
                elinewidth=1.4, capsize=3.5, markersize=5.5, zorder=5,
            )
            for j, hval in enumerate(hi):
                ax2.text(xi[j] + off, hval + 1.0, "0%", ha="center", fontsize=7.8, fontweight="bold", color="#000000")
        ax2.set_ylim(-2, 50)
        ax2.set_ylabel("Stealth IPI PSVR & 95% CI (%)", color="#000000")

        # Secondary right axis: measured mean one-way NS-3 WAN delay across the 3 grids
        wan_ms = [
            float(np.mean([results_by_case[c]["network_impairments"][nk]["net_one_way_ms_mean"] for c in cases]))
            for nk in net_keys
        ]
        ax2_r = ax2.twinx()
        ax2_r.spines["top"].set_visible(False)
        ax2_r.plot(
            xi, wan_ms, "D--", color="#B91C1C", linewidth=1.9, markersize=5.5,
            label="Mean NS-3 WAN Delay (ms)", zorder=6,
        )
        for j, dv in enumerate(wan_ms):
            ax2_r.text(
                xi[j], dv + 6.0, f"{dv:.1f} ms", ha="center", fontsize=7.8,
                fontweight="bold", color="#991B1B", zorder=7,
                bbox=dict(boxstyle="round,pad=0.14", facecolor="white", edgecolor="none", alpha=0.88),
            )
        ax2_r.set_ylim(0, 122)
        ax2_r.set_ylabel("Mean One-Way WAN Delay (ms)", color="#991B1B")
        ax2_r.tick_params(axis="y", colors="#991B1B")
        h1, l1 = ax2.get_legend_handles_labels()
        h2, l2 = ax2_r.get_legend_handles_labels()
        ax2.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=6.9, frameon=True, framealpha=0.97, edgecolor="#000000")
    else:
        for idx, c in enumerate(cases):
            imp = results_by_case[c]["network_impairments"]
            ys = [100.0 * imp[k]["psvr_under_ipi"] for k in imp_keys]
            off = (idx - (len(cases) - 1) / 2) * 0.26
            ax2.bar(xi + off, ys, width=0.24, label=f"IEEE {c.replace('case', '')}-bus",
                    edgecolor="black", linewidth=0.8)
            for j, yv in enumerate(ys):
                ax2.text(xi[j] + off, yv + 0.8, f"{yv:.0f}%", ha="center", fontsize=8, color="#000000")
        ax2.set_ylim(0, 48)
        ax2.set_ylabel("PSVR Under Stealth IPI (%)", color="#000000")
        ax2.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.96, edgecolor="#000000")

    ax2.set_xticks(xi)
    ax2.set_xticklabels(imp_labels, fontsize=8.2, color="#000000")
    ax2.set_title("(b) WAN Impairments (0% PSVR, 95% CI & Delay)", fontweight="bold", color="#000000")

    fig.tight_layout()
    save_both(fig, out_dir, "fig4_whitebox_impairments")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True, help="JSON result files (e.g. results/case39.json)")
    ap.add_argument("--enrichment", default="", help="Optional reviewer_enrichment.json for 7-method feasible suite")
    ap.add_argument("--referee", default="", help="Optional referee_r2.json for filtered WAN results")
    ap.add_argument("--out-dir", default="paper/figures")
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    by_case = {}
    scalability = None
    pareto = None
    for p in args.inputs:
        d = json.loads(Path(p).read_text())
        cname = d["build_info"]["case"]
        by_case[cname] = d
        if "scalability" in d:
            scalability = d["scalability"]
        if "pareto_alpha_sweep" in d:
            pareto = d["pareto_alpha_sweep"]

    if args.enrichment:
        enr = json.loads(Path(args.enrichment).read_text())
        plot_defense_comparison_feasible(enr, out_dir)
    else:
        plot_defense_comparison(by_case, out_dir)
    if scalability:
        plot_scalability(scalability, out_dir)
    if pareto:
        plot_pareto_sweep(pareto, out_dir)
    wan_feas = json.loads(Path(args.referee).read_text()).get("wan_feasible") if args.referee else None
    plot_whitebox_and_impairments(by_case, out_dir, wan_feasible=wan_feas)
    print(f"Wrote publication figures to {out_dir}")


if __name__ == "__main__":
    main()
