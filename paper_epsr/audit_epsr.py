"""Audit EPSR Guide for Authors compliance on paper_epsr/manuscript.tex and submission_files/."""
from __future__ import annotations

import re
from pathlib import Path
from PIL import Image


def strip_latex_words(text: str) -> list[str]:
    """Extract true alphanumeric word tokens (incl. prose, tables, math variables, captions, algorithms)."""
    text = re.sub(r"(?<!\\)%.*", "", text)
    # Remove column specifications and layout commands
    text = re.sub(r"\\begin\{tabularx?\}\{[^}]*\}\{[^}]*\}", " ", text)
    text = re.sub(r"\\setlength\{[^}]*\}\{[^}]*\}", " ", text)
    text = re.sub(r"\\cmidrule\([^)]*\)\{[^}]*\}", " ", text)
    text = re.sub(
        r"\\(label|ref|eqref|cite|bibliographystyle|bibliography|includegraphics|usepackage|documentclass|journal|hypersetup|newtheorem|vspace|hspace|resizebox|multicolumn|multirow)\*?(?:\[[^\]]*\])?(?:\{[^}]*\})*",
        " ",
        text,
    )
    text = re.sub(r"\\(begin|end)\{[^}]*\}(?:\[[^\]]*\])?", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
    return re.findall(r"[A-Za-z0-9]+(?:[-.'\/][A-Za-z0-9]+)*", text)


def normalize_highlight(s: str) -> str:
    return s.replace("$<$", "<").replace("$>$", ">").replace(r"\%", "%").replace(r"\ ", " ").strip()


def main() -> None:
    tex = Path("paper_epsr/manuscript.tex").read_text(encoding="utf-8")
    sub = Path("paper_epsr/submission_files")

    # 1. Abstract word count
    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    assert abs_m, "Abstract not found"
    abs_words = len(strip_latex_words(abs_m.group(1)))

    # 2. Verify graphical abstract and highlights are NOT embedded inside manuscript.tex
    has_ga_in_ms = bool(re.search(r"\\begin\{graphicalabstract\}", tex))
    has_hl_in_ms = bool(re.search(r"\\begin\{highlights\}", tex))
    assert not has_ga_in_ms, "Graphical abstract must be a separate PDF, not inside manuscript.tex!"
    assert not has_hl_in_ms, "Highlights must be a separate PDF, not inside manuscript.tex!"

    # 3. Separate Highlights file checks (highlights.txt + highlights.tex + highlights.pdf)
    hl_txt = [
        l.lstrip("- ").strip()
        for l in (sub / "highlights.txt").read_text(encoding="utf-8").splitlines()
        if l.strip()
    ]
    hl_tex_src = (sub / "highlights.tex").read_text(encoding="utf-8")
    hl_tex_items = [normalize_highlight(m) for m in re.findall(r"\\item\s+(.+)", hl_tex_src)]
    assert hl_txt == hl_tex_items, f"Mismatch between highlights.txt and highlights.tex:\n{hl_txt}\nvs\n{hl_tex_items}"
    hl_pdf_ok = (sub / "highlights.pdf").exists()
    ga_pdf_ok = (sub / "graphical_abstract.pdf").exists()

    # 4. Keywords count (1..7)
    kw_m = re.search(r"\\begin\{keyword\}(.*?)\\end\{keyword\}", tex, re.S)
    assert kw_m, "Keywords not found"
    keywords = [k.strip() for k in kw_m.group(1).split("\\sep") if k.strip()]

    # 5. Total Article Length (Abstract + Main Body + Tables + Figure Captions + Algorithms, excluding References & Acknowledgements)
    body_start = tex.index(r"\begin{abstract}")
    ack_idx = tex.index(r"\section*{Acknowledgements}")
    counted_tex = tex[body_start:ack_idx]
    total_words = len(strip_latex_words(counted_tex))

    # 6. Style & formatting guardrails
    body_only = tex[body_start:]
    em_dash_hits = len(re.findall(r"—|---", body_only))
    certif_hits = len(re.findall(r"certif", body_only, flags=re.I))
    # Check no sentence starts with Fig./Figure/Table/Algorithm/Theorem/Proposition
    plain_lines = []
    for line in body_only.splitlines():
        s = line.strip()
        if not s or s.startswith("%") or s.startswith("\\caption") or s.startswith("\\begin") or s.startswith("\\end"):
            continue
        plain_lines.append(s)
    prose = " ".join(plain_lines)
    sent_start_hits = re.findall(
        r"(?:^|[.!?]\s+)(Fig\.|Figure|Table|Algorithm|Theorem|Proposition)\s*~?\\ref",
        prose,
    )

    print("=== EPSR COMPLIANCE AUDIT ===")
    print(f"Abstract word count      : {abs_words} / 250  ({'PASS' if abs_words <= 250 else 'FAIL'})")
    print(f"Article length (words)   : {total_words} / 7000 ({'PASS' if total_words <= 7000 else 'FAIL'})")
    print(f"Keywords count           : {len(keywords)} (1-7) ({'PASS' if 1 <= len(keywords) <= 7 else 'FAIL'})")
    print(f"Separate GA & HL PDFs    : GA={ga_pdf_ok}, HL={hl_pdf_ok}, Embedded=False ({'PASS' if ga_pdf_ok and hl_pdf_ok else 'FAIL'})")
    print(f"Highlights count         : {len(hl_txt)} (3-5) ({'PASS' if 3 <= len(hl_txt) <= 5 else 'FAIL'})")
    for idx, item in enumerate(hl_txt, 1):
        status = "PASS" if len(item) <= 85 else "FAIL"
        print(f"  Highlight {idx} ({len(item):2d}/85 chars) [{status}]: {item}")
    print(f"Separate highlights.txt  : MATCHES highlights.tex (PASS)")
    print(f"Em-dashes / certif*      : em_dash={em_dash_hits}, certif={certif_hits} ({'PASS' if em_dash_hits == 0 and certif_hits == 0 else 'FAIL'})")
    print(f"Sentence-start Fig/Tab   : {len(sent_start_hits)} ({'PASS' if len(sent_start_hits) == 0 else 'FAIL'})")

    ga = Image.open(sub / "graphical_abstract.png")
    print(f"Graphical abstract PNG   : {ga.size[0]}x{ga.size[1]} px ({'PASS' if ga.size[0] >= 1328 and ga.size[0] > ga.size[1] else 'FAIL'})")
    for i in range(1, 9):
        im = Image.open(sub / f"Figure_{i}.png")
        pdf_ok = (sub / f"Figure_{i}.pdf").exists()
        print(f"Figure_{i}                 : {im.size[0]}x{im.size[1]} px, vector PDF={pdf_ok} ({'PASS' if im.size[0] >= 1063 and pdf_ok else 'FAIL'})")

    assert abs_words <= 250, f"Abstract too long: {abs_words}"
    assert total_words <= 7000, f"Article too long: {total_words}"
    assert all(len(h) <= 85 for h in hl_txt), "Highlight exceeds 85 chars"
    assert em_dash_hits == 0, "Found em-dash!"
    assert certif_hits == 0, "Found certif*!"
    assert len(sent_start_hits) == 0, f"Sentence starts with Fig/Table/Alg/Thm: {sent_start_hits}"


if __name__ == "__main__":
    main()
