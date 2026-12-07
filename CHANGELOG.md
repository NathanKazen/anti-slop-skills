# Changelog

All notable changes to this repository. Versions follow [Semantic Versioning](https://semver.org/).

## [1.1.0] - 2026-12-07

This release answers an external review that scored gate accuracy 4/10 and research grounding 5/10. Every change below is measured in `bench/RESULTS.md` against v1.0.0 on the same data.

### Fixed

- **Solid purple is no longer a gradient.** `audit_ui.py` judged any purple hex as `UI-GRADIENT-SLOP`. It now parses each gradient and flags it only when its stops form a blue-violet-pink sweep, a violet radial glow blob, or a neon pair. A solid brand color declared as a token passes. Gradient precision went from 45.5% to 100% on the UI benchmark.
- **Colors in every syntax.** One hue engine reads hex, `rgb()`/`hsl()`/`oklch()`/`oklab()`, CSS named colors, `var(--x)`, Tailwind v3/v4 classes and arbitrary values, JSX `style={{ background: ... }}` and camelCase properties (`backgroundClip`, `backdropFilter`, `fontWeight`), and Flutter (`Color(0xAARRGGBB)`, `Colors.x`, `LinearGradient`, `BoxShadow`, `ShaderMask`).
- **Ambiguous words are warnings; hype is an error.** Words with a real meaning (`comprehensive`, `crucial`, `seamless`, `komprehensif`, `krusial`) moved from `InflatedFuzz` (error) to the new `ExcessVocabulary` (warning). Three or more in one paragraph trip `SlopDensity` (error). `InflatedFuzz` keeps idioms only (`game-changer`, `delve into`, `lanskap digital`, `garda terdepan`). False failures on pre-2022 human English abstracts fell from 18.0% to 2.8%.
- **Additive contrast is a warning.** `not only X but also Y` and `bukan hanya X, melainkan juga Y` moved to `FalseContrastAdditive` (warning). `FalseContrast` (error) keeps the rhetorical forms (`not just a tool, but`, `bukan sekadar`, `it's not X, it's Y`).
- **Citation framing.** `00-cognitive-editorial-core.md` §1.5 no longer attributes phrase titles to Alley and Garner. Their experiments support visual evidence in the slide body; phrase titles are a stated house convention, backed by a descriptive count on hand-labeled SciDuet titles.
- `TITLE-SENTENCE` no longer fires on question titles whose `?` was stripped (precision 41.2% to 70.0%, recall unchanged at 87.5%, n = 300 labeled titles).

### Added

- `bench/`: reproducible accuracy benchmark with pre-2022 human corpora (284 arXiv abstracts, 216 Indonesian Wikipedia paragraphs), a development slop set, a frozen held-out slop set, 300 hand-labeled SciDuet titles with a codebook, and 76 UI snippets. CI fails when a change drops below `bench/thresholds.json`.
- `references/evidence-map.md`: each rule, its source, what the source shows, and the strength of the link (experimental, corpus, standard, expert, convention).
- EYD V checks: `Hak-Hak` reduplication and bound forms (`Antarlembaga`) in titles; `di mana`, `dilakukan`, `antarlembaga`, `Rp5.000`, `10%` in Indonesian body text (`EYD`, warning).
- `audit_slides.py --title-style assertion` for venues that want sentence headlines.
- `--format github` on both auditors for pull-request annotations; `--format json` (`--json` remains an alias).
- `EVIDENCE-THIN` (info): a long paragraph with evaluative words and no number, name, unit, or code.
- `UI-DEFAULT-ACCENT` (warning): Tailwind's default indigo/violet used as the accent without a `DESIGN.md` contract.
- Single-Purpose Page Budget (`01` §4.0, `02` §1, `05` §7, `07` §4, `SKILL.md`, `scaffold_design.py`, `evidence-map.md`): every non-overview UI page must declare one primary objective and render only components needed for that objective (overview dashboards may still aggregate multi-signal summaries).
- Stage 4 Paraphrase Pass in `anti-slop-design-system/SKILL.md`: a manual rubric for slop the lexical gates miss.
- New idioms in `InflatedFuzz`, `ThroatClearing`, and `ContextualFuzz` (`redefine how`, `endless possibilities`, `more than ever`, `di tengah pesatnya`, `membuka pintu bagi`).
- CI on Ubuntu and Windows with Python 3.8, 3.9, 3.11, and 3.13; ruff; Vale 3.26.0 with a parity test that compares Vale hits to the Python scanner; end-to-end `.pptx` tests; `scripts/check_all.py` to run every gate locally.
- `CONTRIBUTING.md`, this changelog, and `.gitattributes` (LF line endings so the shared-file check passes on Windows).

### Changed

- README: removed the "First ..." claim, replaced example logs and counts with output from this release, and added an accuracy section with the held-out limit.
- The release workflow runs every test suite and the benchmark before packaging, and uses this file as the release body.

### Known Limits

- Paraphrased slop that avoids known phrases still passes the gate (held-out recall 2.5%, n = 40). The Paraphrase Pass covers it by hand.
- Title labels have one annotator until `label_a2` in `bench/titles/sciduet_sample.csv` is filled.

## [1.0.0] - 2026-12-07

- Initial public release: `anti-slop-design-system` and `pptx-anti-slop`, shared Vale rules, `audit_ui.py`, `audit_slides.py`, `scaffold_design.py`, and packaged `.skill` / `.zip` bundles.
