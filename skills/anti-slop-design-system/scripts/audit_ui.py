#!/usr/bin/env python3
"""audit_ui.py - deterministic anti-slop auditor for Web/App UI code, CSS, and DESIGN.md.

Checks what prompt-only UI rules miss:
  * Retired default fonts (Inter, Geist, Poppins, Space Grotesk, Fraunces, etc.)
  * Visual AI slop (purple-pink gradients, gradient text, colored neon glow, glassmorphism, cream defaults)
  * Typography & spacing tells (800/900 weights, tracked uppercase labels, off-4px Tailwind arbitrary px)
  * Motion slop (animate-pulse/ping/bounce, transition-all, hover:scale, floating keyframes)
  * Emoji icons in navigation/buttons/headlines and unverified social proof clichés
  * Visible UI copy and microcopy scanned against config/AntiSlop/*.yml (English + Indonesian)
  * DESIGN.md WCAG 2.x contrast ratios computed mathematically from hex pairs

Standard library Python 3.8+ only. Reuses Vale YAML loader and phrase scanner from audit_slides.py.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_slides as _slides  # noqa: E402

VERSION = "1.0.0"
UI_EXTS = {".html", ".htm", ".css", ".jsx", ".tsx", ".vue", ".svelte", ".dart"}
DESIGN_NAMES = {"design.md"}

RETIRED_FONTS = (
    "Inter", "Geist", "DM Sans", "Space Grotesk", "Poppins", "Roboto", "Open Sans",
    "Lato", "Montserrat", "Fraunces", "Playfair Display", "Satoshi", "Clash Display",
    "General Sans",
)
RETIRED_FONT_URL_RE = re.compile(
    r"family=(?:" + "|".join(re.escape(f).replace(r"\ ", r"[+\s]") for f in RETIRED_FONTS) + r")(?:[:&\"'\s]|$)",
    re.I,
)
RETIRED_FONT_DECL_RE = re.compile(
    r"(?:font-family|fontFamily)\s*:\s*['\"]?(" + "|".join(re.escape(f) for f in RETIRED_FONTS) + r")['\"]?\b",
    re.I,
)

SUPPRESS_RE = re.compile(r"(?:<!--|/\*|//)\s*audit\s*:\s*ui-ok", re.I)

PURPLE_HEX_RE = re.compile(
    r"#(?:8b5cf6|a855f7|9333ea|7c3aed|6d28d9|c084fc|f0abfc|ec4899|db2777|818cf8|6366f1|2a1470|1a0e4a|0d0828)\b",
    re.I,
)
TW_PURPLE_GRAD_RE = re.compile(
    r"\b(?:from|via|to)-(?:purple|violet|fuchsia|pink|indigo)-\d{2,3}\b"
)
CSS_GRADIENT_RE = re.compile(r"\b(?:linear|radial|conic)-gradient\s*\(([^)]+)\)", re.I)
RGBA_RE = re.compile(r"rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)(?:\s*,\s*([0-9.]+))?\s*\)", re.I)

TEXT_GRAD_CSS_RE = re.compile(r"(?:-webkit-)?background-clip\s*:\s*text\b", re.I)
GLASS_RE = re.compile(r"backdrop-filter\s*:\s*blur\s*\(|\bbackdrop-blur(?:-[a-z0-9\[\]]+)?\b", re.I)
CREAM_BG_RE = re.compile(r"#(?:f5f5dc|faf0e6|faebd7|fff8e1)\b", re.I)
WEIGHT_HEAVY_RE = re.compile(
    r"\bfont-(?:extrabold|black)\b|font-weight\s*:\s*(?:800|900)\b|:wght@[^\"'\s]*\b(?:800|900)\b",
    re.I,
)
MOTION_SLOP_RE = re.compile(
    r"\b(?:animate-pulse|animate-ping|animate-bounce|transition-all|hover:scale-\d+)\b|@keyframes\s+float\b",
    re.I,
)
ALLCAPS_TW_RE = re.compile(r"\buppercase\b[^\"']*\btracking-(?:wider|widest)\b|\btracking-(?:wider|widest)\b[^\"']*\buppercase\b")
ARB_SPACE_RE = re.compile(r"\b(m|mt|mb|ml|mr|mx|my|p|pt|pb|pl|pr|px|py|gap|gap-x|gap-y|space-x|space-y)-\[(\d+)px\]")

BANNED_CHARACTER_RE = re.compile(
    r"\b(?:clean|modern|sleek|minimal|minimalist|premium|bersih|elegan|minimalis|profesional|futuristik)\b",
    re.I,
)
SOCIAL_PROOF_RE = re.compile(
    r"\b(?:loved\s+by|trusted\s+by|dipercaya(?:\s+oleh)?)\s+[\d,.]+\s*\+?\s*(?:teams?|users?|companies|developers?|tim|pengguna)\b",
    re.I,
)
HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


# ---------------------------------------------------------------------------
# WCAG 2.x Contrast Math
# ---------------------------------------------------------------------------

def normalize_hex(h: str) -> str:
    raw = h.strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return "#" + raw.upper()


def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    norm = normalize_hex(h).lstrip("#")
    if len(norm) != 6:
        raise ValueError("Invalid hex color: %s" % h)
    return int(norm[0:2], 16), int(norm[2:4], 16), int(norm[4:6], 16)


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def _lin(ch: int) -> float:
        s = ch / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    la = relative_luminance(hex_to_rgb(hex_a))
    lb = relative_luminance(hex_to_rgb(hex_b))
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


# ---------------------------------------------------------------------------
# DESIGN.md Auditor
# ---------------------------------------------------------------------------

DESIGN_CHECKS = [
    ("--color-text", "--color-bg", 4.5, "primary text on background"),
    ("--color-text-muted", "--color-bg", 4.5, "muted text on background"),
    ("--color-on-brand", "--color-brand", 4.5, "text on primary brand action"),
    ("--color-danger", "--color-bg", 4.5, "danger status on background"),
    ("--color-success", "--color-bg", 4.5, "success status on background"),
    ("--color-warning", "--color-bg", 4.5, "warning status on background"),
    ("--color-border-strong", "--color-bg", 3.0, "strong control border on background"),
]


def parse_design_tokens(text: str) -> Tuple[Dict[str, str], Dict[str, str]]:
    """Extract Light and Dark hex maps from DESIGN.md color table or CSS vars."""
    light: Dict[str, str] = {}
    dark: Dict[str, str] = {}
    for line in text.splitlines():
        if "|" in line and "--color-" in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 3 and cells[0].startswith("--color-"):
                tok = cells[0]
                m1 = HEX_RE.search(cells[1])
                m2 = HEX_RE.search(cells[2]) if len(cells) >= 3 else None
                if m1:
                    light[tok] = normalize_hex(m1.group(0))
                if m2:
                    dark[tok] = normalize_hex(m2.group(0))
    return light, dark


def audit_design_md(path: Path, rules: Sequence[_slides.Rule]) -> List[_slides.Finding]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    findings: List[_slides.Finding] = []
    light, dark = parse_design_tokens(text)

    if not light:
        findings.append(_slides.Finding("WARNING", "UI-CONTRACT-EMPTY",
                                        "No --color-* hex tokens parsed from DESIGN.md color table.", None, 1, "design"))
    for mode_name, tokens in (("light", light), ("dark", dark)):
        if not tokens:
            continue
        for fg, bg, minimum, label in DESIGN_CHECKS:
            if fg in tokens and bg in tokens:
                ratio = contrast_ratio(tokens[fg], tokens[bg])
                if ratio < minimum:
                    findings.append(_slides.Finding(
                        "ERROR", "UI-CONTRAST-FAIL",
                        "%s mode %s (%s on %s) contrast is %.2f:1, below WCAG AA %.1f:1."
                        % (mode_name.capitalize(), label, tokens[fg], tokens[bg], ratio, minimum),
                        None, None, "contrast",
                    ))

    states = _slides.line_states(lines)
    for idx, line in enumerate(lines, 1):
        off, disabled = states[idx - 1]
        if SUPPRESS_RE.search(line):
            continue
        if re.match(r"^\s*[-*]?\s*(?:Character|Karakter)\s*:", line, re.I):
            val = line.split(":", 1)[1].split("·")[0]
            for m in BANNED_CHARACTER_RE.finditer(val):
                findings.append(_slides.Finding(
                    "WARNING", "UI-SLOP-CHARACTER",
                    "Generic template character word ('%s'). Use 2-3 concrete sensory words." % m.group(0),
                    None, idx, "design",
                ))
        for m in RETIRED_FONT_DECL_RE.finditer(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-FONT-DEFAULT",
                "Retired AI-default typeface '%s' in DESIGN.md. Choose from a register in references/06-typography.md."
                % m.group(1),
                None, idx, "typography",
            ))
        if rules and not off and not line.strip().startswith(("|", "```", ">")):
            cleaned = _slides.clean_inline(line, keep_code=False)
            findings += _slides.scan_phrases(cleaned, rules, "design", line=idx, off=off, disabled=disabled)
    return findings


# ---------------------------------------------------------------------------
# HTML / CSS / JSX / Dart Auditor
# ---------------------------------------------------------------------------

def _is_colored_glow(line: str) -> Optional[str]:
    if "shadow" not in line.lower():
        return None
    for m in RGBA_RE.finditer(line):
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        alpha = float(m.group(4)) if m.group(4) else 1.0
        spread = max(r, g, b) - min(r, g, b)
        if spread > 30 and alpha >= 0.25:
            return m.group(0)
    return None


def _is_slop_gradient(line: str) -> Optional[str]:
    if PURPLE_HEX_RE.search(line):
        return PURPLE_HEX_RE.search(line).group(0)
    tw = TW_PURPLE_GRAD_RE.findall(line)
    if len(tw) >= 2 or (len(tw) == 1 and "gradient" in line.lower()):
        return " ".join(tw[:2])
    gm = CSS_GRADIENT_RE.search(line)
    if gm:
        inner = gm.group(1)
        if PURPLE_HEX_RE.search(inner):
            return PURPLE_HEX_RE.search(inner).group(0)
        for m in RGBA_RE.finditer(inner):
            r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if (b > g + 35 and r >= g) or (r > g + 40 and b > g + 20):
                return m.group(0)
    return None


def _extract_visible_html_lines(text: str) -> List[Tuple[int, str]]:
    """Strip scripts, styles, SVGs, and tags, keeping approximate source line numbers."""
    stripped = re.sub(r"<(script|style|svg)\b[^>]*>.*?</\1>", lambda m: "\n" * m.group(0).count("\n"),
                      text, flags=re.I | re.S)
    stripped = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), stripped, flags=re.S)
    out: List[Tuple[int, str]] = []
    for ln, raw in enumerate(stripped.splitlines(), 1):
        attrs = " ".join(m.group(1) for m in re.finditer(r'(?:placeholder|alt|aria-label|title)=["\']([^"\']+)["\']', raw, re.I))
        body = re.sub(r"<[^>]+>", " ", raw)
        body = html_lib.unescape(re.sub(r"\s+", " ", (body + " " + attrs)).strip())
        if body:
            out.append((ln, body))
    return out


def _find_design_md(start: Path) -> Optional[Path]:
    cur = start if start.is_dir() else start.parent
    for _ in range(3):
        for name in ("DESIGN.md", "design.md"):
            cand = cur / name
            if cand.is_file():
                return cand
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


def audit_ui_file(path: Path, rules: Sequence[_slides.Rule], design_md: Optional[Path]) -> List[_slides.Finding]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    findings: List[_slides.Finding] = []
    states = _slides.line_states(lines)
    has_root_vars = bool(re.search(r":root\s*\{[^}]*--[a-z0-9-]+", text, re.S | re.I))

    prev_suppressed = False
    raw_hexes: Set[str] = set()
    reported_arb = 0

    for idx, line in enumerate(lines, 1):
        suppressed = bool(SUPPRESS_RE.search(line))
        skip = suppressed or prev_suppressed
        prev_suppressed = suppressed
        if skip:
            continue

        for m in RETIRED_FONT_URL_RE.finditer(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-FONT-DEFAULT",
                "Retired AI-default font imported (%s). Pick a register-matched font (references/06-typography.md)."
                % m.group(0).rstrip(":&\"' "),
                None, idx, "typography",
            ))
        for m in RETIRED_FONT_DECL_RE.finditer(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-FONT-DEFAULT",
                "Retired AI-default typeface '%s' declared as primary font." % m.group(1),
                None, idx, "typography",
            ))

        grad_hit = _is_slop_gradient(line)
        if grad_hit:
            findings.append(_slides.Finding(
                "ERROR", "UI-GRADIENT-SLOP",
                "Purple/pink or neon AI-slop gradient detected (%s). Use solid neutral surfaces from DESIGN.md."
                % grad_hit,
                None, idx, "visual",
            ))

        if TEXT_GRAD_CSS_RE.search(line) or ("bg-clip-text" in line and "text-transparent" in line):
            findings.append(_slides.Finding(
                "ERROR", "UI-TEXT-GRADIENT",
                "Gradient text detected. Use solid high-contrast text color.",
                None, idx, "visual",
            ))

        glow_hit = _is_colored_glow(line)
        if glow_hit:
            findings.append(_slides.Finding(
                "WARNING", "UI-GLOW-SLOP",
                "Colored neon glow shadow (%s). Create elevation with surface contrast and 1px hairline borders."
                % glow_hit,
                None, idx, "visual",
            ))

        if GLASS_RE.search(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-GLASS-SLOP",
                "Glassmorphism blur detected. Use an opaque raised surface unless requested by product media overlay.",
                None, idx, "visual",
            ))

        if CREAM_BG_RE.search(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-CREAM-BG",
                "Generic cream/beige fallback hex (%s). Define a world-tinted neutral ramp in DESIGN.md."
                % CREAM_BG_RE.search(line).group(0),
                None, idx, "color",
            ))

        if WEIGHT_HEAVY_RE.search(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-WEIGHT-HEAVY",
                "Extra-bold weight 800/900 detected. Keep body at 400-500 and headings at 500-600; scale size for hierarchy.",
                None, idx, "typography",
            ))

        if ALLCAPS_TW_RE.search(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-ALLCAPS-TRACKED",
                "Wide-tracked all-caps label detected. Use sentence case with normal tracking.",
                None, idx, "typography",
            ))

        if MOTION_SLOP_RE.search(line):
            findings.append(_slides.Finding(
                "WARNING", "UI-MOTION-SLOP",
                "Decorative/looping motion tell (%s). Animate only state changes and user feedback."
                % MOTION_SLOP_RE.search(line).group(0),
                None, idx, "motion",
            ))

        bad_space = [m.group(0) for m in ARB_SPACE_RE.finditer(line)
                     if int(m.group(2)) > 4 and int(m.group(2)) % 4 != 0]
        if bad_space:
            reported_arb += 1
            if reported_arb <= 5:
                findings.append(_slides.Finding(
                    "WARNING", "UI-SPACING-ARBITRARY",
                    "Off-grid spacing (%s). Snap spacing to multiples of the 4px base grid." % ", ".join(bad_space[:3]),
                    None, idx, "spacing",
                ))

        for hm in HEX_RE.finditer(line):
            h = normalize_hex(hm.group(0))
            if h not in ("#FFFFFF", "#000000", "#FFF", "#000"):
                raw_hexes.add(h)

    if reported_arb > 5:
        findings.append(_slides.Finding(
            "INFO", "UI-SPACING-ARBITRARY",
            "%d additional lines also contain off-4px arbitrary spacing utilities." % (reported_arb - 5),
            None, None, "spacing",
        ))

    if len(raw_hexes) >= 4 and design_md is None and not has_root_vars:
        findings.append(_slides.Finding(
            "WARNING", "UI-NO-CONTRACT",
            "%d distinct raw hex colors used with no DESIGN.md contract or :root CSS tokens." % len(raw_hexes),
            None, None, "contract",
        ))

    if path.suffix.lower() in (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte"):
        for ln, copy_line in _extract_visible_html_lines(text):
            off, disabled = states[ln - 1] if ln - 1 < len(states) else (False, frozenset())
            if rules and not off:
                findings += _slides.scan_phrases(copy_line, rules, "copy", line=ln, off=off, disabled=disabled)
            for metric in _slides.orphan_metrics(copy_line):
                findings.append(_slides.Finding(
                    "WARNING", "ORPHAN-METRIC",
                    "Metric '%s' has no baseline, period, threshold, or sample size." % metric,
                    None, ln, "copy",
                ))
            sm = SOCIAL_PROOF_RE.search(copy_line)
            if sm:
                findings.append(_slides.Finding(
                    "WARNING", "UI-SOCIAL-PROOF",
                    "Unverified generic social proof ('%s'). Cite a real verifiable source or remove." % sm.group(0),
                    None, ln, "copy",
                ))
    return findings


def collect_ui_paths(paths: Sequence[str]) -> List[Path]:
    out: List[Path] = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            for f in sorted(path.rglob("*")):
                if not f.is_file():
                    continue
                if any(part.startswith(".") or part in ("node_modules", "dist", "build", "render") for part in f.parts):
                    continue
                if f.suffix.lower() in UI_EXTS or f.name.lower() in DESIGN_NAMES:
                    out.append(f)
        else:
            out.append(path)
    return out


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="audit_ui.py",
        description="Deterministic anti-slop auditor for UI HTML/CSS/JSX/Dart and DESIGN.md token contracts.",
    )
    ap.add_argument("paths", nargs="+", help="UI files, DESIGN.md, or directories to scan")
    ap.add_argument("--design-md", help="explicit path to DESIGN.md contract")
    ap.add_argument("--rules", default=str(_slides.DEFAULT_RULES_DIR), help="Vale AntiSlop rules folder")
    ap.add_argument("--no-phrases", action="store_true", help="skip Vale copy scanning on UI text")
    ap.add_argument("--strict", action="store_true", help="fail gate on WARNING as well as ERROR")
    ap.add_argument("--json", action="store_true", help="emit JSON report")
    ap.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = build_parser().parse_args(argv)
    rules: List[_slides.Rule] = []
    notes: List[str] = []
    if not args.no_phrases:
        try:
            rules, notes = _slides.load_rules(Path(args.rules))
        except Exception as exc:
            print("audit_ui: failed to load rules: %s" % exc, file=sys.stderr)
            return 2

    explicit_design = Path(args.design_md) if args.design_md else None
    results: List[dict] = []
    input_errors: List[str] = []

    for path in collect_ui_paths(args.paths):
        if not path.is_file():
            input_errors.append("file not found: %s" % path)
            continue
        if path.name.lower() in DESIGN_NAMES:
            fs = audit_design_md(path, rules)
            kind = "design-md"
        elif path.suffix.lower() in UI_EXTS:
            contract = explicit_design or _find_design_md(path)
            fs = audit_ui_file(path, rules, contract)
            kind = "ui-code"
        else:
            input_errors.append("unsupported file type: %s" % path.name)
            continue
        results.append({"file": str(path), "mode": kind, "findings": fs})

    for err in input_errors:
        print("audit_ui: %s" % err, file=sys.stderr)
    if not results:
        return 2

    totals = Counter(f.severity for r in results for f in r["findings"])
    if args.json:
        payload = {
            "version": VERSION,
            "files": [
                {"file": r["file"], "mode": r["mode"], "findings": [f.to_dict() for f in r["findings"]]}
                for r in results
            ],
            "rule_notes": notes,
            "summary": {"error": totals["ERROR"], "warning": totals["WARNING"], "info": totals["INFO"]},
        }
        print(json.dumps(payload, indent=2))
    else:
        for r in results:
            print("== %s  [%s]" % (r["file"], r["mode"]))
            if not r["findings"]:
                print("  (no findings)")
            for f in r["findings"]:
                print("  %-7s %-5s %-10s %-21s %s" % (f.severity, f.where(), f.part or "-", f.code, f.message))
            print()
        failed = totals["ERROR"] > 0 or (args.strict and totals["WARNING"] > 0)
        print("Summary: %d error, %d warning, %d info. Gate: %s" % (
            totals["ERROR"], totals["WARNING"], totals["INFO"],
            "FAILED" if failed else "PASSED",
        ))

    if input_errors:
        return 2
    if totals["ERROR"] > 0 or (args.strict and totals["WARNING"] > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
