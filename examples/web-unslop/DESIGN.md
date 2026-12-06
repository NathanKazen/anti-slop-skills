# DESIGN.md - EmberAI

> Visual contract. UI code reads tokens from this file only. Change this file before changing styles.

## 1. Product and Reading Context
- Product: Automated invoicing from first draft to payment confirmation.
- Character: exact, steady, slightly warm · World: cotton paper, carbon ink, stamped ember seal
- Register: `warm-editorial` (Essays, invoicing/billing products, long-form reports, publishing platforms)
- Moment: <1-2 focal points carrying visual richness> · Signature: <1 consistent product detail>
- Language & number format: en-US: 1,200.5

## 2. Color Tokens (Role-Based, WCAG Verified)
| Token | Light | Dark | Role | Contrast (L / D) |
|---|---|---|---|---|
| --color-bg | #F7F4EE | #171411 | page background | - |
| --color-surface | #EFE9DF | #221E19 | panel, drawer, code block | - |
| --color-text | #1F1B16 | #F2EDE4 | primary body and headings | 15.6 / 15.7 |
| --color-text-muted | #5E554A | #B5AA9C | secondary text, captions | 6.7 / 8.0 |
| --color-border | #DCD4C6 | #332D25 | hairline separator | - |
| --color-border-strong | #7D7366 | #7A7063 | input and control boundary | 4.2 / 3.8 |
| --color-brand | #B43C0F | #F07B52 | one primary action per screen, links | - |
| --color-on-brand | #FFFFFF | #171411 | text over brand background | 5.8 / 6.7 |
| --color-danger | #B42318 | #FF8A80 | error, destructive action | 6.0 / 8.0 |
| --color-success | #067647 | #5DD39E | success state | 5.2 / 9.9 |
| --color-warning | #8A5A00 | #F5B94A | warning state | 5.4 / 10.4 |

Color rules:
- No purple/pink or neon gradients unless explicitly tied to an existing brand mark.
- Semantic tokens (`danger`, `success`, `warning`) are reserved for status, never decoration.
- Never convey status by color alone; pair with label text or a functional line icon.

## 3. Typography
- Register: `warm-editorial`
- Families: heading `Newsreader` / body `Hanken Grotesk` / mono `IBM Plex Mono`
- PPTX system fallback: Georgia / Gill Sans MT (avoid Georgia on metric-heavy slides because of old-style digits)
- Google Fonts CSS: `https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap`
- Rejected defaults: Fraunces + Inter (overused AI editorial template)
- Type scale (1.25 ratio, 16 px base): 12 · 14 · 16 · 20 · 25 · 31 · 39 · 49
- Line length: 60-75 characters (`max-width: 68ch`); tabular figures (`font-variant-numeric: tabular-nums`) in tables and KPIs.
- Weights: 400 body, 500-600 headings. Avoid 800-900 weights.

## 4. Spacing, Radius, and Elevation
- Spacing (4 px grid): 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96
- Intra-group spacing <= half of inter-group spacing.
- Radius: 0 (tables) · 6 (controls) · 12 (dialogs). Nested radius: `inner = outer - padding` (min 4).
- Elevation: 0 (default) · 1 (dropdown, popover) · 2 (dialog). No drop shadows on static content cards.

## 5. Motion
- Durations: 120 ms (hover/focus) · 200 ms (small enter/exit) · 320 ms (panel/drawer).
- Easing: `cubic-bezier(0.2, 0, 0, 1)` enter; `cubic-bezier(0.3, 0, 1, 1)` exit. Respect `prefers-reduced-motion`.

## 6. Breakpoints
390 (mobile) · 768 (tablet) · 1024 (small laptop) · 1440 (desktop)
