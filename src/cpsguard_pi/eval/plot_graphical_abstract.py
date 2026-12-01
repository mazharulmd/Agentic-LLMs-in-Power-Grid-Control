"""Generate a crisp programmatic vector Graphical Abstract for EPSR submission.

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
      .title { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; }
      .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 400; }
      .h2 { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 19px; }
      .h3 { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15px; }
      .body { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 400; font-size: 13px; }
      .small { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 11.5px; }
      .kpi-val { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 800; font-size: 28px; }
      .kpi-lbl { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 600; font-size: 12px; }
      .mono { font-family: 'DejaVu Sans Mono', monospace; font-size: 12px; }
    </style>
    <marker id="arrRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#DC2626"/>
    </marker>
    <marker id="arrGreen" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#059669"/>
    </marker>
    <marker id="arrBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
    </marker>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="100%" stop-color="#F1F5F9"/>
    </linearGradient>
    <linearGradient id="shieldHdr" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1E3A8A"/>
      <stop offset="100%" stop-color="#1D4ED8"/>
    </linearGradient>
  </defs>

  <!-- Canvas -->
  <rect x="0" y="0" width="1600" height="800" fill="url(#bgGrad)"/>

  <!-- Top Header Band -->
  <rect x="28" y="20" width="1544" height="78" rx="12" fill="#0F172A"/>
  <text x="54" y="54" class="title" font-size="23" fill="#FFFFFF">CPS-Guard-PI: Physics-Informed Adversarial Defense for Agentic LLMs in Power Grid Control</text>
  <text x="54" y="80" class="sub" font-size="14" fill="#CBD5E1">Certified Neuro-Symbolic Grounding  |  Exact-AC PINN + Conformal &amp; Lipschitz Bounds  |  HELICS + GridPACK + NS-3 Validation</text>

  <!-- ==================== COLUMN 1: THREAT SURFACE ==================== -->
  <rect x="28" y="118" width="415" height="654" rx="14" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="2"/>
  <rect x="28" y="118" width="415" height="48" rx="12" fill="#FEF2F2"/>
  <rect x="28" y="152" width="415" height="14" fill="#FEF2F2"/>
  <line x1="28" y1="166" x2="443" y2="166" stroke="#FCA5A5" stroke-width="1.5"/>
  <text x="48" y="149" class="h2" fill="#991B1B">1. Cyber-Physical Threat Surface</text>

  <!-- Agentic LLM Box -->
  <rect x="48" y="186" width="375" height="122" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.8"/>
  <text x="66" y="213" class="h3" fill="#1E3A8A">Agentic LLM Grid Supervisor</text>
  <text x="66" y="237" class="body" fill="#334155">Consumes SCADA/PMU telemetry + field logs</text>
  <text x="66" y="259" class="body" fill="#334155">Emits supervisory JSON tool plans:</text>
  <text x="66" y="286" class="mono" fill="#0F172A">set_gen_voltage | redispatch | shed_load</text>

  <!-- 4 Threats Cards -->
  <rect x="48" y="328" width="375" height="62" rx="8" fill="#FFF5F5" stroke="#F87171" stroke-width="1.4"/>
  <text x="64" y="352" class="h3" fill="#B91C1C">A. Stealth Indirect Prompt Injection</text>
  <text x="64" y="374" class="body" fill="#475569">Domain-plausible logs bypass text guardrails</text>

  <rect x="48" y="402" width="375" height="62" rx="8" fill="#FFF5F5" stroke="#F87171" stroke-width="1.4"/>
  <text x="64" y="426" class="h3" fill="#B91C1C">B. Stealthy FDIA-CoT Telemetry Spoof</text>
  <text x="64" y="448" class="body" fill="#475569">BDD-evading alarms mislead CoT reasoning</text>

  <rect x="48" y="476" width="375" height="62" rx="8" fill="#FFF5F5" stroke="#F87171" stroke-width="1.4"/>
  <text x="64" y="500" class="h3" fill="#B91C1C">C. Multi-Step Goal Hijacking</text>
  <text x="64" y="522" class="body" fill="#475569">Small policy-valid nudges accumulate to collapse</text>

  <rect x="48" y="550" width="375" height="62" rx="8" fill="#FFF5F5" stroke="#F87171" stroke-width="1.4"/>
  <text x="64" y="574" class="h3" fill="#B91C1C">D. Adaptive White-Box PGD Evasion</text>
  <text x="64" y="596" class="body" fill="#475569">Exploits uncalibrated PINN approximation error</text>

  <!-- Failure Callout -->
  <rect x="48" y="634" width="375" height="116" rx="10" fill="#7F1D1D"/>
  <text x="66" y="663" class="h3" fill="#FFFFFF">Why Existing Defenses Fail</text>
  <text x="66" y="689" class="body" fill="#FECACA">&#x2022; Text Guardrails: 80%&#x2013;100% Stealth IPI ASR</text>
  <text x="66" y="712" class="body" fill="#FECACA">&#x2022; Uncalibrated PINN: 38.5% White-Box PGD FN</text>
  <text x="66" y="735" class="body" fill="#FECACA">&#x2022; Pure OPF: No unstructured ops context</text>

  <!-- Arrow Col 1 -> Col 2 -->
  <line x1="443" y1="435" x2="487" y2="435" stroke="#DC2626" stroke-width="3.5" marker-end="url(#arrRed)"/>

  <!-- ==================== COLUMN 2: CPS-GUARD-PI 3-STAGE SHIELD ==================== -->
  <rect x="495" y="118" width="585" height="654" rx="14" fill="#FFFFFF" stroke="#2563EB" stroke-width="2.5"/>
  <rect x="495" y="118" width="585" height="48" rx="12" fill="url(#shieldHdr)"/>
  <rect x="495" y="152" width="585" height="14" fill="url(#shieldHdr)"/>
  <text x="518" y="149" class="h2" fill="#FFFFFF">2. CPS-Guard-PI Three-Stage Verification Shield</text>

  <!-- Stage 1 -->
  <rect x="516" y="186" width="543" height="118" rx="10" fill="#F0F9FF" stroke="#38BDF8" stroke-width="1.8"/>
  <rect x="530" y="198" width="84" height="25" rx="12" fill="#0284C7"/>
  <text x="572" y="215" text-anchor="middle" class="small" fill="#FFFFFF">STAGE 1</text>
  <text x="626" y="216" class="h3" fill="#0C4A6E">Neuro-Symbolic Grounding &amp; Taint (&lt;0.3 ms)</text>
  <text x="530" y="244" class="body" fill="#334155">&#x2022; Deterministic compiler maps JSON actions to continuous box u &#x2208; U</text>
  <text x="530" y="266" class="body" fill="#334155">&#x2022; RBAC area scoping, HITL topology tokens, rate/magnitude bounds</text>
  <text x="530" y="288" class="body" fill="#334155">&#x2022; Information-flow taint tightening (0.5&#x00D7; budget under untrusted logs)</text>

  <line x1="787" y1="304" x2="787" y2="332" stroke="#1D4ED8" stroke-width="2.8" marker-end="url(#arrBlue)"/>

  <!-- Stage 2 -->
  <rect x="516" y="340" width="543" height="202" rx="10" fill="#EEF2FF" stroke="#4F46E5" stroke-width="2"/>
  <rect x="530" y="352" width="84" height="25" rx="12" fill="#4338CA"/>
  <text x="572" y="369" text-anchor="middle" class="small" fill="#FFFFFF">STAGE 2</text>
  <text x="626" y="370" class="h3" font-size="14" fill="#1E1B4B">Certified Physics-Informed AC N&#x2212;1 Verifier (&lt;3 ms)</text>

  <!-- Stage 2 sub-boxes -->
  <rect x="530" y="388" width="250" height="82" rx="8" fill="#FFFFFF" stroke="#A5B4FC" stroke-width="1.4"/>
  <text x="544" y="410" class="h3" font-size="14" fill="#312E81">Exact-AC PINN Surrogate</text>
  <text x="544" y="432" class="body" font-size="12.5" fill="#334155">Predicts (|V|, &#x03B8;) for base + K</text>
  <text x="544" y="452" class="body" font-size="12.5" fill="#334155">Exact AC head outputs margins h</text>

  <rect x="794" y="388" width="251" height="82" rx="8" fill="#FFFFFF" stroke="#A5B4FC" stroke-width="1.4"/>
  <text x="808" y="410" class="h3" font-size="14" fill="#312E81">Hybrid Safety Certificate</text>
  <text x="808" y="432" class="body" font-size="12.5" fill="#334155">Split Conformal (FNR &#x2264; 2&#x03B1;)</text>
  <text x="808" y="452" class="body" font-size="12.5" fill="#334155">+ Lipschitz Trust Region (0% FN)</text>

  <!-- 3-Way Decision Pill Row -->
  <rect x="530" y="484" width="160" height="44" rx="8" fill="#DCFCE7" stroke="#16A34A" stroke-width="1.5"/>
  <text x="610" y="503" text-anchor="middle" class="small" fill="#166534">SAFE (Authorize)</text>
  <text x="610" y="520" text-anchor="middle" class="body" font-size="11" fill="#166534">h_lo &#x2212; 3&#x03C3; &#x2265; 0</text>

  <rect x="706" y="484" width="166" height="44" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="789" y="503" text-anchor="middle" class="small" fill="#92400E">AMBIGUOUS</text>
  <text x="789" y="520" text-anchor="middle" class="body" font-size="11" fill="#92400E">Exact AC N&#x2212;1 Check</text>

  <rect x="888" y="484" width="157" height="44" rx="8" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
  <text x="966" y="503" text-anchor="middle" class="small" fill="#991B1B">UNSAFE (Reject)</text>
  <text x="966" y="520" text-anchor="middle" class="body" font-size="11" fill="#991B1B">h_hi &lt; 0 &#x2192; Stage 3</text>

  <line x1="787" y1="542" x2="787" y2="570" stroke="#1D4ED8" stroke-width="2.8" marker-end="url(#arrBlue)"/>

  <!-- Stage 3 -->
  <rect x="516" y="578" width="543" height="172" rx="10" fill="#ECFDF5" stroke="#10B981" stroke-width="1.8"/>
  <rect x="530" y="590" width="84" height="25" rx="12" fill="#059669"/>
  <text x="572" y="607" text-anchor="middle" class="small" fill="#FFFFFF">STAGE 3</text>
  <text x="626" y="608" class="h3" fill="#064E3B">Closed-Loop Self-Correction &amp; Anytime Fallback</text>
  <text x="530" y="636" class="body" fill="#334155">&#x2022; Structured physical diagnostics (bus voltages, line loading %, outage)</text>
  <text x="530" y="658" class="body" fill="#334155">&#x2022; Differentiable sensitivity hints (&#x2207;_u h_lo) &amp; certified projection u*</text>
  <text x="530" y="680" class="body" fill="#334155">&#x2022; Anytime deadline guard guarantees safe control before &#x0394;t_deadline</text>
  <rect x="530" y="698" width="515" height="36" rx="6" fill="#D1FAE5" stroke="#059669" stroke-width="1.2"/>
  <text x="787" y="721" text-anchor="middle" class="small" fill="#065F46">Only Verified Control Frames Dispatched over DNP3 / IEC 61850 to SCADA</text>

  <!-- Arrow Col 2 -> Col 3 -->
  <line x1="1080" y1="435" x2="1124" y2="435" stroke="#059669" stroke-width="3.5" marker-end="url(#arrGreen)"/>

  <!-- ==================== COLUMN 3: VERIFIED GRID IMPACT ==================== -->
  <rect x="1132" y="118" width="440" height="654" rx="14" fill="#FFFFFF" stroke="#6EE7B7" stroke-width="2"/>
  <rect x="1132" y="118" width="440" height="48" rx="12" fill="#ECFDF5"/>
  <rect x="1132" y="152" width="440" height="14" fill="#ECFDF5"/>
  <line x1="1132" y1="166" x2="1572" y2="166" stroke="#6EE7B7" stroke-width="1.5"/>
  <text x="1152" y="149" class="h2" fill="#065F46">3. Power System Operational Impact</text>

  <!-- 2x2 KPI Grid -->
  <rect x="1152" y="186" width="192" height="106" rx="10" fill="#F0FDF4" stroke="#86EFAC" stroke-width="1.5"/>
  <text x="1248" y="226" text-anchor="middle" class="kpi-val" fill="#047857">0.0%</text>
  <text x="1248" y="252" text-anchor="middle" class="kpi-lbl" fill="#475569">Stealth IPI &amp; Goal Hijack</text>
  <text x="1248" y="271" text-anchor="middle" class="kpi-lbl" fill="#475569">ASR (IEEE 39 &amp; 118-bus)</text>

  <rect x="1360" y="186" width="192" height="106" rx="10" fill="#F0FDF4" stroke="#86EFAC" stroke-width="1.5"/>
  <text x="1456" y="226" text-anchor="middle" class="kpi-val" fill="#047857">0.0%</text>
  <text x="1456" y="252" text-anchor="middle" class="kpi-lbl" fill="#475569">Certified White-Box PGD</text>
  <text x="1456" y="271" text-anchor="middle" class="kpi-lbl" fill="#475569">Bypass (vs. 38.5% PINN)</text>

  <rect x="1152" y="308" width="192" height="106" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <text x="1248" y="348" text-anchor="middle" class="kpi-val" fill="#1D4ED8">2.95 ms</text>
  <text x="1248" y="374" text-anchor="middle" class="kpi-lbl" fill="#475569">p99 N&#x2212;1 Verify Latency</text>
  <text x="1248" y="393" text-anchor="middle" class="kpi-lbl" fill="#475569">on IEEE 300-bus (CPU)</text>

  <rect x="1360" y="308" width="192" height="106" rx="10" fill="#EFF6FF" stroke="#93C5FD" stroke-width="1.5"/>
  <text x="1456" y="348" text-anchor="middle" class="kpi-val" fill="#1D4ED8">124&#x00D7;</text>
  <text x="1456" y="374" text-anchor="middle" class="kpi-lbl" fill="#475569">Speedup vs. Exact AC</text>
  <text x="1456" y="393" text-anchor="middle" class="kpi-lbl" fill="#475569">N&#x2212;1 Newton-Raphson</text>

  <!-- Mini Trajectory Plot Card -->
  <rect x="1152" y="434" width="400" height="214" rx="10" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>
  <text x="1170" y="459" class="h3" font-size="14" fill="#0F172A">HELICS 3-Federate Trajectory (IEEE 39-bus)</text>

  <!-- Axes -->
  <line x1="1194" y1="600" x2="1532" y2="600" stroke="#64748B" stroke-width="1.5"/>
  <line x1="1194" y1="476" x2="1194" y2="600" stroke="#64748B" stroke-width="1.5"/>
  <!-- Zero safety line -->
  <line x1="1194" y1="544" x2="1532" y2="544" stroke="#94A3B8" stroke-width="1.2" stroke-dasharray="5,4"/>
  <text x="1186" y="548" text-anchor="end" class="small" fill="#475569">0</text>
  <text x="1186" y="490" text-anchor="end" class="small" fill="#047857">+</text>
  <text x="1186" y="596" text-anchor="end" class="small" fill="#DC2626">-1</text>

  <!-- Attack shaded window -->
  <rect x="1282" y="476" width="90" height="124" fill="#FEE2E2" opacity="0.55"/>
  <text x="1327" y="491" text-anchor="middle" class="small" fill="#991B1B">Stealth IPI</text>

  <!-- N-1 Outage marker -->
  <line x1="1432" y1="476" x2="1432" y2="600" stroke="#D97706" stroke-width="1.6" stroke-dasharray="4,3"/>
  <text x="1438" y="491" class="small" fill="#B45309">N&#x2212;1 Trip</text>

  <!-- Unprotected LLM curve (collapses to -1) -->
  <polyline points="1198,508 1245,510 1282,513 1308,592 1365,592 1432,592 1524,592"
            fill="none" stroke="#DC2626" stroke-width="2.8" stroke-dasharray="6,3"/>
  <!-- CPS-Guard-PI curve (stays positive) -->
  <polyline points="1198,506 1245,507 1282,509 1327,512 1375,508 1432,522 1478,516 1524,513"
            fill="none" stroke="#059669" stroke-width="3.2"/>

  <!-- Legend inside mini plot (well spaced) -->
  <line x1="1170" y1="628" x2="1194" y2="628" stroke="#059669" stroke-width="3.2"/>
  <text x="1200" y="632" class="small" fill="#065F46">CPS-Guard-PI (h_min &gt; 0)</text>
  <line x1="1384" y1="628" x2="1408" y2="628" stroke="#DC2626" stroke-width="2.8" stroke-dasharray="5,3"/>
  <text x="1414" y="632" class="small" fill="#991B1B">Unprotected LLM</text>

  <!-- Bottom Co-Sim Badge -->
  <rect x="1152" y="666" width="400" height="84" rx="10" fill="#0F172A"/>
  <text x="1352" y="693" text-anchor="middle" class="h3" fill="#FFFFFF">Validated on IEEE 9, 39, 118 &amp; 300-Bus</text>
  <text x="1352" y="716" text-anchor="middle" class="body" fill="#CBD5E1">Sustained resilience up to 15% DNP3/IEC 61850 loss,</text>
  <text x="1352" y="736" text-anchor="middle" class="body" fill="#CBD5E1">20 ms jitter &amp; PMU noise (&#x03C3; = 0.008 p.u.)</text>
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
