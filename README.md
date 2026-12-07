<div align="center">

<img src="assets/hero-banner.png" alt="anti-slop-skills: Deterministic UI, prose, and PowerPoint gates for coding agents" width="100%" />

# anti-slop-skills

**First bilingual (English + Indonesian EYD V) deterministic anti-AI-slop design & QA suite across 5 mediums.**

[![skills.sh](https://img.shields.io/badge/skills.sh-npx%20skills%20add-111827?style=flat-square)](https://skills.sh)
[![GitHub stars](https://img.shields.io/github/stars/NathanKazen/anti-slop-skills?style=flat-square&color=0072B2)](https://github.com/NathanKazen/anti-slop-skills/stargazers)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-B43C0F?style=flat-square)](LICENSE)
[![Python 3.8+ Stdlib](https://img.shields.io/badge/Python-3.8%2B%20stdlib-067647?style=flat-square)](#dependencies-and-security)
[![CI](https://img.shields.io/github/actions/workflow/status/NathanKazen/anti-slop-skills/ci.yml?style=flat-square&label=CI%20self-audit)](https://github.com/NathanKazen/anti-slop-skills/actions/workflows/ci.yml)

[What Is New](#about-key-innovations-and-differentiators) · [Quick Install](#install-in-10-seconds) · [Try in 30 Seconds](#try-it-in-30-seconds) · [Before vs. After](#proof-before-vs-after) · [Bilingual EN + ID](#bilingual-engine-english--indonesian-eyd-v) · [CLI Reference](#cli-reference)

</div>

---

Most anti-slop agent skills cover a single medium in English and rely on prompt advice that coding agents forget under long contexts. `anti-slop-skills` pairs cognitive and editorial research with **zero-dependency Python gates** (`audit_ui.py`, `audit_slides.py`, `scaffold_design.py`, OOXML `validate.py`, and `render_slides.py`) that enforce visual, structural, and linguistic discipline across **both English and Indonesian (EYD V)**.

## About: Key Innovations and Differentiators

| Innovation | How Other Skills Work | What `anti-slop-skills` Introduces |
|---|---|---|
| **Deterministic Code & Deck Gates** | Soft Markdown style prompts that models ignore once context grows | Zero-dependency Python scanners exit `1` on `Inter`/retired defaults, purple gradients, off-4px Tailwind spacing, sentence slide titles, subtitle kickers, orphan metrics, and > 110-word slides |
| **Native English + Indonesian (EYD V) Engine** | English-only wordlists (`humanizer`, `impeccable`) that miss Indonesian prose and title rules | Single YAML rule source (`config/AntiSlop/*.yml`) shared with Vale 3.x catching EN + ID rhetorical slop, plus automatic **EYD V** title capitalization and Indonesian long-word wrap tests |
| **5 Mediums Under Strict Domain Boundaries** | Single-domain tools (web CSS only, prose only, or HTML-only slides) | Unifies `Web UI`, `App UX`, `Editable .pptx`, `Journal Figures`, and `Diataxis Docs` on one 7-pillar research core (`00`) without mixing web cards onto paper figures or slides |
| **Editable `.pptx` + `pdffonts` + WCAG Math** | HTML-only decks that cannot open in PowerPoint, or blind CSS hexes | Builds editable `.pptx` with Okabe-Ito native charts, validates OOXML XSD schemas, flags silent LibreOffice/PowerPoint font substitutions, and computes Light/Dark WCAG ratios mathematically across 8 registers |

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
| **1. Research Core** | `references/00` to `07` | Cognitive Load Theory (Sweller), Multimedia Learning (Mayer), Graphical Perception (Tufte, Cleveland & McGill), Information Foraging (NN/g), SciDuet 1,869-slide title stats, Gopen-Swan/Minto/Toulmin, Diataxis |
| **2. Scaffolding** | `scaffold_design.py` | Generates WCAG-checked Light & Dark `DESIGN.md` token contracts and CSS variables from 8 curated typography/palette registers |
| **3. Deterministic Gates** | `audit_ui.py`, `audit_slides.py`, `config/AntiSlop/*.yml` | Scans HTML/CSS/JSX/Dart, `.pptx`, Marp `.md`, Beamer `.tex`, and prose against 11 bilingual EN/ID rules plus structural heuristics |
| **4. Visual & Skeptic QA** | `validate.py`, `render_slides.py`, Playwright | Validates OOXML XSD schemas, exports slide PNGs with `pdffonts` substitution warnings, checks 1440/390 overflow, and runs the 5-second Skeptic Pass |

---

## Proof: Before vs. After

### 1. Web UI Refactor (`examples/web-unslop/`)

`audit_ui.py` caught **14 errors and 35 warnings** on `before.html` (purple-indigo radial glow, gradient text, `Inter` 800 weight, `backdrop-blur` glass, off-grid `[22px]` spacing, `animate-pulse`, emojis, and hype copy). Refactoring with a `warm-editorial` `DESIGN.md` contract brought `after.html` to **0 errors and 0 warnings**.

| Before (`audit_ui.py`: 14 error, 35 warning, FAILED) | After (`audit_ui.py`: 0 error, 0 warning, PASSED) |
|---|---|
| ![Before: AI-slop landing page with purple gradients and emojis](examples/web-unslop/before-1440.png) | ![After: warm editorial layout with real invoice artifact and tabular numerals](examples/web-unslop/after-1440.png) |

<details>
<summary>Mobile responsive output (390 px) and exact audit_ui.py log</summary>

Mobile check (`after-390.png`): zero horizontal overflow, legible 16 px+ body copy, aligned monospace invoice lines.

![Mobile 390px clean view](examples/web-unslop/after-390.png)

<!-- vale off -->
```text
$ python skills/anti-slop-design-system/scripts/audit_ui.py examples/web-unslop/before.html
  WARNING L9    typography UI-FONT-DEFAULT       Retired AI-default font imported (family=Inter).
  ERROR   L15   visual     UI-GRADIENT-SLOP      Purple/pink or neon AI-slop gradient detected (#f0abfc).
  ERROR   L16   visual     UI-TEXT-GRADIENT      Gradient text detected. Use solid high-contrast text color.
  WARNING L22   visual     UI-GLOW-SLOP          Colored neon glow shadow (rgba(139, 92, 246, 0.6)).
  WARNING L27   visual     UI-GLASS-SLOP         Glassmorphism blur detected.
  WARNING L49   spacing    UI-SPACING-ARBITRARY  Off-grid spacing (mt-[22px], px-[26px], py-[13px]).
  WARNING L69   motion     UI-MOTION-SLOP        Decorative/looping motion tell (animate-pulse).
  ERROR   L72   copy       PHRASE                AntiSlop.InflatedFuzz: Empty hype word ('Supercharge').
  WARNING L92   copy       UI-SOCIAL-PROOF       Unverified generic social proof ('Loved by 10,000+ teams').
Summary: 14 error, 35 warning, 1 info. Gate: FAILED

$ python skills/anti-slop-design-system/scripts/audit_ui.py examples/web-unslop/DESIGN.md examples/web-unslop/after.html
Summary: 0 error, 0 warning, 0 info. Gate: PASSED
```
<!-- vale on -->

</details>

---

### 2. Editable PowerPoint `.pptx` Deck (`examples/pptx-anti-slop/`)

`audit_slides.py` flagged **12 errors and 14 warnings** on `before-slop.pptx` (cream `#F5F5DC` background, narrative-sentence title, false-contrast subtitle kicker, 5-emoji bullet wall, orphan `97.1%` metric, missing speaker notes). Rebuilding with `pptx-anti-slop` produced a native Okabe-Ito bar chart, 2 crisp labeled blocks, and full 130 wpm speaker notes passing `validate.py`, `audit_slides.py`, and `render_slides.py`.

| Before (`audit_slides.py`: 12 error, 14 warning, FAILED) | After (`audit_slides.py` + `validate.py`: 0 error, 0 warning, PASSED) |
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
| Before (`10 error, 8 warning, FAILED`) | After (`0 error, 0 warning, PASSED`) |
|---|---|
| **"Exploring the World of Automated Security Auditing."** *In today's fast-paced digital landscape, it is important to note that automated auditing plays a crucial role. Our platform is not just an ordinary scanner, it is a holistic, cutting-edge ecosystem that seamlessly unlocks full potential. Notably, it is fast, secure, and scalable. 97.1% accuracy! Click here to learn more!* | **"Automated HTTP Security Header Auditing."** Gateway checks verify 14 response headers across staging routes before every deployment. Tripled Q3 traffic pushed p95 proxy latency past 2.0 s, cutting checkout completion by 18%. Moving checks out-of-band drops inline overhead to 0.4 ms per request (95% CI 0.3-0.5 ms, n = 5,000) with 97.1% precision (+3.7 pts over regex, n = 1,200). |
<!-- vale on -->

---

## Eight Curated Registers

Instead of defaulting to gray templates and `Inter`, `scaffold_design.py` builds mathematically checked Light/Dark `DESIGN.md` contracts matched to domain, medium, and PPTX system fallbacks:

![8 curated typography and color registers with WCAG contrast verification](assets/registers-specimen.png)

---

## Bilingual Engine: English + Indonesian (EYD V)

Unlike English-only prompt suites, `anti-slop-skills` treats **English and Indonesian as first-class targets** across every layer:

| Layer | English Behavior | Indonesian Behavior |
|---|---|---|
| **Rhetorical & Copy Rules** (`config/AntiSlop/*.yml`) | Flags `In today's fast-paced`, `not just X, but Y`, `seamless`, `supercharge`, `Click here`, `Welcome back!` | Flags `Di era transformasi digital`, `bukan sekadar X melainkan Y`, `komprehensif`, `holistik`, `mulus`, `menyelami`, `Klik di sini` |
| **Slide Title & Subtitle Gate** (`audit_slides.py`) | Enforces 2-6 word headline phrases; rejects narrative clauses and summary kickers | Adds automatic **EYD V** capitalization checks (keeps non-initial `di`, `ke`, `dari`, `dan`, `yang`, `untuk` lowercase) and Indonesian predicate/clause detection |
| **Typography & Locale Rules** (`06-typography.md`, `scaffold_design.py`) | Tests `en-US` numerals (`1,200.5`) and tabular column alignment | Tests agglutinative Indonesian words (`pertanggungjawabannya`, `ketidakberhasilan`) at mobile widths and `id-ID` decimal formatting (`1.200,5`) |

<!-- vale off -->
```text
PASS (EYD V):  "Legalitas Hacking di Indonesia" | "Latensi Enkripsi AES-GCM vs. AES-CBC"
WARN (CASE):   "Legalitas Hacking Di Indonesia" -> lowercase function word 'Di'
ERR  (CLAUSE): "AES-GCM mengenkripsi 1 MB dalam 38 ms" -> narrative sentence in title slot
ERR  (ID-SLOP): "Bukan sekadar sistem, melainkan solusi komprehensif di era digital." -> FalseContrast + InflatedFuzz + ThroatClearing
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

---

## CLI Reference

```bash
# 1. Scaffold a DESIGN.md contract or CSS variables
python skills/anti-slop-design-system/scripts/scaffold_design.py --list
python skills/anti-slop-design-system/scripts/scaffold_design.py \
  --register warm-editorial --product "EmberAI" --out DESIGN.md

# 2. Audit Web/App UI code and DESIGN.md contrast ratios
python skills/anti-slop-design-system/scripts/audit_ui.py DESIGN.md src/

# 3. Audit prose docs or slide decks (.pptx, Marp .md, Beamer .tex)
python skills/anti-slop-design-system/scripts/audit_slides.py --doc README.md
python skills/pptx-anti-slop/scripts/audit_slides.py deck.pptx

# 4. Validate OOXML schema and render slides with font-substitution check
python skills/pptx-anti-slop/scripts/office/validate.py deck.pptx
python skills/pptx-anti-slop/scripts/render_slides.py deck.pptx --gray
```

<details>
<summary>Repository layout and included skill modules</summary>

```text
anti-slop-skills/
├── .claude-plugin/marketplace.json      # Claude Code plugin marketplace manifest
├── .github/workflows/                   # CI regression + release bundle workflows
├── assets/                              # README visual banner and 8-register specimen
├── examples/
│   ├── web-unslop/                      # EmberAI before/after + DESIGN.md + 1440/390 renders
│   ├── pptx-anti-slop/                  # before-slop.pptx vs after-antislop.pptx + PNGs
│   └── copy-lint/                       # before-copy.md vs after-copy.md
├── scripts/
│   ├── sync_shared.py                   # Keeps shared rules & audit_slides.py identical
│   └── package_skills.py                # Builds .skill and .zip bundles into dist/
├── skills/
│   ├── anti-slop-design-system/         # SKILL.md, references/00..07, config/, scripts/
│   └── pptx-anti-slop/                  # SKILL.md, LICENSE.txt, config/, scripts/office/
└── tests/                               # Regression suites (57 title tests + UI/scaffold suite)
```

</details>

---

## Dependencies and Security

- **Zero-network Python stdlib core:** `audit_ui.py`, `audit_slides.py`, `scaffold_design.py`, `sync_shared.py`, and `tests/` use **Python 3.8+ standard library only**, make zero network calls, and emit zero telemetry.
- **Optional external tools:** `python-pptx`, `Pillow`, `defusedxml`, `lxml` for `pptx-anti-slop` XML utilities; `LibreOffice` + `Poppler` for PPTX rendering and `pdffonts`; `Vale 3.x` (redundant fallback built into `audit_slides.py`); `Playwright` for browser screenshots.

### Run Self-Audit & Regression Suites

```bash
python scripts/sync_shared.py --check
python tests/test_titles.py skills/anti-slop-design-system
python tests/test_titles.py skills/pptx-anti-slop
python tests/test_ui_and_scaffold.py
python skills/anti-slop-design-system/scripts/audit_slides.py --doc README.md
```

---

## License and Upstream Credits

Code, CLI utilities, and packaging are released under the **Apache License 2.0** ([`LICENSE`](LICENSE)). Full upstream notices and per-module attributions live in [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md):

- **Anthropic `skills/pptx`** ([Apache-2.0](skills/pptx-anti-slop/LICENSE.txt)): base OOXML validators, XSD schemas, and `pptxgenjs` engineering notes adapted into `pptx-anti-slop`.
- **Damir Sokolovsky (`heydamir/unslop`)** (CC BY 4.0): 9-pass UI cleanup workflow, triage rules, and symptom taxonomy adapted in `07-unslop-ui.md` and UI copy rules.
- **Erich Owens (`typography-expert`) & Wondel.ai (`web-typography`)** (MIT): contextual register system, retired default font list, and real-size tests in `06-typography.md`.
- **`VoltAgent/awesome-design-md`**: structural inspiration for `DESIGN.md` token contracts.
