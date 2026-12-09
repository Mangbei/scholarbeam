#!/usr/bin/env python3
"""Compile academic Beamer deck with latexmk -xelatex, audit .log by slide number,
render 150-DPI PNGs, and build a labeled Contact Sheet for visual QA.

Usage:
  python3 build_and_qa.py <main.tex> [--dpi 150] [--no-render]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

VBOX_HARD_PT = 1.0
HBOX_HARD_PT = 3.0
HBOX_WARN_PT = 1.0


def compile_tex(tex_path: Path, build_dir: Path) -> tuple[bool, str]:
    build_dir.mkdir(parents=True, exist_ok=True)
    latexmk = shutil.which("latexmk")
    xelatex = shutil.which("xelatex")

    if latexmk:
        cmd = [
            latexmk, "-xelatex",
            "-interaction=nonstopmode",
            "-file-line-error",
            "-halt-on-error",
            f"-outdir={build_dir}",
            tex_path.name,
        ]
        res = subprocess.run(cmd, cwd=str(tex_path.parent), capture_output=True, text=True)
        return res.returncode == 0, res.stdout + "\n" + res.stderr

    if xelatex:
        # 2-pass fallback for equal-height tcolorboxes & page counters
        out = ""
        for _ in range(2):
            cmd = [
                xelatex,
                "-interaction=nonstopmode",
                "-file-line-error",
                "-halt-on-error",
                f"-output-directory={build_dir}",
                tex_path.name,
            ]
            res = subprocess.run(cmd, cwd=str(tex_path.parent), capture_output=True, text=True)
            out += res.stdout + "\n" + res.stderr
            if res.returncode != 0:
                return False, out
        return True, out

    raise RuntimeError("Neither `latexmk` nor `xelatex` found in PATH.")


def parse_log(log_path: Path) -> dict:
    """Parse LaTeX .log tracking [N] shipped pages so box overflows map to exact slides."""
    report = {
        "fatal_errors": [],
        "missing_chars": [],
        "undefined_refs": [],
        "vbox_overflows": [],
        "hbox_overflows": [],
        "hbox_warnings": [],
        "flagged_slides": set(),
    }
    if not log_path.exists():
        return report

    text = log_path.read_text(encoding="utf-8", errors="ignore")
    lines = text.splitlines()

    # In LaTeX logs, [N] is printed when page N is shipped OUT, so warnings
    # printed immediately BEFORE [N] belong to slide N (current_slide = last_shipped + 1).
    current_slide = 1
    page_re = re.compile(r"\[(\d+)(?:\s|\]|\{|$)")
    overfull_re = re.compile(r"Overfull \\(h|v)box \(([0-9.]+)pt too (wide|high)\)(.*)")

    for i, line in enumerate(lines):
        # Fatal errors (file:line: msg or ! msg)
        if re.match(r"^! ", line) or re.search(r"\.tex:\d+:", line):
            report["fatal_errors"].append({"slide": current_slide, "msg": line.strip()})
            report["flagged_slides"].add(current_slide)

        if "Missing character:" in line:
            report["missing_chars"].append({"slide": current_slide, "msg": line.strip()})
            report["flagged_slides"].add(current_slide)

        if "LaTeX Warning: Reference" in line or "LaTeX Warning: Citation" in line:
            if "undefined" in line:
                report["undefined_refs"].append({"slide": current_slide, "msg": line.strip()})
                report["flagged_slides"].add(current_slide)

        m = overfull_re.search(line)
        if m:
            kind, pt_s, _, rest = m.groups()
            pt = float(pt_s)
            line_match = re.search(r"at lines? (\d+(?:--\d+)?)", rest)
            tex_lines = line_match.group(1) if line_match else "?"
            entry = {"slide": current_slide, "pt": pt, "lines": tex_lines, "raw": line.strip()}
            if kind == "v":
                if pt > VBOX_HARD_PT:
                    report["vbox_overflows"].append(entry)
                    report["flagged_slides"].add(current_slide)
            else:
                if pt > HBOX_HARD_PT:
                    report["hbox_overflows"].append(entry)
                    report["flagged_slides"].add(current_slide)
                elif pt > HBOX_WARN_PT:
                    report["hbox_warnings"].append(entry)

        # Update shipped page counter after checking line warnings
        for pm in page_re.finditer(line):
            p = int(pm.group(1))
            if p == current_slide or p == current_slide + 1:
                current_slide = p + 1

    report["flagged_slides"] = sorted(report["flagged_slides"])
    return report


def render_slides(pdf_path: Path, qa_dir: Path, dpi: int = 150) -> list[Path]:
    qa_dir.mkdir(parents=True, exist_ok=True)
    for old in qa_dir.glob("page-*.png"):
        old.unlink()

    pdftoppm = shutil.which("pdftoppm")
    gs = shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")

    if pdftoppm:
        subprocess.run(
            [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(qa_dir / "page")],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    elif gs:
        subprocess.run(
            [
                gs, "-dNOPAUSE", "-dBATCH", "-dSAFER",
                "-sDEVICE=png16m", f"-r{dpi}",
                "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
                f"-sOutputFile={qa_dir / 'page-%02d.png'}",
                str(pdf_path),
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    else:
        print("WARN: Neither `pdftoppm` nor `gs` found; skipping PNG rendering.")
        return []

    return sorted(qa_dir.glob("page-*.png"))


def build_contact_sheet(pngs: list[Path], qa_dir: Path, flagged: set[int]) -> Path | None:
    if not pngs:
        return None
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("WARN: Pillow not installed; skipping contact_sheet.png.")
        return None

    cols = 2 if len(pngs) <= 4 else 3
    sample = Image.open(pngs[0])
    tw = 520
    th = int(tw * sample.size[1] / sample.size[0])
    rows = (len(pngs) + cols - 1) // cols
    pad = 18
    hdr = 24

    sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + hdr) + pad), (240, 243, 247))
    draw = ImageDraw.Draw(sheet)

    for idx, png in enumerate(pngs, start=1):
        r, c = divmod(idx - 1, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + pad + hdr)
        im = Image.open(png).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        is_flag = idx in flagged
        bar_color = (192, 57, 43) if is_flag else (27, 54, 93)
        draw.rectangle([x - 2, y - 2, x + tw + 2, y + hdr + th + 2], outline=bar_color, width=3 if is_flag else 1)
        draw.rectangle([x, y, x + tw, y + hdr], fill=bar_color)
        label = f"Slide {idx:02d}" + ("  [LOG FLAG]" if is_flag else "")
        draw.text((x + 8, y + 6), label, fill=(255, 255, 255))
        sheet.paste(im, (x, y + hdr))

    out_path = qa_dir / "contact_sheet.png"
    sheet.save(out_path, optimize=True)
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile Beamer deck + slide-level log audit + Contact Sheet")
    parser.add_argument("tex", help="Path to main.tex (recommended: <DeckName>_src/main.tex)")
    parser.add_argument("--out-pdf", help="Optional destination path for the final user-facing PDF (e.g. ../<DeckName>.pdf)")
    parser.add_argument("--dpi", type=int, default=150, help="PNG render DPI (default 150)")
    parser.add_argument("--no-render", action="store_true", help="Skip PNG rendering")
    args = parser.parse_args()

    tex_path = Path(args.tex).resolve()
    if not tex_path.exists():
        print(f"ERROR: Not found: {tex_path}")
        return 2

    build_dir = tex_path.parent / "build"
    qa_dir = build_dir / "qa"

    ok, _ = compile_tex(tex_path, build_dir)
    log_path = build_dir / f"{tex_path.stem}.log"
    report = parse_log(log_path)

    built_pdf = build_dir / f"{tex_path.stem}.pdf"
    if args.out_pdf:
        out_pdf = Path(args.out_pdf)
        if not out_pdf.is_absolute():
            out_pdf = (Path.cwd() / out_pdf).resolve()
    else:
        out_pdf = tex_path.parent / f"{tex_path.stem}.pdf"

    if ok and built_pdf.exists():
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(built_pdf, out_pdf)

    qa_dir.mkdir(parents=True, exist_ok=True)
    (qa_dir / "qa_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print("=" * 64)
    print(f"BUILD {'OK' if ok else 'FAILED'}: {tex_path.name}")
    print(f"  Fatal errors     : {len(report['fatal_errors'])}")
    print(f"  Missing chars    : {len(report['missing_chars'])}")
    print(f"  Undefined refs   : {len(report['undefined_refs'])}")
    print(f"  Overfull \\vbox   : {len(report['vbox_overflows'])} (hard > {VBOX_HARD_PT}pt)")
    print(f"  Overfull \\hbox   : {len(report['hbox_overflows'])} (hard > {HBOX_HARD_PT}pt) | {len(report['hbox_warnings'])} warns")

    for e in report["fatal_errors"][:5]:
        print(f"  [FATAL] Slide {e['slide']}: {e['msg']}")
    for e in report["missing_chars"][:5]:
        print(f"  [FONT]  Slide {e['slide']}: {e['msg']}")
    for e in report["undefined_refs"][:5]:
        print(f"  [REF]   Slide {e['slide']}: {e['msg']}")
    for e in report["vbox_overflows"]:
        print(f"  [VBOX]  Slide {e['slide']} (lines {e['lines']}): {e['pt']:.2f}pt too high")
    for e in report["hbox_overflows"]:
        print(f"  [HBOX]  Slide {e['slide']} (lines {e['lines']}): {e['pt']:.2f}pt too wide")

    if ok and out_pdf.exists():
        print(f"  Output PDF       : {out_pdf}")
    if ok and out_pdf.exists() and not args.no_render:
        pngs = render_slides(out_pdf, qa_dir, dpi=args.dpi)
        sheet = build_contact_sheet(pngs, qa_dir, set(report["flagged_slides"]))
        print(f"  Rendered PNGs    : {len(pngs)} slides -> {qa_dir}")
        if sheet:
            print(f"  Contact Sheet    : {sheet}")

    hard_fail = (
        not ok
        or bool(report["fatal_errors"])
        or bool(report["missing_chars"])
        or bool(report["undefined_refs"])
        or bool(report["vbox_overflows"])
        or bool(report["hbox_overflows"])
    )
    print("QA GATE:", "FAILED (fix flagged items)" if hard_fail else "PASSED")
    print("=" * 64)
    return 1 if hard_fail else 0


if __name__ == "__main__":
    sys.exit(main())
