#!/usr/bin/env python3
"""audit_ui.py - deterministic anti-slop auditor for Web/App UI code, CSS, and DESIGN.md.

Checks what prompt-only UI rules miss:
  * Retired default fonts (Inter, Geist, Poppins, Space Grotesk, Fraunces, etc.) in CSS, JSX,
    Google Fonts URLs, next/font, @fontsource, and Flutter GoogleFonts
  * Purple/pink "AI sweep" gradients, radial glow blobs, and neon pairs, judged by hue from any
    color syntax: hex, rgb(a), hsl(a), oklch, oklab, CSS named colors, CSS custom properties,
    Tailwind palette classes, and Flutter Color/Colors
  * Gradient text, colored glow shadows, and glassmorphism in CSS, JSX camelCase, and Flutter
  * Typography & spacing tells (800/900 weights, tracked uppercase labels, off-4px Tailwind arbitrary px)
  * Motion slop (pulse/ping/bounce loops, transition: all, hover scale, infinite repeat)
  * Raw Tailwind default indigo/violet accents used with no brand token
  * Emoji icons in navigation/buttons/headlines and unverified social proof cliches
  * Visible UI copy and microcopy scanned against config/AntiSlop/*.yml (English + Indonesian)
  * DESIGN.md WCAG 2.x contrast ratios computed mathematically from hex pairs

Gradients and shadows are parsed per declaration with balanced parentheses, so values that a
formatter splits across lines are still checked. Findings point at the line where the value starts.
A solid purple color is never reported as a gradient.

Standard library Python 3.8+ only. Reuses Vale YAML loader and phrase scanner from audit_slides.py.
"""
from __future__ import annotations

import argparse
import bisect
import colorsys
import html as html_lib
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_slides as _slides  # noqa: E402

VERSION = "1.1.0"
UI_EXTS = {".html", ".htm", ".css", ".scss", ".sass", ".less", ".jsx", ".tsx", ".vue", ".svelte",
           ".astro", ".dart"}
COPY_EXTS = {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
DESIGN_NAMES = {"design.md"}

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------

RETIRED_FONTS = (
    "Inter", "Geist", "DM Sans", "Space Grotesk", "Poppins", "Roboto", "Open Sans",
    "Lato", "Montserrat", "Fraunces", "Playfair Display", "Satoshi", "Clash Display",
    "General Sans",
)
_FONT_KEYS = {re.sub(r"[^a-z]", "", f.lower()): f for f in RETIRED_FONTS}
RETIRED_FONT_URL_RE = re.compile(
    r"family=(?:" + "|".join(re.escape(f).replace(r"\ ", r"[+\s]") for f in RETIRED_FONTS) + r")(?:[:&\"'\s]|$)",
    re.I,
)
RETIRED_FONT_DECL_RE = re.compile(
    r"(?:font-family|fontFamily)\s*:\s*['\"]?(" + "|".join(re.escape(f) for f in RETIRED_FONTS) + r")['\"]?\b",
    re.I,
)
NEXT_FONT_RE = re.compile(r"import\s*\{([^}]*)\}\s*from\s*['\"]next/font/google['\"]")
GEIST_PKG_RE = re.compile(r"from\s*['\"]geist/font(?:/[\w-]+)?['\"]")
FONTSOURCE_RE = re.compile(r"@fontsource(?:-variable)?/([a-z0-9-]+)", re.I)
FLUTTER_FONT_RE = re.compile(r"\bGoogleFonts\.([a-zA-Z]+?)(?:TextTheme)?\s*\(")

SUPPRESS_RE = re.compile(r"(?:<!--|/\*|//|\{/\*)\s*audit\s*:\s*ui-ok", re.I)

# ---------------------------------------------------------------------------
# Line-level visual tells (CSS, Tailwind, JSX camelCase, Flutter)
# ---------------------------------------------------------------------------

TEXT_GRAD_CSS_RE = re.compile(
    r"(?:-webkit-)?background-clip\s*:\s*text\b|\b(?:[Ww]ebkit[Bb]|b)ackgroundClip\s*:\s*['\"`]text['\"`]",
)
GLASS_RE = re.compile(
    r"backdrop-filter\s*:\s*blur\s*\(|\bbackdrop-blur(?:-[a-z0-9\[\]]+)?\b"
    r"|\bbackdropFilter\s*:\s*['\"`]\s*blur\s*\(|\bBackdropFilter\s*\(",
    re.I,
)
CREAM_BG_RE = re.compile(r"#(?:f5f5dc|faf0e6|faebd7|fff8e1)\b", re.I)
WEIGHT_HEAVY_RE = re.compile(
    r"\bfont-(?:extrabold|black)\b|font-weight\s*:\s*(?:800|900)\b|:wght@[^\"'\s]*\b(?:800|900)\b"
    r"|\bfontWeight\s*:\s*['\"`]?(?:800|900|extrabold|extra-bold|black|heavy)\b|\bFontWeight\.w(?:800|900)\b",
    re.I,
)
MOTION_SLOP_RE = re.compile(
    r"\b(?:animate-pulse|animate-ping|animate-bounce|transition-all|hover:scale-\d+)\b|@keyframes\s+float\b"
    r"|\btransition(?:-property|Property)?\s*:\s*['\"`]?all\b"
    r"|\banimation(?:-name|Name)?\s*:\s*['\"`]?[^;'\"`\n]*\b(?:pulse|ping|bounce|float(?:ing)?)\b"
    r"|\brepeat\s*:\s*Infinity\b|\.\.repeat\(\s*(?:reverse\s*:\s*true\s*)?\)"
    r"|\bwhileHover\s*=\s*\{\{\s*scale\b",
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
# Color engine: every color syntax -> (hue deg, saturation, lightness, alpha)
# ---------------------------------------------------------------------------

Color = Tuple[float, float, float, float]

SLOP_BAND = (245.0, 345.0)   # violet -> purple -> fuchsia -> pink
SLOP_ARC = (200.0, 350.0)    # blue -> indigo -> violet -> pink: the "AI sweep"
VIVID_SAT = 0.35
VIVID_LIGHT = (0.06, 0.90)
GLOW_MIN_BLUR_PX = 8.0

TAILWIND_500 = {
    "slate": "#64748b", "gray": "#6b7280", "zinc": "#71717a", "neutral": "#737373", "stone": "#78716c",
    "red": "#ef4444", "orange": "#f97316", "amber": "#f59e0b", "yellow": "#eab308", "lime": "#84cc16",
    "green": "#22c55e", "emerald": "#10b981", "teal": "#14b8a6", "cyan": "#06b6d4", "sky": "#0ea5e9",
    "blue": "#3b82f6", "indigo": "#6366f1", "violet": "#8b5cf6", "purple": "#a855f7", "fuchsia": "#d946ef",
    "pink": "#ec4899", "rose": "#f43f5e",
}
TAILWIND_CHROMATIC = [f for f in TAILWIND_500 if f not in ("slate", "gray", "zinc", "neutral", "stone")]
TAILWIND_SHADE_LIGHT = {50: 0.97, 100: 0.94, 200: 0.88, 300: 0.78, 400: 0.66, 500: 0.55, 600: 0.45,
                        700: 0.37, 800: 0.30, 900: 0.24, 950: 0.15}
TAILWIND_DEFAULT_ACCENT_HEX = {"#6366F1", "#4F46E5", "#4338CA", "#8B5CF6", "#7C3AED", "#6D28D9",
                               "#A855F7", "#9333EA", "#7E22CE"}
MATERIAL_COLORS = {
    "purple": "#9c27b0", "deeppurple": "#673ab7", "indigo": "#3f51b5", "pink": "#e91e63",
    "purpleaccent": "#e040fb", "deeppurpleaccent": "#7c4dff", "pinkaccent": "#ff4081",
    "indigoaccent": "#536dfe", "blue": "#2196f3", "blueaccent": "#448aff", "lightblue": "#03a9f4",
    "cyan": "#00bcd4", "teal": "#009688", "green": "#4caf50", "lightgreen": "#8bc34a", "lime": "#cddc39",
    "yellow": "#ffeb3b", "amber": "#ffc107", "orange": "#ff9800", "deeporange": "#ff5722", "red": "#f44336",
    "redaccent": "#ff5252", "brown": "#795548", "grey": "#9e9e9e", "bluegrey": "#607d8b",
    "black": "#000000", "white": "#ffffff", "transparent": "#00000000",
}
CSS_NAMED = {
    "transparent": "#00000000", "white": "#ffffff", "black": "#000000", "purple": "#800080",
    "violet": "#ee82ee", "fuchsia": "#ff00ff", "magenta": "#ff00ff", "orchid": "#da70d6",
    "mediumpurple": "#9370db", "blueviolet": "#8a2be2", "darkviolet": "#9400d3", "darkorchid": "#9932cc",
    "mediumorchid": "#ba55d3", "plum": "#dda0dd", "indigo": "#4b0082", "rebeccapurple": "#663399",
    "hotpink": "#ff69b4", "deeppink": "#ff1493", "mediumvioletred": "#c71585", "slateblue": "#6a5acd",
    "mediumslateblue": "#7b68ee", "royalblue": "#4169e1", "blue": "#0000ff", "dodgerblue": "#1e90ff",
    "deepskyblue": "#00bfff", "cyan": "#00ffff", "aqua": "#00ffff", "red": "#ff0000", "orange": "#ffa500",
    "gold": "#ffd700", "lime": "#00ff00", "teal": "#008080", "navy": "#000080",
}
COLOR_TOKEN_RE = re.compile(
    r"#[0-9a-fA-F]{3,8}\b"
    r"|\b(rgba?|hsla?|oklch|oklab)\(([^()]*)\)"
    r"|\bColor\(\s*0x([0-9a-fA-F]{8})\s*\)"
    r"|\bColor\.(fromARGB|fromRGBO)\(([^()]*)\)"
    r"|\bColors\.([a-zA-Z]+)"
    r"|\bvar\(\s*(--[\w-]+)[^()]*\)"
    r"|\b(" + "|".join(sorted(CSS_NAMED, key=len, reverse=True)) + r")\b",
    re.I,
)
_NUM_RE = re.compile(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(%|deg|grad|rad|turn)?", re.I)
_LENGTH_RE = re.compile(r"(-?\d*\.?\d+)(px|rem|em)?\b")
_OPACITY_RE = re.compile(r"\.with(?:Opacity\(\s*([\d.]+)\s*\)|Values\(\s*alpha\s*:\s*([\d.]+)\s*\)|Alpha\(\s*(\d+)\s*\))")
CSS_VAR_DEF_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;{}]+)")
CSS_VAR_TAIL_RE = re.compile(r"--[\w-]+\s*:\s*[^;{}]*$")


def _rgb_color(r: float, g: float, b: float, a: float = 1.0) -> Color:
    r, g, b = (min(max(v, 0.0), 1.0) for v in (r, g, b))
    h, light, s = colorsys.rgb_to_hls(r, g, b)
    return (h * 360.0, s, light, max(0.0, min(1.0, a)))


def _hex_color(raw: str) -> Optional[Color]:
    h = raw.strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(ch * 2 for ch in h)
    if len(h) not in (6, 8):
        return None
    try:
        vals = [int(h[i:i + 2], 16) for i in range(0, len(h), 2)]
    except ValueError:
        return None
    alpha = vals[3] / 255.0 if len(vals) == 4 else 1.0
    return _rgb_color(vals[0] / 255.0, vals[1] / 255.0, vals[2] / 255.0, alpha)


def _hue(value: float, unit: str) -> float:
    if unit == "turn":
        value *= 360.0
    elif unit == "rad":
        value = math.degrees(value)
    elif unit == "grad":
        value *= 0.9
    return value % 360.0


def _oklab_to_srgb(L: float, A: float, B: float) -> Tuple[float, float, float]:
    l_ = L + 0.3963377774 * A + 0.2158037573 * B
    m_ = L - 0.1055613458 * A - 0.0638541728 * B
    s_ = L - 0.0894841775 * A - 1.2914855480 * B
    lc, mc, sc = l_ ** 3, m_ ** 3, s_ ** 3
    linear = (4.0767416621 * lc - 3.3077115913 * mc + 0.2309699292 * sc,
              -1.2684380046 * lc + 2.6097574011 * mc - 0.3413193965 * sc,
              -0.0041960863 * lc - 0.7034186147 * mc + 1.7076147010 * sc)

    def encode(x: float) -> float:
        x = min(max(x, 0.0), 1.0)
        return 12.92 * x if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055

    return encode(linear[0]), encode(linear[1]), encode(linear[2])


def _func_color(name: str, inner: str) -> Optional[Color]:
    args = [(float(m.group(1)), (m.group(2) or "").lower()) for m in _NUM_RE.finditer(inner)]
    name = name.lower()
    try:
        if name in ("rgb", "rgba"):
            ch = [(v / 100.0 if u == "%" else v / 255.0) for v, u in args[:3]]
            if len(ch) < 3:
                return None
            alpha = (args[3][0] / 100.0 if args[3][1] == "%" else args[3][0]) if len(args) > 3 else 1.0
            return _rgb_color(ch[0], ch[1], ch[2], alpha)
        if name in ("hsl", "hsla"):
            if len(args) < 3:
                return None
            hue = _hue(*args[0])
            sat, light = args[1][0] / 100.0, args[2][0] / 100.0
            alpha = (args[3][0] / 100.0 if args[3][1] == "%" else args[3][0]) if len(args) > 3 else 1.0
            r, g, b = colorsys.hls_to_rgb(hue / 360.0, min(max(light, 0.0), 1.0), min(max(sat, 0.0), 1.0))
            return _rgb_color(r, g, b, alpha)
        if name in ("oklch", "oklab"):
            if len(args) < 3:
                return None
            L = args[0][0] / 100.0 if args[0][1] == "%" else args[0][0]
            if name == "oklch":
                C = args[1][0] * 0.004 if args[1][1] == "%" else args[1][0]
                hr = math.radians(_hue(*args[2]))
                A, B = C * math.cos(hr), C * math.sin(hr)
            else:
                A = args[1][0] * 0.004 if args[1][1] == "%" else args[1][0]
                B = args[2][0] * 0.004 if args[2][1] == "%" else args[2][0]
            alpha = (args[3][0] / 100.0 if args[3][1] == "%" else args[3][0]) if len(args) > 3 else 1.0
            r, g, b = _oklab_to_srgb(L, A, B)
            return _rgb_color(r, g, b, alpha)
        if name == "fromargb":
            a, r, g, b = (v for v, _ in args[:4])
            return _rgb_color(r / 255.0, g / 255.0, b / 255.0, a / 255.0)
        if name == "fromrgbo":
            r, g, b, o = (v for v, _ in args[:4])
            return _rgb_color(r / 255.0, g / 255.0, b / 255.0, o)
    except (ValueError, IndexError):
        return None
    return None


def _token_color(m: "re.Match[str]", cvars: Dict[str, str], depth: int = 0) -> Optional[Color]:
    tok = m.group(0)
    if tok.startswith("#"):
        return _hex_color(tok)
    if m.group(1):
        return _func_color(m.group(1), m.group(2))
    if m.group(3):
        v = m.group(3)
        return _rgb_color(int(v[2:4], 16) / 255.0, int(v[4:6], 16) / 255.0, int(v[6:8], 16) / 255.0,
                          int(v[0:2], 16) / 255.0)
    if m.group(4):
        return _func_color(m.group(4), m.group(5))
    if m.group(6):
        hexv = MATERIAL_COLORS.get(m.group(6).lower())
        return _hex_color(hexv) if hexv else None
    if m.group(7):
        val = cvars.get(m.group(7))
        if not val or depth > 3:
            return None
        inner = COLOR_TOKEN_RE.search(val)
        return _token_color(inner, cvars, depth + 1) if inner else None
    if m.group(8):
        return _hex_color(CSS_NAMED[m.group(8).lower()])
    return None


def parse_color(text: str, cvars: Optional[Dict[str, str]] = None) -> Optional[Color]:
    """Parse the first color in text (hex, rgb, hsl, oklch, oklab, named, var(), Flutter)."""
    m = COLOR_TOKEN_RE.search(text)
    return _token_color(m, cvars or {}) if m else None


def _colors_in(text: str, cvars: Dict[str, str]) -> List[Tuple[str, Color]]:
    out: List[Tuple[str, Color]] = []
    for m in COLOR_TOKEN_RE.finditer(text):
        c = _token_color(m, cvars)
        if c is None:
            continue
        tail = text[m.end():m.end() + 40]
        om = _OPACITY_RE.match(tail)
        if om:
            if om.group(1):
                alpha = float(om.group(1))
            elif om.group(2):
                alpha = float(om.group(2))
            else:
                alpha = int(om.group(3)) / 255.0
            c = (c[0], c[1], c[2], alpha)
        out.append((m.group(0), c))
    return out


def _vivid(c: Color, min_alpha: float = 0.15) -> bool:
    return c[3] >= min_alpha and c[1] >= VIVID_SAT and VIVID_LIGHT[0] <= c[2] <= VIVID_LIGHT[1]


def _in(hue: float, band: Tuple[float, float]) -> bool:
    return band[0] <= hue <= band[1]


def _hue_gap(a: float, b: float) -> float:
    d = abs(a - b) % 360.0
    return min(d, 360.0 - d)


def judge_gradient(stops: Sequence[Tuple[str, Color]], kind: str) -> Optional[str]:
    """Return a reason when the stops form an AI-slop gradient, else None.

    * sweep: two or more vivid stops, all on the blue-indigo-violet-pink arc, one in the violet-pink band
    * glow blob: a radial or conic gradient whose only vivid stops sit in the violet-pink band
    * neon pair: a highly saturated violet-pink stop next to a highly saturated stop >= 60 deg away
    A single purple color, a neutral gradient, or a blue-to-cyan gradient returns None.
    """
    vivid = [(t, c) for t, c in stops if _vivid(c)]
    band = [(t, c) for t, c in vivid if _in(c[0], SLOP_BAND)]
    if not band:
        return None
    names = ", ".join(t for t, _ in vivid[:3])
    if len(vivid) >= 2 and all(_in(c[0], SLOP_ARC) for _, c in vivid):
        return "blue-violet-pink sweep: %s" % names
    if kind in ("radial", "conic") and len(band) == len(vivid) and band[0][1][3] >= 0.2:
        return "violet/pink glow blob: %s" % names
    for _, b in band:
        for _, other in vivid:
            if b[1] >= 0.8 and other[1] >= 0.8 and _hue_gap(b[0], other[0]) >= 60:
                return "neon pair: %s" % names
    return None


# ---------------------------------------------------------------------------
# Declaration-level scanning helpers
# ---------------------------------------------------------------------------

CSS_GRADIENT_CALL_RE = re.compile(r"\b(?:repeating-)?(linear|radial|conic)-gradient\s*\(", re.I)
DART_GRADIENT_CALL_RE = re.compile(r"\b(Linear|Radial|Sweep)Gradient\s*\(")
DART_SHADERMASK_RE = re.compile(r"\bShaderMask\s*\(")
DART_BOXSHADOW_RE = re.compile(r"\b(?:BoxShadow|Shadow)\s*\(")
DART_BLUR_RE = re.compile(r"\bblurRadius\s*:\s*([\d.]+)")
CSS_SHADOW_RE = re.compile(r"(?<![\w-])(?:box-shadow|text-shadow|boxShadow|textShadow)\s*:\s*", re.I)
CSS_DROP_SHADOW_RE = re.compile(r"(?<![\w-])drop-shadow\(")
TW_SHADOW_ARB_RE = re.compile(r"(?<![\w-])(?:[a-z0-9-]+:)*(?:shadow|drop-shadow)-\[([^\]\s]+)\]")
TW_SHADOW_COLOR_RE = re.compile(
    r"(?<![\w-])(?:[a-z0-9-]+:)*shadow-(" + "|".join(TAILWIND_CHROMATIC) + r")-(\d{2,3})(?:/(\d{1,3}))?(?![\w-])")
TW_GRAD_UTIL_RE = re.compile(
    r"(?<![\w-])(?:[a-z0-9-]+:)*bg-(gradient-to-[a-z]+|linear-(?:to-[a-z]+|\d+|\[[^\]\s]+\])"
    r"|radial(?:-\[[^\]\s]+\])?|conic(?:-\[[^\]\s]+\])?)(?![\w-])")
TW_STOP_RE = re.compile(
    r"(?<![\w-])(?:[a-z0-9-]+:)*(from|via|to)-(\[[^\]\s]+\]|(?:" + "|".join(TAILWIND_500)
    + r")-\d{2,3}(?:/\d{1,3})?|transparent|white|black)(?![\w-])")
TW_ACCENT_CLASS_RE = re.compile(
    r"(?<![\w-])(?:[a-z0-9-]+:)*(?:bg|text|border|ring|outline|fill|stroke|accent|decoration|caret)-"
    r"(?:indigo|violet|purple)-(?:500|600|700)(?:/\d{1,3})?(?![\w-])")


def _balanced(text: str, open_idx: int) -> Tuple[str, int]:
    """Return the text inside the parenthesis that opens at open_idx, and the closing index."""
    depth = 0
    for i in range(open_idx, len(text)):
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return text[open_idx + 1:i], i
    return text[open_idx + 1:], len(text)


def _split_depth0(value: str, sep: str = ",") -> List[str]:
    parts, depth, buf = [], 0, []
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == sep and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
    parts.append("".join(buf))
    return parts


def _css_value(text: str, start: int) -> str:
    """Read a CSS/JSX property value starting at start (quoted JSX string or CSS until ; or })."""
    if start < len(text) and text[start] in "'\"`":
        q = text[start]
        end = text.find(q, start + 1)
        return text[start + 1:end if end != -1 else len(text)]
    depth = 0
    for i in range(start, len(text)):
        ch = text[i]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        elif depth == 0 and ch in ";}\"'`":
            return text[start:i]
    return text[start:]


def _tw_stop_color(token: str, cvars: Dict[str, str]) -> Optional[Color]:
    if token.startswith("["):
        return parse_color(token[1:-1].replace("_", " "), cvars)
    if token == "transparent":
        return (0.0, 0.0, 0.0, 0.0)
    if token in ("white", "black"):
        return _hex_color("#ffffff" if token == "white" else "#000000")
    m = re.match(r"([a-z]+)-(\d{2,3})(?:/(\d{1,3}))?$", token)
    if not m or m.group(1) not in TAILWIND_500:
        return None
    base = _hex_color(TAILWIND_500[m.group(1)])
    if base is None:
        return None
    light = TAILWIND_SHADE_LIGHT.get(int(m.group(2)), base[2])
    alpha = int(m.group(3)) / 100.0 if m.group(3) else 1.0
    return (base[0], base[1], light, alpha)


def _shadow_glow(value: str, cvars: Dict[str, str]) -> Optional[str]:
    for layer in _split_depth0(value.replace("_", " ")):
        colors = _colors_in(layer, cvars)
        if not colors:
            continue
        lengths = []
        for v, unit in _LENGTH_RE.findall(COLOR_TOKEN_RE.sub(" ", layer)):
            try:
                n = float(v)
            except ValueError:
                continue
            lengths.append(n * 16.0 if unit in ("rem", "em") else n)
        blur = lengths[2] if len(lengths) >= 3 else 0.0
        if blur < GLOW_MIN_BLUR_PX:
            continue
        for tok, c in colors:
            if _vivid(c, min_alpha=0.25):
                return tok
    return None


class _LineMap:
    def __init__(self, text: str) -> None:
        self.starts = [0] + [m.end() for m in re.finditer(r"\n", text)]

    def line(self, offset: int) -> int:
        return bisect.bisect_right(self.starts, offset)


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

def _retired_font(ident: str) -> Optional[str]:
    return _FONT_KEYS.get(re.sub(r"[^a-z]", "", ident.lower()))


def _font_imports(line: str) -> List[str]:
    found: List[str] = []
    nm = NEXT_FONT_RE.search(line)
    if nm:
        for name in re.split(r"[\s,]+", nm.group(1)):
            name = name.split(" as ")[0].strip()
            font = _retired_font(name) if name else None
            if font:
                found.append("%s via next/font" % font)
    if GEIST_PKG_RE.search(line):
        found.append("Geist via geist/font")
    for m in FONTSOURCE_RE.finditer(line):
        font = _retired_font(m.group(1))
        if font:
            found.append("%s via @fontsource" % font)
    for m in FLUTTER_FONT_RE.finditer(line):
        font = _retired_font(m.group(1))
        if font:
            found.append("%s via GoogleFonts" % font)
    return found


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


DART_TEXT_RE = re.compile(
    r"\b(?:Text|SelectableText)\(\s*(?:const\s+)?(['\"])((?:\\.|(?!\1).)*)\1"
    r"|\b(?:labelText|hintText|helperText|tooltip|semanticLabel|title|label)\s*:\s*(?:const\s+)?(['\"])((?:\\.|(?!\3).)*)\3"
)


def _extract_dart_strings(text: str) -> List[Tuple[int, str]]:
    lm = _LineMap(text)
    out: List[Tuple[int, str]] = []
    for m in DART_TEXT_RE.finditer(text):
        s = m.group(2) if m.group(2) is not None else m.group(4)
        if s and not re.fullmatch(r"\$?\{?[\w.]+\}?", s):
            out.append((lm.line(m.start()), s))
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


def _scan_gradients(text: str, cvars: Dict[str, str], lm: _LineMap) -> Tuple[List[Tuple[int, str]], List[Tuple[int, int]]]:
    """Return (line, reason) hits and the character spans of every gradient value."""
    hits: List[Tuple[int, str]] = []
    spans: List[Tuple[int, int]] = []
    for rx in (CSS_GRADIENT_CALL_RE, DART_GRADIENT_CALL_RE):
        for m in rx.finditer(text):
            kind = m.group(1).lower()
            kind = "conic" if kind == "sweep" else kind
            open_idx = m.end() - 1
            inner, close = _balanced(text, open_idx)
            spans.append((m.start(), close))
            reason = judge_gradient(_colors_in(inner.replace("_", " "), cvars), kind)
            if reason:
                hits.append((lm.line(m.start()), reason))
    offset = 0
    for ln, line in enumerate(text.splitlines(), 1):
        util = TW_GRAD_UTIL_RE.search(line)
        stops = [(m.group(0), m.group(2), m.start(), m.end()) for m in TW_STOP_RE.finditer(line)]
        if stops and (util or len(stops) >= 2):
            kind = "linear"
            if util and util.group(1).startswith("radial"):
                kind = "radial"
            elif util and util.group(1).startswith("conic"):
                kind = "conic"
            colors = []
            for full, tok, s, e in stops:
                c = _tw_stop_color(tok, cvars)
                spans.append((offset + s, offset + e))
                if c is not None:
                    colors.append((full, c))
            reason = judge_gradient(colors, kind)
            if reason:
                hits.append((ln, reason))
        offset += len(line) + 1
    return hits, spans


def _scan_glows(text: str, cvars: Dict[str, str], lm: _LineMap) -> List[Tuple[int, str]]:
    hits: List[Tuple[int, str]] = []
    for m in CSS_SHADOW_RE.finditer(text):
        tok = _shadow_glow(_css_value(text, m.end()), cvars)
        if tok:
            hits.append((lm.line(m.start()), tok))
    for m in CSS_DROP_SHADOW_RE.finditer(text):
        inner, _ = _balanced(text, m.end() - 1)
        tok = _shadow_glow(inner, cvars)
        if tok:
            hits.append((lm.line(m.start()), tok))
    for m in TW_SHADOW_ARB_RE.finditer(text):
        tok = _shadow_glow(m.group(1), cvars)
        if tok:
            hits.append((lm.line(m.start()), tok))
    for m in TW_SHADOW_COLOR_RE.finditer(text):
        alpha = int(m.group(3)) / 100.0 if m.group(3) else 1.0
        if alpha >= 0.25 and int(m.group(2)) >= 200:
            hits.append((lm.line(m.start()), m.group(0).split(":")[-1]))
    for m in DART_BOXSHADOW_RE.finditer(text):
        inner, _ = _balanced(text, m.end() - 1)
        bm = DART_BLUR_RE.search(inner)
        if not bm or float(bm.group(1)) < GLOW_MIN_BLUR_PX:
            continue
        for tok, c in _colors_in(inner, cvars):
            if _vivid(c, min_alpha=0.25):
                hits.append((lm.line(m.start()), tok))
                break
    return hits


def _scan_dart_text_gradient(text: str, lm: _LineMap) -> List[int]:
    lines: List[int] = []
    for m in DART_SHADERMASK_RE.finditer(text):
        inner, _ = _balanced(text, m.end() - 1)
        if "Gradient" in inner and re.search(r"\bText\(", inner):
            lines.append(lm.line(m.start()))
    return lines


def _design_hexes(design_md: Optional[Path]) -> Set[str]:
    if design_md is None or not design_md.is_file():
        return set()
    try:
        return {normalize_hex(m.group(0)) for m in HEX_RE.finditer(design_md.read_text(encoding="utf-8-sig"))}
    except OSError:
        return set()


def audit_ui_file(path: Path, rules: Sequence[_slides.Rule], design_md: Optional[Path]) -> List[_slides.Finding]:
    text = path.read_text(encoding="utf-8-sig")
    lines = text.splitlines()
    findings: List[_slides.Finding] = []
    states = _slides.line_states(lines)
    has_root_vars = bool(re.search(r":root\s*\{[^}]*--[a-z0-9-]+", text, re.S | re.I))
    cvars = {m.group(1): m.group(2).strip() for m in CSS_VAR_DEF_RE.finditer(text)}
    lm = _LineMap(text)

    suppressed: Set[int] = set()
    for idx, line in enumerate(lines, 1):
        if SUPPRESS_RE.search(line):
            suppressed.update((idx, idx + 1))

    def add(sev: str, code: str, msg: str, ln: Optional[int], part: str) -> None:
        if ln is not None and ln in suppressed:
            return
        if any(f.code == code and f.line == ln for f in findings):
            return
        findings.append(_slides.Finding(sev, code, msg, None, ln, part))

    # Declaration-level checks (values may span several lines)
    grad_hits, grad_spans = _scan_gradients(text, cvars, lm)
    for ln, reason in grad_hits:
        add("ERROR", "UI-GRADIENT-SLOP",
            "AI-slop gradient (%s). Use a solid surface from DESIGN.md; keep brand color for one accent." % reason,
            ln, "visual")
    for ln, tok in _scan_glows(text, cvars, lm):
        add("WARNING", "UI-GLOW-SLOP",
            "Colored glow shadow (%s). Create elevation with surface contrast and 1px hairline borders." % tok,
            ln, "visual")
    for ln in _scan_dart_text_gradient(text, lm):
        add("ERROR", "UI-TEXT-GRADIENT", "Gradient text via ShaderMask. Use a solid high-contrast text color.",
            ln, "visual")

    raw_hexes: Set[str] = set()
    reported_arb = 0
    accent_hits: List[Tuple[int, str]] = []
    design_hexes = _design_hexes(design_md)
    has_contract = design_md is not None or has_root_vars
    offset = 0

    for idx, line in enumerate(lines, 1):
        line_start = offset
        offset += len(line) + 1
        if idx in suppressed:
            continue

        for m in RETIRED_FONT_URL_RE.finditer(line):
            add("WARNING", "UI-FONT-DEFAULT",
                "Retired AI-default font imported (%s). Pick a register-matched font (references/06-typography.md)."
                % m.group(0).rstrip(":&\"' "), idx, "typography")
        for m in RETIRED_FONT_DECL_RE.finditer(line):
            add("WARNING", "UI-FONT-DEFAULT", "Retired AI-default typeface '%s' declared as primary font." % m.group(1),
                idx, "typography")
        for desc in _font_imports(line):
            add("WARNING", "UI-FONT-DEFAULT",
                "Retired AI-default font imported (%s). Pick a register-matched font (references/06-typography.md)."
                % desc, idx, "typography")

        if TEXT_GRAD_CSS_RE.search(line) or ("bg-clip-text" in line and "text-transparent" in line):
            add("ERROR", "UI-TEXT-GRADIENT", "Gradient text detected. Use solid high-contrast text color.",
                idx, "visual")
        if GLASS_RE.search(line):
            add("WARNING", "UI-GLASS-SLOP",
                "Glassmorphism blur detected. Use an opaque raised surface unless requested by product media overlay.",
                idx, "visual")
        cm = CREAM_BG_RE.search(line)
        if cm:
            add("WARNING", "UI-CREAM-BG",
                "Generic cream/beige fallback hex (%s). Define a world-tinted neutral ramp in DESIGN.md." % cm.group(0),
                idx, "color")
        if WEIGHT_HEAVY_RE.search(line):
            add("WARNING", "UI-WEIGHT-HEAVY",
                "Extra-bold weight 800/900 detected. Keep body at 400-500 and headings at 500-600; scale size for hierarchy.",
                idx, "typography")
        if ALLCAPS_TW_RE.search(line):
            add("WARNING", "UI-ALLCAPS-TRACKED", "Wide-tracked all-caps label detected. Use sentence case with normal tracking.",
                idx, "typography")
        mm = MOTION_SLOP_RE.search(line)
        if mm:
            add("WARNING", "UI-MOTION-SLOP",
                "Decorative/looping motion tell (%s). Animate only state changes and user feedback." % mm.group(0).strip(),
                idx, "motion")

        bad_space = [m.group(0) for m in ARB_SPACE_RE.finditer(line)
                     if int(m.group(2)) > 4 and int(m.group(2)) % 4 != 0]
        if bad_space:
            reported_arb += 1
            if reported_arb <= 5:
                add("WARNING", "UI-SPACING-ARBITRARY",
                    "Off-grid spacing (%s). Snap spacing to multiples of the 4px base grid." % ", ".join(bad_space[:3]),
                    idx, "spacing")

        decorative = bool(re.search(r"shadow", line, re.I))  # shadow colors are judged by UI-GLOW-SLOP
        for hm in HEX_RE.finditer(line):
            h = normalize_hex(hm.group(0))
            if h not in ("#FFFFFF", "#000000"):
                raw_hexes.add(h)
            pos = line_start + hm.start()
            in_gradient = any(s <= pos <= e for s, e in grad_spans)
            is_var_def = bool(CSS_VAR_TAIL_RE.search(line[:hm.start()]))
            if (h in TAILWIND_DEFAULT_ACCENT_HEX and not is_var_def and not in_gradient and not decorative
                    and h not in design_hexes):
                accent_hits.append((idx, hm.group(0)))
        if not has_contract:
            for am in TW_ACCENT_CLASS_RE.finditer(line):
                accent_hits.append((idx, am.group(0).split(":")[-1]))

    if reported_arb > 5:
        findings.append(_slides.Finding(
            "INFO", "UI-SPACING-ARBITRARY",
            "%d additional lines also contain off-4px arbitrary spacing utilities." % (reported_arb - 5),
            None, None, "spacing",
        ))

    if accent_hits:
        sample = ", ".join(sorted({t for _, t in accent_hits})[:3])
        add("WARNING", "UI-DEFAULT-ACCENT",
            "Tailwind default indigo/violet accent used raw (%s; %d occurrence%s). Declare the brand color as a "
            "token in DESIGN.md or :root, or choose a product-specific hue."
            % (sample, len(accent_hits), "" if len(accent_hits) == 1 else "s"),
            accent_hits[0][0], "color")

    if len(raw_hexes) >= 4 and design_md is None and not has_root_vars:
        findings.append(_slides.Finding(
            "WARNING", "UI-NO-CONTRACT",
            "%d distinct raw hex colors used with no DESIGN.md contract or :root CSS tokens." % len(raw_hexes),
            None, None, "contract",
        ))

    suffix = path.suffix.lower()
    if suffix in COPY_EXTS or suffix == ".dart":
        copy_lines = _extract_visible_html_lines(text) if suffix in COPY_EXTS else _extract_dart_strings(text)
        for ln, copy_line in copy_lines:
            off, disabled = states[ln - 1] if ln - 1 < len(states) else (False, frozenset())
            if ln in suppressed:
                continue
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
    findings.sort(key=lambda f: (f.line is None, f.line or 0))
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
        description="Deterministic anti-slop auditor for UI HTML/CSS/JSX/Vue/Svelte/Dart and DESIGN.md token contracts.",
    )
    ap.add_argument("paths", nargs="+", help="UI files, DESIGN.md, or directories to scan")
    ap.add_argument("--design-md", help="explicit path to DESIGN.md contract")
    ap.add_argument("--rules", default=str(_slides.DEFAULT_RULES_DIR), help="Vale AntiSlop rules folder")
    ap.add_argument("--no-phrases", action="store_true", help="skip Vale copy scanning on UI text")
    ap.add_argument("--strict", action="store_true", help="fail gate on WARNING as well as ERROR")
    ap.add_argument("--format", choices=("text", "json", "github"), default="text",
                    help="output format; github prints workflow annotations for pull requests")
    ap.add_argument("--json", action="store_true", help="same as --format json")
    ap.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    args = build_parser().parse_args(argv)
    fmt = "json" if args.json else args.format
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
    failed = totals["ERROR"] > 0 or (args.strict and totals["WARNING"] > 0)
    if fmt == "json":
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
    elif fmt == "github":
        for r in results:
            for f in r["findings"]:
                print(_slides.github_annotation(r["file"], f))
        print("Summary: %d error, %d warning, %d info. Gate: %s" % (
            totals["ERROR"], totals["WARNING"], totals["INFO"], "FAILED" if failed else "PASSED"))
    else:
        for r in results:
            print("== %s  [%s]" % (r["file"], r["mode"]))
            if not r["findings"]:
                print("  (no findings)")
            for f in r["findings"]:
                print("  %-7s %-5s %-10s %-21s %s" % (f.severity, f.where(), f.part or "-", f.code, f.message))
            print()
        print("Summary: %d error, %d warning, %d info. Gate: %s" % (
            totals["ERROR"], totals["WARNING"], totals["INFO"],
            "FAILED" if failed else "PASSED",
        ))

    if input_errors:
        return 2
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
