# Cross-Domain Academic Component Gallery

All components below are defined in `styles/academic-components.sty` and automatically inherit the active palette from `styles/academic-palettes.sty`. Keep visuals crisp, functional, and free of cartoonish decoration.

---

## 1. Inline Semantic Helpers & Badges
- Text emphasis: `\key{...}` (`cPrimary` bold), `\ok{...}` (`cOk` bold), `\hl{...}` (`cAlert` bold), `\warn{...}` (`cWarn` bold), `\src{...}` (muted source/caption note), `\sechead{...}` (compact section header).
- Badges: `\numc{cPrimary}{1}` (circular step badge), `\pill{cOk}{SAFE}` (solid status pill), `\softtag{cPrimary}{cPrimaryTint}{Tag}` (outlined soft tag).
- KPI metric tile: `\kpi{cPrimary}{cPrimaryTint}{94.2\%}{Top-1 accuracy gain over baseline}`.
- Height-safe figure frame: `\figpanel[3.2cm]{figures/fig1.png}{Source: Author et al. (2024)}` — wraps an extracted paper figure in a crisp white bordered panel with guaranteed `keepaspectratio` height clamping and clean source caption.

---

## 2. Structural Cards (`tcolorbox`)
1. **`headerbox`**: Colored solid title bar + crisp white body. Supports `[equal height group=grp]` so side-by-side cards match height exactly.
   ```latex
   \begin{headerbox}[cPrimary]{Title}[equal height group=pair]
     Content here...
   \end{headerbox}
   ```
2. **`accentcard`**: Pure white card with hairline border + `2.6pt` colored left accent strip. Ideal for theorems, key findings, or 2×2 takeaways.
3. **`eqbox`**: Soft-tinted formula callout box (`\begin{eqbox}[cPrimaryTint] ... \end{eqbox}`).
4. **`zonebox`**: Neutral `cSurface` grouping container for nested sub-cards or mini-diagrams.

---

## 3. Universal Cross-Domain TikZ Schematics

All TikZ schematics use standardized node styles (`tnode`, `gnode`, `rnode`, `anode`, `snode`, `dnode`) and arrow styles (`arr`, `garr`, `rarr`, `darr`, `sarr`) with `align=flush center` for safe CN/EN text.

### A. Triadic Cycle / Closed-Loop Feedback (`三元循环 / 闭环`)
*Use in: Finance (Loss–Margin–Liquidity spiral), Medicine (Diagnosis–Treatment–Monitoring), CS (Train–Audit–Repair).*
```latex
\begin{tikzpicture}[scale=0.86,transform shape]
  \node[tnode,text width=2.9cm] (A) at (90:1.75cm)  {\textbf{1. Node A}\\Mechanism / Signal};
  \node[rnode,text width=2.9cm] (B) at (210:1.75cm) {\textbf{2. Node B}\\Shock / Constraint};
  \node[anode,text width=2.9cm] (C) at (330:1.75cm) {\textbf{3. Node C}\\Feedback / Impact};
  \draw[arr,line width=1.1pt]  (A) to[bend right=22] node[midway,left=3pt,font=\tiny\color{cMuted}]{trigger} (B);
  \draw[rarr,line width=1.1pt] (B) to[bend right=22] node[midway,below=3pt,font=\tiny\color{cAlert}]{amplify} (C);
  \draw[arr,line width=1.1pt]  (C) to[bend right=22] node[midway,right=3pt,font=\tiny\color{cPrimary}]{reinforce} (A);
  \node[font=\fontsize{6.4}{7.4}\selectfont\bfseries\color{cPrimary},align=flush center] at (0,0) {Core\\Loop};
\end{tikzpicture}
```

### B. Causal Transmission Chain (`因果传导链`)
*Use in: Finance (Policy Shock → Risk Premium → Asset Price), Medicine (Biomarker → Pathway → Outcome), Engineering (Input → Transform → Output).*
```latex
\begin{tikzpicture}[scale=0.88,transform shape]
  \node[snode,text width=2.6cm] (s1) at (0,0) {\textbf{Stage 1}\\Exogenous Shock};
  \node[tnode,text width=2.7cm,right=0.55cm of s1] (s2) {\textbf{Stage 2}\\Transmission Channel};
  \node[anode,text width=2.7cm,right=0.55cm of s2] (s3) {\textbf{Stage 3}\\Amplification};
  \node[gnode,text width=2.6cm,right=0.55cm of s3] (s4) {\textbf{Outcome}\\Observable Effect};
  \draw[arr,line width=1pt] (s1) -- (s2);
  \draw[arr,line width=1pt] (s2) -- (s3);
  \draw[garr,line width=1pt] (s3) -- (s4);
\end{tikzpicture}
```

### C. Branching / Split-vs-Merge Comparison (`分叉对比 / 机制对照`)
*Use in: CS (Plain Net vs Residual Net), Medicine (Control vs Treatment Arm), Finance (Liquid vs Illiquid Regime).*
```latex
\begin{tikzpicture}[scale=0.84,transform shape]
  \node[dnode,minimum width=2.1cm] (root) at (0,0) {Input / Cohort};
  \node[gnode,text width=3.2cm] (top) at (3.6,0.75) {\textbf{Path A (Ours / Safe)}\\Key property \& gain};
  \node[rnode,text width=3.2cm] (bot) at (3.6,-0.75) {\textbf{Path B (Baseline / Risk)}\\Failure mode};
  \draw[garr] (root.east) -- ++(0.35,0) |- (top.west);
  \draw[rarr] (root.east) -- ++(0.35,0) |- (bot.west);
\end{tikzpicture}
```

### D. 4-Stage Closed-Loop Pipeline (`四阶段闭环管道`)
*Use in: System architectures, clinical trial workflows, quantitative trading/risk pipelines.*
- Place 4 equal-width `headerbox` cards inside TikZ nodes (`equal height group=stages`), connect forward with `arr`, and add a dashed feedback return arrow underneath (`(p4.south) -- ++(0,-0.32) -| (p1.south)`).

### E. 2×2 Matrix / Quadrant & Paradigm Shift
- **Paradigm Shift**: Two equal-height `headerbox` cards (`cBody` for Prior Paradigm vs `cPrimary` for New Paradigm) linked by a bold horizontal transition arrow (`Paradigm Shift`) + a bottom synthesis strip.
- **2×2 Matrix**: 2×2 `columns` of `accentcard` tiles color-coded by `cAlert` / `cPrimary` / `cOk` / `cWarn` with `\numc` circular badges.

### F. Scientific `pgfplots` Chart (`sciplot`)
- Always use `sciplot` style (`axis lines=left`, muted axis lines, subtle gridlines, `bar shift=0pt` for multi-color horizontal bar charts, `nodes near coords` for exact values, and optional `anode` amber callout bubble pointing to the key bar).
- **Important Beamer rule**: When embedding inline tables inside `pgfplots` inside a Beamer frame, use `table[row sep=\\]{... \\ ... \\}` or `coordinates {...}` so Beamer never swallows newlines.

---

## 4. Extensible Reusable Diagram Assets (`assets/diagrams/`)
For recurring domain visuals that are cleaner as lightweight external vector PDFs or transparent PNGs (e.g., organ/cell icons, molecular motifs, clean hardware blocks), place them under `assets/diagrams/` and embed them via `\includegraphics` or `\figpanel`. Keep the library disciplined: only clean, flat, academic-grade schematics — never clip-art or cartoon mascots.
