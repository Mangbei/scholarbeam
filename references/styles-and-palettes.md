# Styles, Color Palettes & Bilingual Typography

`beamer-slides` separates **Layout Style** (`modern` vs `classic`), **Color Palette** (`academic-palettes.sty`), and **Language** (`en` vs `zh`) into three independent switches.

---

## 1. Layout Styles

### A. `modern` (Flagship Research & Defense Style)
Inspired by *Nature / MIT CSAIL* scientific graphics and executive research defenses:
- **Canvas**: Pure white (`#FFFFFF`), 16:9 (`aspectratio=169`), base font `9pt` (high information density without clutter) or `9.5pt`/`10pt` for lighter talks.
- **Cover Page**: Full-width colored Hero Band (`cPrimary`) with restrained diagonal geometric accent + 3-segment thin accent divider (`cOk` / `cWarn` / `cBorder`) + bottom-left presenter/artifact summary card + bottom-right numbered Presentation Roadmap.
- **Content Frame Chrome**:
  - Top-left uppercase **Kicker** (`\slidekicker{01 $\cdot$ MOTIVATION}`) in `cPrimary`, top-right subtle venue/context tag (`\slidecontext{...}`).
  - Crisp dark charcoal **Headline** (`\begin{frame}{...}`), underlined by a hairline gray rule + `2.1cm` thick `cPrimary` accent bar.
  - Full-width **`cPrimary` Bottom-Line Takeaway Bar** (`\bottomline{...}`) at the bottom with `Bottom Line:` (or `核心结论：`) in white + `frame / total` counter on the right.
- **Containers**: Flat hairline cards with **zero drop shadows** (`headerbox`, `accentcard`, `eqbox`, `zonebox`, `\kpi`), cleanly aligned via `tcolorbox`'s `equal height group`.

### B. `classic` (University Lecture & Theory Seminar Style)
Designed for university lectures, mathematical/theoretical group meetings, and formal seminar derivations:
- **Canvas**: Pure white (`#FFFFFF`), 16:9 (`aspectratio=169`), base font `10pt` or `11pt`.
- **Chrome**: Classic academic Beamer header (subtle section navigation bar or crisp deep-colored frametitle band in `cPrimary`) + restrained 3-segment bottom navigation bar (Author / Short Title / `Frame / Total`).
- **Environments**: Clean flat theorem/definition/lemma/proposition/proof blocks with chapter-numbered `thmc` counters (preventing Beamer's classic theorem-counter infinite loop) and upright Chinese text when `zh` is enabled.

---

## 2. Independent Color Palette Module (`styles/academic-palettes.sty`)

Inspired by SJTUBeamer's dedicated color layer, every palette defines the exact same semantic tokens so themes, cards, TikZ diagrams, `pgfplots` charts, and tables automatically adapt when you switch a single option:

```latex
\usepackage[palette=oxford-blue]{academic-palettes}
```

| Palette Name | Primary Hex | Character & Best Domain Fit |
|---|---|---|
| `pine-teal` *(default)* | `#0F4C5C` | Deep Pine-Teal — authoritative, fresh scientific defense (AI/Stats/Systems) |
| `oxford-blue` | `#1B365D` | Classic Academic Navy — Computer Science, Engineering, University Lectures |
| `royal-purple` | `#4A2574` | Deep Academic Purple — Medicine, Biomedicine, Life Sciences, Healthcare |
| `graphite` | `#263238` | Institutional Charcoal-Slate — Finance, Economics, Quantitative Strategy |
| `crimson` | `#8C1D40` | Academic Burgundy-Crimson — Formal Institutional Defenses, Humanities/Policy |

### Semantic Token Contract
Every palette provides:
- **Brand / Structure**: `cPrimary`, `cPrimaryMid`, `cPrimaryDark`, `cPrimaryTint` (soft tinted surface)
- **Semantic Accents**:
  - `cOk` / `cOkBg` — positive gain, certified safe, ours, significant improvement (Emerald `#1A7A56`)
  - `cAlert` / `cAlertBg` — risk, failure trap, regression, negative shock (Crimson `#C0392B`)
  - `cWarn` / `cWarnBg` — key insight, callout bubble, caution/abstain (Amber `#B47314`)
- **Neutral Typography & Surfaces**:
  - `cInk` (`#111827`), `cBody` (`#334155`), `cMuted` (`#64748B`), `cBarGray` (`#94A3B8`), `cSurface` (`#F5F7FA`), `cBorder` (`#D8E0E8`)

### Palette Discipline Rules
- **70 / 20 / 10 rule**: 70%+ crisp white canvas and neutral ink, ~20% `cPrimary` / `cPrimaryTint` structural anchors, ≤10% semantic status accents (`cOk` / `cAlert` / `cWarn`).
- Never invent ad-hoc rainbow RGB colors inside slides — always reference semantic tokens!

---

## 3. Bilingual (EN + ZH) Typography & Fonts

Set `\def\slideslang{en}` (default) or `\def\slideslang{zh}` **before** loading `academic-modern` or `academic-classic`:

- **English (`en`)**: Uses `fontspec` with automatic fallback (`Helvetica Neue` on macOS → `IBM Plex Sans` / `Fira Sans` / `TeX Gyre Heros` in TeX Live on Linux/Overleaf) and `\usefonttheme[onlymath]{serif}` for crisp publication math.
- **Chinese / Bilingual (`zh`)**: Automatically loads `\usepackage[UTF8,scheme=plain]{ctex}` (zero hardcoded OS font paths — uses `PingFang SC` on macOS, `FandolHei` on Linux/Overleaf, `Microsoft YaHei` on Windows) + `\xeCJKsetup{CJKglue={\hskip 0pt plus 0.04em}}` + `\zhen{中文}{English}` helper macro.
- **TikZ Chinese Protection**: All built-in TikZ node styles use `align=flush center` (never plain `align=center`) so Chinese characters never stretch awkwardly inside boxes.
