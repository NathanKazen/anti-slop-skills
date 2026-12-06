# Third-Party Notices and Upstream Attributions

This repository incorporates, adapts, and cites materials from the following open-source projects. All required license notices and credits are preserved below and within the corresponding files.

---

## 1. Anthropic `pptx` Skill (Apache License 2.0)

- **Component:** `skills/pptx-anti-slop/` (OOXML validators, XSD schemas, `slide_text.py`, `thumbnail.py`, `add_slide.py`, `clean.py`, `apply_theme.js`, `office/soffice.py`, `office/validate.py`, and upstream `pptxgenjs` / OOXML editing workflows)
- **Upstream:** <https://github.com/anthropics/skills> (`skills/pptx`)
- **License:** Apache License 2.0 (preserved in `skills/pptx-anti-slop/LICENSE.txt`)
- **Modifications:** Renamed to `pptx-anti-slop`; replaced content and design guidance with anti-slop headline rules, labeled content blocks, register-based typography, Okabe-Ito data palette, deterministic `audit_slides.py` gate, `render_slides.py` with `pdffonts` substitution warnings, Windows path resolution in `soffice.py` and `thumbnail.py`, and shared `config/AntiSlop/` rules. Full change summary lives in `skills/pptx-anti-slop/SKILL.md`.

---

## 2. `unslop` by Damir Sokolovsky (CC BY 4.0)

- **Component:** `skills/anti-slop-design-system/references/07-unslop-ui.md`, plus `Exclamation.yml` and `GreetingHeadline.yml` under `config/AntiSlop/`
- **Author:** Damir Sokolovsky ([@heydamir](https://x.com/heydamir))
- **Upstream:** <https://github.com/heydamir/unslop>
- **License:** Creative Commons Attribution 4.0 International (CC BY 4.0)
- **Attribution:** The 9-pass UI cleanup sequence, triage mode, 5-line direction framing, UI symptom catalog, and content-over-chrome principle are adapted from `unslop` by Damir Sokolovsky. Modified font recommendations, token contract checks (`DESIGN.md`), and deterministic Python/Vale gates are documented in `07-unslop-ui.md` §8.

---

## 3. `typography-expert` by Erich Owens (MIT License)

- **Component:** `skills/anti-slop-design-system/references/06-typography.md` (contextual register taxonomy, retired defaults list, and pairing principles)
- **License:** MIT License

---

## 4. `web-typography` by Wondel.ai (MIT License)

- **Component:** `skills/anti-slop-design-system/references/06-typography.md` (typeface testing protocol at real sizes)
- **License:** MIT License

---

## 5. `DESIGN.md` Contract Format Inspiration

- **Reference:** `VoltAgent/awesome-design-md` (<https://github.com/VoltAgent/awesome-design-md>)
- **Scope:** Format inspiration only; no proprietary brand colors, logos, or brand files are bundled in this repository.
