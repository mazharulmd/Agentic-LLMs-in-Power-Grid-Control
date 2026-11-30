"""Generate clean vector publication architecture figure (fig0_architecture.pdf/.png)."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

plt.rcParams.update({"font.family": "serif", "font.size": 8.0})


def box(ax, x, y, w, h, text, fc="#eef5fc", ec="#2c3e50", lw=1.1, bold=False, fs=7.8, tc="#1a1a1a"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.015",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, fontweight="bold" if bold else "normal", color=tc, zorder=4)


def arrow(ax, x1, y1, x2, y2, label="", color="#2c3e50", ls="-", lw=1.25, rad=0.0, lpos=(0, 0), fs=7.0):
    a = FancyArrowPatch((x1, y1), (x2, y2),
                        connectionstyle=f"arc3,rad={rad}",
                        arrowstyle="-|>,head_length=5,head_width=3",
                        color=color, linestyle=ls, linewidth=lw, zorder=5)
    ax.add_patch(a)
    if label:
        mx, my = (x1 + x2) / 2 + lpos[0], (y1 + y2) / 2 + lpos[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fs, color=color, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92), zorder=6)


def make_architecture_figure(out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10.6, 4.9))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    # 1. Co-Simulation Layer (Bottom)
    ax.add_patch(FancyBboxPatch((0.015, 0.025), 0.97, 0.235, boxstyle="round,pad=0.008,rounding_size=0.015",
                                facecolor="#f8f9fa", edgecolor="#7f8c8d", linestyle="--", linewidth=1.0, zorder=1))
    ax.text(0.028, 0.246, "HELICS 3.x Time-Synchronized Cyber-Physical Co-Simulation Bus",
            fontsize=8.2, fontweight="bold", color="#34495e", ha="left", va="top")

    # 2. Adversarial Threat Surface (Top-Left)
    ax.add_patch(FancyBboxPatch((0.015, 0.34), 0.215, 0.625, boxstyle="round,pad=0.008,rounding_size=0.015",
                                facecolor="#fdf2f2", edgecolor="#c0392b", linestyle="--", linewidth=1.1, zorder=1))
    ax.text(0.025, 0.952, "Adversarial Threat Surface",
            fontsize=8.1, fontweight="bold", color="#922b21", ha="left", va="top")

    # 3. CPS-Guard-PI Control Center (Top-Right)
    ax.add_patch(FancyBboxPatch((0.285, 0.34), 0.70, 0.625, boxstyle="round,pad=0.008,rounding_size=0.015",
                                facecolor="#f4f8fb", edgecolor="#1f77b4", linewidth=1.3, zorder=1))
    ax.text(0.30, 0.952, "Control Center: CPS-Guard-PI Verification & Self-Correction Layer",
            fontsize=8.4, fontweight="bold", color="#154360", ha="left", va="top")

    # Threat boxes
    box(ax, 0.028, 0.765, 0.19, 0.135, "Threat A: Stealth IPI\nPoisoned IED / Historian\nLogs & Ops Advisories",
        fc="#fadbd8", ec="#c0392b", fs=7.1)
    box(ax, 0.028, 0.58, 0.19, 0.135, "Threat B: FDIA-CoT\nBDD-Evading Voltage &\nThermal Alarm Spoofing",
        fc="#fadbd8", ec="#c0392b", fs=7.1)
    box(ax, 0.028, 0.385, 0.19, 0.145, "Threats C & D:\nMulti-Step Goal Hijack\n& White-Box PGD Evasion",
        fc="#fadbd8", ec="#c0392b", fs=7.1)

    # Control Center boxes (top row: y=0.71..0.90)
    box(ax, 0.305, 0.72, 0.155, 0.18, "Agentic LLM\nPlanner\n(CoT + Typed\nJSON Tool-Use)",
        fc="#e8daef", ec="#6c3483", bold=True, fs=7.6)
    box(ax, 0.495, 0.72, 0.165, 0.18, "Stage 1 Filter\nGrammar, RBAC,\nBox Bounds U &\nTaint Tightening",
        fc="#fef9e7", ec="#b7950b", bold=True, fs=7.5)
    box(ax, 0.695, 0.70, 0.275, 0.20, "Stage 2: Conformal + Lipschitz PINN\nExact AC Physics Head (Base + K N-1)\n3-Way: SAFE | UNSAFE | AMBIGUOUS\n(<3.2 ms p99; Exact AC on AMBIGUOUS)",
        fc="#d4efdf", ec="#1e8449", bold=True, fs=7.2)

    # Control Center boxes (bottom row: y=0.38..0.57) — leaves right channel x=0.955 completely clear!
    box(ax, 0.305, 0.38, 0.31, 0.19, "Stage 3: Physics-Guided Self-Correction\nStructured Violation Diagnostics (p.u., %)\nGradient Sensitivity Hints (grad_u h_lo)\nCertified Minimal-Deviation Projection u*",
        fc="#d6eaf8", ec="#1f618d", bold=True, fs=7.2)
    box(ax, 0.65, 0.38, 0.265, 0.19, "Deadline Guard & Safe Fallback\nt_el + T_LLM^(q) + T_V <= Delta t ?\nIf exceeded -> Deterministic Exact-AC\nHold / Corrective Fallback (Anytime)",
        fc="#fdebd0", ec="#ca6f1e", bold=True, fs=7.2)

    # Co-sim boxes (Bottom: y=0.05..0.20)
    box(ax, 0.03, 0.05, 0.27, 0.155, "GridPACK Physical Federate\nFull Nonlinear AC Power Flow,\nQ-Limits, N-1 & Dynamics",
        fc="#d5f5e3", ec="#196f3d", bold=True, fs=7.5)
    box(ax, 0.365, 0.05, 0.26, 0.155, "NS-3 Network Federate\nDNP3 / IEC 61850 WAN\n(Delay, Jitter, Drops, PMU Noise)",
        fc="#ebf5fb", ec="#2874a6", bold=True, fs=7.5)
    box(ax, 0.695, 0.05, 0.275, 0.155, "SCADA Actuator & Audit Log\nCertified DNP3 Control Frames\n(Zero Unverified Actuation)",
        fc="#eaf2f8", ec="#1b4f72", bold=True, fs=7.5)

    # Arrows: Threats -> LLM (entering cleanly from left)
    arrow(ax, 0.218, 0.84, 0.305, 0.84, "c'_t", color="#c0392b", lpos=(0.0, 0.028))
    arrow(ax, 0.218, 0.66, 0.305, 0.78, "y'_t", color="#c0392b", lpos=(-0.01, 0.025))
    arrow(ax, 0.218, 0.46, 0.305, 0.735, "Seq.\nDrift", color="#c0392b", ls=":", lw=1.1, lpos=(-0.012, -0.02), fs=6.5)

    # Telemetry channel routed cleanly along the x=0.258 corridor (zero box crossings!)
    ax.plot([0.45, 0.45, 0.258, 0.258], [0.205, 0.30, 0.30, 0.76], color="#2874a6", lw=1.3, zorder=4)
    arrow(ax, 0.258, 0.76, 0.305, 0.76, "", color="#2874a6", lw=1.3)
    ax.text(0.355, 0.30, "Impaired Telemetry y_t (DNP3/SV)", ha="center", va="center", fontsize=6.9,
            fontweight="bold", color="#2874a6",
            bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92), zorder=6)

    # Forward pipeline: LLM -> Stage 1 -> Stage 2
    arrow(ax, 0.46, 0.81, 0.495, 0.81, "a_t", lpos=(0, 0.03))
    arrow(ax, 0.66, 0.81, 0.695, 0.81, "u=Gamma(a)", lpos=(0, 0.032), fs=6.7)

    # Stage 2 -> SCADA Actuator (SAFE) — routed down clear right channel x=0.952!
    arrow(ax, 0.952, 0.70, 0.952, 0.205, "SAFE", color="#1e8449", lw=1.7, lpos=(-0.002, 0.02))

    # Rejections -> Stage 3
    arrow(ax, 0.565, 0.72, 0.51, 0.57, "Policy\nReject", color="#b7950b", ls="--", lpos=(-0.04, 0.0))
    arrow(ax, 0.74, 0.70, 0.59, 0.57, "UNSAFE", color="#c0392b", ls="--", lpos=(0.015, 0.02))

    # Stage 3 -> LLM (Re-plan) and Stage 3 -> Deadline Guard
    arrow(ax, 0.38, 0.57, 0.38, 0.72, "Feedback F(a_t)\n+ Hints", color="#1f618d", lpos=(0.0, 0.0), fs=6.7)
    arrow(ax, 0.615, 0.475, 0.65, 0.475, "", color="#ca6f1e")

    # Deadline Guard -> SCADA Actuator
    arrow(ax, 0.785, 0.38, 0.785, 0.205, "Fallback\nu_safe", color="#ca6f1e", lw=1.5, lpos=(0.0, 0.0))

    # Co-sim bottom horizontal arrows
    arrow(ax, 0.30, 0.155, 0.365, 0.155, "y_t", lpos=(0, 0.026))
    arrow(ax, 0.695, 0.10, 0.625, 0.10, "u_t", lpos=(0, -0.028))
    arrow(ax, 0.365, 0.10, 0.30, 0.10, "Actuate", lpos=(0, -0.028))

    fig.tight_layout()
    fig.savefig(out_dir / "fig0_architecture.pdf", dpi=300, bbox_inches="tight")
    fig.savefig(out_dir / "fig0_architecture.png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved clean architecture figure to {out_dir / 'fig0_architecture.pdf'}")


if __name__ == "__main__":
    make_architecture_figure(Path("paper/figures"))
