# 06 · Contextual Typography: Selecting, Pairing & Verifying Typefaces

Read whenever an artifact needs a font choice: `DESIGN.md`, new decks, posters, landing pages, or "pick a better font". Projects locked by an existing brand or institutional template only need §3 (medium constraints) and §7 (verification).

The register taxonomy, retired defaults list, and pairing rules are adapted from `typography-expert` (Erich Owens, MIT License); typeface testing heuristics draw on `web-typography` (Wondel.ai, MIT License).

## Contents

1. The problem with fixed font defaults
2. Selection workflow
3. Medium constraints (Web, Apps, PPTX, PDF, Journals)
4. Register-to-typeface map (Libre + System PPTX)
5. Pairing rules
6. Candidate testing (including Indonesian long words & numerals)
7. Verifying actual rendered fonts
8. Retired AI-default typefaces

---

## 1. Why Fixed Font Lists Fail

Hardcoding one "safe" font across every project makes every interface look machine-generated. `Inter` has become a primary tell across 2018-2025 AI-generated sites simply because it is picked without reasoning. Every font choice must pass one test: explain why this typeface fits better than its three closest neighbors, within the constraints of the rendering medium.

## 2. Selection Workflow

Record the decision in Stage 1 (`TYPOGRAPHY` line) or scaffold via `scripts/scaffold_design.py`:

```text
TYPOGRAPHY : register <name>; medium <web | app | pptx-other-pc | pptx-own-laptop | pdf | journal>;
             heading <font> / body <font> / mono <font or -> because <register + medium rationale>;
             rejected: <retired defaults avoided and why>
```

1. **Fixed constraint?** If brand/IEEE/university dictates a font, stop and verify medium rendering (§7).
2. **Identify medium (§3):** Browser, mobile app bundle, PPTX played on a third-party PC, PPTX with embedded fonts, PDF, or journal LaTeX class.
3. **Pick register (§4):** Match artifact domain and voice (`scaffold_design.py --list` shows all 8 presets).
4. **Test candidates (§6):** Verify `Il1 O0` distinction, long words, numerals, and weights.
5. **Verify rendered glyphs (§7):** Confirm no silent font substitution occurred.

## 3. Medium Constraints

| Medium | Rendering Behavior | Allowed Fonts | Notes |
|---|---|---|---|
| Web | Browser downloads WOFF2/Google Fonts | OFL fonts or web-licensed brand fonts | Max 2 families + 1 mono; load only active weights |
| Flutter / React Native | Bundled in app assets | OFL or app-licensed fonts (web licenses exclude native apps) | Test OS 200% font scale |
| PPTX on another PC (defense room / conference PC) | Uses only fonts installed on target machine | Windows/Office system fonts (§4 PPTX column) | Missing fonts trigger silent substitution and box overflow |
| PPTX on own laptop or font-embedded | Uses local or embedded `.ttf` | Any installed OFL font | PowerPoint: File -> Options -> Save -> *Embed fonts (all characters)* |
| PDF (Marp, Beamer, Matplotlib, poster) | Embedded inside PDF | Any OFL font (`pdffonts` must show `emb = yes`) | Check with `pdffonts file.pdf` |
| Journal manuscripts & figures | Dictated by publisher class | IEEE Times (`newtxtext`/`newtxmath`), ACM Libertine/Biolinum | Figures must match manuscript body font (`04` §1) |
| Markdown / GitHub README | Platform renderer | System default | Build hierarchy via heading scale, tables, and line length |

### Built-in Safe Fonts for Third-Party PC PPTX (Lining vs. Old-Style Numerals)

| Availability | Lining Numerals (Cap Height) | Old-Style Numerals (Rising/Descending) | Notes |
|---|---|---|---|
| Windows 10/11 & Office (Win + Mac) | Calibri, Cambria, Consolas, Verdana, Trebuchet MS, Arial, Times New Roman | Candara, Constantia, Corbel, Georgia | Safe on almost all campus and office PCs |
| Windows 10/11 only | Segoe UI, Bahnschrift (DIN-style variable) | Sitka (Text, Heading, Display) | Omit if target presentation PC is macOS |
| Office Desktop | Franklin Gothic (Book/Medium/Demi), Gill Sans MT, Rockwell, Century Gothic | Garamond, Book Antiqua, Century Schoolbook | Some download on first use as cloud fonts; verify on target PC |

PowerPoint cannot switch an old-style numeral font to lining figures. Keep `Candara`, `Constantia`, `Corbel`, `Georgia`, and `Sitka` off data tables and metric-heavy titles (`ESP32 with 256-Byte Payloads`), where uneven digit baselines break alignment.

## 4. Register-to-Typeface Map

All 8 primary registers are available as verified contracts via `python scripts/scaffold_design.py --list`:

| Register | Typical Artifacts | Libre Stack (Heading / Body / Mono) | Third-Party PC PPTX (Heading / Body) | Rationale |
|---|---|---|---|---|
| `technical-precision` | Security consoles, system architecture, engineering defenses | IBM Plex Sans / IBM Plex Sans / IBM Plex Mono (alt: Archivo / Hanken Grotesk / JetBrains Mono) | Bahnschrift SemiBold / Segoe UI (Win) or Franklin Gothic Demi / Book; code Consolas | Engineered geometry and crisp numerals; single superfamily guarantees harmony |
| `calm-scholarly` | Proposals, humanities/policy talks, academic monographs | Source Serif 4 / Source Sans 3 / Source Code Pro (alt: Newsreader / Public Sans) | Cambria / Calibri (use Constantia/Corbel only if metric-free) | Scholarly serif weight paired with legible sans chart labels |
| `civic-institutional` | Public services, government/civic portals, institutional SOPs | Public Sans / Public Sans / IBM Plex Mono (alt: Libre Franklin) | Franklin Gothic Demi / Book or Segoe UI Semibold / Segoe UI | Neutral civic voice built for official portals without stiffness |
| `friendly-product` | Consumer web apps, student workspaces, SaaS tools | Schibsted Grotesk / Hanken Grotesk / IBM Plex Mono | Trebuchet MS or Gill Sans MT | Approachable grotesk voice replacing saturated Inter/Poppins defaults |
| `warm-editorial` | Invoicing tools, essays, magazines, long-form reports | Newsreader / Hanken Grotesk / IBM Plex Mono | Georgia / Gill Sans MT (avoid Georgia on metric-heavy slides) | Optical-size text serif for sustained reading comfort |
| `data-dense` | Analytics dashboards, experiment benchmarks, dense tables | IBM Plex Sans (+ `tabular-nums`) / IBM Plex Sans / IBM Plex Mono | Segoe UI / Bahnschrift Condensed tables or Calibri | Uniform tabular numeral alignment saves column width |
| `high-legibility` | Learning modules, accessibility-first apps, field tools | Atkinson Hyperlegible Next / Atkinson Hyperlegible Next / IBM Plex Mono | Verdana / Segoe UI | Maximizes `I/l/1` and `O/0` glyph differentiation |
| `expressive-event` | Symposium pages, release banners, short-title posters | Bricolage Grotesque / Schibsted Grotesk / IBM Plex Mono | Rockwell or Century Gothic (short titles) / Trebuchet MS | Expressive display voice kept strictly to short headlines |

## 5. Pairing Rules

1. **One workhorse face, one voice face.** Workhorse carries body, tables, labels; voice carries display headlines only.
2. **Contrast classifications with matching proportions.** Pair serif + sans with aligned x-heights rather than colliding two expressive faces.
3. **Use a superfamily when unsure.** `IBM Plex` (Sans/Serif/Mono) and `Source` (Sans 3/Serif 4/Code Pro) share structural metrics.
4. **Cap at two families (+ mono for code/numbers).** Drive hierarchy via size, weight (`400`/`500`/`600`), and optical size.

## 6. Candidate Testing

Test candidates on real sample content at real sizes rather than `A-Z` specimens:
- **Ambiguous glyphs:** `Il1 O0 rn m 5S 8B` at body size (fatal in hashes, NIMs, IP addresses, code).
- **Long agglutinative words (Indonesian / German):** `pertanggungjawabannya`, `ketidakberhasilan`, `mengimplementasikan` at real mobile column widths to catch premature wrapping.
- **Numerals:** `97.1% · 1,024 · 0.038 s · ESP32 · 2026` to verify tabular alignment and lining digits.
- **Projector grayscale (`-gray`):** Avoid Light/Thin weights (`300`) that wash out under bright projector rooms.

## 7. Verifying Rendered Output

Declared CSS/XML fonts are frequently overridden silently. Verify actual rendered pixels/PDFs:
- **PPTX:** `render_slides.py` prints a `pdffonts` substitution report; fix or embed any `WARNING ... substituted` font.
- **PDF:** Run `pdffonts file.pdf` and verify every row shows `emb = yes`.
- **Web:** Inspect `document.fonts.check('400 16px "Hanken Grotesk"')` after `document.fonts.ready` inside Playwright alongside full screenshots.

## 8. Retired AI-Default Typefaces

These fonts are not inherently flawed, but LLMs emit them indiscriminately as unthinking defaults (`audit_ui.py` flags them as `UI-FONT-DEFAULT` unless justified in `DESIGN.md`):

| Retired Default | Use Instead (Same Role) |
|---|---|
| `Inter`, `Geist` | `Hanken Grotesk`, `Public Sans`, `Schibsted Grotesk`, `Mona Sans` |
| `Roboto`, `Open Sans`, `Lato` | `Source Sans 3`, `IBM Plex Sans`, `Instrument Sans` |
| `Montserrat`, `Poppins` | `Gabarito`, `Figtree`, `Hanken Grotesk` |
| `Fraunces`, `Playfair Display` (generic serif) | `Newsreader`, `Source Serif 4`, `Libre Caslon Display` |
| `Space Grotesk`, `Satoshi`, `Clash Display`, `General Sans` | `Bricolage Grotesque`, `Familjen Grotesk`, `Spline Sans` |
| Unexamined `Calibri` / `Arial` for every slide deck | Select by register from §4 PPTX column (Calibri remains valid when neutral tabular data fits) |
