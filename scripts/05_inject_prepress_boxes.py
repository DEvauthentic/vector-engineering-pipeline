#!/usr/bin/env python3
"""
05_inject_prepress_boxes.py — Injection binaire TrimBox / BleedBox (3 mm) sur PDF
Prépare un PDF vectoriel avant conversion CMJN FOGRA39 via Ghostscript.

Usage :
    python scripts/05_inject_prepress_boxes.py input.pdf output_prepress.pdf --bleed-mm 3.0
"""
import argparse
from pypdf import PdfReader, PdfWriter
from pypdf.generic import RectangleObject

MM_TO_PT = 72.0 / 25.4


def inject_boxes(src: str, dst: str, bleed_mm: float = 3.0) -> None:
    bleed_pt = bleed_mm * MM_TO_PT
    reader = PdfReader(src)
    writer = PdfWriter()

    for page in reader.pages:
        x0, y0, x1, y1 = [float(v) for v in page.mediabox]
        page.mediabox = RectangleObject((x0, y0, x1, y1))
        page.bleedbox = RectangleObject((x0, y0, x1, y1))
        page.trimbox = RectangleObject((x0 + bleed_pt, y0 + bleed_pt, x1 - bleed_pt, y1 - bleed_pt))
        writer.add_page(page)

    with open(dst, "wb") as f:
        writer.write(f)
    print(f"[OK] Injected TrimBox/BleedBox ({bleed_mm} mm) on {len(reader.pages)} page(s) -> {dst}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Inject explicit MediaBox, BleedBox, and TrimBox into a PDF.")
    p.add_argument("src", help="Input PDF file")
    p.add_argument("dst", help="Output prepress-ready PDF file")
    p.add_argument("--bleed-mm", type=float, default=3.0, help="Bleed margin in millimeters (default: 3.0)")
    args = p.parse_args()
    inject_boxes(args.src, args.dst, args.bleed_mm)
