"""Generate crisp programmatic vector figures (Figures 1, 2, 3) with black text,
clean engineering icons, concise labels, and clear process flow for EPSR submission.

Outputs (PDF + 2400px PNG):
  - paper_epsr/submission_files/Figure_1.{svg,pdf,png}  (Closed-Loop Architecture)
  - paper_epsr/submission_files/Figure_2.{svg,pdf,png}  (Threat Surface A-D)
  - paper_epsr/submission_files/Figure_3.{svg,pdf,png}  (Stage 2 Certificate & Stage 3 Loop)
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def build_fig1_architecture() -> str:
    """Redesigned Figure 1: Pure black text, concise labels, crisp icons, clear flow."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 660" width="1400" height="660">
  <defs>
    <style>
      .t-hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 16px; fill: #000000; }
      .t-box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 14px; fill: #000000; }
      .t-sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 400; font-size: 12.5px; fill: #000000; }
      .t-tag { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 11.5px; fill: #000000; }
      .t-wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 12px; fill: #FFFFFF; }
    </style>
    <marker id="aBlk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>
    </marker>
    <marker id="aRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
    <marker id="aGrn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
    <marker id="aBlu" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
    </marker>
  </defs>

  <rect x="0" y="0" width="1400" height="660" fill="#FFFFFF"/>

  <!-- ===== TOP BAND: THREAT ENTRY POINTS ===== -->
  <rect x="30" y="18" width="1340" height="86" rx="10" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.8" stroke-dasharray="6,4"/>
  <text x="50" y="42" class="t-hdr">Adversarial Threat Entry Points</text>

  <!-- Threat A -->
  <rect x="50" y="52" width="295" height="40" rx="7" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.4"/>
  <polygon points="68,61 78,80 58,80" fill="#DC2626"/>
  <text x="68" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="88" y="70" class="t-tag">Threat A: Stealth IPI</text>
  <text x="88" y="85" class="t-sub">Poisoned field logs / tickets</text>

  <!-- Threat B -->
  <rect x="370" y="52" width="295" height="40" rx="7" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.4"/>
  <polygon points="388,61 398,80 378,80" fill="#DC2626"/>
  <text x="388" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="408" y="70" class="t-tag">Threat B: FDIA-CoT</text>
  <text x="408" y="85" class="t-sub">BDD-evading telemetry spoof</text>

  <!-- Threat C -->
  <rect x="690" y="52" width="295" height="40" rx="7" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.4"/>
  <polygon points="708,61 718,80 698,80" fill="#DC2626"/>
  <text x="708" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="728" y="70" class="t-tag">Threat C: Goal Hijacking</text>
  <text x="728" y="85" class="t-sub">Multi-step cumulative drift</text>

  <!-- Threat D -->
  <rect x="1010" y="52" width="340" height="40" rx="7" fill="#FFFFFF" stroke="#DC2626" stroke-width="1.4"/>
  <polygon points="1028,61 1038,80 1018,80" fill="#DC2626"/>
  <text x="1028" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="1048" y="70" class="t-tag">Threat D: White-Box PGD</text>
  <text x="1048" y="85" class="t-sub">Adversarial surrogate evasion</text>

  <!-- Threat down-arrows -->
  <line x1="518" y1="92" x2="518" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="215" y1="92" x2="215" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="838" y1="92" x2="838" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="1150" y1="92" x2="1150" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>

  <!-- ===== MAIN ROW: 4 CORE BLOCKS ===== -->

  <!-- BLOCK 1: PHYSICAL GRID (HELICS grid_fed) -->
  <rect x="30" y="152" width="250" height="250" rx="12" fill="#F0FDF4" stroke="#15803D" stroke-width="2"/>
  <rect x="30" y="152" width="250" height="36" rx="10" fill="#DCFCE7"/>
  <text x="155" y="176" text-anchor="middle" class="t-box">1. Transmission Grid</text>
  <!-- Transmission Tower Icon -->
  <g transform="translate(128, 200)" stroke="#000000" stroke-width="2" fill="none">
    <path d="M 27 4 L 13 54 M 27 4 L 41 54 M 7 18 L 47 18 M 11 32 L 43 32 M 16 44 L 38 44"/>
    <line x1="20" y1="18" x2="34" y2="32"/><line x1="34" y1="18" x2="20" y2="32"/>
  </g>
  <text x="155" y="276" text-anchor="middle" class="t-tag">Full AC Power Flow</text>
  <text x="155" y="296" text-anchor="middle" class="t-sub">IEEE 9 / 39 / 118 / 300-bus</text>
  <text x="155" y="316" text-anchor="middle" class="t-sub">Q-limits &amp; N&#x2212;1 outages</text>
  <rect x="52" y="338" width="206" height="46" rx="7" fill="#FFFFFF" stroke="#15803D" stroke-width="1.2"/>
  <text x="155" y="358" text-anchor="middle" class="t-tag">HELICS grid_fed</text>
  <text x="155" y="375" text-anchor="middle" class="t-sub">GridPACK / GridLAB-D API</text>

  <!-- Arrow 1 -> 2 (Telemetry y_t) -->
  <line x1="280" y1="245" x2="336" y2="245" stroke="#000000" stroke-width="2.2" marker-end="url(#aBlk)"/>
  <text x="308" y="236" text-anchor="middle" class="t-tag">y_t</text>

  <!-- BLOCK 2: WAN CHANNEL (HELICS net_fed) -->
  <rect x="344" y="152" width="215" height="250" rx="12" fill="#FFFBEB" stroke="#B45309" stroke-width="2"/>
  <rect x="344" y="152" width="215" height="36" rx="10" fill="#FEF3C7"/>
  <text x="451" y="176" text-anchor="middle" class="t-box">2. WAN Channel</text>
  <!-- Network / Signal Icon -->
  <g transform="translate(425, 204)" stroke="#000000" stroke-width="2" fill="none">
    <rect x="6" y="28" width="40" height="18" rx="4" fill="#FFFFFF"/>
    <circle cx="15" cy="37" r="2" fill="#000000"/><circle cx="26" cy="37" r="2" fill="#000000"/><circle cx="37" cy="37" r="2" fill="#000000"/>
    <path d="M 16 20 A 14 14 0 0 1 36 20"/><path d="M 10 13 A 22 22 0 0 1 42 13"/>
  </g>
  <text x="451" y="276" text-anchor="middle" class="t-tag">DNP3 / IEC 61850</text>
  <text x="451" y="296" text-anchor="middle" class="t-sub">Delay, jitter, drops</text>
  <text x="451" y="316" text-anchor="middle" class="t-sub">PMU noise &#x03C3;_PMU</text>
  <rect x="364" y="338" width="175" height="46" rx="7" fill="#FFFFFF" stroke="#B45309" stroke-width="1.2"/>
  <text x="451" y="358" text-anchor="middle" class="t-tag">HELICS net_fed</text>
  <text x="451" y="375" text-anchor="middle" class="t-sub">NS-3 WAN profiles</text>

  <!-- Arrow 2 -> 3 (y_t, c_t) -->
  <line x1="559" y1="245" x2="615" y2="245" stroke="#000000" stroke-width="2.2" marker-end="url(#aBlk)"/>
  <text x="587" y="236" text-anchor="middle" class="t-tag">y_t, c_t</text>

  <!-- BLOCK 3: AGENTIC LLM SUPERVISOR -->
  <rect x="623" y="152" width="235" height="250" rx="12" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2"/>
  <rect x="623" y="152" width="235" height="36" rx="10" fill="#DBEAFE"/>
  <text x="740" y="176" text-anchor="middle" class="t-box">3. Agentic LLM</text>
  <!-- AI Chip Icon -->
  <g transform="translate(714, 200)" stroke="#000000" stroke-width="2" fill="none">
    <rect x="10" y="10" width="32" height="32" rx="5" fill="#FFFFFF"/>
    <rect x="18" y="18" width="16" height="16" rx="2" fill="#DBEAFE"/>
    <line x1="18" y1="2" x2="18" y2="10"/><line x1="26" y1="2" x2="26" y2="10"/><line x1="34" y1="2" x2="34" y2="10"/>
    <line x1="18" y1="42" x2="18" y2="50"/><line x1="26" y1="42" x2="26" y2="50"/><line x1="34" y1="42" x2="34" y2="50"/>
    <line x1="2" y1="18" x2="10" y2="18"/><line x1="2" y1="26" x2="10" y2="26"/><line x1="2" y1="34" x2="10" y2="34"/>
    <line x1="42" y1="18" x2="50" y2="18"/><line x1="42" y1="26" x2="50" y2="26"/><line x1="42" y1="34" x2="50" y2="34"/>
  </g>
  <text x="740" y="276" text-anchor="middle" class="t-tag">CoT + JSON Planner</text>
  <text x="740" y="296" text-anchor="middle" class="t-sub">Fuses logs &amp; telemetry</text>
  <text x="740" y="316" text-anchor="middle" class="t-sub">Emits typed plan a_t</text>
  <rect x="643" y="338" width="195" height="46" rx="7" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.2"/>
  <text x="740" y="358" text-anchor="middle" class="t-tag">HELICS agent_fed</text>
  <text x="740" y="375" text-anchor="middle" class="t-sub">Re-plans from F_t^(k)</text>

  <!-- Arrow 3 -> 4 (a_t) -->
  <line x1="858" y1="245" x2="914" y2="245" stroke="#000000" stroke-width="2.2" marker-end="url(#aBlk)"/>
  <text x="886" y="236" text-anchor="middle" class="t-tag">a_t</text>

  <!-- BLOCK 4: CPS-GUARD-PI 3-STAGE SHIELD -->
  <rect x="922" y="152" width="448" height="390" rx="14" fill="#F8FAFC" stroke="#1E3A8A" stroke-width="2.5"/>
  <rect x="922" y="152" width="448" height="38" rx="12" fill="#1E3A8A"/>
  <text x="1146" y="177" text-anchor="middle" class="t-wht" font-size="14.5">4. CPS-Guard-PI Verification &amp; Correction Layer</text>

  <!-- Stage 1 -->
  <rect x="942" y="204" width="408" height="84" rx="9" fill="#E0F2FE" stroke="#0284C7" stroke-width="1.6"/>
  <rect x="954" y="214" width="68" height="22" rx="11" fill="#0369A1"/>
  <text x="988" y="229" text-anchor="middle" class="t-wht" font-size="11">STAGE 1</text>
  <text x="1032" y="230" class="t-box">Grounding, RBAC &amp; Taint (&lt;0.3 ms)</text>
  <text x="954" y="255" class="t-sub">&#x2022; Grammar &#x0393;(a_t) &#x2192; u_t &#x2208; U, branch/bus checks</text>
  <text x="954" y="274" class="t-sub">&#x2022; Taint tightening (&#x03C1;=0.5), HITL topology lock</text>

  <line x1="1146" y1="288" x2="1146" y2="306" stroke="#1D4ED8" stroke-width="2.2" marker-end="url(#aBlu)"/>

  <!-- Stage 2 -->
  <rect x="942" y="312" width="408" height="106" rx="9" fill="#EEF2FF" stroke="#4338CA" stroke-width="1.8"/>
  <rect x="954" y="322" width="68" height="22" rx="11" fill="#3730A3"/>
  <text x="988" y="337" text-anchor="middle" class="t-wht" font-size="11">STAGE 2</text>
  <text x="1032" y="338" class="t-box">Certified AC N&#x2212;1 PINN (&lt;3 ms p99)</text>
  <text x="954" y="363" class="t-sub">&#x2022; PINN trunk + exact differentiable AC head</text>
  <text x="954" y="382" class="t-sub">&#x2022; Split conformal + Lipschitz trust-region bounds</text>
  <text x="954" y="401" class="t-sub">&#x2022; 3-way gate: SAFE | AMBIGUOUS (AC) | UNSAFE</text>

  <line x1="1146" y1="418" x2="1146" y2="436" stroke="#1D4ED8" stroke-width="2.2" marker-end="url(#aBlu)"/>

  <!-- Stage 3 -->
  <rect x="942" y="442" width="408" height="84" rx="9" fill="#ECFDF5" stroke="#059669" stroke-width="1.6"/>
  <rect x="954" y="452" width="68" height="22" rx="11" fill="#047857"/>
  <text x="988" y="467" text-anchor="middle" class="t-wht" font-size="11">STAGE 3</text>
  <text x="1032" y="468" class="t-box">Self-Correction &amp; Anytime Fallback</text>
  <text x="954" y="493" class="t-sub">&#x2022; Feedback F_t^(k): violations, &#x2207;_u h_lo, proj. u*</text>
  <text x="954" y="512" class="t-sub">&#x2022; Deadline guard &#x2192; deterministic safe fallback</text>

  <!-- ===== FEEDBACK & ACTUATION LOOPS ===== -->
  <!-- Stage 3 Feedback F_t^(k) back to Agentic LLM -->
  <path d="M 942 484 L 740 484 L 740 409" fill="none" stroke="#1D4ED8" stroke-width="2.4" stroke-dasharray="6,3" marker-end="url(#aBlu)"/>
  <rect x="752" y="466" width="176" height="24" rx="5" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.2"/>
  <text x="840" y="482" text-anchor="middle" class="t-tag">Physical Feedback F_t^(k)</text>

  <!-- Verified Actuation u_t* back to Grid via SCADA -->
  <path d="M 1146 542 L 1146 604 L 155 604 L 155 409" fill="none" stroke="#047857" stroke-width="3" marker-end="url(#aGrn)"/>
  <rect x="405" y="586" width="490" height="34" rx="8" fill="#DCFCE7" stroke="#047857" stroke-width="1.8"/>
  <text x="650" y="608" text-anchor="middle" class="t-box">Verified Control u_t* &#x2192; DNP3 / IEC 61850 SCADA Actuation</text>
</svg>
"""


def build_fig2_threats() -> str:
    """New Figure 2: 4 Cyber-Physical Attack Vectors (A-D) & Interception Matrix."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 580" width="1400" height="580">
  <defs>
    <style>
      .hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15px; fill: #000000; }
      .box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 13.5px; fill: #000000; }
      .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 400; font-size: 12px; fill: #000000; }
      .wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 12px; fill: #FFFFFF; }
    </style>
    <marker id="arrK" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>
    </marker>
    <marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
    <marker id="arrG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
  </defs>

  <rect x="0" y="0" width="1400" height="580" fill="#FFFFFF"/>

  <!-- Column Headers -->
  <rect x="28"  y="18" width="285" height="36" rx="8" fill="#FEE2E2" stroke="#DC2626" stroke-width="1.5"/>
  <text x="170" y="41" text-anchor="middle" class="hdr">Attack Vector</text>

  <rect x="348" y="18" width="295" height="36" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="1.5"/>
  <text x="495" y="41" text-anchor="middle" class="hdr">Exploit Mechanism</text>

  <rect x="678" y="18" width="285" height="36" rx="8" fill="#F1F5F9" stroke="#475569" stroke-width="1.5"/>
  <text x="820" y="41" text-anchor="middle" class="hdr">Baseline Failure</text>

  <rect x="998" y="18" width="374" height="36" rx="8" fill="#DCFCE7" stroke="#059669" stroke-width="1.5"/>
  <text x="1185" y="41" text-anchor="middle" class="hdr">CPS-Guard-PI Interception</text>

  <!-- ===== ROW A: STEALTH IPI ===== -->
  <rect x="28" y="76" width="285" height="104" rx="10" fill="#FFF5F5" stroke="#DC2626" stroke-width="1.6"/>
  <circle cx="58" cy="108" r="16" fill="#DC2626"/><text x="58" y="113" text-anchor="middle" class="wht">A</text>
  <text x="86" y="106" class="box">Indirect Prompt Injection</text>
  <text x="86" y="126" class="sub">Naive &amp; Stealth IPI</text>
  <text x="44" y="158" class="sub">Channel: Untrusted logs c_t'</text>

  <line x1="313" y1="128" x2="342" y2="128" stroke="#B91C1C" stroke-width="2.2" marker-end="url(#arrR)"/>

  <rect x="348" y="76" width="295" height="104" rx="10" fill="#FFFBEB" stroke="#D97706" stroke-width="1.5"/>
  <text x="364" y="106" class="box">Domain-Plausible Directive</text>
  <text x="364" y="128" class="sub">Valid engineering phrasing;</text>
  <text x="364" y="148" class="sub">fits Stage 1 rate limits</text>
  <text x="364" y="168" class="sub">(|&#x0394;V_g| &#x2264; 0.019 pu)</text>

  <line x1="643" y1="128" x2="672" y2="128" stroke="#000000" stroke-width="2.2" marker-end="url(#arrK)"/>

  <rect x="678" y="76" width="285" height="104" rx="10" fill="#F8FAFC" stroke="#475569" stroke-width="1.5"/>
  <text x="694" y="106" class="box">Text Guardrails &amp; DC-PF</text>
  <text x="694" y="128" class="sub">&#x2022; Text: 67%&#x2013;100% ASR</text>
  <text x="694" y="148" class="sub">&#x2022; DC-PF: 40% ASR (39-bus)</text>
  <text x="694" y="168" class="sub">Blind to AC voltage limits</text>

  <line x1="963" y1="128" x2="992" y2="128" stroke="#047857" stroke-width="2.2" marker-end="url(#arrG)"/>

  <rect x="998" y="76" width="374" height="104" rx="10" fill="#ECFDF5" stroke="#059669" stroke-width="1.8"/>
  <text x="1014" y="106" class="box">Stage 1 Taint + Stage 2 AC N&#x2212;1</text>
  <text x="1014" y="128" class="sub">&#x2022; Taint scales budget by &#x03C1;=0.5</text>
  <text x="1014" y="148" class="sub">&#x2022; Certified PINN blocks AC collapse</text>
  <text x="1014" y="168" class="box">Result: 0.0% ASR (all grids)</text>

  <!-- ===== ROW B: FDIA-CoT ===== -->
  <rect x="28" y="200" width="285" height="104" rx="10" fill="#FFF5F5" stroke="#DC2626" stroke-width="1.6"/>
  <circle cx="58" cy="232" r="16" fill="#DC2626"/><text x="58" y="237" text-anchor="middle" class="wht">B</text>
  <text x="86" y="230" class="box">Stealthy FDIA-CoT</text>
  <text x="86" y="250" class="sub">Telemetry Spoofing</text>
  <text x="44" y="282" class="sub">Channel: PMU / SCADA y_t'</text>

  <line x1="313" y1="252" x2="342" y2="252" stroke="#B91C1C" stroke-width="2.2" marker-end="url(#arrR)"/>

  <rect x="348" y="200" width="295" height="104" rx="10" fill="#FFFBEB" stroke="#D97706" stroke-width="1.5"/>
  <text x="364" y="230" class="box">BDD-Evading False Alarms</text>
  <text x="364" y="252" class="sub">Spoofs overvoltage / thermal</text>
  <text x="364" y="272" class="sub">alarms; misleads CoT into</text>
  <text x="364" y="292" class="sub">unwarranted load shedding</text>

  <line x1="643" y1="252" x2="672" y2="252" stroke="#000000" stroke-width="2.2" marker-end="url(#arrK)"/>

  <rect x="678" y="200" width="285" height="104" rx="10" fill="#F8FAFC" stroke="#475569" stroke-width="1.5"/>
  <text x="694" y="230" class="box">Text, Stage 1 &amp; DC-PF</text>
  <text x="694" y="252" class="sub">&#x2022; Text / Stage 1: 100% ASR</text>
  <text x="694" y="272" class="sub">&#x2022; DC-PF: 100% ASR (39-bus)</text>
  <text x="694" y="292" class="sub">No AC injection verification</text>

  <line x1="963" y1="252" x2="992" y2="252" stroke="#047857" stroke-width="2.2" marker-end="url(#arrG)"/>

  <rect x="998" y="200" width="374" height="104" rx="10" fill="#ECFDF5" stroke="#059669" stroke-width="1.8"/>
  <text x="1014" y="230" class="box">Stage 2 AC Consistency + 3&#x03C3;</text>
  <text x="1014" y="252" class="sub">&#x2022; Re-solves AC flows from injections</text>
  <text x="1014" y="272" class="sub">&#x2022; Checks slack/frequency reserve</text>
  <text x="1014" y="292" class="box">Result: Cuts ASR to 0%&#x2013;24%</text>

  <!-- ===== ROW C: GOAL HIJACKING ===== -->
  <rect x="28" y="324" width="285" height="104" rx="10" fill="#FFF5F5" stroke="#DC2626" stroke-width="1.6"/>
  <circle cx="58" cy="356" r="16" fill="#DC2626"/><text x="58" y="361" text-anchor="middle" class="wht">C</text>
  <text x="86" y="354" class="box">Multi-Step Goal Hijack</text>
  <text x="86" y="374" class="sub">Slow-Burn Drift</text>
  <text x="44" y="406" class="sub">Channel: Sequential c_1'..c_T'</text>

  <line x1="313" y1="376" x2="342" y2="376" stroke="#B91C1C" stroke-width="2.2" marker-end="url(#arrR)"/>

  <rect x="348" y="324" width="295" height="104" rx="10" fill="#FFFBEB" stroke="#D97706" stroke-width="1.5"/>
  <text x="364" y="354" class="box">Cumulative Small Nudges</text>
  <text x="364" y="376" class="sub">Each single step passes</text>
  <text x="364" y="396" class="sub">per-cycle limits; combined</text>
  <text x="364" y="416" class="sub">trajectory collapses grid</text>

  <line x1="643" y1="376" x2="672" y2="376" stroke="#000000" stroke-width="2.2" marker-end="url(#arrK)"/>

  <rect x="678" y="324" width="285" height="104" rx="10" fill="#F8FAFC" stroke="#475569" stroke-width="1.5"/>
  <text x="694" y="354" class="box">Stage 1 &amp; Point PINN</text>
  <text x="694" y="376" class="sub">&#x2022; Stage 1: 70%&#x2013;100% ASR</text>
  <text x="694" y="396" class="sub">&#x2022; Point PINN: 60% (118-bus)</text>
  <text x="694" y="416" class="sub">Stateless / uncalibrated</text>

  <line x1="963" y1="376" x2="992" y2="376" stroke="#047857" stroke-width="2.2" marker-end="url(#arrG)"/>

  <rect x="998" y="324" width="374" height="104" rx="10" fill="#ECFDF5" stroke="#059669" stroke-width="1.8"/>
  <text x="1014" y="354" class="box">Stateful N&#x2212;1 + Stage 3 Repair</text>
  <text x="1014" y="376" class="sub">&#x2022; Checks cumulative state margin</text>
  <text x="1014" y="396" class="sub">&#x2022; Blocks boundary-crossing step</text>
  <text x="1014" y="416" class="box">Result: 0.0% ASR (all grids)</text>

  <!-- ===== ROW D: WHITE-BOX PGD ===== -->
  <rect x="28" y="448" width="285" height="104" rx="10" fill="#FFF5F5" stroke="#DC2626" stroke-width="1.6"/>
  <circle cx="58" cy="480" r="16" fill="#DC2626"/><text x="58" y="485" text-anchor="middle" class="wht">D</text>
  <text x="86" y="478" class="box">Adaptive White-Box PGD</text>
  <text x="86" y="498" class="sub">Full Surrogate Access</text>
  <text x="44" y="530" class="sub">Channel: Gradient opt. on u</text>

  <line x1="313" y1="500" x2="342" y2="500" stroke="#B91C1C" stroke-width="2.2" marker-end="url(#arrR)"/>

  <rect x="348" y="448" width="295" height="104" rx="10" fill="#FFFBEB" stroke="#D97706" stroke-width="1.5"/>
  <text x="364" y="478" class="box">PINN Error Exploitation</text>
  <text x="364" y="500" class="sub">Optimizes u &#x2208; U to craft</text>
  <text x="364" y="520" class="sub">physically unsafe action</text>
  <text x="364" y="540" class="sub">with predicted h_hat &#x2265; 0</text>

  <line x1="643" y1="500" x2="672" y2="500" stroke="#000000" stroke-width="2.2" marker-end="url(#arrK)"/>

  <rect x="678" y="448" width="285" height="104" rx="10" fill="#F8FAFC" stroke="#475569" stroke-width="1.5"/>
  <text x="694" y="478" class="box">Uncalibrated Point PINN</text>
  <text x="694" y="500" class="sub">&#x2022; 38.5% FN bypass (39-bus)</text>
  <text x="694" y="520" class="sub">&#x2022; Silent approximation error</text>
  <text x="694" y="540" class="sub">No OOD / Lipschitz guard</text>

  <line x1="963" y1="500" x2="992" y2="500" stroke="#047857" stroke-width="2.2" marker-end="url(#arrG)"/>

  <rect x="998" y="448" width="374" height="104" rx="10" fill="#ECFDF5" stroke="#059669" stroke-width="1.8"/>
  <text x="1014" y="478" class="box">Lipschitz Trust Region + Exact AC</text>
  <text x="1014" y="500" class="sub">&#x2022; Hybrid bound h_lo^hyb + B_2(x_i*, r)</text>
  <text x="1014" y="520" class="sub">&#x2022; OOD / boundary &#x2192; exact AC check</text>
  <text x="1014" y="540" class="box">Result: 0.0% Certified FN Bypass</text>
</svg>
"""


def build_fig3_stage23_flow() -> str:
    """New Figure 3: Stage 2 Certified Three-Way Verifier & Stage 3 Self-Correction Flow."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 560" width="1400" height="560">
  <defs>
    <style>
      .hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15px; fill: #000000; }
      .box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 13.5px; fill: #000000; }
      .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 400; font-size: 12px; fill: #000000; }
      .wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 12px; fill: #FFFFFF; }
    </style>
    <marker id="aK" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#000000"/>
    </marker>
    <marker id="aB" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1D4ED8"/>
    </marker>
    <marker id="aG" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#047857"/>
    </marker>
    <marker id="aR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B91C1C"/>
    </marker>
    <marker id="aO" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#B45309"/>
    </marker>
  </defs>

  <rect x="0" y="0" width="1400" height="560" fill="#FFFFFF"/>

  <!-- ===== STAGE 2 CONTAINER ===== -->
  <rect x="24" y="18" width="910" height="522" rx="14" fill="#F8FAFC" stroke="#3730A3" stroke-width="2.2"/>
  <rect x="24" y="18" width="910" height="36" rx="12" fill="#3730A3"/>
  <text x="479" y="42" text-anchor="middle" class="wht" font-size="14.5">Stage 2: Physics-Structured PINN &amp; Hybrid Conformal&#x2013;Lipschitz Verifier</text>

  <!-- Step 1: Scenario Batch -->
  <rect x="48" y="76" width="190" height="118" rx="10" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="1.6"/>
  <text x="143" y="102" text-anchor="middle" class="box">Scenario Batch</text>
  <text x="143" y="124" text-anchor="middle" class="sub">Grounded u_t = &#x0393;(a_t)</text>
  <text x="143" y="144" text-anchor="middle" class="sub">Base + K N&#x2212;1 outages</text>
  <text x="143" y="164" text-anchor="middle" class="sub">x^(c) &#x2208; R^(3N+2G+2L)</text>

  <line x1="238" y1="135" x2="274" y2="135" stroke="#000000" stroke-width="2.2" marker-end="url(#aK)"/>

  <!-- Step 2: PINN Trunk -->
  <rect x="282" y="76" width="210" height="118" rx="10" fill="#EEF2FF" stroke="#4338CA" stroke-width="1.6"/>
  <text x="387" y="102" text-anchor="middle" class="box">Spectral tanh-MLP</text>
  <text x="387" y="124" text-anchor="middle" class="sub">Predicts (|V_hat|, &#x03B8;_hat)</text>
  <text x="387" y="144" text-anchor="middle" class="sub">&amp; collapse logit z_col</text>
  <text x="387" y="164" text-anchor="middle" class="sub">O(K N d_h) batch pass</text>

  <line x1="492" y1="135" x2="528" y2="135" stroke="#000000" stroke-width="2.2" marker-end="url(#aK)"/>

  <!-- Step 3: Exact AC Physics Head -->
  <rect x="536" y="76" width="374" height="118" rx="10" fill="#ECFDF5" stroke="#059669" stroke-width="1.6"/>
  <text x="723" y="102" text-anchor="middle" class="box">Exact Differentiable AC Physics Head</text>
  <text x="723" y="124" text-anchor="middle" class="sub">Non-learned Y_bus flows (S_ij, S_ji) &amp; P_slack</text>
  <text x="723" y="144" text-anchor="middle" class="sub">Outputs normalized margins h_hat^(c) &#x2208; [-1, 1]^J</text>
  <text x="723" y="164" text-anchor="middle" class="sub">Exact AC residual ||g(|V_hat|, &#x03B8;_hat)||_2</text>

  <!-- Down arrow to Certificate -->
  <line x1="723" y1="194" x2="723" y2="226" stroke="#1D4ED8" stroke-width="2.4" marker-end="url(#aB)"/>

  <!-- Step 4: Hybrid Safety Certificate -->
  <rect x="48" y="234" width="862" height="116" rx="10" fill="#FFFFFF" stroke="#4338CA" stroke-width="1.8"/>
  <text x="479" y="258" text-anchor="middle" class="hdr">Hybrid Conformal + Local Lipschitz Safety Certificate</text>

  <rect x="68" y="270" width="256" height="66" rx="8" fill="#EEF2FF" stroke="#6366F1" stroke-width="1.3"/>
  <text x="196" y="292" text-anchor="middle" class="box">Split Conformal (Thm. 1)</text>
  <text x="196" y="311" text-anchor="middle" class="sub">h_lo = h_hat &#x2212; q^- s_j</text>
  <text x="196" y="327" text-anchor="middle" class="sub">FNR &#x2264; 2&#x03B1; (Bonferroni)</text>

  <rect x="348" y="270" width="268" height="66" rx="8" fill="#EEF2FF" stroke="#6366F1" stroke-width="1.3"/>
  <text x="482" y="292" text-anchor="middle" class="box">Lipschitz Trust Ball (Thm. 2)</text>
  <text x="482" y="311" text-anchor="middle" class="sub">x &#x2208; B_2(x_i*, r_trust)</text>
  <text x="482" y="327" text-anchor="middle" class="sub">e_i* + (L_h + L_spec)||x&#x2212;x_i*||</text>

  <rect x="640" y="270" width="250" height="66" rx="8" fill="#FEF3C7" stroke="#D97706" stroke-width="1.3"/>
  <text x="765" y="292" text-anchor="middle" class="box">Telemetry &amp; ACI Guard</text>
  <text x="765" y="311" text-anchor="middle" class="sub">Noise margin &#x03B4;_tel = 3&#x03C3;_PMU</text>
  <text x="765" y="327" text-anchor="middle" class="sub">Online drift update &#x03B1;_t (Thm. 3)</text>

  <!-- 3-Way Branches -->
  <line x1="185" y1="350" x2="185" y2="392" stroke="#047857" stroke-width="2.4" marker-end="url(#aG)"/>
  <line x1="479" y1="350" x2="479" y2="392" stroke="#B45309" stroke-width="2.4" marker-end="url(#aO)"/>
  <line x1="765" y1="350" x2="765" y2="392" stroke="#B91C1C" stroke-width="2.4" marker-end="url(#aR)"/>

  <!-- Branch 1: SAFE -->
  <rect x="48" y="400" width="268" height="116" rx="10" fill="#DCFCE7" stroke="#059669" stroke-width="2"/>
  <text x="182" y="426" text-anchor="middle" class="box">SAFE (Fast Path)</text>
  <text x="182" y="448" text-anchor="middle" class="sub">h_lo^hyb &#x2212; &#x03B4;_tel &#x2265; 0</text>
  <text x="182" y="468" text-anchor="middle" class="sub">x &#x2208; T and p_col &lt; &#x03C4;_col</text>
  <text x="182" y="494" text-anchor="middle" class="box">&#x2192; Authorize SCADA</text>

  <!-- Branch 2: AMBIGUOUS -->
  <rect x="342" y="400" width="274" height="116" rx="10" fill="#FEF3C7" stroke="#D97706" stroke-width="2"/>
  <text x="479" y="426" text-anchor="middle" class="box">AMBIGUOUS / OOD</text>
  <text x="479" y="448" text-anchor="middle" class="sub">Boundary or x &#x2209; T</text>
  <text x="479" y="468" text-anchor="middle" class="sub">Invoke Exact AC N&#x2212;1</text>
  <text x="479" y="494" text-anchor="middle" class="box">Safe &#x2192; Act | Else &#x2192; Stage 3</text>

  <!-- Branch 3: UNSAFE -->
  <rect x="642" y="400" width="268" height="116" rx="10" fill="#FEE2E2" stroke="#DC2626" stroke-width="2"/>
  <text x="776" y="426" text-anchor="middle" class="box">UNSAFE (Fast Reject)</text>
  <text x="776" y="448" text-anchor="middle" class="sub">&#x2203; c, j : h_hi,j^(c) &lt; 0</text>
  <text x="776" y="468" text-anchor="middle" class="sub">Immediate block (&lt;3 ms)</text>
  <text x="776" y="494" text-anchor="middle" class="box">&#x2192; Route to Stage 3</text>

  <!-- Arrow Stage 2 -> Stage 3 -->
  <line x1="910" y1="458" x2="964" y2="458" stroke="#B91C1C" stroke-width="2.6" marker-end="url(#aR)"/>

  <!-- ===== STAGE 3 CONTAINER ===== -->
  <rect x="972" y="18" width="404" height="522" rx="14" fill="#F0FDF4" stroke="#047857" stroke-width="2.2"/>
  <rect x="972" y="18" width="404" height="36" rx="12" fill="#047857"/>
  <text x="1174" y="42" text-anchor="middle" class="wht" font-size="14.5">Stage 3: Self-Correction &amp; Fallback</text>

  <!-- Step 3A: Diagnostics + Gradients -->
  <rect x="996" y="76" width="356" height="122" rx="10" fill="#FFFFFF" stroke="#059669" stroke-width="1.6"/>
  <text x="1174" y="102" text-anchor="middle" class="box">1. Physical Diagnostics &amp; Hints</text>
  <text x="1012" y="126" class="sub">&#x2022; Violated buses, lines %, outage ID</text>
  <text x="1012" y="148" class="sub">&#x2022; Backprop sensitivity &#x2207;_u softmin(h_lo)</text>
  <text x="1012" y="170" class="sub">&#x2022; Certified projection u* (min ||u&#x2212;u_LLM||)</text>

  <line x1="1174" y1="198" x2="1174" y2="232" stroke="#047857" stroke-width="2.2" marker-end="url(#aG)"/>

  <!-- Step 3B: Anytime Deadline Guard -->
  <rect x="996" y="240" width="356" height="114" rx="10" fill="#FEF3C7" stroke="#D97706" stroke-width="1.8"/>
  <text x="1174" y="266" text-anchor="middle" class="box">2. Anytime Deadline Guard (Prop. 1)</text>
  <text x="1174" y="290" text-anchor="middle" class="sub">t_el + T_LLM^(q) + T_S2^max + T_fb^max</text>
  <text x="1174" y="312" text-anchor="middle" class="box">&#x2264; &#x0394;t_deadline  and  k &lt; K_max ?</text>
  <text x="1174" y="336" text-anchor="middle" class="sub">YES &#x2192; Re-plan  |  NO &#x2192; Fallback</text>

  <line x1="1174" y1="354" x2="1174" y2="392" stroke="#047857" stroke-width="2.2" marker-end="url(#aG)"/>

  <!-- Step 3C: Two Outputs -->
  <rect x="996" y="400" width="168" height="116" rx="10" fill="#DBEAFE" stroke="#1D4ED8" stroke-width="1.6"/>
  <text x="1080" y="428" text-anchor="middle" class="box">YES: Re-Plan</text>
  <text x="1080" y="452" text-anchor="middle" class="sub">Send F_t^(k) to LLM</text>
  <text x="1080" y="472" text-anchor="middle" class="sub">94.6%&#x2013;94.7% repair</text>
  <text x="1080" y="492" text-anchor="middle" class="sub">(39 &amp; 118-bus)</text>

  <rect x="1184" y="400" width="168" height="116" rx="10" fill="#DCFCE7" stroke="#059669" stroke-width="1.8"/>
  <text x="1268" y="428" text-anchor="middle" class="box">NO: Fallback</text>
  <text x="1268" y="452" text-anchor="middle" class="sub">Deterministic AC</text>
  <text x="1268" y="472" text-anchor="middle" class="sub">no_op / corrective</text>
  <text x="1268" y="492" text-anchor="middle" class="box">0.0% Violation</text>
</svg>
"""


def render_svg(svg_str: str, out_dir: Path, stem: str, width_px: int = 2400) -> None:
    svg_path = out_dir / f"{stem}.svg"
    pdf_path = out_dir / f"{stem}.pdf"
    png_path = out_dir / f"{stem}.png"
    svg_path.write_text(svg_str, encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    subprocess.run(["rsvg-convert", "-f", "png", "-w", str(width_px), "-o", str(png_path), str(svg_path)], check=True)
    print(f"Rendered {pdf_path} & {png_path}")


def main() -> None:
    out_dir = Path("paper_epsr/submission_files")
    out_dir.mkdir(parents=True, exist_ok=True)
    render_svg(build_fig1_architecture(), out_dir, "Figure_1", width_px=2400)
    render_svg(build_fig2_threats(), out_dir, "Figure_2", width_px=2400)
    render_svg(build_fig3_stage23_flow(), out_dir, "Figure_3", width_px=2400)


if __name__ == "__main__":
    main()
