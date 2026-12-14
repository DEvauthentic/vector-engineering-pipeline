#!/usr/bin/env python3
"""
03_glyph_to_svg_path.py — Conversion de wordmarks en tracés SVG fermés (0 tag <text>)
Extrait chaque glyphe depuis une police statique via fontTools (SVGPathPen + TransformPen)
avec centrage optique et compensation du crénage final (tracking_em).

Usage :
    python scripts/03_glyph_to_svg_path.py "MANSA DRIVE" font.ttf out.svg --size 48 --tracking 0.08 --color "#0F172A"
"""
import argparse
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont


def text_to_svg_path(text: str, font_path: str, size: float, tracking_em: float = 0.0):
    font = TTFont(font_path)
    upem = font["head"].unitsPerEm
    scale = size / upem
    cmap = font.getBestCmap()
    gset = font.getGlyphSet()
    hmtx = font["hmtx"]

    total_w = 0.0
    for idx, ch in enumerate(text):
        gname = cmap.get(ord(ch))
        if not gname:
            continue
        total_w += hmtx[gname][0] * scale
        if idx < len(text) - 1:
            total_w += tracking_em * size

    cursor_x = 20.0
    baseline_y = size * 1.15
    cmds = []
    for idx, ch in enumerate(text):
        gname = cmap.get(ord(ch))
        if not gname:
            continue
        pen = SVGPathPen(gset)
        tpen = TransformPen(pen, (scale, 0, 0, -scale, cursor_x, baseline_y))
        gset[gname].draw(tpen)
        c = pen.getCommands()
        if c:
            cmds.append(c)
        cursor_x += hmtx[gname][0] * scale
        if idx < len(text) - 1:
            cursor_x += tracking_em * size

    vb_w = total_w + 40.0
    vb_h = size * 1.6
    return " ".join(cmds), vb_w, vb_h


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Convert a wordmark into pure closed SVG paths (zero <text>).")
    p.add_argument("text", help="Wordmark string")
    p.add_argument("font", help="Path to static TTF/OTF font")
    p.add_argument("dst", help="Output SVG file")
    p.add_argument("--size", type=float, default=48.0)
    p.add_argument("--tracking", type=float, default=0.06)
    p.add_argument("--color", default="#0F172A")
    args = p.parse_args()

    d, w, h = text_to_svg_path(args.text, args.font, args.size, args.tracking)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" '
        f'width="{w:.2f}" height="{h:.2f}">\n'
        f'  <path d="{d}" fill="{args.color}"/>\n'
        f"</svg>"
    )
    with open(args.dst, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"[OK] Outlined '{args.text}' -> {args.dst} (viewBox 0 0 {w:.1f} {h:.1f})")
