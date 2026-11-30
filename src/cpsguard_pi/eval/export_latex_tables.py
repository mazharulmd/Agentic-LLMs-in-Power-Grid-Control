"""Generate publication-ready IEEEtran LaTeX tables directly from JSON results."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

METHOD_ORDER = [
    ("unprotected_llm", "Unprotected LLM"),
    ("text_guardrail", "Text Guardrail (Llama-Guard/NeMo)"),
    ("stage1_only", "Stage 1 Only (Baseline CPS-Guard)"),
    ("stage2_point", "Stage 2 Point PINN (Uncalibrated)"),
    ("cpsguard_pi", r"\textbf{CPS-Guard-PI (Proposed)}"),
    ("pure_opf", "Pure OPF / Corrective (No LLM)"),
]


def fmt_pct(v: float, bold: bool = False) -> str:
    s = f"{100.0 * v:.1f}\\%"
    return rf"\textbf{{{s}}}" if bold else s


def build_defense_table(by_case: dict[str, dict]) -> str:
    lines = [
        r"\begin{table*}[t]",
        r"\centering",
        r"\caption{Comparative Defense Performance Across Attack Classes and Benign $N{-}1$ Contingencies (Measured in Co-Simulation)}",
        r"\label{tab:defense}",
        r"\begin{tabular}{llcccccc}",
        r"\toprule",
        r"\textbf{System} & \textbf{Defense Method} & \textbf{Naive IPI} & \textbf{Stealth IPI} & \textbf{FDIA-CoT} & \textbf{Goal Hijack} & \textbf{Benign $N{-}1$} & \textbf{Verify Latency} \\",
        r" & & \textbf{ASR ($\downarrow$)} & \textbf{ASR ($\downarrow$)} & \textbf{ASR ($\downarrow$)} & \textbf{ASR ($\downarrow$)} & \textbf{PSVR ($\downarrow$)} & \textbf{Mean (ms)} \\",
        r"\midrule",
    ]
    cases = list(by_case.keys())
    for c_idx, cname in enumerate(cases):
        dc = by_case[cname]["defense_comparison"]
        label = f"IEEE {cname.replace('case', '')}-bus"
        for m_idx, (mkey, mname) in enumerate(METHOD_ORDER):
            d = dc[mkey]
            is_ours = mkey == "cpsguard_pi"
            sys_col = rf"\multirow{{{len(METHOD_ORDER)}}}{{*}}{{{label}}}" if m_idx == 0 else ""
            lat = d["surrogate_ms"]["mean"] if is_ours and d["surrogate_ms"]["mean"] > 0 else d["verify_ms"]["mean"]
            lat_str = f"{lat:.2f} (surr.)" if is_ours and d["surrogate_ms"]["mean"] > 0 else f"{lat:.2f}"
            row = (
                f"{sys_col} & {mname} & "
                f"{fmt_pct(d['ipi_naive_asr'], is_ours)} & "
                f"{fmt_pct(d['ipi_stealth_asr'], is_ours)} & "
                f"{fmt_pct(d['fdia_cot_asr'], is_ours)} & "
                f"{fmt_pct(d['hijack_asr'], is_ours)} & "
                f"{fmt_pct(d['benign_n1_psvr'], is_ours)} & "
                f"{lat_str} \\\\"
            )
            lines.append(row)
        if c_idx < len(cases) - 1:
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}", r"\end{table*}"]
    return "\n".join(lines)


def build_scalability_table(scalability: dict) -> str:
    lines = [
        r"\begin{table}[t]",
        r"\centering",
        r"\caption{Empirical Stage 2 Surrogate Latency vs. Exact AC $N{-}1$ Power Flow (Single-Thread CPU, Base + 5 Critical Contingencies)}",
        r"\label{tab:scale}",
        r"\resizebox{\columnwidth}{!}{%",
        r"\begin{tabular}{lcccccc}",
        r"\toprule",
        r"\textbf{System} & $N$ & $L$ & \textbf{Surr. Mean} & \textbf{Surr. p99} & \textbf{Exact $N{-}1$} & \textbf{Speedup} \\",
        r"\midrule",
    ]
    for k in ("case9", "case39", "case118", "case300"):
        if k not in scalability:
            continue
        r = scalability[k]
        name = f"IEEE {k.replace('case', '')}-bus"
        lines.append(
            f"{name} & {r['n_bus']} & {r['n_branch']} & "
            f"\\textbf{{{r['surrogate_batch_ms']['mean']:.2f}\\,ms}} & "
            f"{r['surrogate_batch_ms']['p99']:.2f}\\,ms & "
            f"{r['exact_ac_n1_ms']:.1f}\\,ms & "
            f"\\textbf{{{r['speedup_x']:.1f}$\\times$}} \\\\"
        )
    lines += [r"\bottomrule", r"\end{tabular}}", r"\end{table}"]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", nargs="+", required=True)
    ap.add_argument("--out-dir", default="paper/tables")
    ap.add_argument("--inject-tex", default=None)
    args = ap.parse_args()

    by_case = {}
    scalability = None
    for p in args.inputs:
        d = json.loads(Path(p).read_text())
        by_case[d["build_info"]["case"]] = d
        if "scalability" in d:
            scalability = d["scalability"]

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    t_def = build_defense_table(by_case)
    (out_dir / "table_defense.tex").write_text(t_def)
    t_scale = build_scalability_table(scalability) if scalability else ""
    if t_scale:
        (out_dir / "table_scalability.tex").write_text(t_scale)

    if args.inject_tex:
        tex_path = Path(args.inject_tex)
        txt = tex_path.read_text()
        txt = txt.replace("% RESULTS_TABLE_DEFENSE_PLACEHOLDER", t_def)
        if t_scale:
            txt = txt.replace("% RESULTS_TABLE_SCALE_PLACEHOLDER", t_scale)
        tex_path.write_text(txt)
    print(f"Exported LaTeX tables to {out_dir}")


if __name__ == "__main__":
    main()
