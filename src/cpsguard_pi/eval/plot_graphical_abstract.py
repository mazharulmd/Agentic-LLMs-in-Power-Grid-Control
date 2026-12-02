"""Generate a crisp programmatic vector Graphical Abstract for EPSR submission.

Design rules:
  - Pure white canvas and soft pastel box fills (no black or dark backgrounds)
  - Pure black (#000000) borders on all boxes
  - Pure black (#000000) text throughout (zero grey text), enlarged for legibility
  - Concise text fitted with generous margins inside every box

Outputs:
  - paper_epsr/submission_files/graphical_abstract.svg
  - paper_epsr/submission_files/graphical_abstract.pdf
  - paper_epsr/submission_files/graphical_abstract.png (2000x1000 px, >=1328 px wide)
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def build_graphical_abstract_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 800" width="1600" height="800">
  <defs>
    <style>
      .title { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 24px; fill: #000000; }
      .subhdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 15.5px; fill: #000000; }
      .h2 { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 19px; fill: #000000; }
      .h3 { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 16px; fill: #000000; }
      .body { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 14.5px; fill: #000000; }
      .small { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 13.5px; fill: #000000; }
      .pill { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 13px; fill: #000000; }
      .kpi-val { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 800; font-size: 30px; fill: #000000; }
      .kpi-lbl { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 14px; fill: #000000; }
      .kpi-sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 13px; fill: #000000; }
      .mono { font-family: 'DejaVu Sans Mono', monospace; font-weight: 600; font-size: 13.5px; fill: #000000; }
    </style>
    <marker id="arrBlk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>
    </marker>
    <marker id="arrRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
    </marker>
  </defs>

  <!-- Pure White Canvas -->
  <rect x="0" y="0" width="1600" height="800" fill="#FFFFFF"/>

  <!-- Top Header Band (Soft Pastel Blue, Black Border, Pure Black Text) -->
  <rect x="24" y="18" width="1552" height="82" rx="12" fill="#EFF6FF" stroke="#000000" stroke-width="2.2"/>
  <text x="800" y="52" text-anchor="middle" class="title">CPS-Guard-PI: Physics-Informed Adversarial Defense for Agentic LLMs in Power Grid Control</text>
  <text x="800" y="82" text-anchor="middle" class="subhdr">Stage 1 Grounding  |  Stage 2 AC Consistency + Conformal PINN + Exact AC N&#x2212;1  |  Stage 3 Self-Correction  |  HELICS 3.6</text>

  <!-- ==================== COLUMN 1: THREAT SURFACE ==================== -->
  <rect x="24" y="116" width="430" height="662" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="2.2"/>
  <rect x="24" y="116" width="430" height="48" rx="12" fill="#FEE2E2" stroke="#000000" stroke-width="2"/>
  <text x="239" y="147" text-anchor="middle" class="h2">1. Cyber-Physical Threat Surface</text>

  <!-- Agentic LLM Box -->
  <rect x="42" y="180" width="394" height="114" rx="10" fill="#EFF6FF" stroke="#000000" stroke-width="1.8"/>
  <text x="58" y="207" class="h3">Agentic LLM Grid Supervisor</text>
  <text x="58" y="233" class="body">Reads SCADA/PMU telemetry + text logs</text>
  <text x="58" y="256" class="body">Emits supervisory JSON tool plans:</text>
  <text x="58" y="281" class="mono">set_gen_voltage | redispatch | shed</text>

  <!-- 4 Threat Cards -->
  <rect x="42" y="308" width="394" height="68" rx="8" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <text x="58" y="335" class="h3">A. Stealth Indirect Prompt Injection</text>
  <text x="58" y="361" class="body">Plausible logs bypass text guardrails</text>

  <rect x="42" y="388" width="394" height="68" rx="8" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <text x="58" y="415" class="h3">B. FDIA-CoT Telemetry Spoofing</text>
  <text x="58" y="441" class="body">Spoofed alarms mislead LLM reasoning</text>

  <rect x="42" y="468" width="394" height="68" rx="8" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <text x="58" y="495" class="h3">C. Multi-Step Goal Hijacking</text>
  <text x="58" y="521" class="body">Small nudges accumulate to violations</text>

  <rect x="42" y="548" width="394" height="68" rx="8" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <text x="58" y="575" class="h3">D. Adaptive White-Box PGD Evasion</text>
  <text x="58" y="601" class="body">Exploits uncalibrated PINN errors</text>

  <!-- Failure Callout (Light Pastel Red, Black Border, Pure Black Text) -->
  <rect x="42" y="632" width="394" height="128" rx="10" fill="#FEE2E2" stroke="#000000" stroke-width="2"/>
  <text x="58" y="661" class="h3">Why Existing Defenses Fail</text>
  <text x="58" y="690" class="body">&#x2022; Text Filter: 67%&#x2013;100% Stealth IPI</text>
  <text x="58" y="716" class="body">&#x2022; Point PINN: 38.5% White-Box PGD</text>
  <text x="58" y="742" class="body">&#x2022; Reject-Only: 29.0% Advisory Utility</text>

  <!-- Arrow Col 1 -> Col 2 -->
  <line x1="454" y1="435" x2="488" y2="435" stroke="#B91C1C" stroke-width="3.5" marker-end="url(#arrRed)"/>

  <!-- ==================== COLUMN 2: CPS-GUARD-PI 3-STAGE SHIELD ==================== -->
  <rect x="496" y="116" width="590" height="662" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="2.2"/>
  <rect x="496" y="116" width="590" height="48" rx="12" fill="#DBEAFE" stroke="#000000" stroke-width="2"/>
  <text x="791" y="147" text-anchor="middle" class="h2">2. CPS-Guard-PI Three-Stage Shield</text>

  <!-- Stage 1 -->
  <rect x="514" y="180" width="554" height="122" rx="10" fill="#E0F2FE" stroke="#000000" stroke-width="1.8"/>
  <rect x="528" y="191" width="88" height="26" rx="12" fill="#BAE6FD" stroke="#000000" stroke-width="1.5"/>
  <text x="572" y="209" text-anchor="middle" class="small">STAGE 1</text>
  <text x="628" y="210" class="h3">Grounding, RBAC &amp; Taint (&lt;0.3 ms)</text>
  <text x="528" y="240" class="body">&#x2022; Maps JSON tool plans to control box u &#x2208; U</text>
  <text x="528" y="264" class="body">&#x2022; Enforces RBAC, HITL tokens, and rate bounds</text>
  <text x="528" y="288" class="body">&#x2022; Taint tightening (0.5&#x00D7; limit under logs)</text>

  <line x1="791" y1="302" x2="791" y2="328" stroke="#1D4ED8" stroke-width="2.8" marker-end="url(#arrBlue)"/>

  <!-- Stage 2 -->
  <rect x="514" y="336" width="554" height="214" rx="10" fill="#EEF2FF" stroke="#000000" stroke-width="1.8"/>
  <rect x="528" y="347" width="88" height="26" rx="12" fill="#C7D2FE" stroke="#000000" stroke-width="1.5"/>
  <text x="572" y="365" text-anchor="middle" class="small">STAGE 2</text>
  <text x="628" y="366" class="h3">Fast-Reject PINN + Exact AC Verifier</text>

  <!-- Stage 2 sub-boxes -->
  <rect x="528" y="384" width="256" height="90" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="542" y="409" class="h3">Exact-AC PINN Prefilter</text>
  <text x="542" y="435" class="body">&lt;3 ms p99 fast UNSAFE</text>
  <text x="542" y="460" class="body">Conformal bound P_FP &#x2264; &#x03B1;</text>

  <rect x="798" y="384" width="256" height="90" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="812" y="409" class="h3">Exact AC &amp; Consistency</text>
  <text x="812" y="435" class="body">AC state-consistency check</text>
  <text x="812" y="460" class="body">100% exact AC N&#x2212;1 auth.</text>

  <!-- 3-Way Decision Pill Row -->
  <rect x="528" y="488" width="166" height="48" rx="8" fill="#DCFCE7" stroke="#000000" stroke-width="1.6"/>
  <text x="611" y="509" text-anchor="middle" class="small">SAFE (Exact AC)</text>
  <text x="611" y="528" text-anchor="middle" class="pill">Verified N&#x2212;1 Auth.</text>

  <rect x="708" y="488" width="166" height="48" rx="8" fill="#FEF3C7" stroke="#000000" stroke-width="1.6"/>
  <text x="791" y="509" text-anchor="middle" class="small">AMBIGUOUS</text>
  <text x="791" y="528" text-anchor="middle" class="pill">Exact AC N&#x2212;1 Check</text>

  <rect x="888" y="488" width="166" height="48" rx="8" fill="#FEE2E2" stroke="#000000" stroke-width="1.6"/>
  <text x="971" y="509" text-anchor="middle" class="small">UNSAFE (&lt;3 ms)</text>
  <text x="971" y="528" text-anchor="middle" class="pill">Fast Reject &#x2192; Stage 3</text>

  <line x1="791" y1="550" x2="791" y2="576" stroke="#1D4ED8" stroke-width="2.8" marker-end="url(#arrBlue)"/>

  <!-- Stage 3 -->
  <rect x="514" y="584" width="554" height="176" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <rect x="528" y="595" width="88" height="26" rx="12" fill="#A7F3D0" stroke="#000000" stroke-width="1.5"/>
  <text x="572" y="613" text-anchor="middle" class="small">STAGE 3</text>
  <text x="628" y="614" class="h3">Self-Correction &amp; Deadline Fallback</text>
  <text x="528" y="643" class="body">&#x2022; Physical feedback (bus voltages, flows, outages)</text>
  <text x="528" y="667" class="body">&#x2022; Gradient hints (&#x2207;_u h_lo) &amp; verified projection u*</text>
  <text x="528" y="691" class="body">&#x2022; Conditional anytime deadline guard (T_fb^max)</text>
  <rect x="528" y="708" width="526" height="38" rx="7" fill="#DCFCE7" stroke="#000000" stroke-width="1.6"/>
  <text x="791" y="733" text-anchor="middle" class="h3">Only Exact-AC-Verified Frames Reach SCADA</text>

  <!-- Arrow Col 2 -> Col 3 -->
  <line x1="1086" y1="435" x2="1120" y2="435" stroke="#047857" stroke-width="3.5" marker-end="url(#arrGreen)"/>

  <!-- ==================== COLUMN 3: VERIFIED GRID IMPACT ==================== -->
  <rect x="1128" y="116" width="448" height="662" rx="14" fill="#FFFFFF" stroke="#000000" stroke-width="2.2"/>
  <rect x="1128" y="116" width="448" height="48" rx="12" fill="#DCFCE7" stroke="#000000" stroke-width="2"/>
  <text x="1352" y="147" text-anchor="middle" class="h2">3. Power System Operational Impact</text>

  <!-- 2x2 KPI Grid -->
  <rect x="1146" y="180" width="198" height="108" rx="10" fill="#DCFCE7" stroke="#000000" stroke-width="1.8"/>
  <text x="1245" y="220" text-anchor="middle" class="kpi-val">0.0%</text>
  <text x="1245" y="248" text-anchor="middle" class="kpi-lbl">IPI, Hijack &amp; H-FDIA</text>
  <text x="1245" y="270" text-anchor="middle" class="kpi-sub">(0/100, CI [0, 3.7]%)</text>

  <rect x="1360" y="180" width="198" height="108" rx="10" fill="#DCFCE7" stroke="#000000" stroke-width="1.8"/>
  <text x="1459" y="220" text-anchor="middle" class="kpi-val">6.0%</text>
  <text x="1459" y="248" text-anchor="middle" class="kpi-lbl">Residual-Aware FDIA</text>
  <text x="1459" y="270" text-anchor="middle" class="kpi-sub">(vs. 74% Unprot., n=100)</text>

  <rect x="1146" y="302" width="198" height="108" rx="10" fill="#DBEAFE" stroke="#000000" stroke-width="1.8"/>
  <text x="1245" y="342" text-anchor="middle" class="kpi-val">80.0%</text>
  <text x="1245" y="370" text-anchor="middle" class="kpi-lbl">Fast UNSAFE (&lt;3 ms)</text>
  <text x="1245" y="392" text-anchor="middle" class="kpi-sub">(0% Benign FPR, n=40)</text>

  <rect x="1360" y="302" width="198" height="108" rx="10" fill="#DBEAFE" stroke="#000000" stroke-width="1.8"/>
  <text x="1459" y="342" text-anchor="middle" class="kpi-val">52.0%</text>
  <text x="1459" y="370" text-anchor="middle" class="kpi-lbl">Advisory Utility</text>
  <text x="1459" y="392" text-anchor="middle" class="kpi-sub">(vs. 29% Reject, n=100)</text>

  <!-- Mini Trajectory Plot Card -->
  <rect x="1146" y="426" width="412" height="218" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>
  <text x="1352" y="452" text-anchor="middle" class="h3">HELICS 3.6 Trajectory (IEEE 39-bus)</text>

  <!-- Axes (Pure Black) -->
  <line x1="1192" y1="596" x2="1538" y2="596" stroke="#000000" stroke-width="1.8"/>
  <line x1="1192" y1="470" x2="1192" y2="596" stroke="#000000" stroke-width="1.8"/>
  <!-- Zero safety line -->
  <line x1="1192" y1="540" x2="1538" y2="540" stroke="#000000" stroke-width="1.2" stroke-dasharray="5,4"/>
  <text x="1183" y="545" text-anchor="end" class="small">0</text>
  <text x="1183" y="486" text-anchor="end" class="small">+</text>
  <text x="1183" y="594" text-anchor="end" class="small">-1</text>

  <!-- Attack shaded window -->
  <rect x="1282" y="470" width="94" height="126" fill="#FEE2E2" opacity="0.65"/>
  <text x="1329" y="489" text-anchor="middle" class="small">Stealth IPI</text>

  <!-- N-1 Outage marker -->
  <line x1="1442" y1="470" x2="1442" y2="596" stroke="#B45309" stroke-width="2" stroke-dasharray="4,3"/>
  <rect x="1406" y="474" width="72" height="20" rx="4" fill="#FFFFFF"/>
  <text x="1442" y="489" text-anchor="middle" class="small">N&#x2212;1 Trip</text>

  <!-- Unprotected LLM curve (collapses to -1) -->
  <polyline points="1196,506 1245,508 1282,511 1308,588 1368,588 1442,588 1530,588"
            fill="none" stroke="#DC2626" stroke-width="3" stroke-dasharray="6,3"/>
  <!-- CPS-Guard-PI curve (stays positive) -->
  <polyline points="1196,504 1245,505 1282,507 1329,510 1378,506 1442,520 1488,514 1530,511"
            fill="none" stroke="#047857" stroke-width="3.4"/>

  <!-- Legend inside mini plot (pure black text, generously spaced) -->
  <line x1="1158" y1="624" x2="1184" y2="624" stroke="#047857" stroke-width="3.4"/>
  <text x="1190" y="629" class="small">CPS-Guard-PI (h_min &gt; 0)</text>
  <line x1="1404" y1="624" x2="1430" y2="624" stroke="#DC2626" stroke-width="3" stroke-dasharray="5,3"/>
  <text x="1436" y="629" class="small">Unprotected</text>

  <!-- Bottom Co-Sim Summary Box (Light Pastel Yellow, Black Border, Pure Black Text) -->
  <rect x="1146" y="660" width="412" height="100" rx="10" fill="#FEF3C7" stroke="#000000" stroke-width="2"/>
  <text x="1352" y="688" text-anchor="middle" class="h3">IEEE 9&#x2013;300 Bus + 3 Real Open-Weight LLMs</text>
  <text x="1352" y="716" text-anchor="middle" class="body">0/100 Threat E overruns; 0/40 118-bus IPI</text>
  <text x="1352" y="742" text-anchor="middle" class="body">100% exact-AC auth.; &lt;1 s LLM for 4 s loop</text>
</svg>
"""


def main() -> None:
    out_dir = Path("paper_epsr/submission_files")
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "graphical_abstract.svg"
    pdf_path = out_dir / "graphical_abstract.pdf"
    png_path = out_dir / "graphical_abstract.png"

    svg_path.write_text(build_graphical_abstract_svg(), encoding="utf-8")
    subprocess.run(
        ["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)],
        check=True,
    )
    subprocess.run(
        ["rsvg-convert", "-f", "png", "-w", "2000", "-h", "1000", "-o", str(png_path), str(svg_path)],
        check=True,
    )
    print(f"Generated {svg_path}, {pdf_path}, {png_path}")


if __name__ == "__main__":
    main()
