# Reusable Schematic Diagrams (`assets/diagrams/`)

This folder is the extensible asset library for lightweight, domain-specific schematics (transparent PNGs or vector PDFs) that complement the native TikZ/pgfplots components in `styles/academic-components.sty`.

## Guidelines for Adding Assets
- **Academic aesthetic only**: Flat, clean, high-contrast scientific diagrams (e.g., clean anatomical silhouettes, molecular motifs, hardware accelerators, market microstructure icons) — never cartoon clip-art.
- **Keep files small & crisp**: Prefer vector `.pdf` or crisp transparent `.png` (`<= 500 KB`).
- **Naming convention**: `<domain>_<concept>.png` or `.pdf` (e.g., `med_cell_pathway.pdf`, `fin_orderbook.png`, `cs_gpu_cluster.pdf`).
- **Usage in slides**: `academic-components.sty` automatically registers `assets/diagrams/` in `\graphicspath`, so slides can embed files directly via `\includegraphics` or `\figpanel`.
