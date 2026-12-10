# Briefing Decks

Read this file when the deck is an institutional briefing rather than a research talk: a public lecture (`kuliah umum`), a briefing for leadership (`paparan pimpinan`), onboarding for new staff, a policy or incident briefing, or a pre-read sent before a meeting. Research talks and thesis defenses stay with `SKILL.md` and the design-system `03` reference.

Run the gate with `--deck-type briefing`. It skips the academic deck checks (`DECK-LIMITATION`, `DECK-STATS`) and keeps every other check.

## 1. Brief

Add four lines to the frame in `SKILL.md` before writing any copy:

```text
EVENT     : <event name, date, place, minutes>; speaker <name, role>
DATA      : <where each number comes from; which numbers are sample data>
CLASS     : <public / internal / restricted>; who may receive the file
DECK TYPE : briefing (live) | briefing (pre-read)
```

A pre-read is read alone on a laptop, so it carries more text per block (body 14 pt, `mode: "preread"` in `kit.js`). A live briefing is spoken over, so the slide holds the evidence and the notes hold the talk (body 18 pt or more).

## 2. Arc

| Step | Job of the slide | Typical title |
|---|---|---|
| Context | The trend or event that makes the topic urgent now, with a number | `Anomali Trafik 2020-2024` |
| Concept | The definition the rest of the deck uses, with its source | `Ciri Perang Siber` |
| Evidence | Data or cases, each with a lesson the audience can name | `Tiga Kasus Serangan Besar` |
| Position | Where the institution stands against that evidence | `Kesiapan Unit Kerja 2026` |
| Priorities | What to do, each item tied back to one piece of evidence | `Tiga Prioritas Investasi` |
| Ask | Owner, deadline, and decision needed; then questions | `Keputusan yang Diminta` |

Close on the ask or the priorities. A closing slogan slide (`X bukan pilihan, tapi keharusan`) restates the topic without adding a decision, and the gate fails it (`AntiSlop.FalseContrast`).

## 3. Sources

**No number without a source.** Keep a ledger next to the deck build script, one row per number shown on a slide:

```text
| Slide | Claim                   | Value          | Source (publisher, title, date)                      | Accessed   | Second source                     |
|-------|-------------------------|----------------|------------------------------------------------------|------------|-----------------------------------|
| 4     | Colonial Pipeline ransom| USD 4.4 million| CEO testimony, US Senate HSGAC hearing, 8 June 2021  | 2026-12-09 | CEO interview, WSJ, 19 May 2021   |
```

- **Source order:** laws and regulations, then official statistics and primary filings (annual reports, regulator filings, testimony), research institutes, peer-reviewed papers, established media, vendor reports (label them as vendor data), and quotes last.
- **Two sources for the headline number** of each slide. When they disagree, show the range or the more conservative figure and say which in the notes.
- **One source line per evidence slide**, bottom left, 12 pt or more: `Sumber: <publisher>, <title>, <year>`. The gate warns (`SOURCE-MISSING`) when a slide shows a chart, a table, or figures with units and has no line starting `Sumber:` / `Source:` / `Data:`. Mark the speaker's own measurements with `[audit:source-ok]` in the notes.
- **Sample data says so on the slide:** `Sumber: data contoh, belum diverifikasi`. Never let placeholder numbers reach a final deck unlabeled.

## 4. Chart Storytelling

A briefing chart answers one question. Build it so the answer is visible before anyone reads a label:

1. **One highlight.** The bar or line that carries the message is blue `0072B2`; every other mark is gray `999999`.
2. **A reference.** Draw the average, target, or last year's value as a dashed line with its value written beside it (`rata-rata 2020-2024: 771`).
3. **Events on the axis.** When a policy, incident, or launch explains a change, mark the category with a thin vermillion line and a short label under the plot.
4. **An insight block beside the chart** states the number and its comparator in one or two sentences (`1.650 juta anomali, 3,3 kali angka 2020`).
5. **KPI tiles carry a comparator** (baseline, period, target, or n). `kit.kpi()` throws without one.

`kit.bar()` does all five with native, editable charts.

## 5. Emphasis

- Bold 2-5 key phrases per block: the number, the mechanism, or the name the audience must remember. Bold everything and nothing stands out.
- Italicize foreign terms in Indonesian text (EYD V): `*ransomware*`, `*backdoor*`.
- No colored highlight markup, no ALL CAPS titles, no underlines. `kit.js` accepts `**bold**` and `*italic*` only; the gate flags leftover markup characters (`MARKUP-LEFTOVER`) and typed bullet characters (`MANUAL-BULLET`).

## 6. Takeaway Band

Optional. One sentence at the bottom of a slide that tells the audience what the evidence above it means.

- Max 20 words, one sentence, carrying a number or a mechanism: `Respons naik dari 9% ke 58%, tetapi 574 notifikasi 2024 belum ditangani.`
- It sits at the bottom, never between the title and the content (that slot is a subtitle, which the skill forbids).
- Use it on evidence slides where the conclusion is not obvious from the chart. Most slides do not need one.
- `kit.takeaway()` names the shape `Takeaway`; the gate checks it (`TAKEAWAY-LONG`, `TAKEAWAY-VAGUE`, `TAKEAWAY-POSITION`). A text box starting `Takeaway:` / `Intinya:` / `Kesimpulan:` is checked the same way.

## 7. Evidence Visuals

- **Screenshots** of a report, dashboard, or news page: crop to the part that proves the claim, and write the source and capture date under it.
- **Photos of people:** name and role in the caption, plus the photo credit.
- **No decorative art:** stock photos, isometric illustrations, and icon circles add no evidence. A diagram that shows a mechanism (attack path, approval flow) is evidence; draw it.
- **Drawn in the deck's style:** `kit.illustration()` with `D.art` keeps one stroke weight and the token colors; one small mechanism drawing above each case block works well (anti-slop-design-system `08` §6).
- **Anchors:** a dark cover, section dividers, one big-number slide, and a closing ask give a long briefing its rhythm (`kit.cover`, `kit.section`, `kit.bigNumber`); content slides stay light.

## 8. Sensitive Data

- Put the classification from the brief (`CLASS`) on the title slide and in the file name when it is not public.
- Do not send restricted numbers, names, or screenshots to external services: online converters, image generators, translation sites, or web search queries. Build, render, and audit locally (`render_slides.py` uses LibreOffice on this machine).
- Speaker notes travel with the file. Keep anything that must not leave the room out of the notes as well.

## 9. Numbers in Indonesian

EYD V writes `1.650`, `9,5%`, `Rp5.000`, `USD 4,4 juta`. PowerPoint formats native chart data labels with the viewer's system locale, so `#,##0` shows `1,650` on an English Windows and contradicts the slide text. Either keep chart values under 1.000 by choosing the unit (`juta` instead of `ribu`), or draw the labels as text (`kit.bar()` does this). The gate warns (`CHART-LOCALE`) when an Indonesian slide shows a native label format with a thousands separator.

## 10. Reference Decks

When the institution supplies last year's deck or a template, read its house style first:

```powershell
python scripts/analyze_deck.py reference.pptx
```

It reports slide size, theme fonts and colors, the fonts and sizes the text uses, layouts in use, and words per slide. Reuse the size, fonts, colors, and layouts the venue requires; the anti-slop rules (phrase titles, word budget, source lines, notes, readable sizes) still apply inside them.

## 11. What Not to Copy From House Templates

Institutional templates often carry habits the gate rejects. Keep the template's frame and fix these inside it:

| Habit | Why it fails | Replace with |
|---|---|---|
| ALL CAPS titles | slower to read; reads as shouting (`TITLE-CASE`) | title case (EYD V) |
| Kicker line above the title, summary line below it | a second title competing with the first (`SUBTITLE`) | one headline phrase |
| Body text under 12 pt on a 10" slide, footers at 6 pt | unreadable from the back row (`FONT-SMALL`) | 18 pt live, 14 pt pre-read, 12 pt source lines |
| 150-200 words per slide | the audience reads instead of listening (`WORDS`) | 60-110 words; the rest goes in the notes |
| Slogan footer and values strip on every slide | repeats on every slide, carries no evidence | slide number and source line only |
| Gradient backgrounds, decorative icon circles | decoration, not evidence (`ICONS`) | white background, one accent color |
| Slogan closing slide | no decision, fails `FalseContrast` | priorities with owner and deadline |
