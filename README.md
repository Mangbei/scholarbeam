# ScholarBeam

> **Publication-grade academic research presentations in LaTeX Beamer (`TeX -> PDF`)** — decoupled layouts (`modern` & `classic`), swappable academic color palettes, cross-domain TikZ/pgfplots components, paper figure extraction, Chinese/English bilingual typesetting, and zero-overflow visual QA.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## Installation (30-Second Setup)

Clone or copy the `scholarbeam/` folder into your AI coding agent's skills directory:

| Agent / Tool | Skills Directory |
|---|---|
| **Antigravity** | `~/.gemini/config/skills/scholarbeam` (or via Magpie `~/.config/magpie/skills/scholarbeam`) |
| **Claude Code** | `~/.claude/skills/scholarbeam` |
| **Codex CLI** | `~/.codex/skills/scholarbeam` |
| **Cursor** | `.cursor/skills/scholarbeam` (or workspace skill path) |

Then invoke `/scholarbeam` (or ask your agent to build academic Beamer slides from your `.pdf` / `.docx` / `.tex` papers). Works across **macOS, Linux, and Windows** (with automatic Overleaf export fallback if no local TeX compiler is installed).

---

## Visual Showcase

### 1. `modern` Style Across 3 Curated Color Palettes & Disciplines

| Computer Science · `oxford-blue` | Biomedicine · `royal-purple` |
|---|---|
| ![Modern Oxford Blue](showcase/modern_oxford_blue.jpg) | ![Modern Royal Purple](showcase/modern_royal_purple.jpg) |

| Quantitative Finance · `graphite` | Chinese Bilingual (`ctex` / XeLaTeX) |
|---|---|
| ![Modern Graphite](showcase/modern_graphite.jpg) | ![Modern Chinese Bilingual](showcase/modern_zh_bilingual.jpg) |

### 2. `classic` Style (University Lecture & Seminar Edition)

![Classic Oxford Blue](showcase/classic_oxford_blue.jpg)

---

## Key Features

- **Two Decoupled Layout Styles**:
  - `modern`: Pure crisp white canvas, Kicker + headline + colored accent bar, full-width `Bottom Line` takeaway banner, flat `tcolorbox` cards (`headerbox`, `accentcard`, `eqbox`, `\kpi`), and clean `booktabs` tables.
  - `classic`: Traditional 16:9 university Beamer with deep-colored header/footer navigation bars and chapter-numbered theorem/definition/remark environments.
- **SJTUBeamer-Inspired Color Palette Module (`styles/academic-palettes.sty`)**:
  - Switch between `pine-teal`, `oxford-blue`, `royal-purple`, `graphite`, and `crimson` with a single package option — headers, footlines, cards, TikZ schematics, and `pgfplots` charts all stay 100% harmonized.
- **Cross-Domain Academic Component Library (`styles/academic-components.sty`)**:
  - Color-linked TikZ schematics (triadic cycles, causal transmission chains, branching contrasts, paradigm shifts, layered blocks) + `pgfplots` scientific charts + extensible `assets/diagrams/` folder for lightweight external diagrams.
- **Dual-Mode Paper Figure Extraction (`scripts/extract_figures.py`)**:
  - Extract figures from `.pdf`, `.docx`, or `.tex` sources via automatic manifest discovery (with coordinate-grid contact sheets) or user-directed 300-DPI cropping with whitespace trimming.
- **Zero-MCP Closed-Loop QA (`scripts/validate_deck.py` + `scripts/build_and_qa.py`)**:
  - Compiles with `latexmk -xelatex`, maps `Overfull \vbox`/`\hbox` warnings to exact slide numbers, renders 150-DPI PNGs, and generates a labeled Contact Sheet for rapid visual inspection.
- **Local TeX First, Overleaf-Ready Fallback**:
  - `scripts/check_env.py` checks local `xelatex`/`latexmk`; if unavailable, every generated deck is self-contained (`.sty` + `figures/` + `main.tex`) and ready for direct Overleaf upload (Compiler: **XeLaTeX**).

---

## Directory Structure

```text
scholarbeam/
├── SKILL.md                      # Agent entry router & 5-phase workflow
├── README.md                     # Overview, showcase & quickstart
├── showcase/                     # Compact visual previews (modern / classic / 3 palettes / ZH)
├── references/                   # On-demand playbooks (workflow, styles, components, QA, troubleshooting)
├── styles/                       # Decoupled .sty packages (palettes, modern, classic, components)
├── templates/                    # Minimal compilable modern & classic 16:9 starters
├── assets/diagrams/              # Extensible library for reusable schematic PNGs/PDFs
└── scripts/                      # Zero-heavy-dependency Python tools (env check, figure extraction, lint, build+QA)
```

---

## Clean PDF-First Output Layout

When you run `/scholarbeam` on one or more papers, your working directory stays spotless — only **one finished PDF** sits at top level, while all LaTeX sources, `.sty` themes, extracted figures, and QA logs are neatly archived inside a single `<DeckName>_src/` folder:

```text
your-folder/
├── ResNet_Slides.pdf             # Ready-to-present PDF (the only file you need to open)
└── ResNet_Slides_src/            # Self-contained source & QA archive (also Overleaf-ready)
    ├── main.tex
    ├── academic-*.sty
    ├── figures/
    └── build/
```

---

## Quick CLI Usage

```bash
# 1. Check local TeX & rendering environment
python3 scripts/check_env.py

# 2. Discover or crop figures from a paper PDF / DOCX / TEX
python3 scripts/extract_figures.py discover paper.pdf --out MyTalk_src/build/scan
python3 scripts/extract_figures.py crop paper.pdf --page 2 --bbox 0.08,0.08,0.92,0.45 --trim --out MyTalk_src/figures/fig1.png

# 3. Validate, compile, QA, and export ONLY the clean PDF to top level
python3 scripts/validate_deck.py MyTalk_src/main.tex
python3 scripts/build_and_qa.py MyTalk_src/main.tex --out-pdf MyTalk.pdf
```
