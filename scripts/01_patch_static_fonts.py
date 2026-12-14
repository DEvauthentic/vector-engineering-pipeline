#!/usr/bin/env python3
"""
01_patch_static_fonts.py — Assainissement binaire des polices statiques (.ttf/.otf)
Corrige OS/2.usWeightClass et les entrées table `name` (ID 1, 2, 4, 6, 16, 17)
afin d'éradiquer le bug silencieux des Variable Fonts retombant sur `*-Thin` en PDF.

Usage :
    python scripts/01_patch_static_fonts.py input.ttf output.ttf --family "Outfit" --style "Bold" --weight 700
"""
import argparse
from fontTools.ttLib import TTFont


def patch_font(src: str, dst: str, family: str, style: str, weight: int) -> None:
    font = TTFont(src)
    if "OS/2" in font:
        font["OS/2"].usWeightClass = int(weight)

    ps_name = f"{family.replace(' ', '')}-{style.replace(' ', '')}"
    full_name = f"{family} {style}"
    name_table = font["name"]

    updates = {
        1: family,
        2: style,
        4: full_name,
        6: ps_name,
        16: family,
        17: style,
    }
    platforms = {(r.platformID, r.platEncID, r.langID) for r in name_table.names}
    if not platforms:
        platforms = {(3, 1, 0x409)}

    for name_id, value in updates.items():
        for pid, eid, lid in platforms:
            name_table.setName(value, name_id, pid, eid, lid)

    font.save(dst)
    print(f"[OK] Patched {dst} -> PS='{ps_name}', usWeightClass={weight}")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Patch OS/2 and PostScript metadata on static fonts.")
    p.add_argument("src", help="Source TTF/OTF file")
    p.add_argument("dst", help="Output patched TTF/OTF file")
    p.add_argument("--family", required=True, help="Font family name (e.g. 'Satoshi')")
    p.add_argument("--style", required=True, help="Weight style name (e.g. 'Bold')")
    p.add_argument("--weight", type=int, required=True, help="OS/2 weight class (400, 500, 600, 700, 800)")
    args = p.parse_args()
    patch_font(args.src, args.dst, args.family, args.style, args.weight)
