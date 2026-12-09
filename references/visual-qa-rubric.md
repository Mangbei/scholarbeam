# Visual QA & Bounded Repair Rubric

Beamer compiles with exit code `0` even when text runs off the bottom of a slide or clips past the right margin. Never rely on compilation success or VLM visual review alone (`VLM-SlideEval` shows VLMs miss subtle clipping without deterministic metrics). Always run **both layers**.

---

## Layer 1: Deterministic Log & Static Audit (Hard Gate)

Run:
```bash
python3 scripts/validate_deck.py main.tex
python3 scripts/build_and_qa.py main.tex
```

`build_and_qa.py` parses `build/main.log` and maps warnings to exact PDF slide numbers:

| Check | Threshold | Severity | Action |
|---|---|---|---|
| Fatal LaTeX error (`! ...`) | Any | **HARD FAIL** | Fix syntax/package error immediately |
| `Missing character` (CJK/math glyph missing) | Any | **HARD FAIL** | Fix font/symbol macro |
| Undefined citation/ref (`??`) | Any | **HARD FAIL** | Fix `\label`/`\ref`/BibTeX key |
| `Overfull \vbox` | `> 1.0pt` | **HARD FAIL** | Slide content hits/clips footline — must shorten or split |
| `Overfull \hbox` | `> 3.0pt` | **HARD FAIL** | Text/equation/table bleeds past right margin |
| `Overfull \hbox` | `1.0pt–3.0pt` | **WARN** | Inspect visually on slide PNG |

---

## Layer 2: Contact Sheet + Zoom-In Visual Inspection

`build_and_qa.py` renders every slide at **150 DPI** (`build/qa/page-NN.png`) and stitches them into a labeled grid (`build/qa/contact_sheet.png`).

1. **Global Scan**: Read `build/qa/contact_sheet.png` to check overall visual rhythm, palette consistency, slide-to-slide density balance, and obvious clipping.
2. **Zoom-In Inspection** (Paper2Poster principle): Read full-resolution `build/qa/page-NN.png` for:
   - Slide 1 (cover title wrapping — watch for ugly word hyphenation like `Au-diting`),
   - Every slide containing extracted paper figures, dense `booktabs` tables, complex equations, or custom TikZ diagrams,
   - Any slide flagged with a warning in `build_and_qa.py`.

### Hard Visual Rules (Must Fix)
- **H1 Out-of-bounds / Footer collision**: Any text, card, or figure touching or hidden behind the bottom-line bar or right margin.
- **H2 Overlap / Occlusion**: TikZ node labels colliding with arrows, axis labels overlapping bars, or callout bubbles obscuring numbers.
- **H3 Unreadable / Distorted Figure**: Cropped paper figure cuts off axis labels, has tiny unreadable text, or breaks aspect ratio.
- **H4 Broken Alignment / Awkward Wrapping**: Ugly hyphenation in cover/frame titles, broken vertical alignment in `tabularx` cells, or mismatched equal-height card pairs.

### Soft Visual Rules (Polish When Noticeable)
- **S1 Whitespace Rhythm**: Neither suffocating walls of text nor awkward 50% hollow gaps.
- **S2 Visual Hierarchy**: At most 1–2 focal color highlights per card; clear distinction between primary evidence and commentary.
- **S3 CJK / Bilingual Harmony**: Even spacing between Chinese and English/math; no stretched Chinese characters inside TikZ boxes.

---

## Bounded Discrete Repair Protocol (Anti-Oscillation)

Cap QA repair at **2–3 iterations**. Apply only discrete, targeted edits — never silently rewrite scientific data:
1. **Vertical overflow (`Overfull \vbox`)**: Tighten `\vspace` slightly (`-0.08cm`), reduce figure `height` by `0.3–0.5cm`, move secondary detail to speaker notes, or split the frame into 2 focused frames.
2. **Horizontal overflow (`Overfull \hbox`)**: Add `\raggedright` inside narrow cards/titles, scale TikZ (`scale=0.82,transform shape`), break long equations with `aligned`, or abbreviate table headers.
3. **Deck-wide issue** (e.g., all slides feel tight or fonts clash): Fix once in `academic-modern.sty` / `preamble` rather than patching 10 frames individually.
