# Vector Engineering Pipeline & Official Agent Skill

> **Calibrez vos agents IA (Claude Code, OpenAI Codex, Cursor, Antigravity) et votre poste local pour passer de l'exploration créative au livrable vectoriel et prépresse 100 % conforme.**

Conçu et maintenu par **Saïd KOMI** (Ingénieur en Réseaux et Systèmes Informatiques · Ouagadougou, Burkina Faso).

---

## Ce que permet ce dépôt

Une image générée par IA brute (`PNG` / `JPEG`) échoue presque systématiquement en imprimerie, en broderie ou en découpe vinyle : pixels fixes, halos gris d'anti-aliasing, polices corrompues et espace RVB non calibré.

![Comparaison image matricielle vs tracé vectoriel analytique](assets/raster_vs_vector.svg)

Ce dépôt Open-Source fournit **deux éléments complémentaires** :
1. **Un Skill officiel normalisé** ([`skills/vector-brand-engineering/SKILL.md`](skills/vector-brand-engineering/SKILL.md) + [`AGENTS.md`](AGENTS.md)) prêt à installer dans **Claude Code, OpenAI Codex, Cursor ou Antigravity** pour calibrer votre agent sur un workflow de branding industriel sans brider la créativité.
2. **Un pipeline Python exécutable de bout en bout** (`run_pipeline.py` + 5 outils CLI modulaires) permettant de reproduire toute la chaîne technique sur votre machine en une seule commande.

> Le **Guide complet d'Ingénierie Vectorielle (PDF, 14 pages)** est également inclus dans [`docs/Guide_Ingenierie_Vectorielle_Said_KOMI.pdf`](docs/Guide_Ingenierie_Vectorielle_Said_KOMI.pdf).

---

## Architecture complète du système (5 couches)

![Architecture complète du pipeline vectoriel](assets/architecture_pipeline.svg)

---

## 1. Prérequis & Outils à installer sur votre machine

Pour exécuter la chaîne complète localement (Web + Atelier + Imprimerie CMJN), installez les outils open-source suivants :

| Outil | Rôle dans le pipeline | Installation Windows (`winget`) | Installation macOS (`brew`) | Installation Linux (`apt`) |
| :--- | :--- | :--- | :--- | :--- |
| **Python 3.10+** | Orchestration, masques `NumPy`, `fontTools`, `vtracer`, `pypdf` | `winget install Python.Python.3.12` | `brew install python` | `sudo apt install python3 python3-pip` |
| **Inkscape** *(Requis)* | Export PNG `600 DPI`, PDF vectoriel et `EPS` PostScript L2 | `winget install Inkscape.Inkscape` | `brew install --cask inkscape` | `sudo apt install inkscape` |
| **Ghostscript** *(Requis CMJN)* | Conversion colorimétrique `DeviceCMYK` (FOGRA39) | `winget install ArtifexSoftware.GhostScript` | `brew install ghostscript` | `sudo apt install ghostscript` |
| **Typst** *(Optionnel)* | Compilation isolée de Brand Books PDF (`--ignore-system-fonts`) | `winget install Typst.Typst` | `brew install typst` | `cargo install typst-cli` |

Installez ensuite les dépendances Python du dépôt et vérifiez votre environnement :

```bash
git clone https://github.com/DEvauthentic/vector-engineering-pipeline.git
cd vector-engineering-pipeline
pip install -r requirements.txt

# Diagnostic automatique de tous les outils installés sur votre poste
python run_pipeline.py --check-env
```

---

## 2. Calibrer votre Agent IA (Claude Code, Codex, Antigravity, Cursor)

Ce dépôt suit le format standard **Agent Skills (`SKILL.md`)** ainsi que la convention **`AGENTS.md`**.

- **Antigravity :** copiez le dossier `skills/vector-brand-engineering/` dans `.agents/skills/` de votre workspace (ou `~/.agents/skills/` en global).
- **Claude Code :** copiez `skills/vector-brand-engineering/` dans `.claude/skills/` (ou lancez Claude directement dans ce dépôt).
- **OpenAI Codex / Cursor :** ouvrez simplement ce dépôt ; [`AGENTS.md`](AGENTS.md) charge automatiquement les règles et le chemin vers `skills/vector-brand-engineering/SKILL.md`.

Une fois calibré, votre agent suit strictement le workflow en 5 étages (liberté créative totale → vectorisation pure → porte d'audit bloquante `strict_print` → compilation multi-supports via `run_pipeline.py`).

---

## 3. Reproduire le pipeline en 1 commande (Quickstart)

Testez immédiatement toute la chaîne sur l'exemple réel **Mansa Drive** inclus :

```bash
# Exécute l'audit bloquant, génère les SVG, PNG 600 DPI, Favicons, PWA Maskable (20%), EPS et PDF CMJN !
python run_pipeline.py examples/mansa_drive/mansa_drive_icone_clair.svg --out dist/mansa_drive --bg-dark "#0F172A"
```

### Utilisation individuelle des 5 scripts CLI

| Script | Rôle exact | Exemple de commande |
| :--- | :--- | :--- |
| [`scripts/01_patch_static_fonts.py`](scripts/01_patch_static_fonts.py) | Assainit `OS/2.usWeightClass` et les noms PostScript (`name` IDs) des polices statiques (corrige le bug Windows `*-Thin`). | `python scripts/01_patch_static_fonts.py in.ttf out.ttf --family "Satoshi" --style "Bold" --weight 700` |
| [`scripts/02_multilayer_vectorize.py`](scripts/02_multilayer_vectorize.py) | Sépare **N couleurs exactes** en masques binaires disjoints (`NumPy` + supersampling `2×` + `vtracer`) -> SVG pur sans halo gris. | `python scripts/02_multilayer_vectorize.py emblem.png out.svg --colors "#0F172A,#D98A1B,#166534"` |
| [`scripts/03_glyph_to_svg_path.py`](scripts/03_glyph_to_svg_path.py) | Convertit un wordmark en courbes `<path>` fermées (`fontTools` `SVGPathPen`) avec `0` tag `<text>`. | `python scripts/03_glyph_to_svg_path.py "MANSA DRIVE" font.ttf wordmark.svg --size 48 --tracking 0.06` |
| [`scripts/04_audit_svg_strict.py`](scripts/04_audit_svg_strict.py) | Porte d'audit bloquante (*Quality Gate*) : 8 critères `strict_print` + contraste **WCAG 2.1**. | `python scripts/04_audit_svg_strict.py examples/mansa_drive/mansa_drive_icone_clair.svg` |
| [`scripts/05_inject_prepress_boxes.py`](scripts/05_inject_prepress_boxes.py) | Injecte les boîtes prépresse `MediaBox`, `BleedBox` (+3 mm) et `TrimBox` avant passage Ghostscript. | `python scripts/05_inject_prepress_boxes.py logo.pdf logo_prepress.pdf --bleed-mm 3.0` |

---

## 4. Preuve visuelle : Étude de cas Mansa Drive

Le Blueprint ci-dessous est généré directement depuis les coordonnées réelles du fichier [`examples/mansa_drive/mansa_drive_icone_clair.svg`](examples/mansa_drive/mansa_drive_icone_clair.svg) (4 tracés Bézier fermés, `#D98A1B` unifié, contraste WCAG 2.1 `17.85 : 1`, `compliant: true`).

![Blueprint Bézier réel Mansa Drive](assets/mansa_drive_blueprint.svg)

---

## 5. Mises en garde : liberté créative & place irremplaçable du designer

- **Aucune limite créative sur le style ou le nombre de couleurs :** les règles techniques (`0 <text>`, `0 <stroke>`, `0` raster caché, `TrimBox`/`BleedBox`, `CMJN FOGRA39`) sont des **normes de solidité de construction** — elles n'imposent ni style, ni limite de couleurs (`2`, `4`, `6` ou `N` couches séparées proprement, tant qu'une variante monochrome `K100` existe en parallèle).
- **Ce que le pipeline ne fait pas :** il ne remplace ni la stratégie de marque, ni l'enquête terrain auprès du client, ni la recherche d'antériorité juridique (**OAPI**, INPI, EUIPO), ni l'œil optique d'un designer.

> *« L'ingénierie garantit la justesse d'exécution ; seul le regard humain garantit la justesse créative. »*

---

## Auteur & Licence

**Saïd KOMI** — Ingénieur en Réseaux et Systèmes Informatiques · Ouagadougou, Burkina Faso
- E-mail : `komisaidou77@gmail.com`
- Projets : [dev.mansa-router.com](https://dev.mansa-router.com) · [laafisuite.mansa-router.com](https://laafisuite.mansa-router.com) · [rue-des-etoiles.mansa-router.com](https://rue-des-etoiles.mansa-router.com)
- Licence du code et du Skill : [MIT](LICENSE) — *La marque Mansa Drive demeure la propriété exclusive de l'auteur.*
