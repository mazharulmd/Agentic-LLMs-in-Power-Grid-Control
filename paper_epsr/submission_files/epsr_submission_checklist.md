# Electric Power Systems Research (EPSR) Submission Compliance Checklist

Every requirement from the official *Electric Power Systems Research* Guide for Authors has been verified against `paper_epsr/manuscript.tex` and `paper_epsr/submission_files/`:

| Requirement | EPSR Rule | Verified Status |
|---|---|---|
| **Official LaTeX Template** | `elsarticle.cls` + `epsr.sty` + `elsarticle-num.bst` (from `epsr-latex-zip.zip`) | **PASS** — Extracted directly from official zip |
| **Layout & Formatting** | Single-column, double spacing, 3 cm margins (A4), 12 pt font, no full justification (`\RaggedRight`), consecutive page numbers | **PASS** — Enforced by `epsr.sty` + `\RaggedRight` |
| **Article Length (Feb 20, 2026)** | Full Length Article **max. 7,000 words** (incl. Abstract, tables, figures, appendices; excl. References & Acknowledgements) | **PASS** — **6,699 words** (301-word safety margin) |
| **Compulsory Cover Letter** | Must include Article Length word count | **PASS** — `submission_files/cover_letter.pdf` & `.txt` |
| **Abstract** | Concise, factual, standalone, no references, **max. 250 words** | **PASS** — **236 words** |
| **Keywords** | 1–7 English keywords, avoid "and"/"of" and unestablished abbreviations | **PASS** — **6 keywords** |
| **Highlights (Separate File)** | 3–5 bullets, **each <= 85 characters incl. spaces**, `highlights` in filename | **PASS** — `submission_files/highlights.txt` (5 bullets: 82, 80, 78, 79, 78 chars) |
| **Graphical Abstract (Separate File)** | Horizontal landscape, **>= 1328 px wide**, readable at 13 cm, no AI raster artifacts | **PASS** — `submission_files/graphical_abstract.pdf` & `.png` (`2000x1000 px`, programmatic vector SVG) |
| **Separate Artwork Files** | Logical naming (`Figure_1`..`Figure_8`), vector PDF + 300-DPI PNG | **PASS** — `submission_files/Figure_1..8.{pdf,png}` |
| **Tables & Equations** | Editable LaTeX, no vertical rules or shading (`booktabs`), italic variables, `exp(...)`, consecutive numbering | **PASS** — 7 tables (incl. Notations, DC-PF baseline, PINN accuracy & Stage 3 recovery), 9 numbered equations, 2 algorithms |
| **Mandatory Back-Matter** | CRediT, Competing Interest, Data Availability (Option C), Funding, GenAI Declaration, Acknowledgements (directly before References) | **PASS** — All 6 sections in exact EPSR order |
| **References** | Square-bracket numbered `[1]`, LTWA journal abbreviations, DOIs, explicit preprint tags | **PASS** — `elsarticle-num.bst` + 28 LTWA entries |

## Final 3 Items for the Author Before Clicking Submit in Editorial Manager
1. **Fill in Author Affiliation & Email** in `paper_epsr/manuscript.tex` (lines 31–40) and `paper_epsr/submission_files/cover_letter.tex` (replace `[Department Name...]`, `[Full Street Address]`, `[corresponding.author@university.edu]`), then recompile (`make` in `paper_epsr/`).
2. **Generate Elsevier's Official Declaration of Interest `.docx`** using Elsevier's online Declarations Tool (`https://declarations.elsevier.com/`) and attach it alongside `manuscript.pdf`, `cover_letter.pdf`, `highlights.txt`, `graphical_abstract.pdf`/`.png`, and `Figure_1.pdf`..`Figure_6.pdf`.
3. **(Optional Strengthening)** Run `notebooks/CPS_Guard_PI_Colab_Real_LLM.ipynb` on a free Google Colab T4 GPU to append a live 4-bit `Qwen2.5-7B-Instruct` validation row if desired before final upload.
