#!/usr/bin/env python3
"""
02_multilayer_vectorize.py — Séparation chromatique multi-couches (N couleurs) et vectorisation SVG pure
Transforme un visuel organique plat à N couleurs sur fond blanc (#FFFFFF) en un fichier SVG
strictement vectoriel à N couches exactes, sans halo gris d'anti-aliasing ni fond opaque.

Usage :
    python scripts/02_multilayer_vectorize.py input.png output.svg --colors "#0F172A,#D98A1B"
    python scripts/02_multilayer_vectorize.py emblem.png output.svg --colors "#0B1324,#B88E3C,#166534,#B91C1C"
"""
import argparse
import io
import re
import numpy as np
from PIL import Image, ImageFilter
import vtracer


def hex_to_rgb(hex_col: str) -> np.ndarray:
    h = hex_col.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def trace_binary_mask(mask_bool: np.ndarray, pad: int = 16):
    h, w = mask_bool.shape
    canvas = np.full((h + 2 * pad, w + 2 * pad), 255, dtype=np.uint8)
    canvas[pad:pad + h, pad:pad + w] = np.where(mask_bool, 0, 255).astype(np.uint8)

    img = Image.fromarray(canvas, mode="L")
    img2 = img.resize((img.width * 2, img.height * 2), Image.Resampling.BICUBIC)
    img2 = img2.filter(ImageFilter.GaussianBlur(radius=0.85))
    clean = np.where(np.array(img2) < 128, 0, 255).astype(np.uint8)

    buf = io.BytesIO()
    Image.fromarray(clean, mode="L").convert("RGB").save(buf, format="PNG")
    # Zero kwargs guarantees PyO3 ABI compatibility across Python 3.10-3.14 on Windows/macOS/Linux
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


def vectorize_multilayer(src: str, dst: str, target_colors: list[str], white_thresh: float = 236.0):
    arr = np.array(Image.open(src).convert("RGB"), dtype=np.float32)
    lum = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

    # Classify every non-white foreground pixel to its nearest target palette color (Euclidean RGB distance)
    # Include white as a competing class so anti-aliasing light-gray fringes cleanly drop into background!
    palette_rgbs = [hex_to_rgb(c) for c in target_colors]
    white_rgb = np.array([255.0, 255.0, 255.0], dtype=np.float32)
    all_centers = np.stack(palette_rgbs + [white_rgb], axis=0)  # (N+1, 3)

    # Vectorized distance calculation: (H, W, N+1)
    diff = arr[:, :, None, :] - all_centers[None, None, :, :]
    dists = np.sum(diff * diff, axis=-1)
    nearest_idx = np.argmin(dists, axis=-1)

    white_idx = len(target_colors)
    fg = (nearest_idx != white_idx) & (lum < white_thresh)
    ys, xs = np.where(fg)
    if len(xs) == 0:
        raise ValueError("No foreground pixels matched the target palette.")
    y0, y1, x0, x1 = int(ys.min()), int(ys.max()) + 1, int(xs.min()), int(xs.max()) + 1

    pad = 16
    layer_results = []
    tw = th = 0
    for idx, hex_col in enumerate(target_colors):
        mask = (nearest_idx[y0:y1, x0:x1] == idx) & fg[y0:y1, x0:x1]
        if not np.any(mask):
            continue
        paths, (tw, th) = trace_binary_mask(mask, pad=pad)
        layer_results.append((hex_col, paths))

    if not layer_results:
        raise ValueError("Vectorization yielded 0 paths.")

    cw, ch = tw - 4 * pad, th - 4 * pad
    scale = 176.0 / max(cw, ch)
    tx = 100.0 - (tw * 0.5) * scale
    ty = 100.0 - (th * 0.5) * scale

    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">',
        f'  <g transform="translate({tx:.3f},{ty:.3f}) scale({scale:.5f})">',
    ]
    summary = []
    for hex_col, paths in layer_results:
        summary.append(f"{hex_col}:{len(paths)}")
        for d, tr in paths:
            tr_attr = f' transform="{tr}"' if tr else ""
            lines.append(f'    <path d="{d}" fill="{hex_col}"{tr_attr}/>')
    lines.extend(["  </g>", "</svg>"])

    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"[OK] Vectorized {len(layer_results)} color layers -> {dst} ({', '.join(summary)})")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Multi-layer N-color separation and pure SVG vectorization.")
    p.add_argument("src", help="Input flat N-color PNG/JPEG on white background")
    p.add_argument("dst", help="Output pure N-color SVG path")
    p.add_argument("--colors", required=True, help="Comma-separated HEX colors, e.g. '#0F172A,#D98A1B,#166534'")
    p.add_argument("--white-thresh", type=float, default=236.0, help="Luminance cutoff for background white")
    args = p.parse_args()
    colors = [c.strip() for c in args.colors.split(",") if c.strip()]
    vectorize_multilayer(args.src, args.dst, colors, args.white_thresh)
