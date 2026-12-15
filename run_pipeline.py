#!/usr/bin/env python3
"""
run_pipeline.py — Orchestrateur bout-en-bout du Vector Engineering Pipeline (Saïd KOMI)

En une seule commande :
  1. Vérifie les prérequis système (--check-env : Python, Inkscape, Ghostscript, Typst)
  2. Exécute la porte d'audit bloquante strict_print=True (0 texte, 0 stroke, 0 raster)
  3. Génère les déclinaisons SVG (Original, Monochrome K100, Monochrome Blanc)
  4. Exporte les PNG haute densité 600 DPI (via Inkscape)
  5. Génère tout le kit Web & PWA (Favicons 16..180, PWA 192..1024 + Maskable marge 20% + JSON)
  6. Produit les livrables Prépresse (EPS PostScript L2 + PDF TrimBox/BleedBox 3 mm + CMJN FOGRA39)

Usage :
    python run_pipeline.py --check-env
    python run_pipeline.py examples/mansa_drive/mansa_drive_icone_clair.svg --out dist/mansa_drive --bg-dark "#0F172A"
"""
import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from PIL import Image

# Import sibling pipeline modules cleanly
SCRIPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scripts")
sys.path.insert(0, SCRIPTS_DIR)
import importlib

audit_mod = importlib.import_module("04_audit_svg_strict")
prepress_mod = importlib.import_module("05_inject_prepress_boxes")


def find_bin(names: list[str], extra_paths: list[str] | None = None) -> str | None:
    for n in names:
        found = shutil.which(n)
        if found:
            return found
    for p in (extra_paths or []):
        if os.path.exists(p):
            return p
    return None


def detect_environment() -> dict:
    py_mods = ["fontTools", "PIL", "numpy", "vtracer", "pypdf"]
    py_status = {m: importlib.util.find_spec(m) is not None for m in py_mods}

    inkscape = find_bin(
        ["inkscape"],
        [
            r"C:\Program Files\Inkscape\bin\inkscape.exe",
            r"C:\Program Files (x86)\Inkscape\bin\inkscape.exe",
        ],
    )
    ghostscript = find_bin(
        ["gswin64c", "gswin32c", "gs"],
        [
            r"C:\Program Files\gs\gs10.04.0\bin\gswin64c.exe",
            r"C:\Program Files\gs\gs10.03.1\bin\gswin64c.exe",
        ],
    )
    # Also scan C:\Program Files\gs if Windows default path version differs
    if not ghostscript and os.path.isdir(r"C:\Program Files\gs"):
        for d in sorted(os.listdir(r"C:\Program Files\gs"), reverse=True):
            cand = os.path.join(r"C:\Program Files\gs", d, "bin", "gswin64c.exe")
            if os.path.exists(cand):
                ghostscript = cand
                break

    typst = find_bin(["typst"])
    return {
        "python": sys.version.split()[0],
        "python_packages": py_status,
        "inkscape": inkscape,
        "ghostscript": ghostscript,
        "typst": typst,
    }


def print_env_report(env: dict) -> None:
    print("=== VECTOR ENGINEERING PIPELINE — ENVIRONMENT CHECK ===")
    print(f"Python       : {env['python']}")
    for pkg, ok in env["python_packages"].items():
        print(f"  - {pkg:<10}: {'OK' if ok else 'MISSING (pip install -r requirements.txt)'}")
    print(f"Inkscape     : {env['inkscape'] or 'MISSING (required for 600 DPI PNG, PDF & EPS export)'}")
    print(f"Ghostscript  : {env['ghostscript'] or 'MISSING (required for CMYK FOGRA39 conversion)'}")
    print(f"Typst        : {env['typst'] or 'OPTIONAL (required for automated Brand Book PDF)'}")


def recolor_svg_monochrome(svg_src: str, svg_dst: str, target_hex: str) -> None:
    with open(svg_src, "r", encoding="utf-8") as f:
        content = f.read()
    # Replace every HEX fill with the target monochrome ink (keeping fill="none" untouched)
    mono = re.sub(r'fill="#[0-9a-fA-F]{3,6}"', f'fill="{target_hex}"', content)
    with open(svg_dst, "w", encoding="utf-8") as f:
        f.write(mono)


def export_png_via_inkscape(inkscape_bin: str, svg_path: str, png_path: str, dpi: int = 600, width_px: int | None = None):
    cmd = [inkscape_bin, svg_path, "--export-type=png", f"--export-filename={png_path}"]
    if width_px:
        cmd.append(f"--export-width={width_px}")
    else:
        cmd.append(f"--export-dpi={dpi}")
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def export_vector_via_inkscape(inkscape_bin: str, svg_path: str, out_path: str, fmt: str):
    cmd = [inkscape_bin, svg_path, f"--export-type={fmt}", f"--export-filename={out_path}"]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def make_square_icon(src_png: str, dst_png: str, size: int, bg_hex: str | None = None, safe_pad_ratio: float = 0.08):
    im = Image.open(src_png).convert("RGBA")
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    inner = int(round(size * (1.0 - 2.0 * safe_pad_ratio)))
    im.thumbnail((inner, inner), Image.Resampling.LANCZOS)
    if bg_hex:
        h = bg_hex.lstrip("#")
        rgb = tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)
        canvas = Image.new("RGBA", (size, size), rgb)
    else:
        canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ox = (size - im.width) // 2
    oy = (size - im.height) // 2
    canvas.paste(im, (ox, oy), im)
    canvas.save(dst_png, "PNG")


def convert_pdf_to_cmyk(gs_bin: str, src_pdf: str, dst_pdf: str) -> None:
    cmd = [
        gs_bin,
        "-dSAFER",
        "-dBATCH",
        "-dNOPAUSE",
        "-sDEVICE=pdfwrite",
        "-dProcessColorModel=/DeviceCMYK",
        "-sColorConversionStrategy=CMYK",
        "-dEmbedAllFonts=true",
        f"-sOutputFile={dst_pdf}",
        src_pdf,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def run_pipeline(svg_input: str, out_dir: str, bg_dark: str, bleed_mm: float) -> None:
    env = detect_environment()
    base = os.path.splitext(os.path.basename(svg_input))[0]

    # 1. QUALITY GATE (BLOCKING!)
    print(f"[1/5] Running strict_print Quality Gate on {svg_input} ...")
    report = audit_mod.audit_svg(svg_input)
    if not report["compliant"]:
        print("[BLOCKED] Quality Gate FAILED! Fix these errors before compilation:")
        for err in report["errors"]:
            print(f"  x {err}")
        sys.exit(1)
    print(f"  [PASS] compliant=True · shapes={report['metrics']['shape_count']} · colors={report['unique_colors']}")

    d_svg = os.path.join(out_dir, "01_LOGOS_VECTORIELS")
    d_png = os.path.join(out_dir, "02_EXPORTS_PNG_600DPI")
    d_pwa = os.path.join(out_dir, "03_WEB_FAVICON_ET_PWA")
    d_prt = os.path.join(out_dir, "04_IMPRESSION_CMJN")
    for d in (d_svg, d_png, d_pwa, d_prt):
        os.makedirs(d, exist_ok=True)

    # Save audit report
    with open(os.path.join(out_dir, "AUDIT_REPORT.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    # 2. SVG VARIANTS (Original + Monochrome K100 + Monochrome White)
    print("[2/5] Generating deterministic SVG variants ...")
    svg_orig = os.path.join(d_svg, f"{base}.svg")
    svg_k100 = os.path.join(d_svg, f"{base}_mono_k100.svg")
    svg_white = os.path.join(d_svg, f"{base}_mono_blanc.svg")
    shutil.copy2(svg_input, svg_orig)
    recolor_svg_monochrome(svg_input, svg_k100, "#000000")
    recolor_svg_monochrome(svg_input, svg_white, "#FFFFFF")

    if not env["inkscape"]:
        print("[WARN] Inkscape not found in PATH — skipped PNG 600 DPI, PWA, PDF and EPS exports.")
        print("       Install Inkscape (https://inkscape.org) and re-run to compile full production assets.")
        return

    # 3. PNG 600 DPI TRANSPARENT EXPORTS
    print("[3/5] Exporting 600 DPI transparent PNGs via Inkscape ...")
    png_orig = os.path.join(d_png, f"{base}_600dpi.png")
    export_png_via_inkscape(env["inkscape"], svg_orig, png_orig, dpi=600)
    export_png_via_inkscape(env["inkscape"], svg_k100, os.path.join(d_png, f"{base}_mono_k100_600dpi.png"), dpi=600)
    export_png_via_inkscape(env["inkscape"], svg_white, os.path.join(d_png, f"{base}_mono_blanc_600dpi.png"), dpi=600)

    # 4. WEB FAVICONS + PWA STANDARD & MASKABLE (20% SAFE ZONE)
    print("[4/5] Generating Web Favicons & PWA Maskable kit (20% safe zone) ...")
    shutil.copy2(svg_orig, os.path.join(d_pwa, "favicon.svg"))
    hi_png = os.path.join(d_pwa, "_tmp_master_2048.png")
    export_png_via_inkscape(env["inkscape"], svg_orig, hi_png, width_px=2048)

    for sz in (16, 32, 48):
        make_square_icon(hi_png, os.path.join(d_pwa, f"favicon-{sz}x{sz}.png"), sz, bg_hex=None, safe_pad_ratio=0.06)
    make_square_icon(hi_png, os.path.join(d_pwa, "apple-touch-icon-180x180.png"), 180, bg_hex="#FFFFFF", safe_pad_ratio=0.12)
    for sz in (192, 512, 1024):
        make_square_icon(hi_png, os.path.join(d_pwa, f"pwa-icon-{sz}x{sz}.png"), sz, bg_hex="#FFFFFF", safe_pad_ratio=0.12)
    for sz in (512, 1024):
        make_square_icon(hi_png, os.path.join(d_pwa, f"pwa-icon-maskable-{sz}x{sz}.png"), sz, bg_hex=bg_dark, safe_pad_ratio=0.20)
    os.remove(hi_png)

    manifest = {
        "icons": [
            {"src": "/pwa-icon-192x192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
            {"src": "/pwa-icon-512x512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
            {"src": "/pwa-icon-maskable-512x512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ]
    }
    with open(os.path.join(d_pwa, "manifest_icons_snippet.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    # 5. PREPRESS PRINT ASSETS (EPS Level 2 + PDF TrimBox/BleedBox 3mm + CMYK FOGRA39)
    print("[5/5] Compiling Prepress EPS & PDF CMYK (TrimBox / BleedBox) ...")
    eps_out = os.path.join(d_prt, f"{base}.eps")
    pdf_raw = os.path.join(d_prt, f"{base}_rgb_tmp.pdf")
    pdf_boxed = os.path.join(d_prt, f"{base}_boxed_tmp.pdf")
    pdf_cmyk = os.path.join(d_prt, f"{base}_CMJN.pdf")

    export_vector_via_inkscape(env["inkscape"], svg_orig, eps_out, "eps")
    export_vector_via_inkscape(env["inkscape"], svg_orig, pdf_raw, "pdf")
    prepress_mod.inject_boxes(pdf_raw, pdf_boxed, bleed_mm=bleed_mm)

    if env["ghostscript"]:
        convert_pdf_to_cmyk(env["ghostscript"], pdf_boxed, pdf_cmyk)
        os.remove(pdf_raw)
        os.remove(pdf_boxed)
        print(f"  [OK] Prepress CMYK PDF -> {pdf_cmyk}")
    else:
        shutil.move(pdf_boxed, os.path.join(d_prt, f"{base}_RGB_TrimBox.pdf"))
        os.remove(pdf_raw)
        print("  [WARN] Ghostscript not found — saved RGB PDF with TrimBox/BleedBox. Install Ghostscript for CMYK.")

    print(f"\n[DONE] Complete production brand kit compiled in: {out_dir}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="End-to-end Vector Engineering Pipeline Orchestrator.")
    p.add_argument("input", nargs="?", help="Path to master SVG file")
    p.add_argument("--out", default="dist/brand-kit", help="Output directory")
    p.add_argument("--bg-dark", default="#0F172A", help="Background HEX for dark maskable PWA icon")
    p.add_argument("--bleed-mm", type=float, default=3.0, help="Prepress bleed margin in mm (default: 3.0)")
    p.add_argument("--check-env", action="store_true", help="Check installed Python & CLI dependencies")
    args = p.parse_args()

    if args.check_env or not args.input:
        print_env_report(detect_environment())
        sys.exit(0)
    run_pipeline(args.input, args.out, args.bg_dark, args.bleed_mm)
