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

---

## 6. `motionmaxxing` Motion Measurements (Apache License 2.0)

- **Component:** `skills/anti-slop-design-system/references/10-motion-video.md` §3 (measured motion habits) and §4 (video slop tells)
- **Upstream:** <https://github.com/Tejashmakwana/motionmaxxing>
- **License:** Apache License 2.0
- **Scope:** The counts (53 professional moments, 4,288 moves, median move length, ease-out share, overshoot share, transform versus fade entrances, hard-cut share, end-hold range) and the page-chrome slop category are cited with attribution. No code or text is copied; the runtime and `audit_video.py` are original.

---

## 7. Benchmark Data (`bench/`, not shipped in the skill bundles)

- **SciDuet slide titles** (`bench/titles/sciduet_sample.csv`): 300 titles sampled from the SciDuet train split (Sun et al., 2021; distributed through GEM on Hugging Face) under the Apache License 2.0. The labels are new and released with this repository.
- **arXiv abstracts** (`bench/prose/human_en_arxiv.jsonl`): arXiv metadata, abstracts included, is released under CC0 1.0.
- **Indonesian Wikipedia paragraphs** (`bench/prose/human_id_wiki.jsonl`): CC BY-SA 3.0/4.0 by their contributors; that file alone stays under CC BY-SA. Revision IDs in each row identify the authors.
- Details per file: `bench/prose/DATA-LICENSES.md`.
