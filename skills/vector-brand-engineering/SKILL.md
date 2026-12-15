---
name: vector-brand-engineering
description: Deterministic vector brand identity & prepress engineering skill for AI coding agents (Claude Code, OpenAI Codex, Cursor, Antigravity). Separates total creative freedom (any style, N colors) from a strict technical production pipeline (pure closed SVG paths, zero unconverted text/strokes, patched static OFL fonts, Quality Gate audit, 600 DPI PNGs, PWA Maskable, EPS Level 2, and CMYK PDF with TrimBox/BleedBox).
---

# Vector Brand Engineering Skill (Open-Core Standard)

This skill calibrates an AI agent to produce **real, print-ready and web-ready vector brand identities** — never raw raster PNGs or broken "fake SVGs".

---

## Core Principle: Technical Rigor, Zero Creative Lock-In

This skill enforces **two strictly separated layers**:

1. **Non-Negotiable Technical Foundation (Engineering):**
   - Every delivered master SVG MUST pass `scripts/04_audit_svg_strict.py` (`compliant: true`).
   - Zero `<text>` tags: convert all wordmarks/taglines into closed vector outlines via `scripts/03_glyph_to_svg_path.py` (`fontTools`).
   - Zero unconverted `<stroke>` attributes, zero embedded `<image>` rasters, zero `<filter>`, `<mask>`, `<gradient>` or `<opacity>` in master flat SVGs.
   - Explicit `viewBox` on every SVG.
   - Static OFL fonts patched cleanly (`OS/2.usWeightClass` + PostScript `name` IDs) via `scripts/01_patch_static_fonts.py`, compiled with `--ignore-system-fonts` when using Typst.
   - Companion monochrome `K100` (`#000000`) and micro-scale (`16 px`) legibility verified visually.

2. **Total Creative Freedom (Art Direction):**
   - **Never** impose a fixed number of colors (`2`, `3`, `4`, `6` or `N` clean vector layers are all valid as long as each layer is cleanly separated without gray anti-aliasing halos and a companion `K100` monochrome version works).
   - **Never** recycle one sector's aesthetic into another (do not give a luxury couture house a SaaS/startup badge, and do not add cliché laurel wreaths or scissors around stock fonts).
   - Always propose **3 genuinely divergent directions** in Phase 1 before compiling final deliverables.

---

## Required Local Toolchain (Verify Before Starting)

Run the environment check first:

```bash
python run_pipeline.py --check-env
```

Required tools on the host machine:
- **Python 3.10+** with `pip install -r requirements.txt` (`fontTools`, `Pillow`, `NumPy`, `vtracer`, `pypdf`)
- **Inkscape** (CLI on `PATH`) — lossless 600 DPI PNG, vector PDF and EPS Level 2 exports
- **Ghostscript** (`gs` / `gswin64c` on `PATH`) — `DeviceCMYK` (FOGRA39) prepress conversion
- **Typst** (optional, on `PATH`) — isolated compilation of editorial Brand Books (`--ignore-system-fonts`)

---

## Mandatory 5-Stage Agent Workflow

### Stage 1 — Brief & Creative Direction (2 Synthesis Paths)
Choose the synthesis path suited to the brand's visual domain:
- **Path A (Analytical Bezier):** Write pure closed cubic Bézier `<path>` geometry directly in Python (`k = (4/3) * tan(theta/4)` for exact circular arcs) for tech, mobility, geometric, or architectural marks.
- **Path B (Organic Multi-Layer):** Explore free organic, calligraphic, heraldic, or Gestalt forms as flat N-color artwork on pure `#FFFFFF`, then run `scripts/02_multilayer_vectorize.py` with `--colors "#HEX1,#HEX2,..."` to produce a clean N-layer SVG with zero anti-aliasing halo.

### Stage 2 — Typography Outlining & Lockup Assembly
1. Verify static font metadata using `scripts/01_patch_static_fonts.py` if any Windows Variable Font weight issue is suspected.
2. Outline all brand text into closed `<path>` geometry with `scripts/03_glyph_to_svg_path.py`.
3. Assemble Horizontal, Stacked, and Icon lockups in Light, Dark, Monochrome `K100`, and Monochrome White variants.

### Stage 3 — Blocking Quality Gate (Automated + Visual)
1. Run `python scripts/04_audit_svg_strict.py <master.svg>` on EVERY master SVG. If `compliant` is `false`, **stop and fix immediately** — never bypass the gate.
2. Render PNG previews and visually inspect them (at full size, `32 px`, `16 px`, and `K100` monochrome) to catch optical imbalances, clipping, or weak spacing that math alone cannot detect.

### Stage 4 — End-to-End Production Compilation
Once the user approves the winning direction, compile the full production kit in one command:

```bash
python run_pipeline.py <approved_master.svg> --out dist/<brand-slug> --bg-dark "#0F172A"
```

This generates `01_LOGOS_VECTORIELS`, `02_EXPORTS_PNG_600DPI`, `03_WEB_FAVICON_ET_PWA` (including 20% safe-zone Maskable icons), `04_IMPRESSION_CMJN` (EPS + TrimBox/BleedBox + CMYK PDF), and `AUDIT_REPORT.json`.

### Stage 5 — Ethical & Legal Guardrails
Always remind the user that this pipeline:
- Does **not** replace brand strategy, field research, or cultural judgment.
- Does **not** perform trademark clearance (OAPI, INPI, EUIPO, USPTO).
- Does **not** replace a human designer's critical eye.
