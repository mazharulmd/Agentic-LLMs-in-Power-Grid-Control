"""Audit EPSR Guide for Authors compliance on paper_epsr/manuscript.tex and submission_files/."""
from __future__ import annotations

import re
from pathlib import Path
from PIL import Image


def strip_latex(text: str) -> str:
    # Remove comments
    text = re.sub(r"(?<!\\)%.*", "", text)
    # Remove LaTeX commands with optional/mandatory non-prose args
    text = re.sub(r"\\(label|ref|cite|bibliographystyle|bibliography|includegraphics|usepackage|documentclass|journal|hypersetup|newtheorem|vspace|hspace|resizebox)\*?(?:\[[^\]]*\])?(?:\{[^}]*\})*", " ", text)
    # Remove math delimiters but keep symbols/words inside lightly
    text = re.sub(r"\\(begin|end)\{[^}]*\}(?:\[[^\]]*\])?", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?", " ", text)
    text = re.sub(r"[{}$&_^~\\]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def main() -> None:
    tex = Path("paper_epsr/manuscript.tex").read_text(encoding="utf-8")

    # 1. Abstract word count
    abs_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    assert abs_m, "Abstract not found"
    abs_words = len(strip_latex(abs_m.group(1)).split())

    # 2. Highlights character count (each <= 85 chars including spaces)
    hl_m = re.search(r"\\begin\{highlights\}(.*?)\\end\{highlights\}", tex, re.S)
    assert hl_m, "Highlights not found"
    hl_items = [line.strip() for line in re.findall(r"\\item\s+(.+)", hl_m.group(1))]

    # 3. Keywords count (1..7)
    kw_m = re.search(r"\\begin\{keyword\}(.*?)\\end\{keyword\}", tex, re.S)
    assert kw_m, "Keywords not found"
    keywords = [k.strip() for k in kw_m.group(1).split("\\sep") if k.strip()]

    # 4. Total Article Length (Abstract + Main Body + Tables + Figure Captions + Algorithms, excluding References & Acknowledgements)
    body_start = tex.index(r"\begin{abstract}")
    ack_idx = tex.index(r"\section*{Acknowledgements}")
    counted_tex = tex[body_start:ack_idx]
    # Remove graphicalabstract and highlights blocks (separate files, though small)
    counted_tex_no_sep = re.sub(r"\\begin\{graphicalabstract\}.*?\\end\{graphicalabstract\}", "", counted_tex, flags=re.S)
    counted_tex_no_sep = re.sub(r"\\begin\{highlights\}.*?\\end\{highlights\}", "", counted_tex_no_sep, flags=re.S)
    total_words = len(strip_latex(counted_tex_no_sep).split())

    print("=== EPSR COMPLIANCE AUDIT ===")
    print(f"Abstract word count      : {abs_words} / 250  ({'PASS' if abs_words <= 250 else 'FAIL'})")
    print(f"Article length (words)   : {total_words} / 7000 ({'PASS' if total_words <= 7000 else 'FAIL'})")
    print(f"Keywords count           : {len(keywords)} (1-7) ({'PASS' if 1 <= len(keywords) <= 7 else 'FAIL'})")
    print(f"Highlights count         : {len(hl_items)} (3-5) ({'PASS' if 3 <= len(hl_items) <= 5 else 'FAIL'})")
    for idx, item in enumerate(hl_items, 1):
        status = "PASS" if len(item) <= 85 else "FAIL"
        print(f"  Highlight {idx} ({len(item):2d}/85 chars) [{status}]: {item}")

    # 5. Check separate highlights.txt matches
    hl_txt = [l.lstrip("- ").strip() for l in Path("paper_epsr/submission_files/highlights.txt").read_text().splitlines() if l.strip()]
    assert hl_txt == hl_items, "Mismatch between manuscript highlights and highlights.txt!"
    print("Separate highlights.txt  : MATCHES manuscript (PASS)")

    # 6. Check figure resolutions
    sub = Path("paper_epsr/submission_files")
    ga = Image.open(sub / "graphical_abstract.png")
    print(f"Graphical abstract PNG   : {ga.size[0]}x{ga.size[1]} px ({'PASS' if ga.size[0] >= 1328 and ga.size[0] > ga.size[1] else 'FAIL'})")
    for i in range(1, 7):
        im = Image.open(sub / f"Figure_{i}.png")
        pdf_ok = (sub / f"Figure_{i}.pdf").exists()
        print(f"Figure_{i}                 : {im.size[0]}x{im.size[1]} px, vector PDF={pdf_ok} ({'PASS' if im.size[0] >= 1063 and pdf_ok else 'FAIL'})")


if __name__ == "__main__":
    main()
