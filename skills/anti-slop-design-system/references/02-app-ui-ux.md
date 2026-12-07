# 02 · Applications: Mobile Apps & Task-Oriented Web Apps

Read after `00` for task-completion interfaces (Flutter, React Native, or interactive web apps). Visual tokens come from `DESIGN.md` (`01` §2).

## Contents

1. Start from task flows, not screens
2. Navigation, affordance, and density
3. Mandatory state matrix
4. Application microcopy
5. Forms and inputs
6. Accessibility
7. Platform specifics (Flutter, React Native, Web)
8. Visual verification and checklist

---

## 1. Start From Task Flows

Define the task flow in Stage 1 before designing any screen:

```text
TASK             : <verb + object>, e.g. "Submit 2-day leave request"
ACTOR & CONTEXT  : <who, where, device, frequency>
STEPS            : 1. <screen> -> <action> -> <visible feedback>
DECISION POINTS  : <where user chooses; options; sensible default>
FAILURE POINTS   : <validation, network, permissions, empty data>
ACTION COUNT     : <minimum taps/clicks from start to completion>
```

Rules:
- Provide sensible defaults at every decision point; tuck rare options into "Advanced options".
- **One goal per screen (except overview dashboards):** An initial overview dashboard may summarize multiple operational signals, while every sub-page (content/slide material view, detail screen, form, checkout) must serve one primary user goal with one dominant primary action. Render only the elements strictly needed for that goal (`01` §4.0).
- Prefer **Undo** over blocking confirmation dialogs for reversible actions; reserve confirmation modals strictly for irreversible/destructive operations.
- Trim redundant taps without removing user agency.

## 2. Navigation, Affordance & Density

- Follow native conventions: Material bottom navigation (3-5 top-level destinations), iOS tab bar, desktop sidebar for web apps. Do not hide primary destinations inside a hamburger drawer if they fit bottom navigation.
- Back navigation never silently discards unsaved work.
- Interactive elements look clearly interactive; plain prose never borrows primary link color.
- Touch targets: Material 48x48 dp, Apple HIG 44x44 pt, minimum 8 dp spacing between targets.
- Adaptive density: single-column row lists on mobile (cards only for discrete actionable objects); list-detail, sortable tables, and side drawers on tablet/desktop.
- Maintain proximity: intra-group gaps <= half inter-group gaps.

## 3. Mandatory State Matrix

Define and mock every applicable state before building screens:

| State | Trigger | Required Content | Example Microcopy |
|---|---|---|---|
| Empty (initial) | Zero records exist | What appears here + clear first action | "No reports yet. Reports appear after your first submission. [Create First Report]" |
| Empty (filtered) | Data exists, filter matches none | Active filter + reset action | "No transactions matching 'Acme' for Nov 1-7. [Clear Date Filter]" |
| Loading | > 300 ms | Layout-matching skeleton; inline button spinner for < 1s; progress % if > 3s known duration | - |
| Partial | Subset failed to load | Show loaded parts + localized retry | "Sales chart failed to load. [Reload Chart]" |
| Error | Action or fetch failed | What failed + concrete cause + recovery action | "Photo rejected: 14 MB exceeds the 10 MB limit. [Compress & Upload] [Choose Another]" |
| Offline | No network | What still works locally + sync expectation | "Offline mode. Attendance saved on device and will sync once connected." |
| Permission denied | Camera, location, notifications | Why permission is needed + settings shortcut | "Camera access is needed to scan attendance QR codes. [Open Settings]" |
| Success | Action completed | What changed + undo if reversible | "Session 'Crypto B' deleted. [Undo]" |

Follow Nielsen timing thresholds (0.1s instant, 1s uninterrupted flow, 10s attention limit). Actionable toasts remain visible >= 6 seconds and pause on hover/focus.

## 4. Application Microcopy

<!-- vale off -->
- **Button labels = verb + object:** `Save Changes`, `Delete Session`, `Submit Request`. Never generic `OK`, `Submit`, `Yes`.
- **Consistent verb lexicon:** Use one verb per concept across the whole app (do not mix `Delete`, `Remove`, and `Trash` for the same operation).
- **Destructive dialogs:** State exact action and object in heading (`Delete 3 sessions?`), state irreversible consequences in body, label destructive button specifically (`Delete 3 Sessions` + `Cancel`).
- **Metrics always pair with comparators:** `Today's steps: 6,240 (8,000 target)`; `Model accuracy: 94.1% (prior release 92.8%)`.
- **Tooltips <= 1 sentence (<= 12 words).**
- **No exclamation marks or empty greetings.**
<!-- vale on -->

## 5. Forms & Inputs

- Labels always sit above inputs; placeholders show format examples only (`e.g., +62 812...`).
- Validate `on blur` rather than on every keystroke; show error below field with both icon and text.
- Never silently disable submit buttons; keep active and highlight incomplete required fields on submit.
- Set proper keyboard types and autofill attributes (`inputmode`/`autocomplete`, Flutter `keyboardType`/`autofillHints`, RN `keyboardType`/`autoComplete`).
- Split multi-step forms with explicit progress (`Step 2 of 4: Academic Details`) and autosave drafts.

## 6. Accessibility

- Contrast meets `01` §7; screen-reader labels on every control (`Semantics`, `accessibilityLabel`, `aria-label`).
- Support 200% dynamic font scaling without fixed-height text clipping.
- Logical focus order; honor `disableAnimations` / `isReduceMotionEnabled` / `prefers-reduced-motion`.

## 7. Platform Notes

- **Flutter:** Build explicit `ThemeData` (`ColorScheme`, `TextTheme`) from `DESIGN.md` tokens. Avoid default `ColorScheme.fromSeed` purple palettes; read `Theme.of(context)` instead of hardcoded `Color(0xFF...)`.
- **React Native:** Centralize tokens in `theme.ts` for `StyleSheet`; pass explicit `ListEmptyComponent` on `FlatList`.
- **Web App:** Expose `DESIGN.md` tokens as CSS custom properties and enforce explicit loading/error/empty views per route.

## 8. Visual Verification & Checklist

Render **every state** in §3, not only the happy path:

| Platform | Capture Method |
|---|---|
| Web app | `audit_ui.py` + Playwright at 1440x900 and 390x844 + overflow probe (`01` §8.2) |
| Flutter | Golden tests per state (`matchesGoldenFile`) or `flutter screenshot` / Chrome width 390 px |
| Android | `adb exec-out screencap -p > shot.png` |
| iOS Simulator | `xcrun simctl io booted screenshot shot.png` |

Inspect every capture for clipped button labels (especially verbose translations), overlap, contrast, touch targets, and navigation consistency.

Checklist:
- [ ] Task flow documented; unnecessary taps removed.
- [ ] Complete state matrix rendered and inspected for every data screen.
- [ ] Button labels follow verb + object with a single consistent lexicon.
- [ ] Error states state cause and recovery action.
- [ ] Metrics include comparators; touch targets >= 48 dp / 44 pt; WCAG AA contrast verified (`audit_ui.py`).
- [ ] `copy.md` passes `audit_slides.py --doc` and Vale with 0 errors.
- [ ] Skeptic Reader Pass completed (`00` §7).
