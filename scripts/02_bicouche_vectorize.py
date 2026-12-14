#!/usr/bin/env python3
"""
02_bicouche_vectorize.py — Séparation chromatique bicouche et vectorisation pure (vtracer)
Transforme un visuel organique 2 tons sur fond blanc en un SVG strictement 2 couleurs,
sans halo anti-aliasing ni rectangle de fond opaque.

Usage :
    python scripts/02_bicouche_vectorize.py input.png output.svg --ink "#0D0C0B" --accent "#B88E3C"
"""
import argparse
import io
import re
import numpy as np
from PIL import Image, ImageFilter
import vtracer


def trace_binary_mask(mask_bool: np.ndarray, pad: int = 16):
    h, w = mask_bool.shape
    canvas = np.full((h + 2 * pad, w + 2 * pad), 255, dtype=np.uint8)
    canvas[pad:pad + h, pad:pad + w] = np.where(mask_bool, 0, 255).astype(np.uint8)

    img = Image.fromarray(canvas, mode="L")
    img2 = img.resize((img.width * 2, img.height * 2), Image.Resampling.BICUBIC)
    img2 = img2.filter(ImageFilter.GaussianBlur(radius=0.9))
    clean = np.where(np.array(img2) < 128, 0, 255).astype(np.uint8)

    buf = io.BytesIO()
    Image.fromarray(clean, mode="L").convert("RGB").save(buf, format="PNG")
    # Zero kwargs for full cross-platform PyO3 compatibility (Python 3.12-3.14 Windows/Linux)
    svg_raw = vtracer.convert_raw_image_to_svg(buf.getvalue())

    paths = []
    for m in re.finditer(r"<path\b([^>]*)/>", svg_raw):
        attrs = m.group(1)
        dm = re.search(r'\bd="([^"]+)"', attrs)
        fm = re.search(r'\bfill="([^"]+)"', attrs)
        tm = re.search(r'\btransform="([^"]+)"', attrs)
        if not dm or not fm:
            continue
        col = fm.group(1).strip().lower()
        if col.startswith("#") and len(col) == 7:
            r, g, b = int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16)
            if (r + g + b) / 3.0 < 128:
                paths.append((dm.group(1), tm.group(1) if tm else ""))
    return paths, (clean.shape[1], clean.shape[0])


def vectorize_duotone(src: str, dst: str, ink_hex: str, accent_hex: str, rb_thresh: int = 28, lum_thresh: int = 155):
    arr = np.array(Image.open(src).convert("RGB"), dtype=np.int16)
    R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = 0.299 * R + 0.587 * G + 0.114 * B

    is_acc = ((R - B) >= rb_thresh) & (lum < 232) & (R > 95)
    is_ink = (~is_acc) & (lum < lum_thresh)

    fg = is_ink | is_acc
    ys, xs = np.where(fg)
    if len(xs) == 0:
        raise ValueError("No foreground shape detected above thresholds.")
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1

    pad = 16
    ink_paths, (tw, th) = trace_binary_mask(is_ink[y0:y1, x0:x1], pad=pad)
    acc_paths, _ = trace_binary_mask(is_acc[y0:y1, x0:x1], pad=pad)

    cw, ch = tw - 4 * pad, th - 4 * pad
    scale = 176.0 / max(cw, ch)
    tx = 100.0 - (tw * 0.5) * scale
    ty = 100.0 - (th * 0.5) * scale

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">',
        f'  <g transform="translate({tx:.3f},{ty:.3f}) scale({scale:.5f})">',
    ]
    for d, tr in ink_paths:
        tr_attr = f' transform="{tr}"' if tr else ""
        lines.append(f'    <path d="{d}" fill="{ink_hex}"{tr_attr}/>')
    for d, tr in acc_paths:
        tr_attr = f' transform="{tr}"' if tr else ""
        lines.append(f'    <path d="{d}" fill="{accent_hex}"{tr_attr}/>')
    lines.extend(["  </g>", "</svg>"])

    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Vectorized {dst} (ink_paths={len(ink_paths)}, accent_paths={len(acc_paths)})")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Duotone binary-layer separation and pure SVG vectorization.")
    p.add_argument("src", help="Input flat 2-tone PNG/JPEG on white background")
    p.add_argument("dst", help="Output pure 2-color SVG path")
    p.add_argument("--ink", default="#0D0C0B", help="Primary ink HEX color")
    p.add_argument("--accent", default="#B88E3C", help="Accent HEX color")
    args = p.parse_args()
    vectorize_duotone(args.src, args.dst, args.ink, args.accent)
