# Electric Power Systems Research (EPSR) Submission Compliance Checklist

Every requirement from the official *Electric Power Systems Research* Guide for Authors has been verified against `paper_epsr/manuscript.tex` and `paper_epsr/submission_files/` using `python3 paper_epsr/audit_epsr.py`:

| Requirement | EPSR Rule | Verified Status |
|---|---|---|
| **Official LaTeX Template** | `elsarticle.cls` + `epsr.sty` + `elsarticle-num.bst` | **PASS** - Extracted directly from official EPSR package |
| **Layout & Formatting** | Single-column, double spacing, 3 cm margins (A4), 12 pt font, no full justification (`\RaggedRight`), consecutive page numbers | **PASS** - Enforced by `epsr.sty` + `\RaggedRight` (32 pages) |
| **Article Length (Feb 20, 2026)** | Full Length Article **max. 7,000 words** (incl. Abstract, tables, figures, appendices; excl. References & Acknowledgements) | **PASS** - **6,997 / 7,000 words** |
| **Compulsory Cover Letter** | Must include Article Length word count | **PASS** - `submission_files/cover_letter.pdf`, `.tex`, `.txt` |
| **Abstract** | Concise, factual, standalone, no references, **max. 250 words**, no short abbreviations | **PASS** - **249 / 250 words** |
| **Keywords** | 1-7 English keywords, avoid "and"/"of" and unestablished abbreviations | **PASS** - **6 keywords** |
| **Highlights (Separate File)** | 3-5 bullets, **each <= 85 characters incl. spaces**, `highlights` in filename | **PASS** - `submission_files/highlights.txt` (5 bullets: 81, 80, 79, 82, 77 chars, matching manuscript identically) |
| **Graphical Abstract (Separate File)** | Horizontal landscape, **>= 1328 px wide**, readable at 13 cm, no AI raster artifacts | **PASS** - `submission_files/graphical_abstract.pdf` & `.png` (`2000x1000 px`, programmatic vector SVG) |
| **Separate Artwork Files** | Logical naming (`Figure_1`..`Figure_8`), vector PDF + 300-DPI PNG | **PASS** - `submission_files/Figure_1..8.{pdf,png}` |
| **Tables & Equations** | Editable LaTeX, no vertical rules or shading (`booktabs`), italic variables, consecutive numbering | **PASS** - 9 tables (incl. Notations, DC-PF baseline, n=100 security & residual-aware FDIA, Holm-Bonferroni utility attribution, per-grid fallback budgets, PINN accuracy, and 3-LLM NVIDIA L4 validation), 2 algorithms |
| **Mandatory Back-Matter** | CRediT, Competing Interest, Data Availability (Option C), Funding, GenAI Declaration, Acknowledgements (directly before References) | **PASS** - All 6 sections in exact EPSR order |
| **Author Details & ORCIDs** | Complete affiliations, corresponding author email, ORCID links | **PASS** - Md Mazharul Islam (First, Corresponding & Supervisor), Md Rakib Hossain, Sazzad Hossain (North South University) |
| **References** | Square-bracket numbered `[1]`, LTWA journal abbreviations, DOIs, explicit preprint tags | **PASS** - `elsarticle-num.bst` + 27 references, zero undefined citations (`CLEAN_LOG`) |

## Final Upload Item in Elsevier Editorial Manager
- Generate Elsevier's official **Declaration of Interest `.docx`** via `https://declarations.elsevier.com/` and upload alongside `manuscript.pdf` (or `CPS_Guard_PI_EPSR_Overleaf.zip`), `cover_letter.pdf`, `highlights.txt`, `graphical_abstract.pdf`/`.png`, and `Figure_1.pdf`..`Figure_8.pdf`.
