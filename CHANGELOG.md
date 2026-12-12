# Changelog

All notable changes to this repository. Versions follow [Semantic Versioning](https://semver.org/).

## [1.2.0] - 2026-12-11

This release adds institutional briefings (public lectures, leadership and onboarding decks) as a deck type, and closes gaps found by auditing decks built outside this skill: titles typed into plain text boxes went unseen, small text and off-slide shapes passed, and a slogan closer passed the phrase rules. It also carries the design system's visual direction beyond web and app: one token file now sets the palette, fonts, motif, and illustration style of slides and Word documents too. Video is the sixth medium: a reference module, a seekable HTML runtime with a parallel Chrome renderer, and an MP4 gate.

### Added

- `pptx-anti-slop/scripts/kit.js`: slide parts for `pptxgenjs` on `LAYOUT_WIDE`. Titles go into the layout's title placeholder; `bar()` draws one highlighted bar, an average line, event marks, and value labels in the deck's number format (`1.650` for Indonesian); `kpi()` refuses a value without a comparator; `takeaway()` and `source()` name their shapes so the audit can check them; `save()` applies the theme and removes ZIP folder entries that OneDrive and SharePoint reject.
- `pptx-anti-slop/references/briefing.md`: briefing arc, source ledger and source order, chart storytelling, emphasis, the optional bottom takeaway band, evidence visuals, sensitive data, Indonesian number format, and the house-template habits to fix.
- `pptx-anti-slop/scripts/analyze_deck.py`: house-style summary of a reference deck (size, theme fonts and colors, fonts and sizes in use, layouts, words per slide).
- `audit_slides.py` 2.2.0:
  - `--deck-type briefing` skips `DECK-LIMITATION` and `DECK-STATS`, which only make sense for research talks.
  - On `.pptx`, a title typed into a plain text box is found from its position and size, so the title checks run on it. `TITLE-PLACEHOLDER` (warning) asks for the real placeholder that screen readers and the outline view use.
  - New warnings: `FONT-SMALL` (below `--min-font`, default 12 pt, scaled to slide width), `OFF-CANVAS`, `MARKUP-LEFTOVER` (`**`, `==`, `^^`, `!!` left in text), `MANUAL-BULLET` (typed bullet characters), `SOURCE-MISSING` (chart, table, or figures with units and no `Sumber:`/`Source:` line), and `CHART-LOCALE` (Indonesian slide with a native data label format that prints `1,650`).
  - The optional takeaway band is checked: `TAKEAWAY-LONG` (over 20 words), `TAKEAWAY-VAGUE` (info, no number), and `TAKEAWAY-POSITION` (upper half of the slide).
  - A phrase split over two lines of one text box is scanned as one phrase.
- `anti-slop-design-system/references/08-visual-direction.md`: one direction brief for every medium (web, app, slides, documents, posters); tokens-to-medium table; backgrounds and dark anchors; motifs drawn from the subject's world; the illustration ladder (chart, diagram, photo, concept object), one style and one stroke weight per artifact, retired illustration defaults, and license notes; photography; rhythm; a template-swap check for visuals.
- `anti-slop-design-system/references/09-formal-documents.md`: anatomy shared by human-made formal templates (styles, front matter, numbered headings, rule-only tables with captions above, figures with captions below, page furniture); paper typography defaults; Peraturan ANRI 5/2021 values for naskah dinas (paper, font, margins, page numbers, with article numbers); skripsi conventions; taste inside a formal document.
- `anti-slop-design-system/scripts/make_doc_template.py` (stdlib): styles-first `.docx` templates for `report`, `letter` (naskah dinas korespondensi: A4, Arial 12), `regulation` (F4, Bookman Old Style 12), `thesis`, and `memo`, with numbered headings, caption and source-line styles, a rule-only table style, first-page letterhead, table-of-contents field, and page X of Y; fonts and accent come from the tokens.
- `scaffold_design.py --format tokens`: the `anti-slop-tokens/1` JSON file (light and dark palettes, Okabe-Ito data colors, web, slide, and document font pairs, motif, illustration style and stroke, and the direction lines) read by `kit.js` and `make_doc_template.py`. `--motif`, `--character`, `--world`, `--moment`, `--signature` fill it.
- `kit.js` reads the tokens: light content slides, dark anchor layouts (`cover`, `section`, `bigNumber`, `photo` with scrim and credit) carrying the motif, `illustration()` and `art` helpers for vector drawings in one stroke weight, recoloring of imported SVG, real PNG fallbacks for SVG when `sharp` is installed, layout types for cover and section slides, and a warning after more than five content slides in a row.
- `audit_slides.py` 2.3.0 counts one big number (60 pt or larger) as visual evidence, so a big-number slide with its comparator no longer reads as `NO-EVIDENCE`.
- `anti-slop-design-system/references/10-motion-video.md`: frame additions for video (format, sound, hook, beats), silent-first workflow, script and beat table, measured motion habits as runtime defaults, video slop tells, visual direction per beat (recurring object, drifting motif, signature move), type sizes and safe zones for 9:16 and 16:9, sound and loudness, build-stack choice (default runtime, HyperFrames, Remotion, Manim) with license notes, and QA gates.
- `anti-slop-design-system/scripts/video/`: `runtime.js` (stateless `seek(t)`, eased entries and exits, pre-roll, highlighter signature, sound cues, impact shake, safe-zone probe), `template.html` (three-beat vertical example), `render_video.mjs` (Node 22+, local Chrome/Chromium/Edge over the DevTools protocol, parallel workers, ffmpeg encode in yuv420p TV range, safe-zone report; no npm packages), and `sfx.py` (effects synthesized from cue lists with NumPy).
- `anti-slop-design-system/scripts/audit_video.py` (stdlib + ffmpeg): `VIDEO-PIXFMT`, `VIDEO-RANGE`, `VIDEO-CODEC`, `VIDEO-SIZE`, `VIDEO-FPS`, `VIDEO-LENGTH`, `VIDEO-STATIC` (identical frames before the end hold), `VIDEO-END-HOLD`, `AUDIO-MISSING`, `AUDIO-PRESENT`, `AUDIO-PEAK`, `AUDIO-LOUDNESS`, and `SAFE-ZONE`; `--sheet` writes a contact sheet; `--format text|github|json`.
- `tests/test_video.py`: synthetic videos for each gate plus a browser smoke test of the template; `check_all.py` and CI run it.
- `FalseContrast` catches slogan closers (`bukan pilihan, tapi keharusan`, `is no longer an option but`); `InflatedFuzz` catches `bukan lagi pilihan` and `no longer a luxury`.

### Fixed

- `render_slides.py` warned about theme fonts no text uses (pptxgenjs leaves Calibri in the theme) and about fonts of hidden chart labels. It now reports only fonts that visible text uses.

### Measured

- The new phrase patterns add no false failures on the human corpora: EN abstracts stay at 2.8% and ID paragraphs at 1.9% (`bench/RESULTS.md` §0, baseline v1.1.0). Vale and the Python scanner agree on the new sentences (63 shared hits, 0 one-sided).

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
