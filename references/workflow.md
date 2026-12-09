# Workflow & Academic Narrative Playbook

This playbook governs Phases 0–3 of `beamer-slides`: verifying the TeX compiler, ingesting research materials without hallucination, planning a tight academic narrative, and deciding when to extract paper figures vs. draw native diagrams.

---

## Phase 0: Compiler Check & Guided User Setup

1. Run `python3 scripts/check_env.py` silently first.
2. **Always guide the user through the basic preferences before starting** (skipping only options they already explicitly stated), **speaking in the user's own conversation language and localizing all style & color names naturally** (e.g., for Chinese users say `现代科研风（默认）/ 经典讲义风` and `深松青（默认）/ 学术深蓝 / 学术深紫 / 石墨灰黑 / 学术砖红`; for Japanese/Thai/Korean/etc., translate them naturally into that language — never show raw internal option IDs to non-English users, just map their answer internally):
   - **Style**: Modern *(default)* vs. Classic → `modern` / `classic`
   - **Slide Language**: Chinese (`zh`) vs. English (`en`)
   - **Color Palette**: Pine-Teal *(default)*, Oxford Blue, Royal Purple, Graphite, or Crimson → `pine-teal` / `oxford-blue` / `royal-purple` / `graphite` / `crimson`
   - **Talk Context / Specified Figures** *(optional)*: presentation occasion & any specific figures the user wants extracted.
3. **If no local TeX compiler is installed**: inform the user inside the same setup message and offer either local MacTeX/TeX Live setup (`references/troubleshooting.md`) or an **Overleaf-ready `<DeckName>_src/` bundle** (Compiler: **XeLaTeX**).
   *(Future roadmap: direct Overleaf MCP sync will plug directly into this same `<DeckName>_src/` bundle.)*

---

## Phase 1: Source Ingestion, Clean Folder Hygiene & Asset Manifest

Researchers typically provide one or more `.pdf`, `.docx`, or `.tex` files and only want to see their finished `<DeckName>.pdf` at top level.

### Clean Output Workspace Rule
- Put **all** TeX sources, copied `.sty` files, cropped `figures/`, and `build/` artifacts inside a single tidy archive folder `<DeckName>_src/`.
- Export **only** the final compiled `<DeckName>.pdf` to the user's top-level working folder via `build_and_qa.py <DeckName>_src/main.tex --out-pdf <DeckName>.pdf`.
- Place any temporary figure-discovery scan output inside `<DeckName>_src/build/scan/` so nothing ever clutters the user's directory.

### Ingestion Priority
1. **`.tex` source available (best)**: Inspect the `.tex` files directly to capture exact equations, macros, table numbers, and original vector figures (`.pdf`/`.eps`/`.png`) without any OCR loss.
2. **`.pdf` paper**:
   - Extract text & tables via `pypdf` / `pdfplumber`.
   - Run `python3 scripts/extract_figures.py discover <paper.pdf> --out <scan_dir>` to inspect figure captions, page locations, and thumbnails.
   - If the user points to specific figures ("extract Fig. 2 and Fig. 4b"), run `extract_figures.py crop` at 300 DPI with whitespace trimming.
3. **`.docx` manuscript**:
   - Run `python3 scripts/extract_figures.py docx <paper.docx> --out figures/` to unpack embedded high-resolution images losslessly from `word/media/`.

### Strict Source Fidelity (Anti-Hallucination)
Before outlining, assemble an internal **Asset Manifest**:
- Exact title, authors, venue, year, and core thesis.
- Exact quantitative claims (copy exact decimals, sample sizes, units, confidence intervals, p-values).
- Available figure files (`figures/*.png` or `figures/*.pdf`) with verified captions and dimensions.
- Key equations copied verbatim from source.

Never fabricate numbers, baselines, or citations. If a schematic diagram uses illustrative/hypothetical numbers, explicitly mark it `(illustrative)` / `（示意）`.

---

## Phase 2: Adaptive Narrative & Slide Budgeting

**Never force every paper into a fixed 10-page mold.** Match slide count and cadence to the talk context and the paper's actual structure:

| Talk Scenario | Typical Content Slides | Pacing & Depth |
|---|---|---|
| **Quick Paper Digest / Lightning Talk (5–8 min)** | 6–8 slides | Core trap/question → Key idea/mechanism → Main figure/table → Takeaway |
| **Conference Oral / Group Meeting (10–15 min)** | 8–12 slides | Motivation → Formulation/Mechanism → Architecture/Design → Main results + Ablation → Limitations & Impact |
| **Long Seminar / Proposal / Thesis Defense (20–35 min)** | 12–22 slides (+ Backup Appendix) | Research lineage → Multiple theorems/modules → Deep empirical evidence → Future roadmap + Q&A ledger |

### Discipline-Aware Narrative Archetypes
- **CS / Engineering**: Problem/Bottleneck → Core Architecture / Formulation → Theoretical or Complexity Property → Benchmark Results & Ablations → Generalization / Downstream Transfer → Summary.
- **Medicine / Biomedicine / Public Health**: Clinical/Biological Challenge → Study Design / Cohort / Mechanism → Core Quantitative Findings (Stratified / Regional / Structural) → Validation / Error Analysis → Translational & Clinical Impact → Summary.
- **Finance / Economics**: Empirical Puzzle / Market Phenomenon → Economic Transmission Mechanism (e.g., feedback cycle / equilibrium model) → Data & Identification Strategy → Main Regression / Pricing Tables → Robustness & Heterogeneity → Policy / Portfolio Implications.

### Slide-Level Design Discipline
1. **One core message per slide**: In `modern` style, the top **Kicker + Headline** names the slide's focus, and the bottom **`\bottomline{...}`** delivers the single-sentence takeaway.
2. **Choose Visual Modality Deliberately** (never draw cartoon illustrations; never dump raw text walls):
   - **Use Extracted Paper Figures** when the paper contains real empirical curves, micrographs, protein structures, geographical maps, heatmaps, or complex multi-panel results that cannot/should not be redrawn.
   - **Use Native TikZ / `pgfplots`** when explaining conceptual loops (triadic cycles, liquidity spirals), causal transmission chains, clean architecture blocks, or crisp comparative bar charts where matching the deck's palette and sharp vector typography elevates readability.
   - **Use `booktabs` Tables** for benchmark comparisons, regression coefficients, or clinical cohort summaries (max ~5–7 columns, highlight key row with `cPrimaryTint` and best/key values with `\key{}`/`\ok{}`).
3. **Speaker-Note Offloading (Chain-of-Speech)**: Put long spoken explanations into LaTeX comments or `\note{...}` rather than crowding the slide canvas.
4. **Anti-AI-Slop Writing Rules**:
   - Ban empty filler ("This slide introduces...", "It is worth noting that...", "本页将介绍...", "值得注意的是...").
   - Prefer crisp `Bold Lead-In: concise phrase` bullets (max 2–3 lines per bullet).
   - Limit color highlights to 1–2 focal values per block so emphasis actually draws the eye.
