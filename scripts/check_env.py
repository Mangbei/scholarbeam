#!/usr/bin/env python3
"""Check local TeX Live, PDF rendering, and figure extraction readiness.

Prints a clear LOCAL_READY or OVERLEAF_FALLBACK_RECOMMENDED verdict so the agent
knows whether to compile locally or offer an Overleaf-ready project export.
"""

from __future__ import annotations

import platform
import shutil
import subprocess
import sys

REQUIRED_TEX_PACKAGES = [
    "beamer.cls",
    "ctex.sty",
    "xeCJK.sty",
    "tcolorbox.sty",
    "tikz.sty",
    "pgfplots.sty",
    "fontawesome5.sty",
    "booktabs.sty",
    "tabularx.sty",
    "colortbl.sty",
    "xurl.sty",
    "amsmath.sty",
    "mathtools.sty",
]


def cmd_version(cmd: str, flag: str = "--version") -> str | None:
    path = shutil.which(cmd)
    if not path:
        return None
    try:
        out = subprocess.check_output([path, flag], stderr=subprocess.STDOUT, text=True, timeout=10)
        return out.strip().splitlines()[0] if out.strip() else path
    except Exception:
        return path


def check_tex_packages() -> list[str]:
    kpse = shutil.which("kpsewhich")
    if not kpse:
        return REQUIRED_TEX_PACKAGES[:]
    missing: list[str] = []
    for pkg in REQUIRED_TEX_PACKAGES:
        res = subprocess.run([kpse, pkg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0:
            missing.append(pkg)
    return missing


def check_python_mod(name: str) -> bool:
    try:
        __import__(name)
        return True
    except ImportError:
        return False


def find_ghostscript() -> str | None:
    for name in ("gs", "gswin64c", "gswin32c"):
        ver = cmd_version(name)
        if ver:
            return f"{name}: {ver}"
    return None


def main() -> int:
    print(f"OS: {platform.system()} {platform.release()} ({platform.machine()})")
    xelatex = cmd_version("xelatex")
    latexmk = cmd_version("latexmk")
    biber = cmd_version("biber")
    bibtex = cmd_version("bibtex")
    gs = find_ghostscript()
    pdftoppm = cmd_version("pdftoppm", "-v")

    print(f"xelatex : {xelatex or 'MISSING'}")
    print(f"latexmk : {latexmk or 'MISSING'}")
    print(f"biber   : {biber or 'missing (optional)'}")
    print(f"bibtex  : {bibtex or 'missing (optional)'}")
    print(f"gs      : {gs or 'MISSING'}")
    print(f"pdftoppm: {pdftoppm or 'missing (optional if gs present)'}")

    py_mods = {m: check_python_mod(m) for m in ("PIL", "pdfplumber", "pypdf")}
    print("Python  : " + ", ".join(f"{k}={'OK' if v else 'missing'}" for k, v in py_mods.items()))

    missing_pkgs = check_tex_packages() if xelatex else REQUIRED_TEX_PACKAGES[:]
    if missing_pkgs:
        print(f"Missing TeX packages ({len(missing_pkgs)}): {', '.join(missing_pkgs)}")
    else:
        print(f"TeX packages: ALL {len(REQUIRED_TEX_PACKAGES)} required packages OK")

    print("-" * 60)
    if xelatex and not missing_pkgs:
        renderer_ok = bool(gs or pdftoppm)
        print("VERDICT: LOCAL_READY")
        if not renderer_ok:
            print("NOTE: Install Ghostscript (gs) or Poppler (pdftoppm) for automated visual QA.")
        if not py_mods["PIL"]:
            print("NOTE: Install Pillow (`pip install pillow`) for Contact Sheet & image cropping.")
        return 0

    print("VERDICT: OVERLEAF_FALLBACK_RECOMMENDED")
    if not xelatex:
        print("ACTION: Ask user whether to (a) install MacTeX/TeX Live locally, or (b) generate a self-contained Overleaf-ready bundle (Compiler: XeLaTeX).")
    else:
        pkg_names = [p.split(".")[0] for p in missing_pkgs]
        print(f"ACTION: Install missing TeX packages via `tlmgr install {' '.join(pkg_names)}` or export for Overleaf.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
