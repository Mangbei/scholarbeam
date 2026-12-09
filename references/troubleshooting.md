# Troubleshooting & Overleaf Handoff Guide

## 1. Environment & Overleaf Handoff

### If Local TeX Is Missing
- **macOS**: Install MacTeX (`brew install --cask mactex-no-gui` or full MacTeX) so `xelatex` and `latexmk` are in `/Library/TeX/texbin`.
- **Linux (Ubuntu/Debian)**: `sudo apt install texlive-xetex texlive-latex-extra texlive-fonts-extra texlive-lang-chinese latexmk ghostscript`
- **No Local Install Desired (Overleaf Handoff)**:
  1. Ensure `main.tex`, `academic-palettes.sty`, `academic-modern.sty` (or `academic-classic.sty`), `academic-components.sty`, and `figures/` are all in one flat project directory.
  2. Zip the project folder and upload to Overleaf.
  3. In Overleaf **Menu → Settings → Compiler**, select **XeLaTeX**.

---

## 2. Battle-Tested XeLaTeX + Beamer + CJK Pitfalls

1. **Beamer Theorem Counter Infinite Loop**:
   - Never redefine `theorem`/`definition` using the existing `theorem` counter. Always `\let\theorem\relax` first and bind to a fresh counter (`\newcounter{thmc}[section]`). Already handled inside `academic-classic.sty`.
2. **TikZ Stretches Chinese Characters**:
   - Standard `align=center` in TikZ stretches CJK characters across `text width`. Always use `align=flush center` or `align=flush left`. Already set on `nodebase` in `academic-components.sty`.
3. **Cover / Frame Title Ugly Hyphenation (`Au-diting`)**:
   - Inside TikZ title nodes with `text width=...`, add `\raggedright` or `\hyphenpenalty=10000\exhyphenpenalty=10000` so titles never break mid-word.
4. **Inline `pgfplots` Tables Inside Beamer Frames**:
   - Beamer swallows literal newlines inside frames. Use `coordinates { (x,y) ... }` or `table[row sep=\\]{... \\ ... \\}` (or add `[fragile]` to the frame).
5. **Multi-Color `xbar` Bar Shift Misalignment**:
   - Adding multiple `\addplot` series in `pgfplots` `xbar` automatically shifts bars vertically off their tick labels. Always specify `bar shift=0pt` in `\begin{axis}[xbar, bar shift=0pt, ...]`.
6. **Table Cell Alignment with `\color` + `tabularx` `X` Columns**:
   - Put `\leavevmode` before `\color{...}` in `>{\bfseries\leavevmode\color{cInk}}p{...}` or `X` columns to avoid stray baseline shifts, and avoid `\\` tricks that break row vertical alignment.
7. **Frame-Start `\textbf{...}\\` Disappearing**:
   - Always prefix standalone bold subheadings at the start of a column/frame with `\leavevmode` (already built into `\sechead{}`).
8. **Fragile Frames for Code (`verbatim`/`lstlisting`/`minted`)**:
   - Always use `\begin{frame}[fragile]{Title}` when placing code listings on a slide.
9. **Never Load `inputenc` Under XeLaTeX**:
   - XeLaTeX is natively UTF-8; omit `\usepackage[utf8]{inputenc}`.
10. **Long URLs / DOIs Overflowing Footlines**:
    - Load `xurl` (already loaded in our styles) so long URLs wrap cleanly.
11. **Equal-Height `tcolorbox` Cards Requiring 2-Pass Compilation**:
    - `equal height group=...` writes heights to `.aux` on Pass 1 and equalizes them on Pass 2. `latexmk -xelatex` handles this automatically; if running `xelatex` manually, always run at least 2 passes.
12. **`ctex` Chinese Font Portability**:
    - Do not hardcode `PingFang SC` or `SimHei` directly in `main.tex`. Let `\usepackage[UTF8,scheme=plain]{ctex}` auto-select fonts per OS (macOS, Windows, Linux, Overleaf `fandol`).
