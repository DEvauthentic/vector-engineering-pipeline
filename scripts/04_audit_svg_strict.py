#!/usr/bin/env python3
"""
04_audit_svg_strict.py — Porte de contrôle qualité bloquante (Quality Gate)
Vérifie les 8 critères strict_print sur tout fichier SVG avant export PNG/CMJN/EPS,
et calcule les ratios de contraste WCAG 2.1 par rapport au blanc (#FFFFFF).

Usage :
    python scripts/04_audit_svg_strict.py examples/mansa_drive/mansa_drive_icone_clair.svg
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET


def rel_luminance(hex_col: str) -> float:
    h = hex_col.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def wcag_ratio(hex1: str, hex2: str = "#FFFFFF") -> float:
    l1, l2 = rel_luminance(hex1), rel_luminance(hex2)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def audit_svg(svg_path: str) -> dict:
    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox")

    counts = {
        "shape_count": 0,
        "unconverted_text_count": 0,
        "unconverted_stroke_count": 0,
        "embedded_raster_count": 0,
        "filter_count": 0,
        "mask_count": 0,
        "gradient_count": 0,
        "opacity_count": 0,
    }
    colors = set()

    for el in root.iter():
        tag = el.tag.split("}")[-1].lower()
        if tag in ("path", "rect", "circle", "ellipse", "polygon", "polyline"):
            counts["shape_count"] += 1
        if tag in ("text", "tspan"):
            counts["unconverted_text_count"] += 1
        if tag == "image":
            counts["embedded_raster_count"] += 1
        if tag == "filter":
            counts["filter_count"] += 1
        if tag == "mask":
            counts["mask_count"] += 1
        if tag in ("lineargradient", "radialgradient"):
            counts["gradient_count"] += 1

        stroke = el.attrib.get("stroke", "").strip().lower()
        if stroke and stroke != "none":
            counts["unconverted_stroke_count"] += 1
        for op_attr in ("opacity", "fill-opacity", "stroke-opacity"):
            if op_attr in el.attrib and float(el.attrib[op_attr]) < 1.0:
                counts["opacity_count"] += 1
        fill = el.attrib.get("fill", "").strip().lower()
        if re.fullmatch(r"#[0-9a-f]{3}([0-9a-f]{3})?", fill):
            colors.add(fill)

    errors = []
    if not vb:
        errors.append("Missing explicit viewBox attribute")
    for k in (
        "unconverted_text_count",
        "unconverted_stroke_count",
        "embedded_raster_count",
        "filter_count",
        "mask_count",
        "gradient_count",
        "opacity_count",
    ):
        if counts[k] > 0:
            errors.append(f"{k} must be 0 (found {counts[k]})")

    return {
        "file": svg_path,
        "compliant": len(errors) == 0,
        "viewBox": vb,
        "errors": errors,
        "metrics": counts,
        "unique_colors": sorted(colors),
        "wcag_vs_white": {c: wcag_ratio(c, "#FFFFFF") for c in sorted(colors)},
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Strict print-compliance audit for SVG master logos.")
    p.add_argument("svg", help="Path to SVG file")
    args = p.parse_args()
    report = audit_svg(args.svg)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    sys.exit(0 if report["compliant"] else 1)
