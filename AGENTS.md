# Agent Instructions — Vector Engineering Pipeline

When working in this repository (with Claude Code, OpenAI Codex, Cursor, or Antigravity):

1. **Read the official skill first:** [`skills/vector-brand-engineering/SKILL.md`](skills/vector-brand-engineering/SKILL.md).
2. **Verify local tools before running exports:** `python run_pipeline.py --check-env`.
3. **Never deliver an unaudited SVG:** every master SVG must pass `python scripts/04_audit_svg_strict.py <file.svg>` with `"compliant": true`.
4. **Never lock creativity to a fixed color count or style:** use `scripts/02_multilayer_vectorize.py --colors "..."` for N-color organic forms or pure analytical Bézier Python for geometric marks.
5. **Always visually inspect rendered outputs** before presenting them to the user.
