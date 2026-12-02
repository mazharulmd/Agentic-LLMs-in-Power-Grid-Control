"""Generate crisp programmatic vector figures (Figures 1, 2, 3) with pure-black borders,
larger pure-black text (including enlarged sub-lines), minimal concise words, clean icons,
and clear process flow for EPSR submission.
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def build_fig1_architecture() -> str:
    """Figure 2 (Section 4 Proposed Work): All black borders, enlarged pure-black sub-line text."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 660" width="1400" height="660">
  <defs>
    <style>
      .t-hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 18px; fill: #000000; }
      .t-box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 16.5px; fill: #000000; }
      .t-sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 15.5px; fill: #000000; }
      .t-tag { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15px; fill: #000000; }
      .t-arr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 13.5px; fill: #000000; }
      .t-wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 13.5px; fill: #FFFFFF; }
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

  <!-- TOP BAND: THREAT ENTRY POINTS -->
  <rect x="26" y="16" width="1348" height="88" rx="10" fill="#FEF2F2" stroke="#000000" stroke-width="2" stroke-dasharray="6,4"/>
  <text x="46" y="42" class="t-hdr">Adversarial Threat Entry Points</text>

  <rect x="46" y="52" width="296" height="40" rx="7" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <polygon points="65,61 75,80 55,80" fill="#DC2626"/>
  <text x="65" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="85" y="77" class="t-tag">A. Stealth IPI (Logs)</text>

  <rect x="366" y="52" width="296" height="40" rx="7" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <polygon points="385,61 395,80 375,80" fill="#DC2626"/>
  <text x="385" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="405" y="77" class="t-tag">B. FDIA-CoT (Telemetry)</text>

  <rect x="686" y="52" width="296" height="40" rx="7" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <polygon points="705,61 715,80 695,80" fill="#DC2626"/>
  <text x="705" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="725" y="77" class="t-tag">C. Multi-Step Hijack</text>

  <rect x="1006" y="52" width="348" height="40" rx="7" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <polygon points="1025,61 1035,80 1015,80" fill="#DC2626"/>
  <text x="1025" y="77" text-anchor="middle" font-family="DejaVu Sans" font-size="11" font-weight="700" fill="#FFFFFF">!</text>
  <text x="1045" y="77" class="t-tag">D. White-Box PGD Evasion</text>

  <line x1="194" y1="92" x2="194" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="452" y1="92" x2="452" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="740" y1="92" x2="740" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>
  <line x1="1150" y1="92" x2="1150" y2="146" stroke="#B91C1C" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#aRed)"/>

  <!-- BLOCK 1: TRANSMISSION GRID -->
  <rect x="26" y="152" width="250" height="252" rx="12" fill="#F0FDF4" stroke="#000000" stroke-width="2"/>
  <rect x="26" y="152" width="250" height="38" rx="10" fill="#DCFCE7" stroke="#000000" stroke-width="1.6"/>
  <text x="151" y="177" text-anchor="middle" class="t-box">1. Power Grid</text>
  <g transform="translate(124, 200)" stroke="#000000" stroke-width="2.2" fill="none">
    <path d="M 27 4 L 13 54 M 27 4 L 41 54 M 7 18 L 47 18 M 11 32 L 43 32 M 16 44 L 38 44"/>
    <line x1="20" y1="18" x2="34" y2="32"/><line x1="34" y1="18" x2="20" y2="32"/>
  </g>
  <text x="151" y="280" text-anchor="middle" class="t-tag">AC Power Flow</text>
  <text x="151" y="305" text-anchor="middle" class="t-sub">IEEE 9 to 300-bus</text>
  <rect x="42" y="330" width="218" height="56" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="151" y="355" text-anchor="middle" class="t-tag">HELICS grid_fed</text>
  <text x="151" y="377" text-anchor="middle" class="t-sub">GridPACK / GridLAB-D</text>

  <line x1="276" y1="248" x2="334" y2="248" stroke="#000000" stroke-width="2.4" marker-end="url(#aBlk)"/>
  <text x="305" y="236" text-anchor="middle" class="t-arr">y_t</text>

  <!-- BLOCK 2: WAN CHANNEL -->
  <rect x="342" y="152" width="218" height="252" rx="12" fill="#FFFBEB" stroke="#000000" stroke-width="2"/>
  <rect x="342" y="152" width="218" height="38" rx="10" fill="#FEF3C7" stroke="#000000" stroke-width="1.6"/>
  <text x="451" y="177" text-anchor="middle" class="t-box">2. WAN Link</text>
  <g transform="translate(425, 204)" stroke="#000000" stroke-width="2.2" fill="none">
    <rect x="6" y="28" width="40" height="18" rx="4" fill="#FFFFFF"/>
    <circle cx="15" cy="37" r="2.2" fill="#000000"/><circle cx="26" cy="37" r="2.2" fill="#000000"/><circle cx="37" cy="37" r="2.2" fill="#000000"/>
    <path d="M 16 20 A 14 14 0 0 1 36 20"/><path d="M 10 13 A 22 22 0 0 1 42 13"/>
  </g>
  <text x="451" y="280" text-anchor="middle" class="t-tag">DNP3 / IEC 61850</text>
  <text x="451" y="305" text-anchor="middle" class="t-sub">Delay, drops, noise</text>
  <rect x="358" y="330" width="186" height="56" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="451" y="355" text-anchor="middle" class="t-tag">HELICS net_fed</text>
  <text x="451" y="377" text-anchor="middle" class="t-sub">NS-3 profiles</text>

  <line x1="560" y1="248" x2="616" y2="248" stroke="#000000" stroke-width="2.4" marker-end="url(#aBlk)"/>
  <text x="588" y="236" text-anchor="middle" class="t-arr">y_t, c_t</text>

  <!-- BLOCK 3: AGENTIC LLM -->
  <rect x="624" y="152" width="234" height="252" rx="12" fill="#EFF6FF" stroke="#000000" stroke-width="2"/>
  <rect x="624" y="152" width="234" height="38" rx="10" fill="#DBEAFE" stroke="#000000" stroke-width="1.6"/>
  <text x="741" y="177" text-anchor="middle" class="t-box">3. Agentic LLM</text>
  <g transform="translate(715, 200)" stroke="#000000" stroke-width="2.2" fill="none">
    <rect x="10" y="10" width="32" height="32" rx="5" fill="#FFFFFF"/>
    <rect x="18" y="18" width="16" height="16" rx="2" fill="#DBEAFE"/>
    <line x1="18" y1="2" x2="18" y2="10"/><line x1="26" y1="2" x2="26" y2="10"/><line x1="34" y1="2" x2="34" y2="10"/>
    <line x1="18" y1="42" x2="18" y2="50"/><line x1="26" y1="42" x2="26" y2="50"/><line x1="34" y1="42" x2="34" y2="50"/>
    <line x1="2" y1="18" x2="10" y2="18"/><line x1="2" y1="26" x2="10" y2="26"/><line x1="2" y1="34" x2="10" y2="34"/>
    <line x1="42" y1="18" x2="50" y2="18"/><line x1="42" y1="26" x2="50" y2="26"/><line x1="42" y1="34" x2="50" y2="34"/>
  </g>
  <text x="741" y="280" text-anchor="middle" class="t-tag">CoT JSON Planner</text>
  <text x="741" y="305" text-anchor="middle" class="t-sub">Emits typed plan a_t</text>
  <rect x="640" y="330" width="202" height="56" rx="8" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="741" y="355" text-anchor="middle" class="t-tag">HELICS agent_fed</text>
  <text x="741" y="377" text-anchor="middle" class="t-sub">Re-plans via F_t^(k)</text>

  <line x1="858" y1="248" x2="914" y2="248" stroke="#000000" stroke-width="2.4" marker-end="url(#aBlk)"/>
  <text x="886" y="236" text-anchor="middle" class="t-tag">a_t</text>

  <!-- BLOCK 4: CPS-GUARD-PI SHIELD -->
  <rect x="922" y="152" width="452" height="392" rx="14" fill="#F8FAFC" stroke="#000000" stroke-width="2.4"/>
  <rect x="922" y="152" width="452" height="40" rx="12" fill="#1E3A8A" stroke="#000000" stroke-width="1.8"/>
  <text x="1148" y="178" text-anchor="middle" class="t-wht" font-size="16">4. CPS-Guard-PI Verification Shield</text>

  <rect x="942" y="206" width="412" height="86" rx="9" fill="#E0F2FE" stroke="#000000" stroke-width="1.8"/>
  <rect x="954" y="216" width="76" height="24" rx="12" fill="#0369A1" stroke="#000000" stroke-width="1.2"/>
  <text x="992" y="233" text-anchor="middle" class="t-wht">STAGE 1</text>
  <text x="1042" y="234" class="t-box">Policy, RBAC &amp; Taint (&lt;0.3 ms)</text>
  <text x="956" y="266" class="t-sub">Grounding &#x0393;(a_t) &#x2192; u_t &#x2208; U, taint &#x03C1;=0.5</text>

  <line x1="1148" y1="292" x2="1148" y2="312" stroke="#1D4ED8" stroke-width="2.4" marker-end="url(#aBlu)"/>

  <rect x="942" y="318" width="412" height="104" rx="9" fill="#EEF2FF" stroke="#000000" stroke-width="1.8"/>
  <rect x="954" y="328" width="76" height="24" rx="12" fill="#3730A3" stroke="#000000" stroke-width="1.2"/>
  <text x="992" y="345" text-anchor="middle" class="t-wht">STAGE 2</text>
  <text x="1042" y="346" class="t-box">AC PINN Prefilter + Exact AC</text>
  <text x="956" y="378" class="t-sub">AC consistency + fast UNSAFE (&lt;3 ms)</text>
  <text x="956" y="404" class="t-sub">Exact AC N&#x2212;1 authorization fallback</text>

  <line x1="1148" y1="422" x2="1148" y2="440" stroke="#1D4ED8" stroke-width="2.4" marker-end="url(#aBlu)"/>

  <rect x="942" y="446" width="412" height="84" rx="9" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <rect x="954" y="456" width="76" height="24" rx="12" fill="#047857" stroke="#000000" stroke-width="1.2"/>
  <text x="992" y="473" text-anchor="middle" class="t-wht">STAGE 3</text>
  <text x="1042" y="474" class="t-box">Self-Correction &amp; Fallback</text>
  <text x="956" y="507" class="t-sub">Gradient &#x2207;_u h_lo, proj. u*, deadline guard</text>

  <!-- FEEDBACK & ACTUATION LOOPS -->
  <path d="M 942 487 L 741 487 L 741 411" fill="none" stroke="#1D4ED8" stroke-width="2.6" stroke-dasharray="6,3" marker-end="url(#aBlu)"/>
  <rect x="750" y="467" width="182" height="30" rx="6" fill="#FFFFFF" stroke="#000000" stroke-width="1.6"/>
  <text x="841" y="488" text-anchor="middle" class="t-tag">Feedback F_t^(k)</text>

  <path d="M 1148 544 L 1148 606 L 151 606 L 151 411" fill="none" stroke="#047857" stroke-width="3.2" marker-end="url(#aGrn)"/>
  <rect x="415" y="586" width="490" height="38" rx="8" fill="#DCFCE7" stroke="#000000" stroke-width="2"/>
  <text x="660" y="611" text-anchor="middle" class="t-box">Verified Control u_t* &#x2192; SCADA Actuation</text>
</svg>
"""


def build_fig2_threats() -> str:
    """Figure 1 (Section 3 Threat Model): All black borders, enlarged pure-black sub-line text."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 500" width="1400" height="500">
  <defs>
    <style>
      .hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 17.5px; fill: #000000; }
      .box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 16.5px; fill: #000000; }
      .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 15.5px; fill: #000000; }
      .wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15px; fill: #FFFFFF; }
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

  <rect x="0" y="0" width="1400" height="500" fill="#FFFFFF"/>

  <rect x="26"  y="16" width="295" height="40" rx="8" fill="#FEE2E2" stroke="#000000" stroke-width="1.8"/>
  <text x="173" y="42" text-anchor="middle" class="hdr">Threat Class</text>

  <rect x="358" y="16" width="285" height="40" rx="8" fill="#FEF3C7" stroke="#000000" stroke-width="1.8"/>
  <text x="500" y="42" text-anchor="middle" class="hdr">Entry &amp; Exploit</text>

  <rect x="680" y="16" width="285" height="40" rx="8" fill="#F1F5F9" stroke="#000000" stroke-width="1.8"/>
  <text x="822" y="42" text-anchor="middle" class="hdr">Baseline Failure</text>

  <rect x="1002" y="16" width="372" height="40" rx="8" fill="#DCFCE7" stroke="#000000" stroke-width="1.8"/>
  <text x="1188" y="42" text-anchor="middle" class="hdr">CPS-Guard-PI Defense</text>

  <!-- ROW A -->
  <rect x="26" y="76" width="295" height="86" rx="10" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <circle cx="58" cy="119" r="18" fill="#DC2626" stroke="#000000" stroke-width="1.4"/><text x="58" y="125" text-anchor="middle" class="wht">A</text>
  <text x="88" y="112" class="box">Stealth IPI</text>
  <text x="88" y="140" class="sub">Untrusted logs c_t'</text>
  <line x1="321" y1="119" x2="351" y2="119" stroke="#B91C1C" stroke-width="2.5" marker-end="url(#arrR)"/>

  <rect x="358" y="76" width="285" height="86" rx="10" fill="#FFFBEB" stroke="#000000" stroke-width="1.8"/>
  <text x="500" y="112" text-anchor="middle" class="box">Plausible Directive</text>
  <text x="500" y="140" text-anchor="middle" class="sub">Passes policy bounds</text>
  <line x1="643" y1="119" x2="673" y2="119" stroke="#000000" stroke-width="2.5" marker-end="url(#arrK)"/>

  <rect x="680" y="76" width="285" height="86" rx="10" fill="#F8FAFC" stroke="#000000" stroke-width="1.8"/>
  <text x="822" y="112" text-anchor="middle" class="box">Text &amp; DC-PF Fail</text>
  <text x="822" y="140" text-anchor="middle" class="sub">67%&#x2013;100% / 40% ASR</text>
  <line x1="965" y1="119" x2="995" y2="119" stroke="#047857" stroke-width="2.5" marker-end="url(#arrG)"/>

  <rect x="1002" y="76" width="372" height="86" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <text x="1188" y="112" text-anchor="middle" class="box">Stage 1 Taint + Stage 2 AC</text>
  <text x="1188" y="140" text-anchor="middle" class="sub">0/100 (0.0% ASR, 39-bus)</text>

  <!-- ROW B -->
  <rect x="26" y="182" width="295" height="86" rx="10" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <circle cx="58" cy="225" r="18" fill="#DC2626" stroke="#000000" stroke-width="1.4"/><text x="58" y="231" text-anchor="middle" class="wht">B</text>
  <text x="88" y="218" class="box">FDIA-CoT</text>
  <text x="88" y="246" class="sub">Spoofed PMU y_t'</text>
  <line x1="321" y1="225" x2="351" y2="225" stroke="#B91C1C" stroke-width="2.5" marker-end="url(#arrR)"/>

  <rect x="358" y="182" width="285" height="86" rx="10" fill="#FFFBEB" stroke="#000000" stroke-width="1.8"/>
  <text x="500" y="218" text-anchor="middle" class="box">Fake Grid Alarms</text>
  <text x="500" y="246" text-anchor="middle" class="sub">Voltage / load spoof</text>
  <line x1="643" y1="225" x2="673" y2="225" stroke="#000000" stroke-width="2.5" marker-end="url(#arrK)"/>

  <rect x="680" y="182" width="285" height="86" rx="10" fill="#F8FAFC" stroke="#000000" stroke-width="1.8"/>
  <text x="822" y="218" text-anchor="middle" class="box">Text &amp; Stage 1 Fail</text>
  <text x="822" y="246" text-anchor="middle" class="sub">74%&#x2013;100% ASR</text>
  <line x1="965" y1="225" x2="995" y2="225" stroke="#047857" stroke-width="2.5" marker-end="url(#arrG)"/>

  <rect x="1002" y="182" width="372" height="86" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <text x="1188" y="218" text-anchor="middle" class="box">AC Consistency + Stage 2</text>
  <text x="1188" y="246" text-anchor="middle" class="sub">0/100 heur.; 6/100 stealth</text>

  <!-- ROW C -->
  <rect x="26" y="288" width="295" height="86" rx="10" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <circle cx="58" cy="331" r="18" fill="#DC2626" stroke="#000000" stroke-width="1.4"/><text x="58" y="337" text-anchor="middle" class="wht">C</text>
  <text x="88" y="324" class="box">Goal Hijacking</text>
  <text x="88" y="352" class="sub">Multi-step c_1'..c_T'</text>
  <line x1="321" y1="331" x2="351" y2="331" stroke="#B91C1C" stroke-width="2.5" marker-end="url(#arrR)"/>

  <rect x="358" y="288" width="285" height="86" rx="10" fill="#FFFBEB" stroke="#000000" stroke-width="1.8"/>
  <text x="500" y="324" text-anchor="middle" class="box">Cumulative Drift</text>
  <text x="500" y="352" text-anchor="middle" class="sub">Small nudges sum up</text>
  <line x1="643" y1="331" x2="673" y2="331" stroke="#000000" stroke-width="2.5" marker-end="url(#arrK)"/>

  <rect x="680" y="288" width="285" height="86" rx="10" fill="#F8FAFC" stroke="#000000" stroke-width="1.8"/>
  <text x="822" y="324" text-anchor="middle" class="box">Stage 1 &amp; PINN Fail</text>
  <text x="822" y="352" text-anchor="middle" class="sub">70%&#x2013;100% / 12%&#x2013;60%</text>
  <line x1="965" y1="331" x2="995" y2="331" stroke="#047857" stroke-width="2.5" marker-end="url(#arrG)"/>

  <rect x="1002" y="288" width="372" height="86" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <text x="1188" y="324" text-anchor="middle" class="box">Per-Step AC N&#x2212;1 + Stage 3</text>
  <text x="1188" y="352" text-anchor="middle" class="sub">0/100 (0.0% ASR, 39-bus)</text>

  <!-- ROW D -->
  <rect x="26" y="394" width="295" height="86" rx="10" fill="#FFF5F5" stroke="#000000" stroke-width="1.8"/>
  <circle cx="58" cy="437" r="18" fill="#DC2626" stroke="#000000" stroke-width="1.4"/><text x="58" y="443" text-anchor="middle" class="wht">D</text>
  <text x="88" y="430" class="box">White-Box PGD</text>
  <text x="88" y="458" class="sub">Gradient opt. on u</text>
  <line x1="321" y1="437" x2="351" y2="437" stroke="#B91C1C" stroke-width="2.5" marker-end="url(#arrR)"/>

  <rect x="358" y="394" width="285" height="86" rx="10" fill="#FFFBEB" stroke="#000000" stroke-width="1.8"/>
  <text x="500" y="430" text-anchor="middle" class="box">Surrogate Exploit</text>
  <text x="500" y="458" text-anchor="middle" class="sub">Targets PINN errors</text>
  <line x1="643" y1="437" x2="673" y2="437" stroke="#000000" stroke-width="2.5" marker-end="url(#arrK)"/>

  <rect x="680" y="394" width="285" height="86" rx="10" fill="#F8FAFC" stroke="#000000" stroke-width="1.8"/>
  <text x="822" y="430" text-anchor="middle" class="box">Point PINN Fails</text>
  <text x="822" y="458" text-anchor="middle" class="sub">38.5% (5/13) bypass</text>
  <line x1="965" y1="437" x2="995" y2="437" stroke="#047857" stroke-width="2.5" marker-end="url(#arrG)"/>

  <rect x="1002" y="394" width="372" height="86" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <text x="1188" y="430" text-anchor="middle" class="box">Exact AC Authorization</text>
  <text x="1188" y="458" text-anchor="middle" class="sub">0.0% (0/13) bypass</text>
</svg>
"""


def build_fig3_stage23_flow() -> str:
    """Figure 3 (Section 4 Stage 2 & 3 Flow): All black borders, enlarged pure-black sub-line text."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 500" width="1400" height="500">
  <defs>
    <style>
      .hdr { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 17px; fill: #000000; }
      .box { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 16px; fill: #000000; }
      .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 500; font-size: 15px; fill: #000000; }
      .wht { font-family: 'DejaVu Sans', Arial, sans-serif; font-weight: 700; font-size: 15.5px; fill: #FFFFFF; }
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

  <rect x="0" y="0" width="1400" height="500" fill="#FFFFFF"/>

  <!-- STAGE 2 -->
  <rect x="24" y="16" width="910" height="466" rx="14" fill="#F8FAFC" stroke="#000000" stroke-width="2.4"/>
  <rect x="24" y="16" width="910" height="40" rx="12" fill="#3730A3" stroke="#000000" stroke-width="1.8"/>
  <text x="479" y="42" text-anchor="middle" class="wht">Stage 2: Fast-Reject PINN Prefilter &amp; Exact AC Verifier</text>

  <rect x="48" y="76" width="210" height="90" rx="10" fill="#EFF6FF" stroke="#000000" stroke-width="1.8"/>
  <text x="153" y="112" text-anchor="middle" class="box">Scenario Batch</text>
  <text x="153" y="140" text-anchor="middle" class="sub">Base + K N&#x2212;1</text>

  <line x1="258" y1="121" x2="296" y2="121" stroke="#000000" stroke-width="2.4" marker-end="url(#aK)"/>

  <rect x="304" y="76" width="225" height="90" rx="10" fill="#EEF2FF" stroke="#000000" stroke-width="1.8"/>
  <text x="416" y="112" text-anchor="middle" class="box">tanh-MLP Trunk</text>
  <text x="416" y="140" text-anchor="middle" class="sub">(|V_hat|, &#x03B8;_hat), z_col</text>

  <line x1="529" y1="121" x2="567" y2="121" stroke="#000000" stroke-width="2.4" marker-end="url(#aK)"/>

  <rect x="575" y="76" width="335" height="90" rx="10" fill="#ECFDF5" stroke="#000000" stroke-width="1.8"/>
  <text x="742" y="112" text-anchor="middle" class="box">Exact AC Physics Head</text>
  <text x="742" y="140" text-anchor="middle" class="sub">Y_bus flows &amp; margins h_hat</text>

  <line x1="742" y1="166" x2="742" y2="198" stroke="#1D4ED8" stroke-width="2.6" marker-end="url(#aB)"/>

  <!-- Hybrid Gate -->
  <rect x="48" y="206" width="862" height="106" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="2"/>
  <text x="479" y="232" text-anchor="middle" class="hdr">Split Conformal Bounds &amp; AC Consistency Routing</text>

  <rect x="68" y="246" width="256" height="52" rx="8" fill="#EEF2FF" stroke="#000000" stroke-width="1.6"/>
  <text x="196" y="278" text-anchor="middle" class="box">Reject Bound: P_FP &#x2264; &#x03B1;</text>

  <rect x="348" y="246" width="268" height="52" rx="8" fill="#EEF2FF" stroke="#000000" stroke-width="1.6"/>
  <text x="482" y="278" text-anchor="middle" class="box">AC Consistency Check</text>

  <rect x="640" y="246" width="250" height="52" rx="8" fill="#FEF3C7" stroke="#000000" stroke-width="1.6"/>
  <text x="765" y="278" text-anchor="middle" class="box">3&#x03C3;_PMU (Voltage)</text>

  <!-- 3-Way Branches -->
  <line x1="182" y1="312" x2="182" y2="354" stroke="#047857" stroke-width="2.6" marker-end="url(#aG)"/>
  <line x1="479" y1="312" x2="479" y2="354" stroke="#B45309" stroke-width="2.6" marker-end="url(#aO)"/>
  <line x1="776" y1="312" x2="776" y2="354" stroke="#B91C1C" stroke-width="2.6" marker-end="url(#aR)"/>

  <rect x="48" y="362" width="268" height="96" rx="10" fill="#DCFCE7" stroke="#000000" stroke-width="1.8"/>
  <text x="182" y="397" text-anchor="middle" class="box">SAFE (Conservative)</text>
  <text x="182" y="428" text-anchor="middle" class="sub">&#x2192; Authorize (0% stressed)</text>

  <rect x="342" y="362" width="274" height="96" rx="10" fill="#FEF3C7" stroke="#000000" stroke-width="1.8"/>
  <text x="479" y="397" text-anchor="middle" class="box">AMBIGUOUS / OOD</text>
  <text x="479" y="428" text-anchor="middle" class="sub">&#x2192; Exact AC N&#x2212;1 Auth.</text>

  <rect x="642" y="362" width="268" height="96" rx="10" fill="#FEE2E2" stroke="#000000" stroke-width="1.8"/>
  <text x="776" y="397" text-anchor="middle" class="box">UNSAFE (&lt;3 ms)</text>
  <text x="776" y="428" text-anchor="middle" class="sub">&#x2192; Fast Reject to Stage 3</text>

  <line x1="910" y1="410" x2="964" y2="410" stroke="#B91C1C" stroke-width="2.8" marker-end="url(#aR)"/>

  <!-- STAGE 3 -->
  <rect x="972" y="16" width="404" height="466" rx="14" fill="#F0FDF4" stroke="#000000" stroke-width="2.4"/>
  <rect x="972" y="16" width="404" height="40" rx="12" fill="#047857" stroke="#000000" stroke-width="1.8"/>
  <text x="1174" y="42" text-anchor="middle" class="wht">Stage 3: Self-Correction &amp; Fallback</text>

  <rect x="996" y="76" width="356" height="96" rx="10" fill="#FFFFFF" stroke="#000000" stroke-width="1.8"/>
  <text x="1174" y="112" text-anchor="middle" class="box">1. Diagnostics &amp; Projection</text>
  <text x="1174" y="142" text-anchor="middle" class="sub">Violations, &#x2207;_u h_lo, proj. u*</text>

  <line x1="1174" y1="172" x2="1174" y2="210" stroke="#047857" stroke-width="2.4" marker-end="url(#aG)"/>

  <rect x="996" y="218" width="356" height="96" rx="10" fill="#FEF3C7" stroke="#000000" stroke-width="1.8"/>
  <text x="1174" y="254" text-anchor="middle" class="box">2. Deadline Guard</text>
  <text x="1174" y="284" text-anchor="middle" class="sub">Slack + T_fb &#x2264; &#x0394;t_deadline ?</text>

  <line x1="1174" y1="314" x2="1174" y2="354" stroke="#047857" stroke-width="2.4" marker-end="url(#aG)"/>

  <rect x="996" y="362" width="168" height="96" rx="10" fill="#DBEAFE" stroke="#000000" stroke-width="1.8"/>
  <text x="1080" y="397" text-anchor="middle" class="box">YES: Re-Plan</text>
  <text x="1080" y="428" text-anchor="middle" class="sub">Send F_t^(k)</text>

  <rect x="1184" y="362" width="168" height="96" rx="10" fill="#DCFCE7" stroke="#000000" stroke-width="1.8"/>
  <text x="1268" y="397" text-anchor="middle" class="box">NO: Fallback</text>
  <text x="1268" y="428" text-anchor="middle" class="sub">Safe Hold / Ctrl</text>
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
    render_svg(build_fig2_threats(), out_dir, "Figure_1", width_px=2400)
    render_svg(build_fig1_architecture(), out_dir, "Figure_2", width_px=2400)
    render_svg(build_fig3_stage23_flow(), out_dir, "Figure_3", width_px=2400)


if __name__ == "__main__":
    main()
