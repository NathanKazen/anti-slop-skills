<div align="center">

<img src="assets/hero-banner.png" alt="anti-slop-skills: Deterministic UI, prose, and PowerPoint gates for coding agents" width="100%" />

# anti-slop-skills

**Bilingual (English + Indonesian EYD V) anti-AI-slop design and QA gates for 6 mediums, video included, with a published accuracy benchmark.**

[![skills.sh](https://img.shields.io/badge/skills.sh-npx%20skills%20add-111827?style=flat-square)](https://skills.sh)
[![GitHub stars](https://img.shields.io/github/stars/NathanKazen/anti-slop-skills?style=flat-square&color=0072B2)](https://github.com/NathanKazen/anti-slop-skills/stargazers)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-B43C0F?style=flat-square)](LICENSE)
[![Python 3.8+ Stdlib](https://img.shields.io/badge/Python-3.8%2B%20stdlib-067647?style=flat-square)](#dependencies-and-security)
[![CI](https://img.shields.io/github/actions/workflow/status/NathanKazen/anti-slop-skills/ci.yml?style=flat-square&label=CI%20self-audit)](https://github.com/NathanKazen/anti-slop-skills/actions/workflows/ci.yml)

[What Is New](#about-key-innovations-and-differentiators) · [Quick Install](#install-in-10-seconds) · [Try in 30 Seconds](#try-it-in-30-seconds) · [Before vs. After](#proof-before-vs-after) · [Accuracy](#accuracy-what-the-gates-catch-and-miss) · [Bilingual EN + ID](#bilingual-engine-english--indonesian-eyd-v) · [CLI Reference](#cli-reference)

</div>

---

Most anti-slop agent skills cover a single medium in English and rely on prompt advice that coding agents forget under long contexts. `anti-slop-skills` pairs cognitive and editorial research with **zero-dependency Python gates** (`audit_ui.py`, `audit_slides.py`, `audit_video.py`, `scaffold_design.py`, OOXML `validate.py`, and `render_slides.py`) that check visual, structural, and linguistic rules in **both English and Indonesian (EYD V)**, and it publishes how often those gates are right and wrong.

## About: Key Innovations and Differentiators

| Innovation | How Other Skills Work | What `anti-slop-skills` Introduces |
|---|---|---|
| **Deterministic Code & Deck Gates** | Soft Markdown style prompts that models ignore once context grows | Stdlib Python scanners exit `1` on blue-violet-pink gradient sweeps, gradient text, sentence slide titles, subtitle sentences, hype idioms, and slides of 150+ words; they warn on `Inter` and other retired defaults, off-4px spacing, glow shadows, and orphan metrics |
| **Colors Judged by Hue, in Every Syntax** | Hex blocklists that miss `hsl()`, `oklch()`, JSX `style={{}}`, Tailwind v4, or Flutter | One color engine reads hex, `rgb`/`hsl`/`oklch`/`oklab`, named colors, CSS variables, Tailwind classes, and Dart `Color(0x...)` / `Colors.x`, then judges whole gradients; a solid purple brand token stays legal |
| **Native English + Indonesian (EYD V) Engine** | English-only wordlists (`humanizer`, `impeccable`) that miss Indonesian prose and title rules | One YAML rule source (`config/AntiSlop/*.yml`) shared with Vale 3.x, split into tiers (hype idioms are errors, over-used words are warnings until 3 share a paragraph), plus **EYD V** title capitalization and body-text spelling checks |
| **Measured, Not Claimed** | No numbers, or numbers from the author's own examples | `bench/` measures false failures on pre-2022 human text (arXiv, Indonesian Wikipedia), recall on a frozen held-out slop set, title precision against 300 hand-labeled SciDuet titles, and UI precision per rule ([`bench/RESULTS.md`](bench/RESULTS.md)) |
| **6 Mediums Under Strict Domain Boundaries** | Single-domain tools (web CSS only, prose only, or HTML-only slides) | `Web UI`, `App UX`, `Editable .pptx`, `Journal Figures`, `Diataxis Docs`, and `Explainer Video` share one research core (`00`) whose sources and link strength are listed rule by rule in `evidence-map.md` |

<br>

## Install in 10 Seconds

Compatible with **Claude Code, Antigravity, Cursor, Codex CLI, Gemini CLI, Windsurf, and GitHub Copilot**.

```bash
# Universal install via skills.sh (installs both skills)
npx skills add NathanKazen/anti-slop-skills

# Or target a single skill
npx skills add NathanKazen/anti-slop-skills --skill anti-slop-design-system
npx skills add NathanKazen/anti-slop-skills --skill pptx-anti-slop
```

**Claude Code Plugin Marketplace:**

```text
/plugin marketplace add NathanKazen/anti-slop-skills
/plugin install anti-slop-design-system@anti-slop-skills
/plugin install pptx-anti-slop@anti-slop-skills
```

**Manual / Desktop App:** Download pre-packaged `.skill` or `.zip` archives from [Releases](https://github.com/NathanKazen/anti-slop-skills/releases), or copy `skills/*` into `~/.claude/skills/` or `~/.gemini/config/skills/`.

---

## Try It in 30 Seconds

Open your coding agent in any repository and paste one prompt:

| Goal | Prompt to Paste | Gate Executed |
|---|---|---|
| **Audit existing UI** | `Audit src/ and DESIGN.md with anti-slop-design-system and list exact line defects.` | `audit_ui.py` |
| **Unslop a landing page** | `Run unslop mode on index.html: scaffold a warm-editorial DESIGN.md, apply 9 passes, and verify 1440/390 renders.` | `scaffold_design.py` + `audit_ui.py` + Playwright |
| **Build a native `.pptx` deck** | `Create a 10-minute benchmark deck in .pptx using pptx-anti-slop with Okabe-Ito charts and speaker notes.` | `audit_slides.py` + `validate.py` + `render_slides.py` |
| **Lint README or thesis copy** | `Run lint-copy mode on docs/: cut 25% filler and pass Vale and audit_slides --doc with zero errors.` | `audit_slides.py --doc` + Vale |

---

## The Four-Layer System

| Layer | Component | What It Enforces |
|---|---|---|
| **1. Research Core** | `references/00` to `10`, `evidence-map.md` | Cognitive Load Theory (Sweller), Multimedia Learning (Mayer), Graphical Perception (Tufte, Cleveland & McGill), Information Foraging (Pirolli & Card, NN/g), assertion-evidence slides (Alley, Garner), excess-vocabulary studies (Kobak, Liang), Gopen-Swan/Minto/Toulmin, Diataxis |
| **2. Scaffolding** | `scaffold_design.py`, `make_doc_template.py`, `kit.js`, `scripts/video/` | Generates WCAG-checked Light & Dark `DESIGN.md` token contracts, CSS variables, and one cross-media token file from 8 curated registers; the same tokens style slide decks (dark anchors, motif, vector illustration) and Word templates (reports, naskah dinas per ANRI 5/2021, theses); a seekable HTML runtime renders explainer video in parallel headless Chrome with no npm packages |
| **3. Deterministic Gates** | `audit_ui.py`, `audit_slides.py`, `audit_video.py`, `config/AntiSlop/*.yml` | Scans HTML, CSS/SCSS, JSX/TSX, Vue, Svelte, Astro, Dart, `.pptx`, Marp `.md`, Beamer `.tex`, and prose against 14 bilingual EN/ID rules, EYD V spelling, and structural heuristics; checks rendered MP4 files for dead frames, end hold, pixel format, loudness, and text outside the platform safe zone |
| **4. Visual & Skeptic QA** | `validate.py`, `render_slides.py`, Playwright | Validates OOXML XSD schemas, exports slide PNGs with `pdffonts` substitution warnings, checks 1440/390 overflow, and runs the Skeptic and Paraphrase passes |

Slide titles default to a 2-6 word phrase. That is a house convention measured on conference decks (SciDuet: 8 of 300 hand-labeled titles are sentences, 2.7%, n = 300), not a finding of the assertion-evidence studies, which used sentence headlines. Run `audit_slides.py --title-style assertion` when a venue wants those.

---

## Proof: Before vs. After

### 1. Web UI Refactor (`examples/web-unslop/`)

`audit_ui.py` caught **9 errors and 37 warnings** on `before.html` (blue-violet-pink gradient sweeps, a radial glow blob, gradient text, `Inter` at weight 800, `backdrop-blur` glass, off-grid `[22px]` spacing, `animate-pulse`, emojis, and hype copy). Refactoring with a `warm-editorial` `DESIGN.md` contract brought `after.html` to **0 errors and 0 warnings**.

| Before (`audit_ui.py`: 9 error, 37 warning, FAILED) | After (`audit_ui.py`: 0 error, 0 warning, PASSED) |
|---|---|
| ![Before: AI-slop landing page with purple gradients and emojis](examples/web-unslop/before-1440.png) | ![After: warm editorial layout with real invoice artifact and tabular numerals](examples/web-unslop/after-1440.png) |

<details>
<summary>Mobile responsive output (390 px) and audit_ui.py log excerpt</summary>

Mobile check (`after-390.png`): zero horizontal overflow, legible 16 px+ body copy, aligned monospace invoice lines.

![Mobile 390px clean view](examples/web-unslop/after-390.png)

<!-- vale off -->
```text
$ python skills/anti-slop-design-system/scripts/audit_ui.py examples/web-unslop/before.html
  WARNING L9    typography UI-FONT-DEFAULT       Retired AI-default font imported (family=Inter). Pick a register-matched font (references/06-typography.md).
  ERROR   L15   visual     UI-GRADIENT-SLOP      AI-slop gradient (blue-violet-pink sweep: #f0abfc, #818cf8). Use a solid surface from DESIGN.md; keep brand color for one accent.
  ERROR   L16   visual     UI-TEXT-GRADIENT      Gradient text detected. Use solid high-contrast text color.
  WARNING L22   visual     UI-GLOW-SLOP          Colored glow shadow (rgba(139, 92, 246, 0.6)). Create elevation with surface contrast and 1px hairline borders.
  WARNING L27   visual     UI-GLASS-SLOP         Glassmorphism blur detected. Use an opaque raised surface unless requested by product media overlay.
  ERROR   L46   visual     UI-GRADIENT-SLOP      AI-slop gradient (violet/pink glow blob: rgba(168,85,247,0.55)). Use a solid surface from DESIGN.md; keep brand color for one accent.
  WARNING L49   spacing    UI-SPACING-ARBITRARY  Off-grid spacing (mt-[22px], px-[26px], py-[13px]). Snap spacing to multiples of the 4px base grid.
  WARNING L69   motion     UI-MOTION-SLOP        Decorative/looping motion tell (animate-pulse). Animate only state changes and user feedback.
  ERROR   L72   copy       PHRASE                AntiSlop.InflatedFuzz: Hype phrase ('Supercharge'). Replace with a concrete mechanism, unit, or testable system behavior.
  WARNING L76   copy       PHRASE                AntiSlop.ExcessVocabulary: LLM-overused word ('seamlessly'). Keep it only when it carries a specific, checkable meaning here.
  WARNING L92   copy       UI-SOCIAL-PROOF       Unverified generic social proof ('Loved by 10,000+ teams'). Cite a real verifiable source or remove.
Summary: 9 error, 37 warning, 1 info. Gate: FAILED

$ python skills/anti-slop-design-system/scripts/audit_ui.py examples/web-unslop/DESIGN.md examples/web-unslop/after.html
Summary: 0 error, 0 warning, 0 info. Gate: PASSED
```
<!-- vale on -->

</details>

---

### 2. Editable PowerPoint `.pptx` Deck (`examples/pptx-anti-slop/`)

`audit_slides.py` flagged **8 errors and 20 warnings** on `before-slop.pptx` (narrative-sentence title, false-contrast and hype phrases, three over-used words in one paragraph, a 5-emoji bullet wall, an orphan `97.1%` metric, missing speaker notes). Rebuilding with `pptx-anti-slop` produced a native Okabe-Ito bar chart, 2 labeled blocks, and 130 wpm speaker notes that pass `validate.py`, `audit_slides.py`, and `render_slides.py`.

| Before (`audit_slides.py`: 8 error, 20 warning, FAILED) | After (`audit_slides.py` + `validate.py`: 0 error, 0 warning, PASSED) |
|---|---|
| ![Before: cream slop slide with sentence title, subtitle kicker, and emoji bullets](examples/pptx-anti-slop/before-slide-2.png) | ![After: clean headline phrase, highlighted Okabe-Ito bar chart, and labeled blocks](examples/pptx-anti-slop/after-slide-2.png) |

<details>
<summary>Exact validate.py, audit_slides.py, and font-substitution output</summary>

<!-- vale off -->
```text
$ python skills/pptx-anti-slop/scripts/office/validate.py examples/pptx-anti-slop/after-antislop.pptx
All validations PASSED!

$ python skills/pptx-anti-slop/scripts/audit_slides.py examples/pptx-anti-slop/after-antislop.pptx
== examples/pptx-anti-slop/after-antislop.pptx  [deck-pptx]  2 slides, 1 core; notes pacing ~1.5 min (budget 1.5-2.5 min)
  (no findings)

Summary: 0 error, 0 warning, 0 info. Gate: PASSED

$ python skills/pptx-anti-slop/scripts/render_slides.py examples/pptx-anti-slop/after-antislop.pptx
FONTS requested: Calibri
FONTS rendered : Calibri
FONTS ok: every requested font rendered as itself on this machine.
```
<!-- vale on -->

</details>

---

### 3. Prose & Copy Gate (`examples/copy-lint/`)

<!-- vale off -->
| Before (`9 error, 11 warning, FAILED`) | After (`0 error, 0 warning, PASSED`) |
|---|---|
| **"Exploring the World of Automated Security Auditing."** *In today's fast-paced digital landscape, it is important to note that automated auditing plays a crucial role. Our platform is not just an ordinary scanner, it is a holistic, cutting-edge ecosystem that seamlessly unlocks full potential. Notably, it is fast, secure, and scalable. 97.1% accuracy! Click here to learn more!* | **"Automated HTTP Security Header Auditing."** Gateway checks verify 14 response headers across staging routes before every deployment. Tripled Q3 traffic pushed p95 proxy latency past 2.0 s, cutting checkout completion by 18%. Moving checks out-of-band drops inline overhead to 0.4 ms per request (95% CI 0.3-0.5 ms, n = 5,000) with 97.1% precision (+3.7 pts over regex, n = 1,200). |
<!-- vale on -->

---

## Accuracy: What the Gates Catch and Miss

Numbers from [`bench/RESULTS.md`](bench/RESULTS.md), regenerated by `python bench/run_bench.py --write bench/RESULTS.md`. CI fails when a change drops below `bench/thresholds.json`.

| Measure | v1.0.0 | v1.1.0 |
|---|---|---|
| Human English abstracts (arXiv 2019-2021, n = 284) failing the gate | 18.0% | 2.8% |
| Human Indonesian paragraphs (Wikipedia before 2022, n = 216) failing the gate | 2.3% | 1.9% |
| Known slop patterns (n = 36) failing the gate | 80.6% | 100.0% |
| Paraphrased slop, frozen held-out set (n = 40), failing the gate | 2.5% | 2.5% |
| UI snippets matching expected findings | 37/76 | 76/76 |
| `TITLE-SENTENCE` precision / recall on 300 hand-labeled SciDuet titles | 41.2% / 87.5% | 70.0% / 87.5% |

What these numbers mean:

- **The gates are a lexical floor.** Paraphrased slop that avoids known phrases passes almost every time. Stage 4 of the skill adds a Paraphrase Pass rubric (checkable fact, swap test, describe instead of evaluate) for the reviewer to apply by hand.
- **Remaining human-text failures are clichés** kept as errors on purpose (`plays a key role`, `when it comes to`, `cutting-edge`, `di era modern`).
- **Development data is disclosed.** The UI snippets, the human corpora, and the title sample shaped the rules; only the held-out slop set is untouched. Title labels have one annotator until a second fills `label_a2`.

---

## Eight Curated Registers

Instead of defaulting to gray templates and `Inter`, `scaffold_design.py` builds mathematically checked Light/Dark `DESIGN.md` contracts matched to domain, medium, and PPTX system fallbacks:

![8 curated typography and color registers with WCAG contrast verification](assets/registers-specimen.png)

---

## Bilingual Engine: English + Indonesian (EYD V)

Unlike English-only prompt suites, `anti-slop-skills` treats **English and Indonesian as first-class targets** across every layer:

<!-- vale off -->
| Layer | English Behavior | Indonesian Behavior |
|---|---|---|
| **Hype idioms & templates (ERROR)** | `In today's fast-paced`, `not just a tool, but`, `game-changer`, `delve into`, `Click here` | `Di era transformasi digital`, `bukan sekadar X melainkan Y`, `lanskap digital`, `garda terdepan`, `Klik di sini` |
| **Over-used words (WARNING; 3+ per paragraph = ERROR)** | `comprehensive`, `crucial`, `pivotal`, `seamless`, `holistic` | `komprehensif`, `krusial`, `holistik`, `transformatif`, `revolusioner` |
| **Slide Title & Subtitle Gate** (`audit_slides.py`) | 2-6 word headline phrases; rejects narrative clauses and summary kickers; `--title-style assertion` for sentence headlines | EYD V capitalization (non-initial `di`, `ke`, `dari`, `dan`, `yang`, `untuk` lowercase; `Hak-Hak`; `Antarlembaga`) and Indonesian predicate detection |
| **EYD V body text (WARNING)** | Not applicable | `dimana` → `di mana`, `di lakukan` → `dilakukan`, `antar lembaga` → `antarlembaga`, `Rp. 5.000` → `Rp5.000`, `10 %` → `10%` |
| **Typography & Locale Rules** (`06-typography.md`, `scaffold_design.py`) | Tests `en-US` numerals (`1,200.5`) and tabular column alignment | Tests long Indonesian words (`pertanggungjawabannya`, `ketidakberhasilan`) at mobile widths and `id-ID` decimal formatting (`1.200,5`) |

```text
PASS (EYD V):   "Legalitas Hacking di Indonesia" | "Latensi Enkripsi AES-GCM vs. AES-CBC"
WARN (CASE):    "Legalitas Hacking Di Indonesia" -> lowercase function word 'Di'
WARN (CASE):    "Hak-hak Warga Negara" -> 'Hak-Hak'
ERR  (CLAUSE):  "AES-GCM mengenkripsi 1 MB dalam 38 ms" -> narrative sentence in title slot
ERR  (ID-SLOP): "Bukan sekadar sistem, melainkan solusi komprehensif di era digital."
                -> FalseContrast + ThroatClearing (errors), komprehensif (warning)
WARN (EYD):     "Biaya Rp. 5.000,00 naik 10 %" -> 'Rp5.000,00', '10%'
```
<!-- vale on -->

---

## How `anti-slop-skills` Compares

| Capability | Prompt-Only UI Skills | HTML Deck Skills | Upstream `pptx` | `anti-slop-skills` |
|---|---|---|---|---|
| Deterministic UI code & `DESIGN.md` contrast audit | Rare | No | No | **Yes (`audit_ui.py`)** |
| 8-register WCAG-verified design scaffolding | Limited | No | No | **Yes (`scaffold_design.py`)** |
| Editable native `.pptx` + OOXML XSD validation | No | HTML only | Yes | **Yes + anti-slop & font QA** |
| Journal figures & technical diagrams (`04`) | No | No | No | **Yes (Okabe-Ito, PRISMA/CONSORT)** |
| Bilingual English + Indonesian (EYD V) linter | No | No | No | **Yes (shared with Vale 3.x)** |
| Published precision, recall, and false-failure rates | No | No | No | **Yes (`bench/`)** |

---

## CLI Reference

```bash
# 1. Scaffold a DESIGN.md contract or CSS variables
python skills/anti-slop-design-system/scripts/scaffold_design.py --list
python skills/anti-slop-design-system/scripts/scaffold_design.py \
  --register warm-editorial --product "EmberAI" --out DESIGN.md

# 1b. One token file for slides and documents, then a Word template from it
python skills/anti-slop-design-system/scripts/scaffold_design.py --register technical-precision \
  --format tokens --motif circuit --world "security operations room" --out design-tokens.json
python skills/anti-slop-design-system/scripts/make_doc_template.py --kind report --tokens design-tokens.json --out report.docx
python skills/anti-slop-design-system/scripts/make_doc_template.py --kind letter --out surat-dinas.docx

# 2. Audit Web/App UI code and DESIGN.md contrast ratios
python skills/anti-slop-design-system/scripts/audit_ui.py DESIGN.md src/

# 3. Audit prose docs or slide decks (.pptx, Marp .md, Beamer .tex)
python skills/anti-slop-design-system/scripts/audit_slides.py --doc README.md
python skills/pptx-anti-slop/scripts/audit_slides.py deck.pptx
python skills/pptx-anti-slop/scripts/audit_slides.py --title-style assertion deck.pptx
python skills/pptx-anti-slop/scripts/audit_slides.py --deck-type briefing deck.pptx   # lectures, leadership briefings

# 3b. Summarize an institution's reference deck before matching its house style
python skills/pptx-anti-slop/scripts/analyze_deck.py reference.pptx

# 4. Validate OOXML schema and render slides with font-substitution check
python skills/pptx-anti-slop/scripts/office/validate.py deck.pptx
python skills/pptx-anti-slop/scripts/render_slides.py deck.pptx --gray

# 5. Explainer video: copy the template, check stills, render, then gate the MP4 (Node 22+, Chrome, ffmpeg)
cp skills/anti-slop-design-system/scripts/video/* my-video/
node my-video/render_video.mjs my-video/template.html --stills 1.5,5,8
node my-video/render_video.mjs my-video/template.html --out video.mp4          # silent first; --sfx adds effects
python skills/anti-slop-design-system/scripts/audit_video.py video.mp4 --safe-zone video.safe-zone.json --sheet sheet.png

# 6. In CI: print findings as GitHub pull-request annotations
python skills/anti-slop-design-system/scripts/audit_ui.py --format github src/
python skills/anti-slop-design-system/scripts/audit_slides.py --doc --format github docs/
```

Both auditors take `--format {text,json,github}`; `--json` still works as an alias.

<details>
<summary>Repository layout and included skill modules</summary>

```text
anti-slop-skills/
├── .claude-plugin/marketplace.json      # Claude Code plugin marketplace manifest
├── .github/workflows/                   # CI (Ubuntu + Windows, Python 3.8-3.13) and release bundles
├── assets/                              # README visual banner and 8-register specimen
├── bench/                               # Accuracy benchmark: corpora, labels, run_bench.py, RESULTS.md
├── examples/
│   ├── web-unslop/                      # EmberAI before/after + DESIGN.md + 1440/390 renders
│   ├── pptx-anti-slop/                  # before-slop.pptx vs after-antislop.pptx + PNGs
│   └── copy-lint/                       # before-copy.md vs after-copy.md
├── scripts/
│   ├── check_all.py                     # Runs every CI gate locally
│   ├── sync_shared.py                   # Keeps shared rules & audit_slides.py identical
│   └── package_skills.py                # Builds .skill and .zip bundles into dist/
├── skills/
│   ├── anti-slop-design-system/         # SKILL.md, references/00..10 + evidence-map, config/, scripts/ (video/ runtime)
│   └── pptx-anti-slop/                  # SKILL.md, LICENSE.txt, config/, scripts/office/
├── tests/                               # Titles, v1.1 rules, UI/scaffold, pptx end-to-end, video, Vale parity
├── CHANGELOG.md
└── CONTRIBUTING.md
```

</details>

---

## Dependencies and Security

- **Zero-network Python stdlib core:** `audit_ui.py`, `audit_slides.py`, `audit_video.py` (plus the ffmpeg program), `scaffold_design.py`, `make_doc_template.py`, `sync_shared.py`, and `tests/` use the **Python 3.8+ standard library only**, make zero network calls, and emit zero telemetry. CI runs them on Ubuntu and Windows from Python 3.8 to 3.13.
- **Optional external tools:** `python-pptx`, `Pillow`, `defusedxml`, `lxml` for `pptx-anti-slop` XML utilities (`validate.py` needs Python 3.10+); `LibreOffice` + `Poppler` for PPTX rendering and `pdffonts`; `Vale 3.x` (CI checks that Vale and `audit_slides.py` report the same hits); `Playwright` for browser screenshots; Node 22+, Chrome or Chromium, and ffmpeg for video (`render_video.mjs` uses no npm packages; `sfx.py` needs NumPy).
- **Benchmark only:** `bench/` reads its corpora from local files. The build scripts that fetched them from arXiv, Wikipedia, and Hugging Face are kept for reproducibility and are never run by the skills.

### Run Self-Audit & Regression Suites

```bash
python scripts/check_all.py
```

It runs ruff (when installed), the shared-file sync check, every test suite, the Vale parity test (when Vale is installed), the benchmark thresholds, and the README self-audit. See [`CONTRIBUTING.md`](CONTRIBUTING.md) before adding or changing a rule.

---

## License and Upstream Credits

Code, CLI utilities, and packaging are released under the **Apache License 2.0** ([`LICENSE`](LICENSE)). Full upstream notices and per-module attributions live in [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md):

- **Anthropic `skills/pptx`** ([Apache-2.0](skills/pptx-anti-slop/LICENSE.txt)): base OOXML validators, XSD schemas, and `pptxgenjs` engineering notes adapted into `pptx-anti-slop`.
- **Damir Sokolovsky (`heydamir/unslop`)** (CC BY 4.0): 9-pass UI cleanup workflow, triage rules, and symptom taxonomy adapted in `07-unslop-ui.md` and UI copy rules.
- **Erich Owens (`typography-expert`) & Wondel.ai (`web-typography`)** (MIT): contextual register system, retired default font list, and real-size tests in `06-typography.md`.
- **`VoltAgent/awesome-design-md`**: structural inspiration for `DESIGN.md` token contracts.
- **`Tejashmakwana/motionmaxxing`** (Apache-2.0): published frame-by-frame motion measurements and the video slop list behind `10-motion-video.md` §3-4; cited, no code copied.
- **Benchmark data** in `bench/`: SciDuet slide titles (Apache-2.0), arXiv abstract metadata (CC0 1.0), and Indonesian Wikipedia text (CC BY-SA 3.0/4.0, that file only); see `bench/prose/DATA-LICENSES.md`.
