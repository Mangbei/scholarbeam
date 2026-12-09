#!/usr/bin/env python3
"""Dual-mode academic paper figure extractor (.pdf, .docx, .tex).

Subcommands:
  discover <paper.pdf> --out <dir> [--dpi 120]
      Scan PDF pages for Figure/Table captions & embedded image regions, write
      manifest.json, and render figure-bearing pages + contact sheet for review.

  crop <paper.pdf> --page <1-based> --bbox x0,y0,x1,y1 --out <file.png> [--dpi 300] [--trim]
      Render a single PDF page at high DPI, crop normalized box (0..1, top-left origin),
      optionally auto-trim pure white margins, and save a sharp PNG.

  docx <paper.docx> --out <dir>
      Losslessly unpack all embedded media images from word/media/.

  tex <paper_dir> --out <manifest.json>
      Scan .tex files for \\includegraphics paths and \\caption blocks.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


def render_pdf_page(pdf_path: Path, page_num: int, out_png: Path, dpi: int = 300) -> None:
    """Render 1-based page_num of pdf_path to out_png using pdftoppm or Ghostscript (macOS/Linux/Windows)."""
    out_png.parent.mkdir(parents=True, exist_ok=True)
    pdftoppm = shutil.which("pdftoppm")
    gs = shutil.which("gs") or shutil.which("gswin64c") or shutil.which("gswin32c")

    if pdftoppm:
        prefix = out_png.with_suffix("")
        cmd = [
            pdftoppm, "-png", "-r", str(dpi),
            "-f", str(page_num), "-l", str(page_num), "-singlefile",
            str(pdf_path), str(prefix),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return

    if gs:
        cmd = [
            gs, "-dNOPAUSE", "-dBATCH", "-dSAFER",
            "-sDEVICE=png16m", f"-r{dpi}",
            "-dTextAlphaBits=4", "-dGraphicsAlphaBits=4",
            f"-dFirstPage={page_num}", f"-dLastPage={page_num}",
            f"-sOutputFile={out_png}",
            str(pdf_path),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return

    raise RuntimeError("Neither `pdftoppm` nor `gs` (Ghostscript) found in PATH.")


def trim_whitespace(img, pad: int = 12, threshold: int = 246):
    """Auto-trim near-white borders around a cropped scientific figure."""
    from PIL import Image

    rgb = img.convert("RGB")
    gray = rgb.convert("L")
    # Pixels darker than threshold are foreground
    bw = gray.point(lambda p: 255 if p < threshold else 0)
    bbox = bw.getbbox()
    if not bbox:
        return img
    x0, y0, x1, y1 = bbox
    w, h = img.size
    x0 = max(0, x0 - pad)
    y0 = max(0, y0 - pad)
    x1 = min(w, x1 + pad)
    y1 = min(h, y1 + pad)
    return img.crop((x0, y0, x1, y1))


def cmd_discover(args: argparse.Namespace) -> int:
    import pdfplumber
    from PIL import Image, ImageDraw

    pdf_path = Path(args.pdf).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    cap_re = re.compile(
        r"((?:Figure|Fig\.?|Table|Extended Data Fig\.?|图|表)\s*[S]?\d+[a-zA-Z]?[\s:\.\-—][^\n]{5,180})",
        re.IGNORECASE,
    )

    manifest = {
        "source_pdf": str(pdf_path),
        "total_pages": 0,
        "figure_pages": [],
    }

    with pdfplumber.open(str(pdf_path)) as pdf:
        manifest["total_pages"] = len(pdf.pages)
        for idx, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            captions = [m.group(1).strip() for m in cap_re.finditer(text)]
            # Also collect embedded raster image bboxes normalized to [0,1]
            pw, ph = float(page.width), float(page.height)
            img_boxes = []
            for im in page.images:
                bw = (im["x1"] - im["x0"]) / pw
                bh = (im["bottom"] - im["top"]) / ph
                if bw * bh >= 0.015:  # skip tiny icons/lines
                    img_boxes.append({
                        "x0": round(im["x0"] / pw, 3),
                        "y0": round(im["top"] / ph, 3),
                        "x1": round(im["x1"] / pw, 3),
                        "y1": round(im["bottom"] / ph, 3),
                    })

            if captions or img_boxes:
                manifest["figure_pages"].append({
                    "page": idx,
                    "captions": captions[:8],
                    "image_boxes": img_boxes[:8],
                })

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Scanned {manifest['total_pages']} pages -> {len(manifest['figure_pages'])} pages with figures/tables.")
    print(f"Manifest: {manifest_path}")

    # Render up to max_pages figure-bearing pages and build a grid sheet with coordinate guides
    pages_to_render = [p["page"] for p in manifest["figure_pages"][: args.max_pages]]
    thumbs = []
    for pno in pages_to_render:
        png = out_dir / f"page-{pno:02d}.png"
        render_pdf_page(pdf_path, pno, png, dpi=args.dpi)
        # Overlay subtle 0.1-grid ticks so exact normalized crop bboxes are effortless to read
        im = Image.open(png).convert("RGB")
        draw = ImageDraw.Draw(im)
        w, h = im.size
        for step in range(1, 10):
            gx = int(w * step / 10)
            gy = int(h * step / 10)
            draw.line([(gx, 0), (gx, h)], fill=(220, 232, 240), width=1)
            draw.line([(0, gy), (w, gy)], fill=(220, 232, 240), width=1)
            draw.text((gx + 2, 4), f".{step}", fill=(120, 140, 160))
            draw.text((4, gy + 2), f".{step}", fill=(120, 140, 160))
        grid_png = out_dir / f"page-{pno:02d}-grid.png"
        im.save(grid_png)
        thumbs.append((pno, im))

    if thumbs:
        cols = 3
        tw = 420
        th = int(tw * thumbs[0][1].size[1] / thumbs[0][1].size[0])
        rows = (len(thumbs) + cols - 1) // cols
        pad = 16
        sheet = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + 20) + pad), (245, 247, 250))
        sdraw = ImageDraw.Draw(sheet)
        for i, (pno, im) in enumerate(thumbs):
            r, c = divmod(i, cols)
            x = pad + c * (tw + pad)
            y = pad + r * (th + pad + 20)
            resized = im.resize((tw, th), Image.Resampling.LANCZOS)
            sheet.paste(resized, (x, y + 18))
            sdraw.rectangle([x, y, x + tw, y + 18], fill=(27, 54, 93))
            sdraw.text((x + 6, y + 3), f"Page {pno}", fill=(255, 255, 255))
        sheet_path = out_dir / "figures_contact_sheet.png"
        sheet.save(sheet_path)
        print(f"Contact sheet: {sheet_path}")

    for entry in manifest["figure_pages"]:
        caps = " | ".join(entry["captions"][:2])
        print(f"  p.{entry['page']:02d} (imgs={len(entry['image_boxes'])}): {caps[:110]}")
    return 0


def cmd_crop(args: argparse.Namespace) -> int:
    from PIL import Image

    pdf_path = Path(args.pdf).resolve()
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    parts = [float(v.strip()) for v in args.bbox.split(",")]
    if len(parts) != 4:
        raise ValueError("--bbox must be x0,y0,x1,y1 in [0,1]")
    x0, y0, x1, y1 = parts

    with tempfile.TemporaryDirectory() as tmp:
        raw_png = Path(tmp) / "page.png"
        render_pdf_page(pdf_path, args.page, raw_png, dpi=args.dpi)
        img = Image.open(raw_png).convert("RGB")
        w, h = img.size
        box = (
            max(0, int(round(x0 * w))),
            max(0, int(round(y0 * h))),
            min(w, int(round(x1 * w))),
            min(h, int(round(y1 * h))),
        )
        cropped = img.crop(box)
        if args.trim:
            cropped = trim_whitespace(cropped, pad=args.pad)
        cropped.save(out_path, optimize=True)
        print(f"Cropped p.{args.page} {args.bbox} -> {out_path} ({cropped.size[0]}x{cropped.size[1]}px)")
    return 0


def cmd_docx(args: argparse.Namespace) -> int:
    docx_path = Path(args.docx).resolve()
    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    extracted = []
    with zipfile.ZipFile(docx_path, "r") as zf:
        for name in sorted(zf.namelist()):
            if name.startswith("word/media/") and not name.endswith("/"):
                dest = out_dir / Path(name).name
                dest.write_bytes(zf.read(name))
                extracted.append(str(dest))
    print(f"Extracted {len(extracted)} images from {docx_path.name} -> {out_dir}")
    for p in extracted:
        print(f"  {p}")
    return 0


def cmd_tex(args: argparse.Namespace) -> int:
    root = Path(args.tex_dir).resolve()
    fig_re = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
    cap_re = re.compile(r"\\caption(?:\[[^\]]*\])?\{([^}]+)\}")
    results = []
    for tex in sorted(root.rglob("*.tex")):
        text = tex.read_text(encoding="utf-8", errors="ignore")
        figs = fig_re.findall(text)
        caps = [re.sub(r"\s+", " ", c).strip() for c in cap_re.findall(text)]
        if figs:
            results.append({"tex": str(tex.relative_to(root)), "graphics": figs, "captions": caps})
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Indexed {sum(len(r['graphics']) for r in results)} graphics references -> {out_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract figures from academic papers (.pdf/.docx/.tex)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_disc = sub.add_parser("discover", help="Scan PDF for figures/captions and render grid thumbnails")
    p_disc.add_argument("pdf", help="Input paper PDF")
    p_disc.add_argument("--out", required=True, help="Output scan directory")
    p_disc.add_argument("--dpi", type=int, default=120, help="Preview DPI (default 120)")
    p_disc.add_argument("--max-pages", type=int, default=18, help="Max figure pages to render")
    p_disc.set_defaults(func=cmd_discover)

    p_crop = sub.add_parser("crop", help="Crop a high-DPI figure from a PDF page")
    p_crop.add_argument("pdf", help="Input paper PDF")
    p_crop.add_argument("--page", type=int, required=True, help="1-based page number")
    p_crop.add_argument("--bbox", required=True, help="Normalized x0,y0,x1,y1 in [0,1]")
    p_crop.add_argument("--out", required=True, help="Output PNG path")
    p_crop.add_argument("--dpi", type=int, default=300, help="Render DPI (default 300)")
    p_crop.add_argument("--trim", action="store_true", help="Auto-trim outer white margins")
    p_crop.add_argument("--pad", type=int, default=12, help="Padding pixels when trimming")
    p_crop.set_defaults(func=cmd_crop)

    p_docx = sub.add_parser("docx", help="Extract embedded images from a .docx file")
    p_docx.add_argument("docx", help="Input DOCX file")
    p_docx.add_argument("--out", required=True, help="Output figures directory")
    p_docx.set_defaults(func=cmd_docx)

    p_tex = sub.add_parser("tex", help="Index figures from a LaTeX source folder")
    p_tex.add_argument("tex_dir", help="Input LaTeX source directory")
    p_tex.add_argument("--out", required=True, help="Output manifest JSON path")
    p_tex.set_defaults(func=cmd_tex)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
