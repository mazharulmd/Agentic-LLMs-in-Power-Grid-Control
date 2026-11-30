"""Generate a clean, minimalist, IEEE/Elsevier-grade TRUE VECTOR architecture diagram.

Writes ``paper/figures/fig0_architecture.svg`` with crisp geometric engineering
icons, orthogonal routing, true typographic subscripts, and zero text overflow,
then renders true vector PDF + 300-DPI PNG via ``rsvg-convert``.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

SVG_CONTENT = r"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 560" width="1120" height="560">
  <defs>
    <style>
      .zone       { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 11.5px; font-weight: 700; letter-spacing: 0.35px; }
      .card-title { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 11.2px; font-weight: 700; fill: #0F172A; }
      .card-sub   { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.6px; fill: #334155; }
      .badge      { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.0px; font-weight: 700; fill: #FFFFFF; }
      .lbl        { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.8px; font-weight: 600; fill: #1E293B; }
      .lbl-sub    { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 8.8px; fill: #475569; }
      .step-num   { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.5px; font-weight: 700; fill: #FFFFFF; }
      .threat-lbl { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 9.4px; font-weight: 700; fill: #991B1B; }
      .threat-sub { font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif; font-size: 8.5px; fill: #7F1D1D; }
      .sub        { font-size: 7.4px; }
    </style>

    <!-- Arrowhead markers -->
    <marker id="arr-dark" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#334155"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#1D4ED8"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#047857"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#B91C1C"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.2" markerHeight="6.2" orient="auto-start-reverse">
      <path d="M 0 1.5 L 9 5 L 0 8.5 z" fill="#B45309"/>
    </marker>
  </defs>

  <!-- Pure White Canvas -->
  <rect x="0" y="0" width="1120" height="560" fill="#FFFFFF"/>

  <!-- ================= ZONE 1: CONTROL CENTER (TOP) ================= -->
  <rect x="214" y="18" width="888" height="342" rx="10" fill="#F8FAFC" stroke="#94A3B8" stroke-width="1.3"/>
  <text x="232" y="40" class="zone" fill="#1E3A5F">SUPERVISORY CONTROL CENTER  —  CPS-GUARD-PI VERIFICATION &amp; SELF-CORRECTION LAYER</text>

  <!-- ================= ZONE 2: ADVERSARIAL THREAT INPUTS (LEFT) ================= -->
  <rect x="16" y="18" width="178" height="342" rx="10" fill="#FEF2F2" stroke="#DC2626" stroke-width="1.1" stroke-dasharray="5,4"/>
  <text x="105" y="40" text-anchor="middle" class="zone" fill="#991B1B">THREAT VECTORS</text>

  <!-- Threat A -->
  <rect x="26" y="62" width="158" height="74" rx="7" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1.1"/>
  <g transform="translate(36, 77)" stroke="#B91C1C" stroke-width="1.5" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M3 1h8l5 5v14a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2z"/>
    <path d="M11 1v5h5"/>
    <line x1="8.5" y1="9.5" x2="8.5" y2="14.5"/>
    <circle cx="8.5" cy="18" r="0.8" fill="#B91C1C"/>
  </g>
  <text x="60" y="86" class="threat-lbl">Threat A: Stealth IPI</text>
  <text x="60" y="102" class="threat-sub">Poisoned IED &amp; historian</text>
  <text x="60" y="116" class="threat-sub">logs (valid syntax)</text>

  <!-- Threat B -->
  <rect x="26" y="154" width="158" height="74" rx="7" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1.1"/>
  <g transform="translate(34, 173)" stroke="#B91C1C" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="0,11 4.5,11 7.5,3 11.5,19 15,8 17.5,11 21,11"/>
  </g>
  <text x="60" y="178" class="threat-lbl">Threat B: FDIA-CoT</text>
  <text x="60" y="194" class="threat-sub">BDD-evading voltage &amp;</text>
  <text x="60" y="208" class="threat-sub">thermal alarm spoofing</text>

  <!-- Threats C & D -->
  <rect x="26" y="246" width="158" height="84" rx="7" fill="#FFFFFF" stroke="#FCA5A5" stroke-width="1.1"/>
  <g transform="translate(36, 266)" stroke="#B91C1C" stroke-width="1.5" fill="none">
    <circle cx="9.5" cy="9.5" r="8.5"/>
    <circle cx="9.5" cy="9.5" r="4.8"/>
    <circle cx="9.5" cy="9.5" r="1.4" fill="#B91C1C"/>
  </g>
  <text x="60" y="270" class="threat-lbl">Threats C &amp; D</text>
  <text x="60" y="286" class="threat-sub">Multi-step goal hijack</text>
  <text x="60" y="300" class="threat-sub">&amp; adaptive white-box</text>
  <text x="60" y="314" class="threat-sub">PGD surrogate evasion</text>

  <!-- ================= ZONE 3: CO-SIMULATION PLANT (BOTTOM) ================= -->
  <rect x="16" y="396" width="1086" height="148" rx="10" fill="#F1F5F9" stroke="#64748B" stroke-width="1.2" stroke-dasharray="6,4"/>
  <text x="34" y="418" class="zone" fill="#334155">HELICS 3.x TIME-SYNCHRONIZED CYBER-PHYSICAL CO-SIMULATION TESTBED</text>

  <!-- ====================================================================== -->
  <!-- CONTROL CENTER CARDS (TOP PIPELINE)                                    -->
  <!-- ====================================================================== -->

  <!-- CARD 1: Agentic LLM Planner -->
  <rect x="234" y="60" width="198" height="118" rx="8" fill="#FFFFFF" stroke="#4F46E5" stroke-width="1.6"/>
  <rect x="234" y="60" width="198" height="28" rx="8" fill="#EEF2FF"/>
  <line x1="234" y1="88" x2="432" y2="88" stroke="#C7D2FE" stroke-width="1"/>
  <circle cx="250" cy="74" r="8.5" fill="#4F46E5"/>
  <text x="250" y="77.5" text-anchor="middle" class="step-num">1</text>
  <g transform="translate(264, 65.5)" stroke="#4338CA" stroke-width="1.35" fill="none">
    <rect x="4" y="4" width="9" height="9" rx="1.8"/>
    <line x1="6.8" y1="1.2" x2="6.8" y2="4"/><line x1="10.2" y1="1.2" x2="10.2" y2="4"/>
    <line x1="6.8" y1="13" x2="6.8" y2="15.8"/><line x1="10.2" y1="13" x2="10.2" y2="15.8"/>
    <line x1="1.2" y1="6.8" x2="4" y2="6.8"/><line x1="1.2" y1="10.2" x2="4" y2="10.2"/>
    <line x1="13" y1="6.8" x2="15.8" y2="6.8"/><line x1="13" y1="10.2" x2="15.8" y2="10.2"/>
  </g>
  <text x="286" y="78" class="card-title" fill="#312E81">Agentic LLM Planner</text>
  <text x="246" y="108" class="card-sub">• Ingests telemetry y<tspan dy="2.5" class="sub">t</tspan><tspan dy="-2.5"> &amp; logs c</tspan><tspan dy="2.5" class="sub">t</tspan></text>
  <text x="246" y="126" class="card-sub">• CoT reasoning + JSON tool-use</text>
  <text x="246" y="144" class="card-sub">• Emits typed plan a<tspan dy="2.5" class="sub">t</tspan><tspan dy="-2.5"> ∈ A</tspan><tspan dy="-3" class="sub">K</tspan></text>
  <text x="246" y="164" class="lbl-sub" font-style="italic">(Qwen2.5 / Llama-3.1 / GPT-4o)</text>

  <!-- CARD 2: Stage 1 Policy Filter -->
  <rect x="488" y="60" width="198" height="118" rx="8" fill="#FFFFFF" stroke="#B45309" stroke-width="1.6"/>
  <rect x="488" y="60" width="198" height="28" rx="8" fill="#FEF3C7"/>
  <line x1="488" y1="88" x2="686" y2="88" stroke="#FDE68A" stroke-width="1"/>
  <circle cx="504" cy="74" r="8.5" fill="#B45309"/>
  <text x="504" y="77.5" text-anchor="middle" class="step-num">2</text>
  <g transform="translate(518, 65.5)" stroke="#92400E" stroke-width="1.45" fill="none" stroke-linejoin="round">
    <path d="M8.5 1 L15 3.8 V8.5 C15 12.5 12 15.4 8.5 16.6 C5 15.4 2 12.5 2 8.5 V3.8 Z"/>
    <polyline points="5.5,8.5 7.8,10.8 11.8,6.4"/>
  </g>
  <text x="540" y="78" class="card-title" fill="#78350F">Stage 1: Policy Filter</text>
  <text x="500" y="108" class="card-sub">• Closed grammar &amp; RBAC scope</text>
  <text x="500" y="126" class="card-sub">• Box bounds U &amp; rate limits</text>
  <text x="500" y="144" class="card-sub">• Taint budget tightening (ρ = 0.5)</text>
  <text x="500" y="164" class="lbl-sub" font-style="italic">Deterministic O(|a<tspan dy="2" class="sub">t</tspan><tspan dy="-2">|), &lt;0.3 ms</tspan></text>

  <!-- CARD 3: Stage 2 Physics-Informed Verifier -->
  <rect x="748" y="56" width="336" height="148" rx="8" fill="#FFFFFF" stroke="#047857" stroke-width="1.8"/>
  <rect x="748" y="56" width="336" height="28" rx="8" fill="#D1FAE5"/>
  <line x1="748" y1="84" x2="1084" y2="84" stroke="#A7F3D0" stroke-width="1"/>
  <circle cx="764" cy="70" r="8.5" fill="#047857"/>
  <text x="764" y="73.5" text-anchor="middle" class="step-num">3</text>
  <g transform="translate(778, 61.5)" stroke="#065F46" stroke-width="1.5" fill="none">
    <circle cx="8.5" cy="8.5" r="7.5"/>
    <path d="M3.2 8.5 Q5.8 3.2 8.5 8.5 T13.8 8.5"/>
  </g>
  <text x="801" y="74" class="card-title" fill="#064E3B">Stage 2: Physics-Informed Verifier</text>
  <text x="760" y="103" class="card-sub">• PINN trunk + exact differentiable AC Physics Head</text>
  <text x="760" y="120" class="card-sub">• Batch check: Base + K credible N−1 (&lt;3.0 ms p99)</text>
  <text x="760" y="137" class="card-sub">• Hybrid bound: Split Conformal + Lipschitz trust region</text>
  <text x="760" y="154" class="card-sub">• Telemetry margin δ<tspan dy="2.5" class="sub">tel</tspan><tspan dy="-2.5"> = 3σ</tspan><tspan dy="2.5" class="sub">PMU</tspan><tspan dy="-2.5"> + collapse detector</tspan></text>
  <!-- 3-Way Decision Pills -->
  <rect x="760" y="169" width="66" height="22" rx="4" fill="#047857"/>
  <text x="793" y="183.5" text-anchor="middle" class="badge">SAFE</text>
  <rect x="834" y="169" width="76" height="22" rx="4" fill="#B91C1C"/>
  <text x="872" y="183.5" text-anchor="middle" class="badge">UNSAFE</text>
  <rect x="918" y="169" width="154" height="22" rx="4" fill="#B45309"/>
  <text x="995" y="183.5" text-anchor="middle" class="badge">AMBIGUOUS → Exact AC</text>

  <!-- CARD 4: Stage 3 Self-Correction -->
  <rect x="364" y="232" width="302" height="110" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.6"/>
  <rect x="364" y="232" width="302" height="28" rx="8" fill="#DBEAFE"/>
  <line x1="364" y1="260" x2="666" y2="260" stroke="#BFDBFE" stroke-width="1"/>
  <circle cx="380" cy="246" r="8.5" fill="#1D4ED8"/>
  <text x="380" y="249.5" text-anchor="middle" class="step-num">4</text>
  <g transform="translate(394, 237.5)" stroke="#1E40AF" stroke-width="1.5" fill="none" stroke-linecap="round">
    <path d="M13.5 6.5A5.6 5.6 0 0 0 3.8 5.2"/>
    <polyline points="2.3,2.8 3.8,5.6 6.6,4.2"/>
    <path d="M3.5 10.5A5.6 5.6 0 0 0 13.2 11.8"/>
    <polyline points="14.7,14.2 13.2,11.4 10.4,12.8"/>
  </g>
  <text x="416" y="250" class="card-title" fill="#1E3A8A">Stage 3: Physics-Guided Self-Correction</text>
  <text x="376" y="279" class="card-sub">• Structured violations (bus voltage p.u., line %, N−1)</text>
  <text x="376" y="296" class="card-sub">• Gradient control sensitivity hints: sign(∇<tspan dy="2.5" class="sub">u</tspan><tspan dy="-2.5"> h</tspan><tspan dy="2.5" class="sub">lo</tspan><tspan dy="-2.5">)</tspan></text>
  <text x="376" y="313" class="card-sub">• Certified minimal-deviation projection u* ∈ U</text>
  <text x="376" y="331" class="lbl-sub" font-style="italic">Iterative LLM re-planning (round k ≤ K<tspan dy="2" class="sub">max</tspan><tspan dy="-2">)</tspan></text>

  <!-- CARD 5: Deadline Guard & Safe Fallback -->
  <rect x="728" y="232" width="268" height="110" rx="8" fill="#FFFFFF" stroke="#C2410C" stroke-width="1.6"/>
  <rect x="728" y="232" width="268" height="28" rx="8" fill="#FFEDD5"/>
  <line x1="728" y1="260" x2="996" y2="260" stroke="#FED7AA" stroke-width="1"/>
  <g transform="translate(740, 237.5)" stroke="#9A3412" stroke-width="1.45" fill="none" stroke-linecap="round">
    <circle cx="8.5" cy="10" r="6.2"/>
    <line x1="8.5" y1="10" x2="8.5" y2="6.5"/>
    <line x1="8.5" y1="10" x2="11.5" y2="10"/>
    <line x1="6.5" y1="2" x2="10.5" y2="2"/>
  </g>
  <text x="763" y="250" class="card-title" fill="#7C2D12">Deadline Guard &amp; Safe Fallback</text>
  <text x="740" y="279" class="card-sub">• Anytime guard: t<tspan dy="2.5" class="sub">el</tspan><tspan dy="-2.5"> + T</tspan><tspan dy="2.5" class="sub">LLM</tspan><tspan dy="-2.5"> + T</tspan><tspan dy="2.5" class="sub">V</tspan><tspan dy="-2.5"> ≤ Δt</tspan></text>
  <text x="740" y="297" class="card-sub">• If deadline reached: bypass LLM</text>
  <text x="740" y="315" class="card-sub">• Execute deterministic exact-AC Hold or</text>
  <text x="740" y="330" class="card-sub">  sensitivity-guided corrective control</text>

  <!-- ====================================================================== -->
  <!-- CO-SIMULATION PLANT CARDS (BOTTOM ROW)                                 -->
  <!-- ====================================================================== -->

  <!-- BOTTOM 1: GridPACK & GridLAB-D -->
  <rect x="34" y="434" width="308" height="94" rx="8" fill="#FFFFFF" stroke="#0F766E" stroke-width="1.6"/>
  <g transform="translate(48, 458)" stroke="#0F766E" stroke-width="1.55" fill="none" stroke-linejoin="round" stroke-linecap="round">
    <path d="M13 2 L5.5 40 M13 2 L20.5 40"/>
    <line x1="2.5" y1="11.5" x2="23.5" y2="11.5"/>
    <line x1="1" y1="21" x2="25" y2="21"/>
    <line x1="7.5" y1="30.5" x2="18.5" y2="30.5"/>
    <line x1="8.5" y1="11.5" x2="18.5" y2="21"/>
    <line x1="17.5" y1="11.5" x2="7.5" y2="21"/>
  </g>
  <text x="84" y="458" class="card-title" fill="#134E4A">Physical Grid (GridPACK / GridLAB-D)</text>
  <text x="84" y="477" class="card-sub">• Nonlinear AC power flow &amp; Q-limits</text>
  <text x="84" y="494" class="card-sub">• IEEE 39-, 118-, 300-bus &amp; N−1 dynamics</text>
  <text x="84" y="511" class="card-sub">• T&amp;D feeder coupling via HELICS</text>

  <!-- BOTTOM 2: NS-3 Cyber Network -->
  <rect x="412" y="434" width="286" height="94" rx="8" fill="#FFFFFF" stroke="#1D4ED8" stroke-width="1.6"/>
  <g transform="translate(426, 461)" stroke="#1D4ED8" stroke-width="1.55" fill="none" stroke-linecap="round">
    <circle cx="13" cy="17" r="2.1" fill="#1D4ED8"/>
    <path d="M8.8 12.8 A6 6 0 0 1 17.2 12.8"/>
    <path d="M5.5 9.5 A10.8 10.8 0 0 1 20.5 9.5"/>
    <line x1="13" y1="19.5" x2="13" y2="33"/>
    <line x1="7.5" y1="33" x2="18.5" y2="33"/>
  </g>
  <text x="460" y="458" class="card-title" fill="#1E3A8A">Cyber Network (NS-3 WAN)</text>
  <text x="460" y="477" class="card-sub">• DNP3 / TCP-IP &amp; IEC 61850 SV</text>
  <text x="460" y="494" class="card-sub">• Propagation delay, jitter &amp; drops</text>
  <text x="460" y="511" class="card-sub">• Realistic PMU measurement noise</text>

  <!-- BOTTOM 3: SCADA Actuator Interface -->
  <rect x="768" y="434" width="316" height="94" rx="8" fill="#FFFFFF" stroke="#1E3A5F" stroke-width="1.6"/>
  <g transform="translate(782, 461)" stroke="#1E3A5F" stroke-width="1.55" fill="none" stroke-linejoin="round" stroke-linecap="round">
    <rect x="1" y="3" width="25" height="19" rx="2.5"/>
    <line x1="6" y1="28" x2="21" y2="28"/>
    <line x1="13.5" y1="22" x2="13.5" y2="28"/>
    <polyline points="6,15.5 10.5,11 14.5,13.8 20.5,8"/>
  </g>
  <text x="818" y="458" class="card-title" fill="#0F172A">SCADA Actuator &amp; Audit Gate</text>
  <text x="818" y="477" class="card-sub">• Executes ONLY certified controls u<tspan dy="2.5" class="sub">t</tspan></text>
  <text x="818" y="494" class="card-sub">• Zero unverified LLM actuation</text>
  <text x="818" y="511" class="card-sub">• Dispatches DNP3 frames to grid</text>

  <!-- ====================================================================== -->
  <!-- CLEAN ORTHOGONAL CONNECTORS & LABELS (ZERO OVERLAPS!)                  -->
  <!-- ====================================================================== -->

  <!-- Threats -> Agentic LLM Planner -->
  <path d="M 184 99 L 232 99" stroke="#B91C1C" stroke-width="1.55" fill="none" marker-end="url(#arr-red)"/>
  <path d="M 184 191 L 201 191 L 201 121 L 232 121" stroke="#B91C1C" stroke-width="1.5" fill="none" marker-end="url(#arr-red)"/>
  <path d="M 184 288 L 207 288 L 207 143 L 232 143" stroke="#B91C1C" stroke-width="1.4" stroke-dasharray="4,3" fill="none" marker-end="url(#arr-red)"/>

  <!-- 1 -> 2: Plan a_t -->
  <path d="M 432 119 L 486 119" stroke="#334155" stroke-width="1.75" fill="none" marker-end="url(#arr-dark)"/>
  <text x="459" y="111" text-anchor="middle" class="lbl">Plan a<tspan dy="2.5" class="sub">t</tspan></text>

  <!-- 2 -> 3: Grounding u = Gamma(a) -->
  <path d="M 686 119 L 746 119" stroke="#334155" stroke-width="1.75" fill="none" marker-end="url(#arr-dark)"/>
  <text x="716" y="111" text-anchor="middle" class="lbl">u = Γ(a)</text>

  <!-- Stage 1 -> Stage 3 (Policy Reject, dashed amber) -->
  <path d="M 552 178 L 552 230" stroke="#B45309" stroke-width="1.5" stroke-dasharray="5,3" fill="none" marker-end="url(#arr-amber)"/>
  <rect x="510" y="196" width="84" height="15" rx="3" fill="#F8FAFC"/>
  <text x="552" y="207" text-anchor="middle" class="lbl" fill="#92400E">Policy Reject</text>

  <!-- Stage 2 -> Stage 3 (UNSAFE, dashed red) -->
  <path d="M 792 204 L 792 216 L 635 216 L 635 230" stroke="#B91C1C" stroke-width="1.55" stroke-dasharray="5,3" fill="none" marker-end="url(#arr-red)"/>
  <rect x="688" y="208" width="52" height="15" rx="3" fill="#F8FAFC"/>
  <text x="714" y="219" text-anchor="middle" class="lbl" fill="#991B1B">UNSAFE</text>

  <!-- Stage 3 -> Agentic LLM (Structured Feedback + Hints, solid blue) -->
  <path d="M 364 287 L 315 287 L 315 180" stroke="#1D4ED8" stroke-width="1.65" fill="none" marker-end="url(#arr-blue)"/>
  <rect x="271" y="216" width="88" height="28" rx="3" fill="#F8FAFC"/>
  <text x="315" y="228" text-anchor="middle" class="lbl" fill="#1E40AF">Feedback F(a<tspan dy="2" class="sub">t</tspan><tspan dy="-2">)</tspan></text>
  <text x="315" y="241" text-anchor="middle" class="lbl-sub" fill="#1E40AF">+ ∇<tspan dy="2" class="sub">u</tspan><tspan dy="-2"> h Hints</tspan></text>

  <!-- Stage 3 -> Deadline Guard (Deadline Reached, solid orange) -->
  <path d="M 666 287 L 726 287" stroke="#C2410C" stroke-width="1.65" fill="none" marker-end="url(#arr-amber)"/>
  <text x="696" y="276" text-anchor="middle" class="lbl" fill="#9A3412">Deadline</text>
  <text x="696" y="302" text-anchor="middle" class="lbl" fill="#9A3412">Reached</text>

  <!-- Stage 2 -> SCADA Actuator (SAFE, bold solid green down clean right channel x=1048) -->
  <path d="M 1048 204 L 1048 432" stroke="#047857" stroke-width="2.1" fill="none" marker-end="url(#arr-green)"/>
  <rect x="1026" y="294" width="44" height="18" rx="4" fill="#ECFDF5" stroke="#6EE7B7" stroke-width="0.9"/>
  <text x="1048" y="306.5" text-anchor="middle" class="lbl" fill="#047857">SAFE</text>

  <!-- Deadline Guard -> SCADA Actuator (Safe Fallback, solid orange down x=862) -->
  <path d="M 862 342 L 862 432" stroke="#C2410C" stroke-width="1.75" fill="none" marker-end="url(#arr-amber)"/>
  <rect x="814" y="369" width="96" height="18" rx="4" fill="#FFF7ED" stroke="#FDBA74" stroke-width="0.9"/>
  <text x="862" y="381.5" text-anchor="middle" class="lbl" fill="#9A3412">Fallback u<tspan dy="2.5" class="sub">safe</tspan></text>

  <!-- Bottom Row: GridPACK <-> NS-3 <-> SCADA -->
  <path d="M 342 463 L 410 463" stroke="#0F766E" stroke-width="1.7" fill="none" marker-end="url(#arr-green)"/>
  <text x="376" y="454" text-anchor="middle" class="lbl" fill="#0F766E">State y<tspan dy="2.5" class="sub">t</tspan></text>

  <path d="M 412 499 L 344 499" stroke="#334155" stroke-width="1.7" fill="none" marker-end="url(#arr-dark)"/>
  <text x="378" y="515" text-anchor="middle" class="lbl">Actuate u<tspan dy="2.5" class="sub">t</tspan></text>

  <path d="M 768 481 L 700 481" stroke="#334155" stroke-width="1.75" fill="none" marker-end="url(#arr-dark)"/>
  <text x="734" y="472" text-anchor="middle" class="lbl">Cmd u<tspan dy="2.5" class="sub">t</tspan></text>

  <!-- NS-3 -> Agentic LLM Planner (Impaired Telemetry, routed cleanly along y=378 and x=256) -->
  <path d="M 555 434 L 555 378 L 256 378 L 256 180" stroke="#1D4ED8" stroke-width="1.75" fill="none" marker-end="url(#arr-blue)"/>
  <rect x="312" y="368" width="188" height="20" rx="4" fill="#EFF6FF" stroke="#93C5FD" stroke-width="0.9"/>
  <text x="406" y="381.5" text-anchor="middle" class="lbl" fill="#1D4ED8">Impaired Telemetry (DNP3/SV)</text>
</svg>
"""


def make_architecture_figure(out_dir: Path = Path("paper/figures")):
    out_dir.mkdir(parents=True, exist_ok=True)
    svg_path = out_dir / "fig0_architecture.svg"
    pdf_path = out_dir / "fig0_architecture.pdf"
    png_path = out_dir / "fig0_architecture.png"
    svg_path.write_text(SVG_CONTENT.strip() + "\n", encoding="utf-8")
    subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(pdf_path), str(svg_path)], check=True)
    subprocess.run(["rsvg-convert", "-d", "300", "-p", "300", "-o", str(png_path), str(svg_path)], check=True)
    print(f"Generated polished true vector SVG, PDF & 300-DPI PNG in {out_dir}")


if __name__ == "__main__":
    make_architecture_figure()
