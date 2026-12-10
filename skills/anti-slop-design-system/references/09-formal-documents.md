# 09 · Formal Documents: Reports, Letters, Naskah Dinas, Theses

Read for Word (.docx) and PDF deliverables that people print, sign, file, or submit: reports, proposals, SOP documents, official letters, naskah dinas, memos, skripsi and tesis. Page content patterns (Diataxis pages, SOP steps, READMEs) stay in `05`; visual direction comes from `08`.

## Contents

1. What human formal templates share
2. Typography for paper
3. Mandated formats
4. Taste inside a formal document
5. Building the template
6. Checklist

## 1. What Human Formal Templates Share

Formal documents made by people who do this every day share one anatomy, whatever the institution:

| Part | Contents | Notes |
|---|---|---|
| Styles, not manual formatting | Normal, Title, Heading 1-3, Caption, List, Quote, Table, Header, Footer | Styles give the navigation pane, the table of contents, and an accessible PDF export; GOV.UK's accessible-documents guidance asks for them |
| Front matter | Title page with title, institution, date, document number, version, classification; document control table for SOPs and reports; table of contents; lists of figures and tables for theses | No subtitle slogans on the title page |
| Numbered structure | Reports and theses: `1`, `1.1`, `1.1.1` (three levels at most). Naskah dinas: the numbering its regulation prescribes | Number headings with the heading style, not typed digits |
| Body | One column; paragraphs separated by spacing, not empty lines | Empty lines break pagination and screen readers |
| Tables | Caption above (`Tabel 2.1`), horizontal rules only (top, under the header, bottom), header row repeated across pages, numbers right-aligned, source line below | No vertical rules, no full grid, no zebra stripes on short tables |
| Figures | Caption below (`Gambar 2.1`), source line, alt text | Vector charts and diagrams (`04`) |
| Page furniture | Header: short title and classification. Footer: page number, document number | The same on every body page |
| Back matter | References in one citation style; appendices (Lampiran) labeled and numbered | |
| Sign-off | Signature block, carbon-copy list (tembusan) for letters | Placement per the governing regulation |

## 2. Typography for Paper

Defaults when no regulation or campus guide applies, after Butterick's *Practical Typography*:

| Element | Default |
|---|---|
| Body size | 10-12 pt on paper (11 pt for most serif and humanist sans faces) |
| Line spacing | 120-145% of the point size (Word: 1.15-1.3 "multiple") |
| Line length | 45-90 characters per line; set it with the side margins, not the font size |
| Paragraph spacing | 6-8 pt after each paragraph, no first-line indent; or indent with 0 pt spacing, never both |
| Headings | Size steps of about 1.2×, bold, sentence or title case, never all caps; more space before than after; keep with next |
| Alignment | Left-aligned for screen-first documents; justified is acceptable for print when hyphenation is on and no line shows rivers |
| Emphasis | Bold for a few key terms, italics for foreign terms (EYD V); no underline except links |

Fonts come from `type.document` in the tokens (`08` §3). A body serif (Cambria, Georgia) or a humanist sans (Franklin Gothic Book, Segoe UI, Verdana) reads well at 11 pt; avoid display faces in body text.

## 3. Mandated Formats

A regulation, a campus guide, or a journal template overrides every default above. Check the institution's own regulation first: it may tighten the general one.

**Naskah dinas (Indonesian official documents).** General guideline: Peraturan ANRI Nomor 5 Tahun 2021 tentang Pedoman Umum Tata Naskah Dinas.

| Rule | Naskah dinas arahan (pengaturan) | Naskah dinas korespondensi | Naskah dinas khusus | Article |
|---|---|---|---|---|
| Paper | HVS, F4, permanent paper of at least 70 g/m² | HVS, A4, at least 70 g/m² | per institution's needs | Pasal 68-70 |
| Font | Bookman Old Style 12 | Arial 12 | Arial 12 | Pasal 76 |
| Line spacing | not fixed; set for harmony and aesthetics | same | same | Pasal 75 |
| Top margin | 2 line spaces below the letterhead (kop); at least 2 cm without a kop | same | same | Pasal 78 |
| Bottom, left, right margins | at least 2.5 cm, 3 cm, 2 cm | same | same | Pasal 78 |
| Page numbers | Arabic numerals; position set by each institution | same | same | Pasal 79 |
| Continuation word (kata penyambung) | on paper only, bottom right; omitted in electronic documents | same | same | Pasal 77 |
| Document number | Arabic numerals with classification code, number, and year; external letters add the security category | same | number and year | Pasal 63-65 |

**Skripsi and tesis.** The faculty guide wins and varies between campuses: a common pattern is Times New Roman 12, 1.5 or 2 line spacing, and margins of 4 cm left (binding) and 3 cm on the other sides, but some guides use 4-4-3-3 or narrower margins. Read the faculty's current guide before building.

**Journals and conferences.** Use the venue's template class unchanged (`04` §7).

## 4. Taste Inside a Formal Document

Formal does not mean bare. Inside the mandated frame, the document still has one direction (`08` §2):

- **Color:** near-black body ink; one accent from the tokens (or the institution's color) used only for the title-page band, heading rules, table header tint, and chart highlight. Never color body text, never shade heading boxes, never use page borders, WordArt, or clip art.
- **Hierarchy** comes from size, weight, and space. Color and underline do not build hierarchy.
- **Tables** carry the signature: one table style for the whole document (`08` §9), with the accent only in the header rule or tint.
- **Callouts:** at most one per page, as a light surface-tint box with a label (`Catatan`, `Peringatan`). No icons.
- **Visuals:** charts follow `04` (Okabe-Ito, direct labels); diagrams are vectors; photos carry a caption and a source line.
- **Cover page:** title, document number, institution, date, classification, and version. The motif from the tokens may appear on a band at the top or bottom of the cover only (`08` §5); mandated letterheads replace it.

## 5. Building the Template

`scripts/make_doc_template.py` writes a styles-only Word file from the tokens with the Python standard library:

```powershell
python scripts/make_doc_template.py --kind report --tokens design-tokens.json --out laporan-template.docx
python scripts/make_doc_template.py --kind letter --out surat-dinas-template.docx
```

| Kind | Page | Fonts | Contents |
|---|---|---|---|
| `report` | A4, 2.5 cm margins (3 cm left) | `type.document` from the tokens | title page with accent band, document control table, table of contents field, numbered Heading 1-3, table style, captions, source-line style, header and footer with page X of Y |
| `letter` | A4, ANRI margins | Arial 12 (Pasal 76) | first-page letterhead placeholder, number/nature/attachment/subject block, body, signature block, tembusan |
| `regulation` | F4, ANRI margins | Bookman Old Style 12 (Pasal 76) | letterhead placeholder, title, considerations, articles |
| `thesis` | A4, 4-3-3-3 cm | Times New Roman 12, 1.5 spacing | title page, numbered chapters, captions; replace with the faculty guide's values |
| `memo` | A4, 2.5 cm margins | `type.document` | to/from/date/subject block and body |

Use the result as a Pandoc reference document (`--reference-doc`), as the starting file for python-docx or docx-js, or open it in Word and save it as a `.dotx` template. Bracketed text (`[Nama Instansi]`) marks every field to fill.

## 6. Checklist

1. The governing regulation or guide is named in the hand-off, and its paper, font, and margins are applied.
2. Every heading, caption, and list uses a style; no manual bold-as-heading.
3. Tables have captions above, horizontal rules only, and repeated header rows; figures have captions below and source lines.
4. Body text: 10-12 pt, 45-90 characters per line, no colored body text, no empty-line spacing.
5. Render to PDF (`soffice --headless --convert-to pdf`) and inspect every page; check fonts with `pdffonts`.
6. Run Word's accessibility checker (Review → Check Accessibility) before export; the table of contents field is updated.
