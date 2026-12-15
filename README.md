# Vector Engineering Pipeline

> **De l'exploration créative assistée par IA au livrable vectoriel et prépresse 100 % conforme (SVG · EPS · CMJN FOGRA39 · 600 DPI · PWA Maskable).**

Conçu et documenté par **Saïd KOMI** (Ingénieur en Réseaux et Systèmes Informatiques · Ouagadougou, Burkina Faso).

---

## Pourquoi ce dépôt existe

Une image générée par IA brute (`PNG` / `JPEG`) échoue presque systématiquement en production réelle : matrice fixe, halos gris d'anti-aliasing sur les contours, typographie instable, espace RVB non calibré pour le papier, et rejet par les traceurs de découpe ou machines de broderie.

![Comparaison image matricielle vs tracé vectoriel analytique](assets/raster_vs_vector.svg)

Ce dépôt met en libre accès les **briques techniques déterministes** permettant de combler cet écart entre créativité libre et rigueur industrielle — ainsi que le **Guide complet d'Ingénierie Vectorielle (PDF, 14 pages)** dans [`docs/Guide_Ingenierie_Vectorielle_Said_KOMI.pdf`](docs/Guide_Ingenierie_Vectorielle_Said_KOMI.pdf).

---

## Architecture complète du système (5 couches)

![Architecture complète du pipeline vectoriel](assets/architecture_pipeline.svg)

---

## Outils inclus dans ce dépôt

| Script | Rôle exact |
| :--- | :--- |
| [`scripts/01_patch_static_fonts.py`](scripts/01_patch_static_fonts.py) | Assainit les tables binaires `OS/2.usWeightClass` et `name` (`ID 1, 2, 4, 6, 16, 17`) des polices statiques afin d'éliminer le bug Windows des Variable Fonts (`*-Thin`). |
| [`scripts/02_bicouche_vectorize.py`](scripts/02_bicouche_vectorize.py) | Sépare une forme organique 2 tons en deux masques binaires disjoints (`NumPy`), applique un supersampling `2×` (`Pillow`) et trace chaque couche séparément (`vtracer`) pour produire un SVG 2 couleurs sans halo gris. |
| [`scripts/03_glyph_to_svg_path.py`](scripts/03_glyph_to_svg_path.py) | Convertit un wordmark en chemins `<path>` fermés via `fontTools` (`SVGPathPen` + `TransformPen`) avec compensation optique `tracking_em` (`0` tag `<text>`). |
| [`scripts/04_audit_svg_strict.py`](scripts/04_audit_svg_strict.py) | Porte d'audit bloquante (*Quality Gate*) vérifiant les 8 critères `strict_print` (`text=0`, `stroke=0`, `raster=0`, `filter=0`, `mask=0`, `gradient=0`, `opacity=0`, `viewBox`) + calcul contraste **WCAG 2.1**. |
| [`scripts/05_inject_prepress_boxes.py`](scripts/05_inject_prepress_boxes.py) | Injecte les boîtes prépresse normalisées (`MediaBox`, `BleedBox`, `TrimBox` 3 mm) avant conversion CMJN FOGRA39 via Ghostscript. |

---

## Démarrage rapide (Quickstart)

```bash
pip install -r requirements.txt

# 1. Tester immédiatement la porte d'audit bloquante sur l'icône réelle de Mansa Drive
python scripts/04_audit_svg_strict.py examples/mansa_drive/mansa_drive_icone_clair.svg

# 2. Vectoriser une forme organique 2 tons (séparation bicouche -> SVG pur)
python scripts/02_bicouche_vectorize.py source.png emblem_pure.svg --ink "#0D0C0B" --accent "#B88E3C"

# 3. Convertir un PDF vectoriel avec TrimBox/BleedBox 3 mm avant conversion Ghostscript CMJN FOGRA39
python scripts/05_inject_prepress_boxes.py logo_raw.pdf logo_prepress.pdf --bleed-mm 3.0
```

Conversion finale en `DeviceCMYK` (profil *ISO Coated v2 / FOGRA39*) via Ghostscript :

```bash
gs -dSAFER -dBATCH -dNOPAUSE -sDEVICE=pdfwrite    -dProcessColorModel=/DeviceCMYK -sColorConversionStrategy=CMYK    -sOutputICCProfile=ISOcoated_v2_eci.icc -dEmbedAllFonts=true    -sOutputFile=logo_CMJN_FOGRA39.pdf logo_prepress.pdf
```

---

## Preuve visuelle : Étude de cas Mansa Drive

Le Blueprint ci-dessous est généré directement depuis les coordonnées réelles du fichier [`examples/mansa_drive/mansa_drive_icone_clair.svg`](examples/mansa_drive/mansa_drive_icone_clair.svg) (4 tracés Bézier fermés, contraste WCAG 2.1 `17.8 : 1`, `compliant: true`).

![Blueprint Bézier réel Mansa Drive](assets/mansa_drive_blueprint.svg)

---

## Mises en garde : ce que ce pipeline ne fait pas (et pourquoi il ne bride pas la créativité)

- **Aucune limite créative sur le style ou le nombre de couleurs :** les règles techniques (`0 <text>`, `0 <stroke>`, `0` raster caché, `TrimBox`/`BleedBox`, `CMJN FOGRA39`) sont des **normes de construction**, exactement comme le béton armé en architecture — elles n'imposent ni style, ni nombre de couleurs fixe (`2`, `4`, `6` ou `N` couches séparées proprement, tant qu'une variante monochrome `K100` existe en parallèle).
- **Il ne remplace pas la stratégie de marque** ni l'enquête terrain auprès d'un client.
- **Il ne remplace pas la recherche d'antériorité juridique** (OAPI, INPI, EUIPO).
- **Il ne remplace pas le designer :** un fichier techniquement `compliant: true` peut rester banal ou mal équilibré optiquement.

> *« L'ingénierie garantit la justesse d'exécution ; seul le regard humain garantit la justesse créative. »*

---

## Auteur & Contact

**Saïd KOMI** — Ingénieur en Réseaux et Systèmes Informatiques · Ouagadougou, Burkina Faso
- E-mail : `komisaidou77@gmail.com`
- Projets : [dev.mansa-router.com](https://dev.mansa-router.com) · [laafisuite.mansa-router.com](https://laafisuite.mansa-router.com) · [rue-des-etoiles.mansa-router.com](https://rue-des-etoiles.mansa-router.com)
- Licence du code : [MIT](LICENSE) — *La marque Mansa Drive demeure la propriété exclusive de l'auteur.*
