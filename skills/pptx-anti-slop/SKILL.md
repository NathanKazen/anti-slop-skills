---
name: pptx-anti-slop
description: "Anti-AI-slop edition of the PowerPoint skill; when the built-in pptx skill is also listed, use this one instead. Use any time a .pptx or .potx file is involved: creating PowerPoint decks, pitch decks, thesis defense (sidang TA, skripsi, tesis, seminar proposal), institutional briefings and public lectures (paparan pimpinan, kuliah umum, onboarding), and conference slides; reading or extracting text, notes, tables, or charts; editing, restyling, or filling templates; combining or splitting slide files; layouts, speaker notes, comments. Every deck follows the anti-slop standard: headline titles (a 2-6 word phrase), no subtitle line, content in labeled blocks, visual evidence instead of bullet walls, a word budget, speaker notes, fonts chosen by register, and a gate (audit_slides.py, validate.py, rendered PNG review with a font-substitution report) before hand-off. When the user asks for slides without naming a format and the session offers a slide-deck artifact type, default to that; otherwise use this skill. Triggers: create, revise, or audit PPT/PPTX, slide sidang, paparan seminar."
license: Complete terms in LICENSE.txt
---

# PPTX Creation, Editing, and Analysis (Anti-Slop Edition)

If this session offers a dedicated slide-deck artifact type or a separate slides skill, and the user has neither asked for a PowerPoint/.pptx file nor supplied a .pptx/.potx file to edit, fill in, or convert, build the deck with that type or skill instead. A .pptx/.potx file given only as source material or as an example for a new deck ("make another deck like this one") does not count as supplied: read it with this skill, then build the new deck with that type or skill. This skill remains the right tool for producing .pptx files and for reading, editing, templating, or converting existing .pptx/.potx files.

This skill is named `pptx-anti-slop` so it can sit beside a built-in `pptx` skill without collision. When both are available, use this one for every `.pptx` task and do not load the built-in one as well. It is derived from Anthropic's `pptx` skill (Apache-2.0, `LICENSE.txt`) with local additions documented in [Changes from upstream](#changes-from-upstream). When the companion `anti-slop-design-system` skill is available, read its `references/00-cognitive-editorial-core.md` and `references/03-academic-presentation.md` for research rationale, defense specifics, and the human-authored labeled-block presentation pattern (`03` §10).

A `.pptx` is a ZIP archive of XML files. Choose your approach by task:

| Task | Approach |
|---|---|
| **Create** a new deck | Titles and messages first ([Anti-slop workflow](#anti-slop-workflow-for-new-decks)), then a `pptxgenjs` script (see gotchas below) built as a [structured deck](#structured-decks) unless the user asks for a quick throwaway |
| **Edit** an existing deck, or build from a template | unpack -> edit `ppt/slides/slideN.xml` -> zip; run the anti-slop gate on the result |
| **Read** content | `python scripts/slide_text.py deck.pptx` (one block per slide under `<!-- Slide number: N -->` markers); visual grid: `python scripts/thumbnail.py deck.pptx` |
| **Audit** a deck someone else made | `python scripts/audit_slides.py deck.pptx`, then `python scripts/render_slides.py deck.pptx` and inspect every PNG |
| **Briefing**, lecture, or leadership deck | Read [`references/briefing.md`](references/briefing.md) (arc, source ledger, chart storytelling, takeaway band, sensitive data), build with `scripts/kit.js`, gate with `--deck-type briefing` |
| **Match** an institution's reference deck | `python scripts/analyze_deck.py reference.pptx` (size, fonts, colors, layouts, words per slide) |

## Scripts

Paths are relative to this skill's directory (`SKILL_DIR`). On Windows, `python` may be `py -3`.

| Script | What it does |
|---|---|
| `scripts/slide_text.py deck.pptx` | Every slide's title, text, tables, chart data (scatter/bubble: series names only), picture alt text, and speaker notes as Markdown. Reads `.potx` too |
| `scripts/audit_slides.py deck.pptx` | Anti-slop gate. Also reads `slides.md` (Marp/Slidev/reveal) and Beamer `.tex`. Flags sentence titles (`TITLE-SENTENCE`), subtitle lines between title and content (`SUBTITLE`), meta, vague, generic, and long titles, Indonesian EYD V title capitalization (`TITLE-CASE`), words per slide (> 110 warning, >= 150 error), bullet walls, slides without visual evidence, decorative icon clusters, oversized tables, numbers without comparators, missing notes, pacing, bilingual EN/ID slop phrases from `config/AntiSlop/` (hype idioms are errors, over-used words are warnings until 3 share a paragraph), and EYD V spelling in Indonesian body text (`EYD`). On `.pptx` it also finds titles typed into plain text boxes (`TITLE-PLACEHOLDER`) and flags text below `--min-font` scaled to slide width (`FONT-SMALL`), shapes past the slide edge (`OFF-CANVAS`), leftover `**`/`==` markup (`MARKUP-LEFTOVER`), typed bullet characters (`MANUAL-BULLET`), data slides without a source line (`SOURCE-MISSING`), takeaway bands that are long, vague, or high on the slide (`TAKEAWAY-*`), and native chart labels that print `1,650` on Indonesian slides (`CHART-LOCALE`). Exit 0 = pass, 1 = errors. Options: `--max-words N`, `--wpm 130`, `--title-style {phrase,assertion}`, `--deck-type {academic,briefing}`, `--min-font 12`, `--format {text,json,github}` |
| `scripts/render_slides.py deck.pptx [outdir]` | PPTX -> PDF -> one PNG per slide, absolute paths printed, plus a `pdffonts` substitution warning report for the fonts visible text uses (unused theme fonts and hidden chart labels are ignored). `--gray` adds grayscale copies, `--dpi 150`. Cross-platform (PowerShell, bash, zsh) |
| `scripts/kit.js` | Node module of slide parts on `LAYOUT_WIDE`: `newDeck({tokens, register, mode, lang})`, `slide(title)` into the title placeholder, `blocks`, `kpi` (comparator required), `bar` (one highlight, average line, event marks, labels in the deck's number format), `timeline`, `source`, `takeaway`; dark anchors `cover`, `section`, `bigNumber`, `photo` (scrim + credit) with the token motif; `illustration` and `art` for vector drawings in one stroke weight; `save` (theme, layout types, PNG fallbacks for SVG, ZIP cleanup for OneDrive/SharePoint). See [Building with kit.js](#building-with-kitjs) |
| `scripts/analyze_deck.py ref.pptx [--json]` | House-style summary of a reference deck: slide size, theme fonts/colors, fonts and sizes in use, colors, layouts, words/pictures/charts/tables per slide |
| `scripts/thumbnail.py deck.pptx [prefix]` | Labeled grid of every slide for picking template layouts (`.pptx` only; always pass a deck-specific `prefix` so runs don't overwrite each other) |
| `scripts/add_slide.py unpacked/ slide2.xml [--after slideN.xml]` | Duplicate a slide (or `slideLayoutN.xml`) with full package bookkeeping (`-o out.pptx` for direct `.pptx` editing) |
| `scripts/clean.py unpacked/` | Remove unreferenced slides, media, and rels after `<p:sldIdLst>` is final |
| `scripts/apply_theme.js` | Node module & CLI: writes `THEME` colors and theme name (XML-escaped) into `deck.pptx` after `pres.writeFile()` |
| `scripts/office/validate.py deck.pptx [--original src.pptx]` | Schema, relationship, content-type, chart, and slide validation; pass `--original` for template-derived decks |
| `scripts/office/soffice.py --headless --convert-to pdf deck.pptx` | Cross-platform LibreOffice wrapper locating `soffice` via `$SOFFICE_PATH`, `PATH`, or standard install folders |

## Anti-slop workflow for new decks

Do not write `pptxgenjs` code before steps 1-3 pass. A structural message error costs ten slides of rework; a theme color tweak costs one line.

1. **Frame** (in chat for a full deck, in working notes for a small one):

   ```text
   AUDIENCE  : <who; prior knowledge; room: projector in lit room, laptop pre-read, print>
   GOAL      : After this deck, <audience> <understands / believes / does> <specific thing>.
   DURATION  : <minutes> -> <n> core slides (sizing table below)
   STRUCTURE : <per core slide: headline title | visual evidence or labeled content blocks>
   OMITTED   : <what is deliberately left out, and why>
   ```

2. **Draft all copy first** in `slides.md` (one `---`-separated slide per message): headline title, evidence image line (`![Bar chart: encryption latency](evidence/latency.png)`), labeled content blocks (`label + 1-3 explanatory sentences`), footer source line, and speaker notes (`::: notes`). Cut 20-30% of non-informative words.
3. **Gate the text:** `python scripts/audit_slides.py slides.md`. Errors must be 0; fix every warning or justify in one line at hand-off. If Vale is installed, also run `vale --config "$SKILL_DIR/config/.vale.ini" slides.md`.
4. **Build** the deck with `pptxgenjs` copying verified strings verbatim (if text changes, rerun step 3).
5. **Gate the file:** `python scripts/office/validate.py deck.pptx`, then `python scripts/audit_slides.py deck.pptx`.
6. **Render and inspect:** `python scripts/render_slides.py deck.pptx` and open every generated PNG ([Visual QA](#visual-qa-required)).
7. **Skeptic pass:** As an examiner who has never seen the project, log: (a) the 5-second message of each core slide, (b) any sentence requiring a second read, (c) any decorative or AI-looking element, (d) the sharpest first question an examiner will ask and which slide answers it. Fix and rerun steps 5-6 (up to 3 rounds).

Small edits (single title, single chart) skip the frame: gate and render only what changed.

## Creating with pptxgenjs — gotchas

Check `node -e "require('pptxgenjs')"` in the working folder first (`npm init -y && npm install pptxgenjs` if missing; global installs are ignored by `require`). Run scripts with `NODE_PATH` pointing to that folder's `node_modules` (`$env:NODE_PATH = "$PWD\node_modules"; node build.js` in PowerShell, or `NODE_PATH="$PWD/node_modules" node build.js` in bash). Critical footguns:

- **Set `pres.layout = "LAYOUT_WIDE"` (13.333" x 7.5") before adding slides.** Default `LAYOUT_16x9` is only 10" x 5.625", causing coordinates past 10" to drop off-canvas silently.
- **Hex colors: never `#`, never 8 digits.** Use `"FF0000"`. Both `"#FF0000"` and 8-digit RGBA hexes corrupt the file. Use `transparency: 0-100` on fills/images and `opacity: 0.0-1.0` on shadows.
- **Never share option/shadow objects across `add*` calls.** `pptxgenjs` mutates options to EMU in place; construct fresh objects per call.
- **Shadow `offset` must be >= 0** (negative offsets corrupt the file; use `angle: 270` with positive offset to cast upward).
- **Use `charSpacing`, not `letterSpacing`** (silently ignored).
- **Lists:** `bullet: true` per item (never literal `•`), `breakLine: true` on all items except the last, space via `paraSpaceAfter` instead of `lineSpacing`.
- **One `new pptxgen()` per output file**; `rectRadius` works only on `ROUNDED_RECTANGLE`.
- **Accessibility & alignment:** pass `isTextBox: true` on non-placeholder `addText`; set `margin: 0` when aligning text flush with shapes; pass `align: "left"` on title placeholders to override centered master inheritance.
- **Horizontal bar charts (`barDir: "bar"`) draw the first category at the bottom.** Put the highlighted category last so it sits on top.
- **Disable shrink-on-overflow:** pass `fit: "none"` on titles and body text so overflows surface visually during QA.
- **Speaker notes go in `slide.addNotes("...")`**, never inside slide text boxes.
- **Keep charts native (`addChart()`).** On Indonesian slides with values of 1.000 or more, native data labels follow the viewer's locale and print `1,650`; use `kit.bar()` (labels drawn as text) or a unit that keeps values below 1.000. Otherwise set `showValue: true`, `dataLabelPosition`, quiet `valGridLine`/`catGridLine`, `showLegend: false` for <= 3 series (direct labels), and keep `showTitle` off unless 2 charts share a slide. On stacked bar/column charts, `dataLabelPosition` must be `ctr`, `inEnd`, or `inBase` (`outEnd` corrupts the file). Secondary-axis combo charts require BOTH two-entry `valAxes` and two-entry `catAxes`.
- **Never reorder children of `<p:presentation>`.**
- **Functional icons only:** rasterize `react-icons` via `sharp` at >= 256 px and embed `data:image/png;base64,...`.
- **`defineSlideMaster()` creates a slide *layout***; escape `&` as `&amp;` in `pres.company` and layout `title`/`masterName`.

### Structured decks

Build new decks using theme + layouts + placeholders + sections so they can be restyled cleanly in PowerShell/PowerPoint:

1. **Theme first:** `const THEME = { name, headFontFace, bodyFontFace, colors: { dk1, lt1, dk2, lt2, accent1 ... accent6, hlink, folHlink } }`. Pass `"+mn-lt"` / `"+mj-lt"` on chart `*FontFace` options so chart labels inherit theme fonts instead of hardcoding Arial.
2. **`const C = pres.SchemeColor`** for slide colors (`valGridLine.color`, `catGridLine.color`, `shadow.color`, and multi-color `chartColors` take hex from `THEME`).
3. **Sections:** Declare `pres.addSection({ title })` right before each section's first slide and pass `sectionTitle` on every `addSlide()`.
4. **One layout per slide frame (`defineSlideMaster()`):** title, section divider, title + evidence (title `x: 0.6, y: 0.35, w: 12.1, h: 0.9`, body zone `~5.4"` tall directly below with zero subtitle in between, footer `0.4"`), two-panel evidence, table. Always pass `color` on image/chart/table placeholders.
5. **Fill by name:** Pass explicit `w`/`h` on `addImage({ placeholder })`, and pass `x`, `y`, `w`, `autoPageSlideStartY` on `addTable({ placeholder })`.
6. **Write, then apply theme:** `await pres.writeFile({ fileName: "deck.pptx" })`, then `await applyTheme("deck.pptx", THEME)`.

### Building with kit.js

`scripts/kit.js` packages the structured-deck rules above for the common slide types, so a deck script states content instead of coordinates:

```js
const kit = require(process.env.SKILL_DIR + "/scripts/kit.js");   // or an absolute path
const D = kit.newDeck({ title: "Ruang Siber", tokens: "design-tokens.json", mode: "live" });
D.cover({ title: "Ruang Siber sebagai Medan Perang", lines: ["Kuliah Umum 2026"], stamp: "2026-12-14 09:00 WIB" });
let s = D.slide("Anomali Trafik 2020-2024");                       // title placeholder, not a text box
D.bar(s, { labels: ["2020", "2021", "2022"], values: [495, 1650, 976], highlight: 1,
           unit: "Anomali trafik (juta)", average: true, x: 0.6, y: 1.55, w: 7.4, h: 4.25 });
D.blocks(s, [{ label: "Puncak 2021", body: "**1.650 juta** anomali, **3,3 kali** angka 2020." }],
         { x: 8.4, y: 1.5, w: 4.33, h: 4.3, cols: 1 });
D.takeaway(s, "Respons naik dari 9% ke 58%, tetapi 574 notifikasi belum ditangani.");   // optional
D.source(s, "Laporan Tahunan Pusat Operasi 2024");
s.addNotes("...");
await D.save("deck.pptx");
```

- `tokens` is the design-system token file (`anti-slop-design-system/scripts/scaffold_design.py --format tokens`): light palette on content slides, dark palette on anchors, slide fonts, motif, and illustration stroke. Without it, `register` picks the title/body pair from the typography table (third-party-PC-safe column) on a neutral palette. `mode: "preread"` drops body text to 14 pt.
- **Anchors** (dark, same layout every time): `D.cover({title, lines, stamp})`, `D.section(title, {number, line})`, `D.bigNumber(title, {value, label, comparator, source})`, `D.photo(title, {path, credit, alt, scrim})`. Plan one per 3-5 content slides; `save` warns after more than five content slides in a row. The motif (`grid`, `dots`, `contour`, `circuit`, `rules`, `waves`) appears only on anchors, at 1.3-1.6:1 contrast.
- **Illustration**: draw the mechanism of the content, not decoration. `D.illustration(s, {body, x, y, w, h, alt})` takes SVG markup drawn in points inside the box; `D.art.stroke()`, `D.art.fill()`, `D.art.accent` keep one stroke weight and token colors. Imported SVG (`svg:` string or file) is recolored to the palette; alt text is required. `save` writes real PNG fallbacks for SVG when `sharp` is installed. Rules: anti-slop-design-system `references/08-visual-direction.md` §5-§6.
- `lang: "id"` writes numbers as `1.650` and `9,5`; `"en"` as `1,650` and `9.5`.
- Block bodies accept `**bold**` and `*italic*` only. The kit warns on blocks over 35 words and takeaways over 20 words or without a number.
- Mix kit parts with plain `pptxgenjs` calls on the same slide (`D.pres`, `D.C` colors, `D.Z` sizes) for anything the kit lacks.

## Editing existing decks and templates

Inspect layout thumbnails first (`python scripts/thumbnail.py template.pptx template-thumbs`), then unpack -> structural edits (`add_slide.py`, `<p:sldIdLst>` edits, `clean.py`) -> content XML edits (`defusedxml.minidom`) -> pack -> `validate.py --original` -> `audit_slides.py` -> `render_slides.py`.

Key rules:
- Run all structural operations (add/delete/reorder slides) **before** editing slide XML.
- Delete `<p:timing>` if removing an animated shape from a template slide.
- Strip `<a:normAutofit/>` (replace with `<a:noAutofit/>`) on filled shapes so text overflow surfaces during render QA.
- Preserve list `<a:pPr>` spacing and use `xml:space="preserve"` on `<a:t>` with leading/trailing spaces.
- A mandatory campus or conference template overrides default colors/fonts/logos, while anti-slop headline, evidence, word-budget, and note rules still apply inside it.

## Deck content and flow

- **Core slide title = 2-6 word headline phrase** naming what the slide holds (`Three Audit Reference Documents`, `Encryption Latency: AES-GCM vs. AES-CBC`), max 8 words / ~60 chars, single line, left-aligned, no final period. Indonesian titles follow EYD V title capitalization (`Legalitas Hacking di Indonesia`).
- **Go straight from title to content, with zero subtitle line.** Place labeled blocks (`Label` + 1-3 explanatory sentences, 15-35 words per block) or annotated visual evidence (70-80% of body area) immediately below the title. `audit_slides.py` flags summary subtitle lines as `SUBTITLE`.
- **One message per slide; 60-110 words per slide body** (warn > 110, error >= 150; `--max-words 45` for chart-driven conference talks). Max 4 discrete bullets; draw causal flows instead of causal bullets.
- **Every metric carries a comparator** (`97.1%, +3.7 pts above CNN baseline, n = 1,200`).
- **Every slide with data carries a source line** at the bottom left (`Sumber: <publisher>, <title>, <year>`, 12 pt or more); sample numbers say so (`Sumber: data contoh, belum diverifikasi`).
- **Optional takeaway band:** one sentence of max 20 words with a number or mechanism, at the bottom of an evidence slide, never between title and content ([`references/briefing.md`](references/briefing.md) §6).
- **Briefings and lectures** follow the arc in [`references/briefing.md`](references/briefing.md) §2 and end on priorities or an ask with owner and deadline, not a slogan slide.
- **Speaker notes (200-330 words per core slide, ~130 wpm):** spoken takeaway, gaze cue, key metric meaning, caveat, transition.
- **Talk sizing:** 7 min -> 3-4 core slides; 10 min -> 4-6; 15 min -> 6-9; 20 min -> 8-12; 30 min -> 12-18 (backup appendix slides excluded).

## Design rules

### Color

- Institutional/brand template wins if required.
- Default light room palette: white `#FFFFFF`, primary ink `1A1A1A` (17.4:1), secondary ink `595959` (7.0:1), target >= 7:1 for projector washout.
- With design-system tokens, content slides take the register's tinted near-white and ink (still >= 7:1) and anchor slides take its dark palette; the brand color is the one accent (highlighted bar, block labels, takeaway band).
- **Okabe-Ito colorblind-safe data palette:** highlight `0072B2` (blue), baseline `999999` / `595959` (gray), second highlight `D55E00` (vermillion, large fills only), plus `009E73`, `E69F00`, `56B4E9`, `CC79A7`.

### Typography

Pick from the deck's register within what the presenting machine can render (never default unthinkingly to Calibri or Inter, and never use Aptos due to missing metric fallbacks):

| Register | Third-Party PC Safe (Title / Body) | Windows-Only Alt | Embedded / Own Laptop (OFL) |
|---|---|---|---|
| Technical (security, systems, engineering defenses) | Franklin Gothic Demi / Book; Consolas | Bahnschrift SemiBold / Segoe UI | IBM Plex Sans + IBM Plex Mono |
| Calm scholarly (proposals, humanities) | Cambria / Calibri (keep old-style Constantia/Corbel off metric slides) | Sitka Heading / Text | Source Serif 4 / Source Sans 3 |
| Civic / institutional | Franklin Gothic Demi / Book | Segoe UI Semibold / Segoe UI | Public Sans |
| Friendly product | Trebuchet MS | Segoe UI | Hanken Grotesk, Schibsted Grotesk |
| Warm editorial (prose-heavy) | Georgia / Gill Sans MT | Sitka Heading / Text | Newsreader / Hanken Grotesk |
| Data-dense | Calibri (tabular figures) | Segoe UI; Bahnschrift Condensed tables | IBM Plex Sans |
| High-legibility | Verdana | Segoe UI | Atkinson Hyperlegible Next |
| Expressive event (short titles) | Rockwell or Century Gothic / Trebuchet MS | Bahnschrift | Bricolage Grotesque / Schibsted Grotesk |

**Numeral warning:** `Candara`, `Constantia`, `Corbel`, `Georgia`, and `Sitka` use old-style digits that bounce on slides with numbers (`ESP32`, `256`); use lining-figure fonts on data slides. Always check the font substitution report at the end of `render_slides.py`.

| Element | Live Talk (Projector) | Pre-read Deck |
|---|---|---|
| Title | 32-40 pt bold, 1 line | 28-32 pt bold |
| Body / chart labels / ticks | >= 18 pt (20-24 pt preferred) | >= 14 pt |
| Overline / Footer | 14-16 pt / 12-14 pt | 12-14 pt / 10-12 pt |

### Layout and Avoid

- 16:9 wide (`13.333" x 7.5"`), `0.5-0.6"` margins, `0.3"` / `0.5"` consistent gaps, left-aligned titles and body.
- Avoid sentence titles, subtitle kickers, bare section titles (`Results`), ALL CAPS titles, bullet walls, decorative icons/accent lines/color stripes, gradients, generic cream backgrounds (`F5F5DC`, `FAF0E6`), orphan metrics, multi-segment pies, 3D charts, forced triplets, per-bullet builds, centered body text, trailing periods on titles, slogan footers or value strips repeated on every slide, and slogan closing slides (`bukan pilihan, tapi ...`).

## QA (Required)

1. **Content QA:** `python scripts/slide_text.py output.pptx` (and check for leftover `lorem`/`TODO`/`xxxx` placeholder strings).
2. **Anti-slop gate:** `python scripts/audit_slides.py output.pptx` (0 errors required; suppress verified slide heuristics via `[audit:title-ok]` / `[audit:subtitle-ok]` / `[audit:source-ok]` in speaker notes with 1-line hand-off justification). When the user or venue wants assertion-evidence slides (full-sentence headlines), run with `--title-style assertion` instead of overriding every title; phrase titles are this skill's house style, not a research finding. Lectures and institutional briefings run with `--deck-type briefing`, which drops the academic-only limitation and statistics checks.
3. **File QA:** `python scripts/office/validate.py output.pptx` (pass `--original template.pptx` when built from a template).
4. **Visual QA (required):** `python scripts/render_slides.py output.pptx` (plus `--gray` for print handouts). Inspect every PNG for text cutoffs, `< 18 pt` projector labels, collisions, lines crossing text, footer overlap, uneven gaps, and font substitutions. For decks over 8 slides, also look at the whole deck at once (`python scripts/thumbnail.py output.pptx output-grid --cols 4`) to catch a slide whose margins, title position, or colors drift from the rest.

## Hand-off

```text
OUTPUT   : <file path>; <n> slides (<n> core, <n> backup); est. speaking time <m> min
GATE     : audit_slides <n> error, <n> warning; validate.py PASSED; vale <status>
RENDER   : slides viewed: <all / list>; findings fixed: <...>; checks skipped + reason
SKEPTIC  : 5-second takeaway = "<...>"; adjusted: <...>
REMAINING: warnings left with 1-line reason; template overrides
```

## Dependencies

- Python: `python-pptx`, `Pillow`, `defusedxml`, `lxml` for `slide_text`, `thumbnail`, `clean`, `validate` (`audit_slides.py` needs Python 3.8+ stdlib only).
- Node: `pptxgenjs` (local working dir; `kit.js` also uses the `jszip` that ships with it); `react-icons`, `react`, `react-dom`, `sharp` only when functional icons are needed; `sharp` also lets `kit.js` write PNG fallbacks for SVG motifs and illustrations.
- LibreOffice + Poppler (`soffice`, `pdftoppm`, `pdffonts`; override via `SOFFICE_PATH` / `POPPLER_BIN`).
- Optional: Vale 3.x (when missing, `audit_slides.py` enforces the exact same `config/AntiSlop/` rules).

## Changes from upstream

Modified from Anthropic's `pptx` skill (Apache-2.0, see `LICENSE.txt`):

- Renamed to `pptx-anti-slop` to coexist safely beside built-in `pptx` skills.
- Replaced "Deck content and flow" and "Design Ideas" with the anti-slop content rules (2-6 word headline titles with EYD V support, zero subtitle kickers, labeled blocks + visual evidence, word budgets, register-based typography, Okabe-Ito data palette, deterministic QA gate, and Skeptic Pass) informed by a human-authored reference deck.
- `scripts/office/soffice.py`: Added cross-platform `find_soffice()` and `find_poppler()`, skipping the Linux `AF_UNIX` shim on Windows.
- `scripts/thumbnail.py`: Uses `find_poppler()` cleanly across OSes.
- Added `scripts/render_slides.py` (with `pdffonts` substitution warnings), `scripts/audit_slides.py`, and shared `config/AntiSlop/` Vale YAML rules.
- v1.1: `audit_slides.py` gained `--title-style assertion`, `--format github`, EYD V body-text checks, and tiered prose rules (`ExcessVocabulary`, `SlopDensity`, `FalseContrastAdditive`).
- v1.2: added `scripts/kit.js` (with design-system tokens, dark anchors, motifs, and vector illustration), `scripts/analyze_deck.py`, and `references/briefing.md`; `audit_slides.py` gained `--deck-type briefing`, `--min-font`, title inference from plain text boxes, and the layout, source, takeaway, and chart-locale checks; `render_slides.py` reports only fonts that visible text uses.
