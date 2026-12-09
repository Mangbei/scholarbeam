---
name: scholarbeam
description: >-
  ScholarBeam — Build publication-grade academic research presentations in LaTeX Beamer
  (TeX -> PDF) for conferences, group meetings, proposals, and thesis defenses across
  CS/Engineering, Medicine, and Finance. Supports two decoupled layout styles (`modern`
  and `classic`), swappable academic color palettes, cross-domain TikZ/pgfplots
  components, paper figure extraction (.pdf/.docx/.tex), Chinese/English bilingual
  typesetting, and closed-loop compile + Contact Sheet visual QA.
  Use when the user asks to create academic slides, research defense decks, paper
  presentation Beamer PDFs, or extract paper figures into LaTeX slides.
---

# ScholarBeam (`scholarbeam`)

A clean, single-purpose skill for creating **publication-grade academic presentations in LaTeX Beamer (`TeX -> PDF`)**. Designed for researchers across **CS/Engineering, Medicine/Biomedicine, Finance/Economics, and Mathematics** — crisp visual hierarchy, zero cartoonish clutter, strict source fidelity, and verified zero-overflow PDFs.

## Core Design Pillars

1. **Two Decoupled Layout Styles**:
   - `modern` *(default for research talks & defenses)*: Crisp white canvas, uppercase Kicker + bold headline + colored accent rule, full-width Bottom-Line takeaway bar, flat hairline cards (`headerbox`, `accentcard`, `eqbox`, `\kpi`), native TikZ/pgfplots, and clean `booktabs` tables.
   - `classic` *(university lecture & theory seminar)*: Traditional 16:9 academic Beamer geometry with deep-colored header/footer navigation bars, crisp theorem/definition/proof blocks, and generous breathing room.
2. **Independent Color Palette Module** (`styles/academic-palettes.sty`, inspired by SJTUBeamer):
   - Layout and color are fully decoupled. Pick any palette — `pine-teal` (default), `oxford-blue`, `royal-purple`, `graphite`, `crimson` — and every banner, card, TikZ node, arrow, chart, and table updates harmoniously.
3. **Cross-Domain Academic Component Library** (`styles/academic-components.sty` + `assets/diagrams/`):
   - Curated, color-linked TikZ/pgfplots building blocks (triadic cycles, causal transmission chains, branching comparisons, paradigm-shift matrices, layered architectures, roadmaps, `booktabs` tables) plus an extensible `assets/diagrams/` slot for reusable schematic PNGs/PDFs.
4. **Paper Ingestion & Dual-Mode Figure Extraction** (`scripts/extract_figures.py`):
   - Accepts single or multiple `.pdf`, `.docx`, or `.tex` manuscripts.
   - Supports both **auto-discovery** (listing all figures + captions so the agent selects key visuals) and **user-directed extraction** (300-DPI cropping + whitespace trim for specific figures or sub-panels).

---

## Mandatory 5-Phase Workflow

Follow these phases in order. Load reference docs from `references/` only when needed.

### Phase 0: Environment Check & Guided User Setup (⛔ ALWAYS CONFIRM BEFORE ACTING)
1. **Silent Compiler Check**:
   - Run `python3 scripts/check_env.py` to detect `xelatex`, `latexmk`, required packages, `gs`/`pdftoppm`, and `PIL`.
2. **Guided Setup Inquiry (ask clearly before generating unless the user already specified all items)**:
   - **Always match the user's conversation language** (Chinese, English, Japanese, Thai, etc.) and present style/palette choices using **natural localized names** — never dump raw English internal option keys to non-English users; map their reply internally to the `.sty` option key.
     - *Example (Chinese)*: 版面风格（现代科研风（默认）/ 经典讲义风）、汇报语言（中文 / 英文）、配色（深松青（默认）/ 学术深蓝 / 学术深紫 / 石墨灰黑 / 学术砖红）
     - *Example (English)*: Style (`modern` (default) / `classic`), Slide Language (English / Chinese / etc.), Palette (Pine-Teal (default) / Oxford Blue / Royal Purple / Graphite / Crimson)
     - *Other languages (Japanese, Thai, etc.)*: Translate the style and color names naturally into the user's language in the exact same way.
   - Ask one compact, easy-to-answer setup question covering 4 items (with clear defaults so they can reply "默认" / "use defaults"):
     1. **Layout Style**: Modern *(default — crisp academic defense/research style)* or Classic *(traditional university lecture style)* → maps to `modern` / `classic`
     2. **Slide Language**: e.g., Chinese (`zh`, via `ctex`) or English (`en`)
     3. **Color Palette**: Pine-Teal *(default)* | Oxford Blue | Royal Purple | Graphite | Crimson → maps internally to `pine-teal` | `oxford-blue` | `royal-purple` | `graphite` | `crimson`
     4. **Talk Context & Must-Keep Figures** *(optional)*: e.g., group meeting / conference oral / defense, and whether any specific figures from their paper(s) must be extracted.
   - **If `check_env.py` reports no local TeX compiler**: include this right inside the same setup prompt, asking whether they want to (a) install TeX Live / MacTeX locally, or (b) receive a self-contained **Overleaf-ready folder/zip** (`<deck_name>_src/`, Compiler: **XeLaTeX**).
   - *(Roadmap note: Phase 1 targets local `xelatex` compilation + Overleaf export; direct Overleaf MCP sync is a planned future extension.)*

### Phase 1: Source Analysis & Asset Manifest
- Read all user-provided manuscripts (single or multiple `.pdf`, `.docx`, `.tex`, notes, or figures).
- Create ONE single clean working subfolder `<deck_name>_src/` inside the user's target directory (see **Output Hygiene Contract** below) so the user's folder is never polluted with `.tex`/`.sty`/`.aux` clutter.
- If source papers contain figures, run `scripts/extract_figures.py` to discover or crop key figures into `<deck_name>_src/figures/` and record every figure, key equation, and exact metric in an internal **Asset Manifest** (strict anti-hallucination: never invent numbers, p-values, or citations).

---

## Output Hygiene Contract (PDF-First, Zero Workspace Clutter)

Researchers want to see **their finished PDF immediately**, not a pile of `.sty`, `.aux`, `.log`, and `.tex` files scattered across their working folder:

```text
<user_workdir>/
├── <DeckName>.pdf          # ✅ THE ONLY top-level deliverable the user needs to open
└── <DeckName>_src/         # 📦 Single tidy archive holding all source & build files
    ├── main.tex            # Self-contained Beamer source (also Overleaf-ready)
    ├── academic-*.sty      # Copied theme/palette/component packages
    ├── figures/            # Cropped paper figures
    └── build/              # TeX aux/log + build/qa/contact_sheet.png & slide PNGs
```

- Always pass `--out-pdf ../<DeckName>.pdf` to `scripts/build_and_qa.py` so the verified PDF is exported cleanly to `<user_workdir>/<DeckName>.pdf` while every intermediate file stays tucked inside `<DeckName>_src/`.
- Never leave temporary scan folders, `.sty` files, or `build/` directories loose in `<user_workdir>/`.

---

## Incremental Edit & Multi-Paper Discipline
- **Localized Edit Mode**: When the user asks to revise specific slides (e.g., "swap the figure on slide 4", "split slide 6", "switch palette to royal-purple"), apply **minimal targeted edits** and re-verify only the affected slides + QA gate — never rewrite or disturb already-approved slides.
- **Multi-Paper Synthesis**: When the user supplies multiple papers (e.g., literature review or group-meeting comparison), maintain a unified cross-paper comparison table where appropriate and label every borrowed figure/metric with `\src{Author, Year}` so provenance stays unambiguous.

### Phase 2: Narrative Planning & Outline Gate (⛔ Blocking in Full Mode)
- Load `references/workflow.md` for pacing budgets and narrative structure.
- Tailor slide count and layout to the paper's actual argument (do **not** force every talk into a rigid 10-page template — a sharp paper may take 7, 8, 9, or 14 slides).
- Present a concise slide-by-slide plan: `Slide # | Kicker & Title | Core Visual (Extracted Fig / TikZ Diagram / Table / Chart) | Bottom-Line Takeaway`.
- In **Full Mode**, wait for user approval before writing full LaTeX (unless the user explicitly asked for end-to-end execution in one go).

### Phase 3: Modular TeX Authoring
- Load `references/styles-and-palettes.md` and `references/components-gallery.md` as needed.
- Copy the required `.sty` files from `styles/` into `<DeckName>_src/` alongside `main.tex` (so `<DeckName>_src/` is **100% self-contained** and compiles locally or on Overleaf with zero path dependencies).
- Decide consciously per slide: **extract real paper figure** (e.g., complex plots, micrographs, protein structures, benchmark curves) vs. **draw native TikZ/pgfplots** (e.g., conceptual loops, causal transmission chains, architecture schematics, clean bar comparisons).
- Maintain strict academic writing discipline: concise scannable phrases, no AI filler transitions, exact numbers with units, and `\src{...}` attribution on every borrowed figure/table.

### Phase 4: Deterministic Build & Visual QA Loop (Max 2–3 Passes)
- Load `references/visual-qa-rubric.md`.
- Run pre-compile lint: `python3 scripts/validate_deck.py <DeckName>_src/main.tex`
- Run compile + log audit + render + clean PDF export:
  `python3 scripts/build_and_qa.py <DeckName>_src/main.tex --out-pdf <DeckName>.pdf`
- **Hard Gates (must be 0 before delivery)**:
  - Zero LaTeX fatal errors, zero `Missing character`, zero undefined citations/references (`??`).
  - Zero `Overfull \vbox > 1.0pt` (vertical overflow / footline collision) and zero `Overfull \hbox > 3.0pt` (right-margin clipping).
- **Visual Inspection (Contact Sheet + Zoom-in)**:
  - Inspect `build/qa/contact_sheet.png` for global visual rhythm, whitespace balance, and palette consistency.
  - Inspect individual 150-DPI slide PNGs (`build/qa/page-NN.png`) for any dense table, equation, TikZ diagram, or cropped figure (Paper2Poster-style zoom-in check).
  - Apply **bounded discrete fixes** (split slide, switch 1/2-column layout, adjust figure `height`, trim verbose text, fix hyphenation/table spacing) — never silently alter scientific facts.

---

## Reference Map (Load On Demand)

| File | When to Read |
|---|---|
| `references/workflow.md` | Planning narrative arcs, talk-duration budgets, and paper-to-slide ingestion |
| `references/styles-and-palettes.md` | Customizing `modern` / `classic` layouts, color palettes, and CN/EN bilingual fonts |
| `references/components-gallery.md` | Choosing or adapting cross-domain TikZ diagrams, pgfplots charts, cards, and PNG assets |
| `references/visual-qa-rubric.md` | Diagnosing log warnings, inspecting Contact Sheets, and applying bounded visual fixes |
| `references/troubleshooting.md` | Resolving XeLaTeX/CJK/TikZ/pgfplots errors or packaging for Overleaf |
