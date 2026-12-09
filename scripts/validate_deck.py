#!/usr/bin/env python3
"""Pre-compile static linter for academic Beamer decks.

Catches common structural, asset, XeLaTeX/CJK, and density issues BEFORE running latexmk.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def strip_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        # Strip unescaped % comments
        cleaned = re.sub(r"(?<!\\)%.*$", "", line)
        lines.append(cleaned)
    return "\n".join(lines)


def resolve_graphic(base_dir: Path, name: str) -> bool:
    search_dirs = [base_dir, base_dir / "figures", base_dir / "assets" / "diagrams"]
    exts = ["", ".pdf", ".png", ".jpg", ".jpeg", ".eps"]
    for d in search_dirs:
        for ext in exts:
            if (d / f"{name}{ext}").exists():
                return True
    return False


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 validate_deck.py <main.tex>")
        return 2

    tex_path = Path(sys.argv[1]).resolve()
    if not tex_path.exists():
        print(f"ERROR: File not found: {tex_path}")
        return 2

    raw = tex_path.read_text(encoding="utf-8", errors="ignore")
    clean = strip_comments(raw)
    base_dir = tex_path.parent

    errors: list[str] = []
    warnings: list[str] = []

    # 1. XeLaTeX anti-patterns
    if re.search(r"\\usepackage(?:\[[^\]]*\])?\{inputenc\}", clean):
        warnings.append("Remove `inputenc` — XeLaTeX is natively UTF-8.")

    is_zh = bool(re.search(r"\\def\\slideslang\{zh\}", clean))
    if is_zh and re.search(r"\balign\s*=\s*center\b", clean):
        warnings.append("Chinese deck detected: replace TikZ `align=center` with `align=flush center` to prevent CJK character stretching.")

    # 2. Frame pairing
    frame_starts = list(re.finditer(r"\\begin\{frame\}(?:\[([^\]]*)\])?", clean))
    frame_ends = list(re.finditer(r"\\end\{frame\}", clean))
    if len(frame_starts) != len(frame_ends):
        errors.append(f"Mismatched frame tags: {len(frame_starts)} \\begin{{frame}} vs {len(frame_ends)} \\end{{frame}}.")

    # 3. Missing figure paths
    img_refs = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", clean))
    img_refs.update(re.findall(r"\\figpanel(?:\[[^\]]*\])?\{([^}]+)\}", clean))
    for img in sorted(img_refs):
        if "#" in img:  # macro parameter definition
            continue
        if not resolve_graphic(base_dir, img.strip()):
            errors.append(f"Missing graphic file: `{img}` (checked root, figures/, assets/diagrams/).")

    # 4. Per-frame fragile & density checks
    frames = re.findall(r"\\begin\{frame\}(\[[^\]]*\])?(.*?)\\end\{frame\}", clean, flags=re.DOTALL)
    for idx, (opts, body) in enumerate(frames, start=1):
        opts = opts or ""
        if any(env in body for env in ("\\begin{verbatim}", "\\begin{lstlisting}", "\\begin{minted}")) and "fragile" not in opts:
            errors.append(f"Slide {idx}: code environment requires `\\begin{{frame}}[fragile]`.")
        items = len(re.findall(r"\\item\b", body))
        if items > 8:
            warnings.append(f"Slide {idx}: high bullet density ({items} \\item entries) — consider tightening or splitting.")

    print(f"Validated {tex_path.name}: {len(frames)} frames, {len(img_refs)} graphic refs.")
    for e in errors:
        print(f"  [ERROR] {e}")
    for w in warnings:
        print(f"  [WARN]  {w}")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors, {len(warnings)} warnings)")
        return 1
    print(f"VALIDATION PASSED (0 errors, {len(warnings)} warnings)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
