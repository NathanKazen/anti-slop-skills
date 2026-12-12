# 07 · Nine-Pass UI Unslop Procedure

Read for web and application interfaces in two scenarios: refactoring an existing vibecoded UI (`unslop` mode), and executing a final pre-handoff sweep on a new screen. Slides, figures, and docs skip passes 1-9 and apply the template-swap test in §7.

**Attribution (CC BY 4.0):** The triage protocol, 9-pass sequence, UI symptom table, and visual-richness principles in this file are adapted from the **unslop** skill by **Damir Sokolovsky** ([@heydamir](https://x.com/heydamir), <https://github.com/heydamir/unslop>), licensed under **CC BY 4.0**. This attribution must remain intact in every copy or derivative.

## Contents

1. Core principle: move visual richness from chrome to content
2. Honest triage before editing
3. Five-line creative direction
4. Nine sequential passes
5. UI symptom checklist (paired with `audit_ui.py`)
6. Generated hero visuals
7. Template-swap check (all domains)
8. Differences from upstream `unslop`

---

## 1. Principle: Calm Chrome, Rich Content Moment

AI slop leaks gradients, blurs, glows, and badges across *chrome* (backgrounds, navbars, borders, pills). Mature interfaces keep chrome quiet and place visual richness on **one or two genuine content moments** (a crafted chart, an interactive artifact, or real product data). Simply deleting slop leaves behind a bland gray template; every pass must end with an interface that fits only this specific product.

## 2. Honest Triage Before Editing

1. **Inspect both code and rendered pixels:** Run `python "$SKILL_DIR/scripts/audit_ui.py"` and inspect screenshots at 1440x900 and 390x844.
2. **List line-numbered findings** from §5.
3. **Match intervention intensity honestly:**
   - **Heavy slop** (gradients/glow + retired fonts + emoji icons + hype copy): run §3 and all 9 passes of §4.
   - **Light slop** (coherent brand layout with isolated defects): polish only the flagged defects while preserving palette, typography, and layout structure.
   - **Clean UI** (zero slop findings): state that plainly and propose at most 2-3 surgical enhancements without rewriting working design.
4. Present the audit + 5-line direction (§3) before large-scale rewrites unless instructed to execute directly.

## 3. Five-Line Creative Direction

Write this in Stage 1 (`DIRECTION`) grounded in what the product does rather than empty adjectives:

| Line | Content | Example Shape (Do Not Copy Verbatim) |
|---|---|---|
| Product | What it does, for whom, 1 sentence | Certificate request portal for university students |
| Character | 2-3 concrete sensory words | calm, exact, slightly warm |
| World | Physical origin or material; sets neutral tint and accent | Monitoring tools belong to instrument panels and night shifts; note apps belong to paper and ink |
| Moment | 1-2 focal elements allowed color/detail | Primary telemetry chart; live invoice artifact on hero |
| Signature | 1 small distinctive product detail | Live status dot for monitors; inked payment stamp for billing |

<!-- vale off -->
Prohibited template adjectives: *clean, modern, sleek, minimal, minimalist, premium, bersih, elegan, minimalis, profesional, futuristik*.
<!-- vale on -->

## 4. Nine Sequential Passes

Complete each pass across the full screen before moving to the next:

| # | Pass | Core Rules | Starting Values |
|---|---|---|---|
| 1 | Spacing | Snap every margin, padding, and gap to the 4 px grid; intra-group <= half inter-group; align icon/label/metric columns; replace arbitrary `[13px]` values | `4-8-12-16-20-24-32-40-48-64-80-96` |
| 2 | Color | One world-tinted neutral ramp; 3 text roles (primary, secondary, muted); 1 rare accent; neutral gray surfaces on apps/dashboards; 1px hairline borders | `DESIGN.md` tokens (`scaffold_design.py`); >= 4.5:1 text contrast |
| 3 | Icons | Replace emoji nav/badges with one consistent line-icon set (`lucide` or project icons) or remove icons without meaning | `16` or `18 px`, `1.5` stroke, `8-10 px` gap |
| 4 | Copy | Headline states what the product does for whom; zero `!`; zero greetings; comparators on deltas; replace hype words and unverifiable social proof | Pass `audit_ui.py` & Vale (`config/AntiSlop/`) |
| 5 | Typography | Pick register (`06` §4); weights `400`/`500` (`600` rare emphasis); no `800`/`900`; sentence case; no negative tracking on small text; `tabular-nums` for numbers | Scale `01` §2; tracking `0` below `16 px` |
| 6 | Layout | Enforce one goal per non-overview page (`01` §4.0) and strip unrelated widgets/sections; app proportions (sidebar `240-280`, fluid body capped `1440-1600`); asymmetric hero split or wide preview instead of centered pile; 1 primary CTA | Desktop hero `56-72 px`, mobile `36-44 px` |
| 7 | Details | Nested radii (`inner = outer - padding >= 4`); counts as muted mono text instead of glowing pills; keycaps for shortcuts; stat cards = label + figure + comparator (no filler sparklines); visible keyboard focus | Controls `8-10`, cards `12-16`, panels `14-20` |
| 8 | Visuals | Strip decorative 3D blobs, orbs, nebulae, floating cubes, glowing grids, hologram brains; place real product UI or domain scene in hero | Real UI artifact or `unslop/references/visuals.md` |
| 9 | Motion | Remove `animate-pulse` on static items, `transition-all`, bouncy springs, `hover:scale` on cards; animate state transitions only | Motion tokens `01` §2 (`120/200/320 ms`) |

After pass 9, rerun `audit_ui.py`, verify 1440x900 and 390x844 screenshots, and run the overflow probe (`01` §8.2).

## 5. UI Symptom Reference

<!-- vale off -->

| Group | Symptom | Fix |
|---|---|---|
| Surfaces & Color | Purple-blue or violet-pink gradients on backgrounds/cards/buttons | Neutral surfaces; reserve accent for primary action and key data |
| | Gradient text on headings or metrics (`bg-clip-text text-transparent`) | Solid primary text token |
| | Colored neon glows, glowing pills, `backdrop-blur` glass cards | Flat/raised neutral surfaces with 1px hairline border (`6-10%` ink opacity) |
| | Generic cream/beige defaults (`#F5F5DC`, `#FAF0E6`, `#FAEBD7`, `#FFF8E1`) | Intentional world-tinted neutral ramp |
| Typography | `800`/`900` extra-bold headings; `Inter`/`Geist`/`Space Grotesk`/`Poppins` defaults | Weights `400`-`600`; choose register in `06` §4 |
| | Wide-tracked all-caps labels (`NAVIGASI`, `FEATURES`) | Sentence case, normal tracking |
| Icons & Motion | Emoji icons (`✨`, `🚀`, `🔥`); `animate-pulse`, `transition-all`, `hover:scale` | Line icons or none; quiet state transitions |
| Copy & Hero | Centered pile + 3 symmetric feature cards + `Loved by 10,000+ teams!` | Asymmetric split or real product stage; verifiable proof only |

<!-- vale on -->

## 6. Generated Hero Visuals

Dashboards and app screens almost never need generated illustrations. When a marketing hero legitimately calls for a visual scene and image generation is available, write the single-sentence scene first and request user approval before calling paid image APIs.

## 7. Template-Swap Check (All Domains)

Replace the product, thesis, or project name with a competitor's or peer's. If the artifact still fits untouched, specificity is too weak:

| Artifact | Swap Test | If It Still Fits |
|---|---|---|
| Landing / App | Swap product name with a rival | Sharpen nouns, world tint, real artifact preview, signature detail |
| Defense Slides | Swap thesis title with another project in the same department | Replace generic section titles with specific object names (`Encryption Latency: AES-GCM vs. AES-CBC`) |
| Deck or document visuals | Swap the topic; do the palette, motif, illustrations, and photos still fit? | Rewrite the world line, then redraw motif and illustrations from it (`08` §2, §10) |
| Journal Figure | Cover caption; could this plot belong to another paper? | Add direct finding annotations and condition labels inside the plot |
| Docs / Modules | Swap system name | Replace toy examples with real payloads, schemas, and real failure logs |

## 8. Differences From Upstream `unslop`

| Upstream `unslop` | In `anti-slop-design-system` | Reason |
|---|---|---|
| Font table includes `Geist`, `Inter`, `DM Sans`, `Space Grotesk`, `Fraunces` | Chosen via `06` §2-§4 (`scaffold_design.py`) | Those 5 fonts are retired defaults in `06` §8 |
| Color ramps in `tokens.md` | Contrast-verified tokens in `DESIGN.md` (`audit_ui.py`) | Single project contract with mathematical WCAG checks |
| Prose audit manual | Deterministic `audit_ui.py` + `audit_slides.py` + bilingual EN/ID Vale YAML | Automated CI-enforced zero-error gate |
