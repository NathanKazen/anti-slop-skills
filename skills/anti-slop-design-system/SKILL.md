---
name: anti-slop-design-system
description: >-
  Anti-AI-slop standard AND deterministic gate for visual design, UI code, slides, figures,
  formal documents, explainer video, and technical documentation (English and Indonesian, including
  EYD V). One visual direction (palette, type, motif, illustration) carries across web, app, slides,
  Word documents, and video through one token file. Use for landing pages, web or mobile apps (React, Next.js,
  Tailwind, Flutter, React Native), slide decks (.pptx, Marp, Slidev, Beamer), thesis/seminar
  defenses, scientific posters, journal figures and diagrams (Matplotlib, TikZ, draw.io), Word
  reports, proposals, official letters and naskah dinas (ANRI 5/2021), skripsi templates,
  learning modules, SOPs, READMEs, and motion graphics or short-form video (Reels, TikTok, Shorts,
  course openings) rendered from HTML. Ships zero-dependency Python gates and generators
  (audit_ui.py, audit_slides.py, audit_video.py, scaffold_design.py, make_doc_template.py), a
  seekable video runtime with a parallel Chrome renderer, plus Vale YAML rules.
  Triggers: design, redesign, unslop, audit UI, create slides, paper figures, Word template,
  README, DESIGN.md, explainer video, animation, motion graphics, desain web, slide sidang, grafik
  jurnal, laporan, surat dinas, templat dokumen, modul belajar, video animasi, video pendek.
---

# Anti-Slop Design System

Every artifact passes through two channels. The **visual channel** checks layout, spacing, color contrast, contextual typography, and actual rendered pixels. The **information channel** checks argument order, prose cohesion, numerical comparators, and reader cognitive load. Clean pixels wrapping vague claims still fail, and sharp ideas clipped off-screen fail too.

The research basis behind every rule lives in `references/00-cognitive-editorial-core.md` (seven empirical pillars). This file contains the operating modes, domain router, deterministic CLI gates, and hand-off contract.

## 0. Modes and Local Tools

Invoke a focused mode when the task does not need a full build from scratch:

| Mode | When to use | Primary actions |
|---|---|---|
| `audit` | Review existing UI code, `DESIGN.md`, copy, slides, or a rendered video | Run `audit_ui.py` / `audit_slides.py` / `audit_video.py` + Skeptic Reader Pass; report line-numbered findings (read-only) |
| `unslop` | Fix an existing vibecoded landing page or app UI | Triage (`07` §2), write 5-line direction, execute 9 passes (`07` §4), re-verify with `audit_ui.py` + Playwright |
| `scaffold` | Start a new web or app UI, deck, or document without falling into gray + Inter defaults | Run `scaffold_design.py --register <name>` for a WCAG-verified `DESIGN.md`, CSS tokens, or `--format tokens` for the cross-media token file (`08` §3) |
| `build` | Create a new deck, site, app, journal figure, docs page, or video | Full 4-stage workflow below (Frame -> Copy & Gate -> Contract Build -> Two-Channel QA) |
| `lint-copy` | Tighten prose, microcopy, READMEs, or slide copy | Trim 20-30% non-informative words (`00` §4), then gate with `audit_slides.py --doc` and Vale |

`SKILL_DIR` is the directory containing this file. All commands below run relative to `$SKILL_DIR` with zero required external Python packages:

| Tool | Purpose | Check | Fallback |
|---|---|---|---|
| Python 3.8+ | `audit_ui.py`, `audit_slides.py`, `scaffold_design.py`, `make_doc_template.py` (stdlib only) | `python --version` | Required for deterministic gates |
| Vale 3.x (optional) | Lint bilingual slop phrases from `config/AntiSlop/` | `vale --version` | `audit_slides.py --doc` and `audit_ui.py` read the exact same `config/AntiSlop/*.yml` rules |
| LibreOffice + Poppler | Render PPTX/PDF to PNG and verify embedded fonts | `soffice --version`, `pdftoppm -v` | Use `pptx-anti-slop/scripts/render_slides.py`; report if visual deck QA was skipped |
| Playwright (MCP or CLI) | Capture desktop (1440x900) and mobile (390x844) renders | `npx playwright --version` | Use available browser tool or report unverified viewports honestly |
| Node 22+, Chrome or Chromium, ffmpeg | Video: `scripts/video/render_video.mjs` renders frames, `audit_video.py` checks the MP4 (no npm or Python packages) | `node --version`, `ffmpeg -version` | Without them, deliver stills from a browser tool and say the video was not rendered |

Never claim a channel was verified unless you actually ran it and inspected the output.

## 1. Context Routing

Always read `references/00-cognitive-editorial-core.md`. Read `references/06-typography.md` whenever an artifact requires font selection. Read `references/07-unslop-ui.md` for web and app UI audits, unslopping, and final pre-handoff sweeps. Read `references/08-visual-direction.md` for every artifact people look at (web, app, slides, documents, posters): it turns one direction into backgrounds, motifs, illustration, and photography per medium. Read `references/evidence-map.md` before calling a rule research-backed in a report or a reply. Then load **one** primary domain module:

| Domain | Request signals | Primary module |
|---|---|---|
| Web | landing page, product site, portal, web dashboard, pricing page | `references/01-web-design.md` |
| App UI/UX | mobile app, Flutter, React Native, task-oriented web app, forms, states, onboarding | `references/02-app-ui-ux.md` |
| Presentation | slide deck, `.pptx`, thesis/dissertation defense, seminar, conference talk, poster | `references/03-academic-presentation.md` |
| Journal Graphics | paper figure, benchmark plot, TikZ, Matplotlib, architecture diagram, PRISMA, CONSORT | `references/04-journal-graphics.md` |
| Docs & Learning | learning module, LMS, training material, SOP, playbook, README, system docs | `references/05-docs-learning.md` |
| Formal Documents | Word/PDF report, proposal, official letter, naskah dinas, memo, skripsi or tesis template | `references/09-formal-documents.md` |
| Motion & Video | explainer video, animation, motion graphics, Reels/TikTok/Shorts, course or module opening, animated diagram | `references/10-motion-video.md` |

Routing rules:
1. **Route by consumption medium, not noun.** A chart projected during a defense follows `03`. The same chart in a journal manuscript follows `04`. A web dashboard chart follows `01`.
2. **Borrow secondary modules only for sub-artifacts.** A chart inside a slide takes chart encoding and direct-annotation rules from `04`, while font sizes, contrast, and layout stay on `03`.
3. **Never mix domain idioms.** Web cards do not belong on paper figures; web animations do not belong on conference slides; slide layouts do not belong in video (`10` §4).
4. **Precedence:** explicit user constraints and mandatory institutional templates (university, IEEE/ACM, brand guidelines) > `00` for information quality > domain module for visual rules > aesthetic preference.
5. **Proportionality.** Small edits (one label, one color) skip long framing; gate the modified text and re-render the affected view.
6. **Honest triage on existing work (`07` §2).** Heavy slop: run all 9 passes. Light slop: fix only audit findings and preserve working layout/palette. Clean work: state that plainly and suggest at most three concrete improvements.

If the user has an active personal voice skill, sentence texture follows that skill while structure, blocklist, and visual gates remain governed by this skill.

## 1A. Companion Skills & MCP Delegation

This skill owns the information contract, copy gate, and final QA. Visual construction may delegate to installed companion tools (`unslop`, `ui-ux-pro-max`, `frontend-design`, `impeccable`, `pptx-anti-slop`, `tikz-academic`, `scientific-visualization`, `typography-expert`, `canvas-design`, `algorithmic-art`, `shadcn` MCP, `drawio` MCP, `playwright` MCP):

| Context | Stage 3 Companion | Stage 4 Verification |
|---|---|---|
| Web and app | `scaffold_design.py` for `DESIGN.md`; `unslop` / `frontend-design` / `impeccable` / `ui-ux-pro-max` / `shadcn` MCP (one aesthetic lead per artifact; reject default purple gradients or retired fonts from `06` §8) | `audit_ui.py` + Playwright 1440x900 and 390x844 |
| PPTX and posters | `scaffold_design.py --format tokens`, then `pptx-anti-slop` `kit.js` with those tokens (preferred over built-in `pptx` whenever available), `scientific-slides`, `pptx-posters`, `latex-posters` | `audit_slides.py` + `validate.py` + `render_slides.py` PNGs + font report |
| Word and PDF documents | `make_doc_template.py` from the same tokens, then `docx` skill, python-docx, docx-js, or Pandoc `--reference-doc` | `validate.py`, `soffice --convert-to pdf` + page PNGs, `pdffonts`, Word accessibility checker |
| Journal figures & diagrams | `tikz-academic`, `scientific-visualization`, `drawio` MCP | `pdftoppm -r 150`, `pdffonts`, `-gray` grayscale check |
| Motion & video | `scripts/video/` runtime + `render_video.mjs` (default, zero npm); HyperFrames or Remotion only when the team already uses them and the license fits (`10` §8) | `render_video.mjs` safe-zone report + `audit_video.py --sheet` + stills opened one by one |
| Typography selection | `typography-expert` for extended catalog; cross-check against `06` §8 retired defaults | `render_slides.py`, `pdffonts`, `document.fonts.check()` |

Skip unavailable companions cleanly and record skipped tools in the hand-off block.

## 2. Mandatory 4-Stage Workflow

Do not write UI code, PPTX generators, or TikZ before Stage 1 and Stage 2 pass. Fixing a structural message error after rendering forces ten slides or three screens of rework.

### Stage 1: Frame & Typography Register

Write this frame in chat for large artifacts (or in working notes for small edits):

```text
DOMAIN       : <web | app | presentation | journal figure | docs | formal document | video>; modules: 00 + 0X (+ secondary: ...)
AUDIENCE     : <who; prior knowledge; viewing medium: 13" laptop, lit projector room, 2-col print>
GOAL         : After viewing this, <audience> <understands / trusts / executes> <specific outcome>.
PAGE SCOPE   : (web/app) <each non-overview route -> 1 primary goal -> required elements only; overview dashboard excepted>
STRUCTURE    : <SCQA | slide-by-slide headline + labeled blocks | task flow | Diataxis page type>
DATA SHAPE   : <raw data> -> <visual form> because <encoding reason>
TYPOGRAPHY   : register <name>; medium <...>; heading / body / mono <...> because <...>; rejected: <defaults>
DIRECTION    : character <2-3 concrete words>; world <place or material>; moment <1-2 rich areas>; signature <1 detail>; motif <08 §5>
OMITTED      : <deliberately excluded elements and why>
```

For video, add `FORMAT`, `SOUND`, `HOOK`, and `BEATS` (`10` §1); silent-first is the default. Write `DIRECTION` for every visual medium, slides, documents, and video included (`08` §2); under a mandatory template it applies to the content moments only. For multi-page web or app portals, complete `PAGE SCOPE` per route before writing layout code (`01` §4.0). Except for an overview dashboard aggregating multi-signal summaries, assign one primary objective to each page and render only the components strictly required for that objective (for example, a lesson slide page needs only the slide viewer, explanation, and basic unit navigation).

### Stage 2: Write Plain Copy, Trim 20-30%, and Run Deterministic Gates

1. Draft all text first in a plain file (`copy.md`, `slides.md`, or `notes.md`). For UI apps, mirror every visible JSX/Dart/HTML label, headline, CTA, and error string into `copy.md`.
2. Cut 20-30% of words that carry zero new information (`00` §4). Record before/after word counts.
3. Run deterministic gates:

```bash
# Optional Vale check (skip if Vale is not installed)
vale --config "$SKILL_DIR/config/.vale.ini" copy.md

# Prose / docs / slides gate (English + Indonesian EYD V)
python "$SKILL_DIR/scripts/audit_slides.py" --doc copy.md
python "$SKILL_DIR/scripts/audit_slides.py" deck.pptx

# Web/App contract and UI code gate
python "$SKILL_DIR/scripts/scaffold_design.py" --register technical-precision --product "<Name>" --out DESIGN.md
python "$SKILL_DIR/scripts/audit_ui.py" DESIGN.md src/
```

Rule tiers, measured in the repository's `bench/RESULTS.md`:

| Tier | Examples | Level |
|---|---|---|
| Hype idioms and rhetorical templates | `delve into`, `game-changer`, `lanskap digital`, `not just a tool, but`, `bukan sekadar` | ERROR |
| Words LLMs over-use that also carry a real meaning | `comprehensive`, `crucial`, `pivotal`, `komprehensif`, `krusial` | WARNING; 3+ in one paragraph is an ERROR (`SlopDensity`) |
| Additive correlatives | `not only X but also Y`, `bukan hanya X, melainkan juga Y` | WARNING |
| EYD V spelling in Indonesian text | `dimana`, `di lakukan`, `antar lembaga`, `Rp. 5.000`, `10 %` | WARNING (`EYD`) |

- **0 ERRORs required** before proceeding to Stage 3 (exit code 1 blocks hand-off).
- Fix every **WARNING** or document a one-line technical justification in `REMAINING`.
- Silence verified false positives (such as `robust regression` or valid narrative body paragraphs) inline using `<!-- vale AntiSlop.ContextualFuzz = NO -->` ... `<!-- vale AntiSlop.ContextualFuzz = YES -->`, `<!-- audit: title-ok -->`, or `<!-- audit: ui-ok -->`, and list each exception in the report. Quoted Indonesian text that must keep its original spelling (a law title, a citation) takes `<!-- vale AntiSlop.EYD = NO -->` ... `<!-- vale AntiSlop.EYD = YES -->`.

### Stage 3: Contract-Based Visual Execution

| Domain | Required Contract | Render Stack |
|---|---|---|
| Web / App | Verified `DESIGN.md` at project root (`audit_ui.py DESIGN.md` passes); code consumes tokens only | React/Next.js + Tailwind CSS, HTML + CSS vars, Flutter, React Native |
| Slides / Posters | Headline phrase titles, zero subtitle lines, word budget passed Stage 2, embedded speaker notes | `pptx-anti-slop` (PptxGenJS / python-pptx), Marp, Beamer (`03` §8) |
| Figures / Diagrams | Target journal column width, matching manuscript font, Okabe-Ito palette | Matplotlib/Seaborn, TikZ, draw.io (`04` §7) -> vector PDF/SVG |
| Docs | Explicit Diataxis page label (`05` §1) | Markdown or static docs site |
| Formal documents | Governing regulation or guide named; styles for every heading, caption, and list (`09` §1) | `make_doc_template.py` -> Word, python-docx, docx-js, Pandoc |
| Video | Beat table, on-screen copy passed Stage 2, one `DUR` array, page exports `DURATION` and stateless `seek(t)` (`10` §8) | `scripts/video/template.html` + `runtime.js` -> `render_video.mjs` -> MP4 (H.264, yuv420p) |

### Stage 4: Two-Channel Verification

**A. Visual Channel (Inspect rendered pixels, never judge source code alone):**

| Artifact | Render Command | Inspect For |
|---|---|---|
| Web / App | `audit_ui.py` + Playwright 1440x900 & 390x844 full-page screenshots | Overflow, clipped text, horizontal scroll on 390 px, contrast, density, all UI states |
| PPTX | `pptx-anti-slop/scripts/render_slides.py deck.pptx` | Clipped/shrunk text, arrow collisions, margin leaks, chart labels < 18 pt, font substitution warnings |
| Figures | Compile PDF -> `pdftoppm -png -r 150 fig.pdf render/fig` & `pdffonts fig.pdf` | Embedded fonts (`emb = yes`), readability at print column width, grayscale distinction (`-gray`) |
| Docs | Markdown/HTML preview | Heading hierarchy, single callouts, runnable code snippets |
| Word / PDF documents | `soffice --headless --convert-to pdf` -> `pdftoppm -png -r 60` + `pdffonts` | Margins and paper per regulation, caption placement, table rules, header/footer fields, font embedding |
| Video | `render_video.mjs --stills` first, then the full render; `audit_video.py video.mp4 --safe-zone video.safe-zone.json --sheet sheet.png` | Text outside the safe zone, unreadable text at 360 px width, dead frames, end hold, template rhythm on the contact sheet, slop tells (`10` §4) |

Open every rendered PNG and log exact defects with locations (e.g., `"slide 4: y-axis label clipped"`).

**B. Cognitive Channel: Skeptic Reader Pass (`00` §7):**
Act as a skeptical first-time reader or examiner with zero project context:
1. **5-second message:** What primary claim lands in the first 5 seconds? Does it match `GOAL`?
2. **Re-read traps:** Which sentence or visual forces a second read, and where?
3. **Decorative/AI tells:** What looks ornamental or machine-generated (`00` §2, `07` §5, `10` §4)? Does the visual direction survive a topic swap (`08` §10)? For video: what lands in the first 3 seconds with the sound off?
4. **Examiner / buyer objection:** What is the sharpest first question they will ask, and which slide/section answers it?

**C. Paraphrase Pass (the gates are a lexical floor).** Regex rules catch known phrases; on the repository's frozen set of paraphrased slop they flag only a small fraction (`bench/RESULTS.md`). Read every headline, lead sentence, and CTA once more and ask:
1. **Checkable fact:** does the sentence carry a number, name, unit, mechanism, or code identifier? If not, add one or cut the sentence.
2. **Swap test:** would the sentence stay true if the product, method, or institution name were swapped for a competitor's? If yes, it is template filler.
3. **Describe, not evaluate:** does it report what happens, or only praise it (sets standards, opens chapters, brings fresh air)? Replace praise with the observed behavior.
4. **Indonesian and English alike:** apply the same three questions to both languages; paraphrased slop crosses languages easily.

Run at most **3 fix-and-verify loops**. If defects remain after loop 3, disclose them transparently at hand-off.

## 3. Hand-off Format

```text
OUTPUT     : <files / URL / components built>
GATES      : audit_ui <e> error, <w> warning | audit_slides <e> error, <w> warning | audit_video <e> error, <w> warning | vale <status>
RENDER     : <viewports / slides / pages inspected; any skipped checks + reason>
SKEPTIC    : 5s message = "<...>"; fixed: <...>
TRIM       : <words before> -> <words after> (<percent>)
COMPANIONS : <skills/MCPs invoked; skipped tools + reason>
REMAINING  : <warnings kept with 1-line reason; inline suppressions>
```

## 4. Core Prohibitions (Non-Negotiable)

<!-- vale off -->
- Throat-clearing openings, rhetorical false contrasts ("not just X, but Y"), and hype idioms (`game-changer`, `delve into`, `lanskap digital`). Words with a real technical sense (`comprehensive`, `crucial`, `komprehensif`) stay only when the sentence makes that sense checkable. State mechanisms, units, and behaviors.
- Forced rule-of-three layouts or adjective triplets. Let count follow data.
- Card-itis: wrapping every section in bordered boxes. Group with spacing and typographic hierarchy.
- Multi-goal sub-pages (`01` §4.0): cramming stats tiles, side promos, or competing toolbars onto focused pages. Except for an overview dashboard, keep one goal per page and render only the components needed to fulfill it.
- Orphan metrics without a comparator (baseline, period, threshold, or `n`).
- Disconnected bullet lists for cause-and-effect chains. Use transitional prose or flow diagrams.
- Narrative-sentence slide titles or summary subtitle kickers between title and content (`03` §2). Titles are 2-6 word headline phrases; explanatory sentences live inside content blocks or speaker notes.
- Separate legends for <= 3 chart series, multi-segment pie/donut charts, 3D effects, heavy gridlines.
- Unmotivated purple-pink or neon gradients, gradient text, glowing cards, and decorative icons next to headings.
- Obvious or exclamation-heavy microcopy ("Click here", "Use the form below", "Welcome back! 👋").
- Emoji icons, extra-bold 800-900 heading defaults, and looping motion (`animate-pulse`, `hover:scale`) on static UI (`07` §5).
- In video: page chrome (corner labels, `02 / 05` counters, progress bars), letter-by-letter typed headlines, a fade at every cut, dead frames, and claiming the sound was checked when it was only measured (`10` §4, §7).
<!-- vale on -->

## 5. Skill Boundaries

- Do not invoke for headless backend code, database migrations, or CI scripts with no human-facing output.
- Mandatory institutional, university, or journal style guides override aesthetic defaults (Rule 4); log overrides in `REMAINING`.
- Heuristic overrides (`<!-- audit: title-ok -->`, `<!-- audit: subtitle-ok -->`, `<!-- audit: ui-ok -->`, or `[audit:title-ok]` in PPTX notes) require a 1-line reason at hand-off.
- Phrase titles are a house style, not a research finding (`00` §1.5). When a user or venue asks for assertion-evidence slides (full-sentence headlines), run `audit_slides.py --title-style assertion` instead of overriding every slide.
- In CI, add `--format github` to `audit_ui.py` or `audit_slides.py` so findings appear as pull-request annotations.
