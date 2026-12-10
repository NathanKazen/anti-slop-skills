# 03 · Academic & Technical Presentations: Defenses, Seminars, Conferences & Posters

Read after `00` when artifacts are projected while spoken (slides) or read standing 1-2 m away (posters). Charts inside slides borrow encoding and annotation rules from `04` §2-§3 while inheriting font sizes and colors from this file. Institutional briefings, public lectures, and leadership decks (`paparan pimpinan`, `kuliah umum`) use the arc, source ledger, and takeaway band in the `pptx-anti-slop` skill's `references/briefing.md`, and run the gate with `--deck-type briefing`.

## Contents

1. Five-act narrative arc and speaking budget
2. Title and evidence rules (EN + Indonesian EYD V)
3. Title conversion examples
4. Text budget and 16:9 layout geometry
5. Projector-safe color and typography
6. Speaker notes and pacing
7. Special contexts: thesis defense, international conference, scientific poster
8. Render stacks (python-pptx, PptxGenJS, Marp, Beamer)
9. Verification and checklist
10. Labeled-block presentation pattern (reference lecture deck)

---

## 1. Five-Act Narrative Arc & Speaking Budget

Core slides follow five beats:

| Act | Audience Question Answered | Typical Visual Evidence |
|---|---|---|
| 1. Problem stakes | Why does this matter, to whom, and how large is the impact? | Impact figure, incident metric, field photo |
| 2. Gap & research question | What remains unsolved? What exact question does this work answer? | Prior-work comparison table (<= 4x5), single RQ |
| 3. Core mechanism / architecture | How does the solution operate? | Clean flow/architecture diagram, key code snippet |
| 4. Experimental proof | How strong is the evidence? | Annotated chart with baseline, `n`, spread (CI/SD), test, `p`, effect size |
| 5. Limitations & impact | Where do results fail to hold? What changes in practice? | Boundary conditions, threats to validity, next steps |

**Mapping to mandatory university chapters.** When campuses require `Background -> Problem -> Objectives -> Scope -> Method -> Results -> Conclusion`, preserve the exact order using small section overlines (`14-16 pt`, sentence case; avoid tracked all-caps) above specific content-naming titles (e.g., overline `Planning`, title `Three Audit Reference Documents`). If an institutional template forces the chapter name into the title slot, use `Chapter: Specific Topic` (`Latar Belakang: Gateway IoT tanpa Enkripsi`).

**Time budget:** Allocate `1.5-2.5 min` per core slide (~130 wpm):

| Talk Duration | Core Slides | Total (+ Title & Closing) |
|---|---|---|
| 7 min | 3-4 | 5-6 |
| 10 min | 4-6 | 6-8 |
| 15 min | 6-9 | 8-11 |
| 20 min | 8-12 | 10-14 |
| 30 min | 12-18 | 14-20 |

Backup appendix slides after the closing slide do not count against the talk budget.

## 2. Title & Evidence Rules

Titles name what the slide contains, like book chapter titles. Explanatory prose belongs inside labeled content blocks, chart annotations, and speaker notes, not in the slide title or in a summary subtitle line.

Human presenters write short titles: across all 1,869 slides in the ACL SciDuet train split, the median title is 3 words and 93% are <= 6 words. In a seeded 300-title sample labeled by hand, 2.7% are full sentences (95% CI 1.4-5.2%); see `bench/RESULTS.md` in the repository.

1. **Core title = 2-6 word headline phrase** (max 8 words / ~60 chars, single line, no ending period): `Three Audit Reference Documents` or `Encryption Latency: AES-GCM vs. AES-CBC`. Never a narrative sentence and never a bare section label (`Results`, `Perencanaan`).
2. **Capitalization (EYD V & English):**
   - **Indonesian (EYD V):** Capitalize every word except non-initial function words (`di`, `ke`, `dari`, `dan`, `yang`, `untuk`, `pada`, `dengan`, `atau`): `Legalitas Hacking di Indonesia`. Preserve exact product/unit casing (`ESP32`, `eBPF`, `ms`).
   - **English:** Use consistent Title Case or sentence case across the deck.
3. **Effective title forms (§10):** noun phrases (`Refleksi Etika Keamanan Siber`), topic + narrower (`Spektrum Hacker: Motif & Legalitas`), comparisons (`Ethical Hacker vs. Peretas: Perbedaan Mendasar`), gerund/verb-first activity without mid-title predicate (`Membangun Pagar Etis: Rules of Engagement`), or short question strictly for definition/RQ slides (`Apa itu Ethical Hacking?`).
4. **Go straight from title to content.** Zero subtitle kickers or summary lines between the title and the content blocks (`audit_slides.py` flags these as `SUBTITLE`). Inside a content block, a short label (`Consolidation`) followed by 1-3 explanatory sentences (15-35 words) is clean and readable.
5. **Slide body = content blocks or visual evidence (70-80% area):** aligned labeled blocks, annotated charts, architecture/flow diagrams, before-after comparisons, cropped screenshots, or compact tables (<= 4x5 cells). Anchor values directly on data series.
6. **Zero bullet walls.** Reserve bullets for <= 4 short parallel items (<= 1 line each). Draw causal chains as flow diagrams.
7. **Source line** in slide footer (`12-14 pt`): `[Author, Year]` or `Data: author benchmark, n = 30`.

Structural slides (cover, agenda, section dividers, thank-you/Q&A, references, appendix) are automatically exempted by `audit_slides.py`.

*Research note:* Alley & Neeley (2005) and Garner & Alley (2013) recommend full-sentence assertion titles. This skill keeps their visual-evidence body and departs from their title format as a stated house style: phrase titles match the human reference deck (§10) and the SciDuet convention above, which describes what presenters write, not what audiences learn best from. For talks that follow the assertion-evidence method, run `audit_slides.py --title-style assertion`, which accepts sentence titles up to two lines and flags phrase titles instead.

## 3. Title Conversion Examples

| Rejected: Generic Section | Rejected: Narrative Sentence | Accepted: Headline Phrase | Where Message Moves |
|---|---|---|---|
| Planning | Planning produces three documents guiding the team throughout the audit. | Three Audit Reference Documents | 3 labeled blocks: document name + 1-2 sentence scope |
| Background | 30 of 64 campus IoT gateways (47%) still transmit sensor data unencrypted. | Unencrypted Campus IoT Gateways | Big annotated metric `30 of 64 (47%)` on visual |
| Methodology | Experiments compare 3 AES modes across 4 payload sizes with 30 runs each. | Three-Mode AES Benchmark Design | 3x4 matrix labeled `n = 30 per cell` |
| Results | AES-GCM encrypts 1 MB in 38 ms, 2.7x faster than AES-CBC. | Encryption Latency: AES-GCM vs. AES-CBC | Direct labels `38 ms` and `2.7x faster` on GCM bar + notes |
| Limitations | Findings do not cover payloads > 256 bytes due to 320 KB ESP32 RAM limit. | 256-Byte ESP32 Payload Limit | `320 KB RAM` callout on memory diagram + notes |

<!-- vale off -->
Meta titles like `"This slide explains the system architecture"` or `"Membahas Arsitektur Sistem"` are flagged as `TITLE-META`.
<!-- vale on -->

## 4. Text Budget & 16:9 Geometry

- **Word budget:** 60-110 words per core slide body (`audit_slides.py` warns > 110, errors >= 150) and ~15-35 words per content block. Chart-heavy conference talks can tighten with `--max-words 45`.
- **Canvas:** 16:9 widescreen (`13.333 x 7.5 in`); margins `0.5-0.6 in`; fixed title box (`0.9 in` tall); content zone immediately below (`~5.4 in` tall, zero subtitle in between); footer (`0.4 in`) for source and slide numbers.
- **Disable shrink-to-fit (`fit: "none"` / `MSO_AUTO_SIZE.NONE`)** so overflows are caught visually instead of silently shrinking below readable projector size.
- **One message per slide.** Dual charts must share aligned axes supporting one shared takeaway.

## 5. Projector-Safe Color & Typography

| Element | Rule |
|---|---|
| Font sizes (live room) | Title `32-40 pt` bold single line; body/table/chart labels `>= 18 pt` (`20-24 pt` preferred); overline `14-16 pt`; footer `12-14 pt` |
| Font families | Select by register (`06` §2). Use system/Office lining-figure fonts (`Bahnschrift` + `Segoe UI`, `Franklin Gothic`, `Cambria` + `Calibri`) if presenting on another PC; avoid old-style digit fonts (`Constantia`, `Corbel`, `Candara`, `Georgia`, `Sitka`) on metric slides; embed OFL fonts or present from your own laptop |
| Ink & background | White or a tinted near-white from the register tokens (`08` §3), `#1A1A1A` primary text (`17.4:1`), `#595959` secondary (`7.0:1`). Target >= 7:1 for projector washout |
| Anchor slides | Cover, section dividers, one big number, closing ask, and full-bleed photos may use the dark token palette, same layout each time, one anchor per 3-5 content slides (`08` §4); content slides stay light |
| Data colors (Okabe-Ito) | Highlight `#0072B2` (blue), comparison `#595959` / `#999999` (gray), second highlight `#D55E00` (vermillion, large fills only) |
| Dark rooms | Use light backgrounds by default unless confirmed dark theater |

Skip decorative gradients, textured templates, accent underlines under titles, decorative icons per bullet, and per-bullet entrance builds. A faint line motif drawn from the talk's world (`08` §5) is allowed on anchor slides only, and illustrations show the mechanism of the content (`08` §6). Progressive builds are allowed solely to step through diagram layers in spoken order.

## 6. Speaker Notes & Pacing

Write 200-330 words of natural spoken notes per core slide (~130 wpm) covering:
1. Spoken takeaway (1-2 sentences, never reading slide text verbatim).
2. Gaze cue (`"Look at the blue bar on the right..."`).
3. Key number + meaning for the audience.
4. Caveat or boundary condition if relevant.
5. Bridge question leading to the next slide.

## 7. Special Contexts

### 7.1 Thesis / Dissertation Defense & Proposal Seminars

- Display slide numbers on every slide for examiner reference.
- Proof slides state baseline, `n`, spread (`95% CI` or `SD`), statistical test, `p`, and effect size.
- Dedicated specific **Limitations** slide covering internal, external, and construct validity threats.
- Dedicated **Backup** slides for dataset details, hyperparameters, full tables, alternative baselines, and testing ethics/authorization.
- Anticipated Q&A list saved in the closing slide's speaker notes.

### 7.2 International Conferences (IEEE / ACM / Scopus)

- Strict headline phrases; define any local/regional acronyms.
- Open slide 1 after title with stakes + primary quantified finding (answer-first).
- Use SI units and English decimal dots (`38.0 ms`, `1,200`).

### 7.3 Scientific Posters

- Concise study title; key numeric takeaway inside labeled conclusion block rather than subtitle prose.
- A0 viewing at 1.5-2 m: title `>= 72 pt`, section headers `>= 40 pt`, body/chart labels `>= 24 pt`, total words `<= 600`.
- Include QR code to repository or paper. Use companion skills `pptx-posters` or `latex-posters`.

## 8. Render Stacks

Prefer `pptx-anti-slop` for `.pptx` creation and editing.

### 8.1 python-pptx
```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.dml.color import RGBColor

INK = RGBColor(0x1A, 0x1A, 0x1A)
prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
TITLE_ONLY = prs.slide_layouts[5]

def _text(box, text, size, bold=False, color=INK):
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.text = text
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    for run in p.runs:
        run.font.size, run.font.bold, run.font.color.rgb = Pt(size), bold, color
```

### 8.2 PptxGenJS
```js
import pptxgen from "pptxgenjs";
const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in
const s = pptx.addSlide();
s.addText("p95 Latency Before and After Caching", {
  x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontFace: "Franklin Gothic Demi", fontSize: 36,
  color: "1A1A1A", valign: "top", fit: "none", isTextBox: true,
});
s.addNotes("Spoken message... Direct eye to... Key metric... Next slide...");
```

### 8.3 Marp / 8.4 LaTeX Beamer
- Marp (`marp: true`, `size: 16:9`, `paginate: true`): render via `npx @marp-team/marp-cli@latest slides.md --pdf`, audit source `.md` with `audit_slides.py`.
- Beamer (`aspectratio=169,11pt`): put `\note{...}` inside frames and audit `.tex` directly with `audit_slides.py`.

## 9. Verification & Checklist

```bash
python "$SKILL_DIR/scripts/audit_slides.py" deck.pptx
python "<pptx-anti-slop-dir>/scripts/office/validate.py" deck.pptx
python "<pptx-anti-slop-dir>/scripts/render_slides.py" deck.pptx --gray
```

Checklist:
- [ ] Five-act arc complete; core slide count matches talk budget.
- [ ] Every core title is a 2-6 word single-line headline phrase (`TITLE-*` = 0 error).
- [ ] Zero subtitle lines between title and content (`SUBTITLE` = 0).
- [ ] Slide body stays within `<= 110` words (`15-35` per block) with visual evidence or structured blocks.
- [ ] Proof slides cite baseline, `n`, spread, test, `p`, effect size.
- [ ] Speaker notes present on all core slides; font sizes `>= 18 pt`; contrast `>= 7:1`.
- [ ] Every rendered slide PNG inspected and Skeptic Reader Pass written.

## 10. Reference Pattern: Human-Authored Labeled Blocks

Derived from a human-authored 10-slide cybersecurity & cyber-law lecture deck (`Ethical Hacking & Legalitas Siber di Indonesia`), filtering out anti-patterns (`00` §2):

- **Consistent frame:** Fixed title zone + directly adjacent content blocks (short bold/titled label + 1-3 explanatory sentences of 15-35 words), zero subtitle kickers.
- **Bilingual term pairing:** Native term first, English technical term in parentheses (`Izin & Otorisasi (Authorization)`), italics for unassimilated foreign terms in body text (never italicized in titles).
- **Specific statutory/standard citations:** Cite exact article numbers (`Pasal 30 UU ITE`, `OWASP Top 10`, `PTES`) rather than vague policy claims.
- **Explicit rejections from raw reference:** Do not copy empty hype subtitles (`Komparasi Komprehensif...`), > 110-word slides, clipped card edges, yellow highlighter bars, watermarked stock images, or all-caps shouting words (`BOLEH`).
