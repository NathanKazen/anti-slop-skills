# 01 · Web: Landing Pages, Product Sites, Portals & Dashboards

Read after `00` for artifacts consumed in a browser as standalone sites or dashboards. For task-centric interactive web apps (forms, multi-step flows, CRUD), use `02` as primary and pull the `DESIGN.md` contract from this file.

## Contents

1. Web execution sequence
2. Visual contract `DESIGN.md` (template + generator)
3. Open-source stack and local fallbacks
4. Page patterns: landing page, portal, dashboard
5. Layout, typography, color, and motion rules
6. Web copy and microcopy
7. Accessibility and responsiveness
8. Visual verification (Playwright + `audit_ui.py`) and checklist

---

## 1. Web Execution Sequence

1. Write the Stage 1 frame (`SKILL.md`). For multi-page sites and portals, define each page's single primary goal and required elements first (§4.0). For landing pages, express `STRUCTURE` as the visitor's decision questions: *What is it? Who is it for? What proves it? What does it cost? What is the first step?*
2. Check for `DESIGN.md` at project root. If missing, scaffold one from a register (`python "$SKILL_DIR/scripts/scaffold_design.py" --register <name> --product "<Name>" --out DESIGN.md`) or build from §2 with WCAG-verified brand colors.
3. Draft UI copy in `copy.md` and run `audit_slides.py --doc copy.md`.
4. Build components reading tokens exclusively from `DESIGN.md` (CSS variables, Tailwind theme tokens).
5. Gate UI code and contract with `python "$SKILL_DIR/scripts/audit_ui.py" DESIGN.md src/` and visually inspect rendered screenshots (§8).

## 2. Visual Contract `DESIGN.md`

Following open token-contract conventions (such as `VoltAgent/awesome-design-md`), `DESIGN.md` acts as the single contract read by both humans and coding agents before UI code is written. **UI code only references tokens defined in `DESIGN.md`; style updates start by editing `DESIGN.md`.**

Use `scripts/scaffold_design.py` to generate a register-tuned, mathematically verified contract, or start from this template (contrast ratios computed against respective Light/Dark backgrounds):

````markdown
# DESIGN.md - <Product Name>

> Visual contract. Components consume tokens from this file only. Edit this file before editing styles.

## 1. Product and Reading Context
- Product: <one sentence: what it does and for whom>
- Character: <2-3 concrete words; never clean/modern/sleek/minimal/premium> · World: <material or setting origin> (`07` §3)
- Moment: <1-2 areas carrying color/detail richness> · Signature: <1 consistent product detail>
- Page scope: <1 primary goal per non-overview page; keep only components required for that goal (overview dashboard excepted)>
- Primary visitor task: <verb + object>
- Viewing context: <office desktop | field phone | meeting projector>
- Language & numbers: <en-US: 1,200.5 | id-ID: 1.200,5>

## 2. Color Tokens (Role-Based)
| Token | Light | Dark | Role | Contrast (L / D) |
|---|---|---|---|---|
| --color-bg | #FFFFFF | #0F1115 | page background | - |
| --color-surface | #F5F6F8 | #171A21 | panel, drawer, code surface | - |
| --color-text | #14161A | #E8EAED | primary text | 18.1 / 15.7 |
| --color-text-muted | #5B6270 | #A3A9B5 | secondary text, captions | 6.1 / 8.0 |
| --color-border | #D9DDE3 | #2A2F3A | subtle divider (only when spacing is insufficient) | - |
| --color-border-strong | #868E99 | #6B7380 | input and control boundary | 3.3 / 4.0 |
| --color-brand | #1F5FBF | #7AA7FF | single primary action per view, links | 6.1 / 7.9 |
| --color-on-brand | #FFFFFF | #0F1115 | text over brand button | 6.1 / 7.9 |
| --color-danger | #B42318 | #FF8A80 | error, destructive action | 6.6 / 8.3 |
| --color-success | #067647 | #5DD39E | success state | 5.7 / 10.2 |
| --color-warning | #8A5A00 | #F5B94A | warning state | 5.9 / 10.7 |

Color rules:
- No gradients unless defined here with an explicit brand justification.
- Semantic colors are reserved for status, never ornament.
- Never convey status by color alone; include text or an icon.

## 3. Typography
- Register: <register from 06 §4>
- Families: heading <font> / body <font> (+ mono <font> for code/tables). Max 2 families + 1 mono (`06` §2).
- Fallback: `<font>, system-ui, sans-serif`
- Scale (1.25 ratio, 16 px base): 12 · 14 · 16 · 20 · 25 · 31 · 39 · 49
- Body 16-18 px, line-height 1.5-1.6; heading line-height 1.1-1.25; prose max-width 68ch.
- Table and KPI numerals: `font-variant-numeric: tabular-nums`.
- Weights: 400 body, 500-600 headings. Use weight rather than italic for UI emphasis.

## 4. Spacing, Radius, Elevation
- Spacing (4 px grid): 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96
- Intra-group gap <= half inter-group gap.
- Radius: 0 (tables) · 6 (controls) · 12 (dialogs). Nested radius: `inner = outer - padding` (min 4).
- Elevation: 0 (default) · 1 (dropdown, popover) · 2 (dialog). No drop shadows on static cards.

## 5. Motion
- Durations: 120 ms (hover, focus) · 200 ms (small enter/exit) · 320 ms (panel, drawer).
- Easing: `cubic-bezier(0.2, 0, 0, 1)` enter; `cubic-bezier(0.3, 0, 1, 1)` exit. Respect `prefers-reduced-motion`.

## 6. Breakpoints
390 (mobile) · 768 (tablet) · 1024 (small laptop) · 1440 (desktop)

## 7. Components
- Buttons: primary (max 1 per view), secondary, ghost, destructive. Label = verb + object.
- Inputs: label above field, helper text below, error below with icon + message.
- Cards: only for actionable units (open, select, drag). Never nest cards inside cards.
- Tables: right-aligned tabular numbers, left-aligned text, sticky header past 20 rows.
- Stat cards: label, metric, delta with comparator. No decorative sparklines or icon badges.
````

## 3. Stack and Fallbacks

Use available companion tools cleanly and fall back to local web standards if absent:

| Need | Primary | Local Fallback |
|---|---|---|
| Framework | React / Next.js + Tailwind CSS | Semantic HTML + CSS custom properties |
| Components | `shadcn` MCP (`@jpisnice/shadcn-ui-mcp-server`) | `npx shadcn@latest add <component>` |
| Aesthetics & Critique | `unslop` / `frontend-design` / `impeccable` (one lead per screen) | `07` 9-pass workflow + `audit_ui.py` |
| Palette & Type Pairing | `scaffold_design.py` + `typography-expert` | `06` §4 register table |
| Narrative Motion | GSAP + ScrollTrigger / R3F only for explanatory 3D or sequence | CSS state transitions |
| Visual Assets | `canvas-design` / `algorithmic-art` | Custom inline SVG, real product screenshots, diagrams |
| Browser Verification | `playwright` MCP | `npx playwright screenshot` (§8) |

## 4. Page Patterns

### 4.0 Single-Purpose Page Budget (Required Before Layout)

Before selecting layout blocks, write one primary objective for each page stating what the visitor or participant needs to accomplish or learn there. Only an initial overview dashboard may combine KPI summaries, status feeds, and entry points across modules because cross-module orientation is its job. Every sub-page keeps strictly one point and an element budget containing only components required to fulfill that point, cutting extras under the Deletion test (`00` §1.1).

For instance, a slide/PPT delivery page aims solely to teach that deck clearly. Render only the slide viewer, explanation text, and unit navigation, while moving streak widgets, unrelated KPI tiles, or promo cards back to the overview dashboard.

| Page Type | Single Primary Objective | Keep (Required Only) | Cut / Move Elsewhere |
|---|---|---|---|
| **Overview Dashboard** (exception) | Orient user across active workspaces and exceptions | Top KPIs (with comparators), active work queue, primary navigation | Full lesson prose, deep configuration forms |
| **Slide / PPT Material Page** | Deliver lesson slides and explanation clearly | Slide/deck viewer, concise explanation or notes, prev/next navigation | Secondary analytics cards, social widgets, unrelated sidebars |
| **Report / Evaluation View** | Communicate verified findings and next fix | Structured result summary, itemized defects/evidence, download/export action | Marketing copy, decorative badges, unrelated module links |
| **Settings / Form Page** | Complete and validate one configuration group | Labeled inputs, inline helper/error state, primary save action | Summary charts, announcement banners |

### 4.1 Landing Pages & Product Sites

| Section | Required Content | Prohibited |
|---|---|---|
| Hero | Headline = what the product does for whom (<= 12 words, front-loaded). Subheadline = mechanism or proof. **Real product preview** (screenshot, live demo, realistic artifact). 1 primary CTA + max 1 secondary. | 3 generic feature cards under hero; abstract 3D blobs; "Welcome to..." |
| Proof | Quantified metrics with comparators, real customer names (with permission), short case studies | Fake logo strips; anonymous 5-star testimonials |
| How it works | Actual workflow steps matching reality | Forced 3-step grids |
| Features | Grouped by user task; concrete title + concrete outcome + visual | Decorative icon per feature; empty buzzwords |
| Pricing | Clear comparison table with explicit unit (per seat/month) | Opaque "Contact us" without scope explanation |
| FAQ | Progressive disclosure accordion addressing genuine objections | Invented filler questions |
| Footer | Contact, legal, system status | Unstructured dump of all nav links |

### 4.2 Information Portals

- Organize navigation by visitor tasks ("Submit Transcript Request", "Track Application"), not internal org charts.
- Index pages use layer-cake scannable headings + 1-sentence summaries + destination links.
- Display "Last updated" dates on policy and procedural pages.

### 4.3 Web Dashboards

- **KPI tile:** label · metric · delta · comparator · period (`30d Uptime · 99.92% · +0.05 pts vs. prior month · 99.9% SLA`). Never render bare numbers.
- Place the highest-priority KPI top-left; global time-range selector visible and reflected in panel titles.
- Charts follow `04` §2-§3 (accurate encoding + direct labels) using `DESIGN.md` colors.
- Cover empty, loading, partial, and error states (`02` §3).

## 5. Layout, Typography, Color & Motion

- **Anti card-itis:** Use cards only when items are independent actionable units, heterogeneous feed entries, or directly comparable plans/objects. Otherwise group via spacing, headings, or 1px hairlines. Zero nested cards.
- **Grid:** 12 columns desktop, 4 mobile. Asymmetric layouts are encouraged when content weight differs.
- **Hierarchy:** One visual entry point per viewport; max 3 type scale tiers per screen (e.g., 39 / 20 / 16 px).
- **Color:** Neutral surfaces + 1 brand accent + semantic status colors only. No unmotivated purple-pink gradients or glow (`00` §2A).
- **Motion:** Only for state changes and action feedback; zero `animate-pulse` on non-live UI.

## 6. Web Copy & Microcopy

<!-- vale off -->
- Front-load hero headlines with concrete nouns/verbs.
- CTAs specify action + target (`Start Free Trial`, `Download Q3 Report (PDF, 2.4 MB)`). Avoid repeated `Learn more`.
- Link text names its destination; never `Click here`.
- Replace buzzwords (`00` §2C3) with mechanisms and units.
<!-- vale on -->

## 7. Accessibility & Responsiveness

- WCAG 2.x AA minimum: normal text >= 4.5:1, large text (>= 24 px or >= 18.66 px bold) and functional icons/borders >= 3:1; long-form prose targets >= 7:1.
- Minimum touch target 24x24 px (WCAG 2.2 AA), recommended 44x44 px.
- Semantic HTML (`header`, `nav`, `main`, `footer`), single `h1`, unbroken heading order, visible `:focus-visible`.
- Dedicated dark-mode tokens (never naive color inversion); re-verify contrast on both themes.
- Zero horizontal overflow at 390 px width.

## 8. Visual Verification & Checklist

Run deterministic UI audit first, then capture 1440x900 and 390x844 full-page screenshots via Playwright:

```bash
python "$SKILL_DIR/scripts/audit_ui.py" DESIGN.md src/
npx playwright screenshot --viewport-size "1440, 900" --full-page http://localhost:3000 shots/desktop-1440.png
npx playwright screenshot --viewport-size "390, 844"  --full-page http://localhost:3000 shots/mobile-390.png
```

Run this automated overflow probe inside Playwright `evaluate` or DevTools Console (must return `[]`):

```js
(() => {
  const vw = document.documentElement.clientWidth;
  const issues = [];
  if (document.documentElement.scrollWidth > vw + 1) issues.push({ issue: 'horizontal page scroll', width: document.documentElement.scrollWidth });
  for (const el of document.querySelectorAll('body *')) {
    const cs = getComputedStyle(el);
    if (cs.display === 'inline' || cs.display === 'none' || cs.visibility === 'hidden') continue;
    const r = el.getBoundingClientRect();
    const overflowX = el.scrollWidth > el.clientWidth + 1;
    let issue = null;
    if (r.right > vw + 1 && r.width > 0) issue = 'outside viewport';
    else if (overflowX && ['hidden', 'clip'].includes(cs.overflowX) && cs.textOverflow !== 'ellipsis') issue = 'clipped';
    else if (overflowX && cs.overflowX === 'visible' && el.children.length === 0) issue = 'overflow';
    if (issue) issues.push({ issue, tag: el.tagName.toLowerCase(), cls: String(el.className).slice(0, 40), text: (el.textContent || '').trim().slice(0, 50) });
  }
  return issues.slice(0, 30);
})();
```

Checklist:
- [ ] `DESIGN.md` exists and passes `audit_ui.py` (0 errors, verified contrast).
- [ ] Every non-overview page declares one primary goal and renders only elements required for that goal (§4.0).
- [ ] Hero displays real product preview rather than 3 generic claim cards.
- [ ] Headings are front-loaded and read as a clean outline.
- [ ] No card-itis; no nested cards; counts match data.
- [ ] Every KPI carries comparator and period.
- [ ] 1440x900 and 390x844 screenshots inspected; overflow script returned `[]`.
- [ ] Skeptic Reader Pass completed (`00` §7).
