# 08 · Visual Direction Across Media

Read for every artifact people look at: web pages, app screens, slide decks, Word or PDF documents, posters, and figures. This module turns one direction into matching decisions in each medium. Domain modules keep their own medium rules: sizes, contrast, and structure stay in `01`-`05` and `09`.

## Contents

1. Two kinds of taste
2. Direction brief
3. One token set, every medium
4. Backgrounds and surfaces
5. Motifs
6. Illustration
7. Photography
8. Rhythm and variety
9. Medium translation table
10. Checks

## 1. Two Kinds of Taste

**Subtractive taste** removes what does not belong: gradients, glows, decorative icons, hype copy. The gates in this skill enforce it, and `07` catalogs it. On its own it leaves a plain gray template that could carry any topic.

**Additive taste** puts in what only this subject has: the tint of its world, its real objects and places, one recurring detail. An artifact needs both. One that passes every gate but still fits another topic after a name swap fails `07` §7.

The rule that joins them is **calm chrome, rich content moment** (`07` §1), and it holds in every medium:

| Medium | Chrome (keep calm) | Moment (allowed richness) |
|---|---|---|
| Web | navigation, page background, borders, footers | hero artifact, key chart, live product preview |
| App | bars, lists, settings, empty states | the screen's main object: the map, the chart, the document |
| Slides | slide master, footer, slide numbers | cover, section dividers, one chart or photo per section |
| Documents | header, footer, body pages | cover page, one summary table or chart per chapter |
| Posters | margins, logo strip, references | the central figure and the headline result |

## 2. Direction Brief

Write this in Stage 1 for every visual artifact, whatever the medium. It replaces adjectives with things that can be drawn:

```text
DIRECTION
  TOPIC     : what it is and for whom, 1 sentence
  CHARACTER : 2-3 concrete sensory words (exact, warm, nocturnal)
  WORLD     : the physical place or material the subject comes from
  MOMENT    : 1-2 focal elements per unit (screen, slide section, chapter)
  SIGNATURE : 1 small recurring detail
  REGISTER  : one of the 8 registers (scaffold_design.py --list)
```

The world line does most of the work. It sets the neutral tint, the accent, the motif (§5), the illustration subjects (§6), and what the photos show (§7).

| Artifact | World | Moment | Signature |
|---|---|---|---|
| Lecture on cyber warfare | security operations room on a night shift; network topology | anomaly chart; attack timeline | incident timestamps set in mono (`2021-05-07 05:00`) |
| Leadership report on archives | archive stacks, ruled ledgers, folder tabs | one summary table per chapter | document number and classification in every header |
| Harbor logistics dashboard | quay cranes, nautical charts, container codes | live berth map | container-code style labels |
| Student certificate portal | campus registry, stamped paper | the request status card | stamp mark on completed requests |

<!-- vale off -->
Never use template adjectives as direction: *clean, modern, sleek, minimal, premium, bersih, elegan, minimalis, profesional, futuristik*.
<!-- vale on -->

**Mandatory templates.** When an institution prescribes the frame (an official letterhead, a campus slide template, a journal class), its chrome wins. Direction then applies only to the content moments: charts, tables, diagrams, and photos inside the frame.

## 3. One Token Set, Every Medium

`scaffold_design.py` writes the register as tokens once, and every renderer reads the same file:

```powershell
python scripts/scaffold_design.py --register technical-precision --format tokens --product "Ruang Siber" --lang id-ID --world "security operations room on a night shift" --motif circuit --out design-tokens.json
```

| Token | Web / app | Slides (`kit.js`) | Documents (`make_doc_template.py`) | Figures |
|---|---|---|---|---|
| `color.light` | light theme CSS variables | content slides: background, cards, ink, accent | body pages: ink, heading rule, table header tint | background and ink |
| `color.dark` | dark theme | anchor slides: cover, dividers, big numbers, closing ask | cover band only | none |
| `color.data` | charts | charts (Okabe-Ito) | charts | all series |
| `type.web` | font stack | none | none | none |
| `type.slides` | none | title and body fonts | none | labels on figures meant for slides |
| `type.document` | none | none | heading and body styles | labels on figures meant for print |
| `motif` | hero or footer band | cover and anchor slides | cover page | none |
| `illustration` | spot illustrations | slide illustrations | figures and cover art | diagrams |

Brand color is an accent in every medium: one action per screen, the highlighted bar, heading rules, the table header tint. It never colors body text.

## 4. Backgrounds and Surfaces

- **Content surfaces stay plain.** Body text sits on the background or surface token. Slides need at least 7:1 contrast for projector washout, the web needs 4.5:1, and print uses near-black ink on white or near-white paper.
- **Tint neutrals from the world.** A near-white with a cool or warm cast taken from the register beats both pure gray and the generic cream defaults (`F5F5DC`, `FAF0E6`).
- **Use dark anchors to mark structure.** On slides, the cover, section dividers, big-number statements, and the closing ask use the dark palette, every divider with the same layout. Plan one anchor per 3-5 content slides. On the web, use at most one dark band per page. Documents use none inside the body; a dark band on the cover is optional.
- **Full-bleed photos belong on low-text units only:** covers, dividers, and web heroes. Put a dark scrim of 40-60% opacity over the photo before setting type on it, and write a credit line. Never put a photo behind paragraphs or charts.
- **Gradients only carry data or a scrim.** A heatmap legend or the fade under a photo caption is a gradient with a job. Blue-violet sweeps, glow blobs, glass panels, and noise textures are decoration and stay banned (`07` §5).

## 5. Motifs

A motif is a quiet line pattern drawn from the world. It gives chrome a texture of its own without competing with content.

| World | Motif | Pattern |
|---|---|---|
| networks, control rooms, systems | `circuit` or `grid` | orthogonal traces with nodes; instrument grid |
| land, sea, maps, agriculture | `contour` | topographic lines |
| paper, archives, law, editorial | `rules` | ledger lines with a margin rule |
| statistics, measurement, data | `dots` | dot matrix |
| health, sound, signals | `waves` | stacked signal traces |
| civic services, government | `none` | quiet authority; the content carries the direction |

Motif rules:

1. Use one motif per artifact, in the border or surface token of its background, so it stays at about 1.3-1.6:1 contrast against that background.
2. Place it on chrome-heavy units only: covers, dividers, web hero or footer bands, document cover pages. Keep it out from behind body text, tables, and charts.
3. Draw it as vectors from the tokens (`kit.motif()` draws all six). Stock textures and photos of patterns do not count.

## 6. Illustration

Pick the first rung that works:

1. **Data** becomes a chart (`04`).
2. **A mechanism, process, or structure** becomes a vector diagram: draw.io, TikZ, or SVG.
3. **A real object, place, or person** becomes a photograph or screenshot with a credit (§7).
4. **A concept with neither photo nor data** becomes a vector illustration of its concrete object: the server rack, the pipeline valve, the signed software package. Not people at laptops.

Style rules, after IBM's illustration and pictogram guidance (few line weights, one weight per set, a grid):

- **One style per artifact:** outline, flat, or duotone, as `illustration.style` in the tokens.
- **One stroke weight:** `illustration.stroke_pt`, with corners from the register (square for technical and civic, round for friendly and editorial).
- **Token colors only:** ink, one accent, and the surface tint. Recolor imported art to the palette (`kit.illustration(..., { recolor: true })`).
- **Size it as evidence or as a labeled icon.** An illustration takes at least a quarter of its area or acts as a functional, labeled icon. Clusters of decorative icons fail `ICONS`.
- **Write alt text** that names the object and what it shows.

**Sources, with licenses checked at the source before use:**
- Draw it yourself as SVG or a diagram.
- CC0 sets: Open Doodles, Open Peeps.
- Icon sets: Tabler Icons (MIT), Lucide (ISC), Phosphor (MIT), IBM Carbon pictograms (Apache-2.0).
- unDraw and Humaaans: read their own terms first.

Record source and license in the source ledger (pptx-anti-slop `references/briefing.md` §3).

**Generated vector art.** When an image or vector generation tool is available, write a one-sentence brief from the direction: subject, style, stroke, and palette hex values. Ask before paid calls, then recolor and check it like any imported art.

**Retired illustration defaults:** isometric office scenes, faceless purple people, floating blobs, 3D clay icons, generic teamwork scenes, emoji used as pictures, and robot or brain-circuit images for anything about AI.

## 7. Photography

- **Real over stock.** Show the actual room, building, device, or event from the world line.
- **One treatment per artifact:** full color, grayscale, or a duotone in ink and accent. Keep one crop family (for example 3:2 and full-bleed only).
- **Credit and date every photo.** People need consent. Blur badges, screens, and documents that should not leave the room.

## 8. Rhythm and Variety

Vary by **unit type**, never at random. Units of the same type share one layout, so variety comes from alternating types:

| Medium | Unit types | Rhythm rule |
|---|---|---|
| Slides | content (light), anchor (dark), evidence (full-width chart or photo) | More than five slides in a row with one layout reads as a template; insert a divider or an evidence slide |
| Web | sections | One moment per viewport height; never three identical card grids in a row |
| Documents | chapters, tables, figures | Headings, numbered tables and figures, and white space make the rhythm; color only in heading rules, table headers, and charts |

Check rhythm on the whole artifact at once: the slide sorter or `thumbnail.py`, a full-page web screenshot, or a PDF page spread.

## 9. Medium Translation Table

| Decision | Web | App | Slides (.pptx) | Documents (.docx, PDF) |
|---|---|---|---|---|
| Background | tinted near-white; one dark band at most | neutral surfaces; dark mode from `color.dark` | light content slides, dark anchors | white or near-white paper |
| Accent | one primary action per screen, links | selected state, primary action | highlighted bar, labels, takeaway band | heading rule, table header tint, chart highlight |
| Type | `type.web` | platform or `type.web` | `type.slides`, 18 pt+ live | `type.document`, 10-12 pt print |
| Motif | hero or footer band | none, or onboarding only | cover and anchors | cover page |
| Illustration | spot art at moments | empty states only | one per section, as evidence | figures, cover |
| Photo | hero, about | user content | cover, dividers, evidence | figures with caption and source |
| Density | 60-75 characters per line | one task per screen | 60-110 words per slide | 45-90 characters per line |
| Signature | one detail in components | one detail in the main object | one recurring label style | document number, classification, table style |

Video translates the same decisions per beat: the world becomes a recurring object, the motif drifts behind every beat, and the signature becomes one recurring move (`10-motion-video.md` §5).

## 10. Checks

1. Swap the topic for another one. If the colors, motif, illustrations, and photos still fit, the direction was never applied (template swap with visuals).
2. Every color comes from the tokens, plus Okabe-Ito for data.
3. Text meets the contrast of its medium (§4), and motif strokes stay faint (§5).
4. The whole artifact, seen at once, alternates unit types (§8).
5. Every illustration and photo has a source line or a ledger row with its license.
