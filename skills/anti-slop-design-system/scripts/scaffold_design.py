#!/usr/bin/env python3
"""scaffold_design.py - generate a WCAG-verified DESIGN.md contract or CSS variables from 8 registers.

Prevents falling back to generic "plain gray + Inter" templates by encoding concrete world palettes,
non-retired typography pairings from references/06-typography.md, and mathematically checked contrast ratios.

Standard library Python 3.8+ only.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Dict, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_ui import contrast_ratio  # noqa: E402

REGISTERS: Dict[str, dict] = {
    "technical-precision": {
        "title": "Technical Precision",
        "use_for": "Developer tools, security consoles, system dashboards, engineering docs",
        "character": "exact, restrained, high-signal",
        "world": "oscilloscope grid, anodized aluminum, monospace telemetry",
        "heading_font": "IBM Plex Sans",
        "body_font": "IBM Plex Sans",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Bahnschrift SemiBold / Segoe UI (Windows) or Franklin Gothic Demi / Book; code Consolas",
        "fonts_url": "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap",
        "rejected": "Inter, Geist (overused SaaS defaults)",
        "light": {
            "--color-bg": "#F8FAFC", "--color-surface": "#EFF3F8", "--color-text": "#0F172A",
            "--color-text-muted": "#475569", "--color-border": "#CBD5E1", "--color-border-strong": "#64748B",
            "--color-brand": "#1D4ED8", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B91C1C", "--color-success": "#047857", "--color-warning": "#92400E",
        },
        "dark": {
            "--color-bg": "#0B1120", "--color-surface": "#131C31", "--color-text": "#F1F5F9",
            "--color-text-muted": "#94A3B8", "--color-border": "#1E293B", "--color-border-strong": "#64748B",
            "--color-brand": "#60A5FA", "--color-on-brand": "#0B1120",
            "--color-danger": "#F87171", "--color-success": "#34D399", "--color-warning": "#FBBF24",
        },
    },
    "warm-editorial": {
        "title": "Warm Editorial",
        "use_for": "Essays, invoicing/billing products, long-form reports, publishing platforms",
        "character": "exact, steady, slightly warm",
        "world": "cotton paper, carbon ink, stamped ember seal",
        "heading_font": "Newsreader",
        "body_font": "Hanken Grotesk",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Georgia / Gill Sans MT (avoid Georgia on metric-heavy slides because of old-style digits)",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:opsz,wght@6..72,400;6..72,500&display=swap",
        "rejected": "Fraunces + Inter (overused AI editorial template)",
        "light": {
            "--color-bg": "#F7F4EE", "--color-surface": "#EFE9DF", "--color-text": "#1F1B16",
            "--color-text-muted": "#5E554A", "--color-border": "#DCD4C6", "--color-border-strong": "#7D7366",
            "--color-brand": "#B43C0F", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B42318", "--color-success": "#067647", "--color-warning": "#8A5A00",
        },
        "dark": {
            "--color-bg": "#171411", "--color-surface": "#221E19", "--color-text": "#F2EDE4",
            "--color-text-muted": "#B5AA9C", "--color-border": "#332D25", "--color-border-strong": "#7A7063",
            "--color-brand": "#F07B52", "--color-on-brand": "#171411",
            "--color-danger": "#FF8A80", "--color-success": "#5DD39E", "--color-warning": "#F5B94A",
        },
    },
    "calm-scholarly": {
        "title": "Calm Scholarly",
        "use_for": "Research labs, thesis portals, academic seminars, humanities repositories",
        "character": "measured, archival, unhurried",
        "world": "typeset monograph, matte stock, archival indigo ink",
        "heading_font": "Source Serif 4",
        "body_font": "Source Sans 3",
        "mono_font": "Source Code Pro",
        "pptx_fonts": "Cambria / Calibri (lining figures for slides with citations and metrics)",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Source+Code+Pro:wght@400;500&family=Source+Sans+3:wght@400;500;600&family=Source+Serif+4:wght@500;600&display=swap",
        "rejected": "Playfair Display + Roboto (generic blog defaults)",
        "light": {
            "--color-bg": "#FAF9F6", "--color-surface": "#F0EFEA", "--color-text": "#1C1D21",
            "--color-text-muted": "#525560", "--color-border": "#D6D5CE", "--color-border-strong": "#717580",
            "--color-brand": "#273B7A", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#A82424", "--color-success": "#176B45", "--color-warning": "#855800",
        },
        "dark": {
            "--color-bg": "#121318", "--color-surface": "#1B1D24", "--color-text": "#ECEEF2",
            "--color-text-muted": "#A3A8B5", "--color-border": "#2A2D38", "--color-border-strong": "#6F7485",
            "--color-brand": "#8BA4F5", "--color-on-brand": "#121318",
            "--color-danger": "#F88B8B", "--color-success": "#5FD19B", "--color-warning": "#F2BC52",
        },
    },
    "civic-institutional": {
        "title": "Civic Institutional",
        "use_for": "Public services, government portals, SOP handbooks, compliance systems",
        "character": "clear, accountable, direct",
        "world": "public service counter, printed dossier, signal blue",
        "heading_font": "Public Sans",
        "body_font": "Public Sans",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Franklin Gothic Demi / Franklin Gothic Book; Windows: Segoe UI Semibold / Segoe UI",
        "fonts_url": "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Public+Sans:wght@400;500;600&display=swap",
        "rejected": "Open Sans, Roboto (default portal templates)",
        "light": {
            "--color-bg": "#FFFFFF", "--color-surface": "#F3F5F8", "--color-text": "#121820",
            "--color-text-muted": "#4B5563", "--color-border": "#D1D5DB", "--color-border-strong": "#6B7280",
            "--color-brand": "#16529A", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B42318", "--color-success": "#067647", "--color-warning": "#8A5A00",
        },
        "dark": {
            "--color-bg": "#0E131B", "--color-surface": "#161E29", "--color-text": "#F3F6FA",
            "--color-text-muted": "#9CA8B8", "--color-border": "#263140", "--color-border-strong": "#6B7B8F",
            "--color-brand": "#7CB2F5", "--color-on-brand": "#0E131B",
            "--color-danger": "#FF8A80", "--color-success": "#5DD39E", "--color-warning": "#F5B94A",
        },
    },
    "friendly-product": {
        "title": "Friendly Product",
        "use_for": "Consumer productivity apps, student tools, workspace SaaS",
        "character": "approachable, nimble, grounded",
        "world": "field notebook, matte graphite, botanical pine",
        "heading_font": "Schibsted Grotesk",
        "body_font": "Hanken Grotesk",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Trebuchet MS (single family) or Segoe UI",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&family=Schibsted+Grotesk:wght@500;600&display=swap",
        "rejected": "Poppins, Montserrat (generic startup defaults)",
        "light": {
            "--color-bg": "#FAFAFA", "--color-surface": "#F0F2F1", "--color-text": "#181C1B",
            "--color-text-muted": "#525C58", "--color-border": "#D6DCD9", "--color-border-strong": "#6B7772",
            "--color-brand": "#0F6A5B", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B91C1C", "--color-success": "#0F6A5B", "--color-warning": "#92400E",
        },
        "dark": {
            "--color-bg": "#111514", "--color-surface": "#1A201E", "--color-text": "#EEF2F0",
            "--color-text-muted": "#9EA9A4", "--color-border": "#29322F", "--color-border-strong": "#6B7873",
            "--color-brand": "#4FD1B8", "--color-on-brand": "#111514",
            "--color-danger": "#F87171", "--color-success": "#4FD1B8", "--color-warning": "#FBBF24",
        },
    },
    "data-dense": {
        "title": "Data-Dense",
        "use_for": "Analytics dashboards, experiment benchmarks, tabular reporting",
        "character": "compact, tabular, comparative",
        "world": "calibration chart, fine hairline table, Okabe-Ito blue",
        "heading_font": "IBM Plex Sans",
        "body_font": "IBM Plex Sans",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Segoe UI + Bahnschrift Condensed tables (Windows) or Calibri",
        "fonts_url": "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500;600&display=swap",
        "rejected": "Inter without tabular-nums",
        "light": {
            "--color-bg": "#FFFFFF", "--color-surface": "#F4F6F9", "--color-text": "#14161A",
            "--color-text-muted": "#535B68", "--color-border": "#D9DDE3", "--color-border-strong": "#6E7785",
            "--color-brand": "#0072B2", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B42318", "--color-success": "#006C4E", "--color-warning": "#8A5A00",
        },
        "dark": {
            "--color-bg": "#0F1115", "--color-surface": "#171A21", "--color-text": "#E8EAED",
            "--color-text-muted": "#A3A9B5", "--color-border": "#2A2F3A", "--color-border-strong": "#6B7380",
            "--color-brand": "#56B4E9", "--color-on-brand": "#0F1115",
            "--color-danger": "#FF8A80", "--color-success": "#5DD39E", "--color-warning": "#F5B94A",
        },
    },
    "high-legibility": {
        "title": "High-Legibility",
        "use_for": "Learning modules, accessibility-first interfaces, field mobile forms",
        "character": "unmistakable, open, sturdy",
        "world": "wayfinding signage, crisp matte white, high-contrast ink",
        "heading_font": "Atkinson Hyperlegible Next",
        "body_font": "Atkinson Hyperlegible Next",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Verdana or Segoe UI (distinct I/l/1 and O/0 glyphs)",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;500;600&family=IBM+Plex+Mono:wght@400;500&display=swap",
        "rejected": "Lato, Inter (ambiguous Il1 glyphs at small sizes)",
        "light": {
            "--color-bg": "#FFFFFF", "--color-surface": "#F2F4F7", "--color-text": "#0D1117",
            "--color-text-muted": "#3E4652", "--color-border": "#C5CCD6", "--color-border-strong": "#5C6675",
            "--color-brand": "#0A4DA2", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#991B1B", "--color-success": "#065F46", "--color-warning": "#78350F",
        },
        "dark": {
            "--color-bg": "#0A0D12", "--color-surface": "#141922", "--color-text": "#F8FAFC",
            "--color-text-muted": "#B6C0CE", "--color-border": "#2A3442", "--color-border-strong": "#798699",
            "--color-brand": "#7CC0FF", "--color-on-brand": "#0A0D12",
            "--color-danger": "#FCA5A5", "--color-success": "#6EE7B7", "--color-warning": "#FCD34D",
        },
    },
    "expressive-event": {
        "title": "Expressive Event",
        "use_for": "Workshop portals, symposiums, release pages, short-title posters",
        "character": "crisp, rhythmic, assertive",
        "world": "letterpress poster, warm stock, vermillion ink",
        "heading_font": "Bricolage Grotesque",
        "body_font": "Schibsted Grotesk",
        "mono_font": "IBM Plex Mono",
        "pptx_fonts": "Rockwell or Century Gothic (short titles) / Trebuchet MS",
        "fonts_url": "https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;600&family=IBM+Plex+Mono:wght@400;500&family=Schibsted+Grotesk:wght@400;500;600&display=swap",
        "rejected": "Space Grotesk, Clash Display (overused AI event defaults)",
        "light": {
            "--color-bg": "#FCFBF8", "--color-surface": "#F2EFE8", "--color-text": "#181512",
            "--color-text-muted": "#595248", "--color-border": "#DBD5C9", "--color-border-strong": "#756D60",
            "--color-brand": "#C2410C", "--color-on-brand": "#FFFFFF",
            "--color-danger": "#B91C1C", "--color-success": "#047857", "--color-warning": "#92400E",
        },
        "dark": {
            "--color-bg": "#141210", "--color-surface": "#201C18", "--color-text": "#F7F4EE",
            "--color-text-muted": "#B4ACA0", "--color-border": "#332E28", "--color-border-strong": "#7A7065",
            "--color-brand": "#FB923C", "--color-on-brand": "#141210",
            "--color-danger": "#F87171", "--color-success": "#34D399", "--color-warning": "#FBBF24",
        },
    },
}

# Cross-media choices per register (references/08-visual-direction.md). Office fonts ship with Windows
# and Office, so slides and documents render the same on a third-party PC (06 §3-§4).
MEDIA: Dict[str, dict] = {
    "technical-precision": {
        "slides": ("Franklin Gothic Demi", "Franklin Gothic Book"), "document": ("Franklin Gothic Demi", "Cambria"),
        "mono": "Consolas", "motif": "grid", "illustration": ("outline", 1.5, "square"),
    },
    "warm-editorial": {
        "slides": ("Georgia", "Gill Sans MT"), "document": ("Gill Sans MT", "Georgia"),
        "mono": "Consolas", "motif": "rules", "illustration": ("flat", 1.25, "round"),
    },
    "calm-scholarly": {
        "slides": ("Cambria", "Calibri"), "document": ("Cambria", "Cambria"),
        "mono": "Consolas", "motif": "none", "illustration": ("outline", 1.0, "round"),
    },
    "civic-institutional": {
        "slides": ("Franklin Gothic Demi", "Franklin Gothic Book"), "document": ("Franklin Gothic Demi", "Franklin Gothic Book"),
        "mono": "Consolas", "motif": "none", "illustration": ("flat", 1.5, "square"),
    },
    "friendly-product": {
        "slides": ("Trebuchet MS", "Trebuchet MS"), "document": ("Trebuchet MS", "Trebuchet MS"),
        "mono": "Consolas", "motif": "dots", "illustration": ("flat", 2.0, "round"),
    },
    "data-dense": {
        "slides": ("Calibri", "Calibri"), "document": ("Calibri", "Cambria"),
        "mono": "Consolas", "motif": "dots", "illustration": ("outline", 1.0, "square"),
    },
    "high-legibility": {
        "slides": ("Verdana", "Verdana"), "document": ("Verdana", "Verdana"),
        "mono": "Consolas", "motif": "none", "illustration": ("flat", 2.5, "round"),
    },
    "expressive-event": {
        "slides": ("Rockwell", "Trebuchet MS"), "document": ("Rockwell", "Trebuchet MS"),
        "mono": "Consolas", "motif": "contour", "illustration": ("duotone", 2.0, "round"),
    },
}
MOTIFS = ("none", "grid", "dots", "contour", "circuit", "rules", "waves")


def render_tokens(register: str, product: str, lang: str, direction: Dict[str, str], motif: Optional[str]) -> str:
    """Cross-media token file read by pptx-anti-slop kit.js and make_doc_template.py."""
    import json

    reg, med = REGISTERS[register], MEDIA[register]

    def palette(p: Dict[str, str]) -> Dict[str, str]:
        return {k.replace("--color-", "").replace("-", "_"): v for k, v in p.items()}

    style, stroke, corner = med["illustration"]
    data = {
        "format": "anti-slop-tokens/1",
        "register": register,
        "product": product,
        "lang": lang,
        "direction": {
            "character": direction.get("character") or reg["character"],
            "world": direction.get("world") or reg["world"],
            "moment": direction.get("moment") or "",
            "signature": direction.get("signature") or "",
        },
        "color": {"light": palette(reg["light"]), "dark": palette(reg["dark"]),
                  "data": ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#56B4E9", "#CC79A7"]},
        "type": {
            "web": {"heading": reg["heading_font"], "body": reg["body_font"], "mono": reg["mono_font"]},
            "slides": {"heading": med["slides"][0], "body": med["slides"][1], "mono": med["mono"]},
            "document": {"heading": med["document"][0], "body": med["document"][1], "mono": med["mono"]},
        },
        "motif": motif or med["motif"],
        "illustration": {"style": style, "stroke_pt": stroke, "corner": corner},
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


TOKEN_ROLES = [
    ("--color-bg", "page background", None),
    ("--color-surface", "panel, drawer, code block", None),
    ("--color-text", "primary body and headings", "--color-bg"),
    ("--color-text-muted", "secondary text, captions", "--color-bg"),
    ("--color-border", "hairline separator", None),
    ("--color-border-strong", "input and control boundary", "--color-bg"),
    ("--color-brand", "one primary action per screen, links", None),
    ("--color-on-brand", "text over brand background", "--color-brand"),
    ("--color-danger", "error, destructive action", "--color-bg"),
    ("--color-success", "success state", "--color-bg"),
    ("--color-warning", "warning state", "--color-bg"),
]


def render_design_md(register: str, product: str, summary: str, lang: str) -> str:
    reg = REGISTERS[register]
    light, dark = reg["light"], reg["dark"]
    rows = []
    for tok, role, bg_ref in TOKEN_ROLES:
        if bg_ref:
            lc = contrast_ratio(light[tok], light[bg_ref])
            dc = contrast_ratio(dark[tok], dark[bg_ref])
            ratio_str = "%.1f / %.1f" % (lc, dc)
        else:
            ratio_str = "-"
        rows.append("| %s | %s | %s | %s | %s |" % (tok, light[tok], dark[tok], role, ratio_str))

    num_fmt = "id-ID: 1.200,5" if lang == "id-ID" else "en-US: 1,200.5"
    lines = [
        "# DESIGN.md - %s" % product,
        "",
        "> Visual contract. UI code reads tokens from this file only. Change this file before changing styles.",
        "",
        "## 1. Product and Reading Context",
        "- Product: %s" % summary,
        "- Character: %s · World: %s" % (reg["character"], reg["world"]),
        "- Register: `%s` (%s)" % (register, reg["use_for"]),
        "- Moment: <1-2 focal points carrying visual richness> · Signature: <1 consistent product detail>",
        "- Page scope: 1 primary goal per non-overview page; keep only components required for that goal (overview dashboard excepted)",
        "- Language & number format: %s" % num_fmt,
        "",
        "## 2. Color Tokens (Role-Based, WCAG Verified)",
        "| Token | Light | Dark | Role | Contrast (L / D) |",
        "|---|---|---|---|---|",
        *rows,
        "",
        "Color rules:",
        "- No purple/pink or neon gradients unless explicitly tied to an existing brand mark.",
        "- Semantic tokens (`danger`, `success`, `warning`) are reserved for status, never decoration.",
        "- Never convey status by color alone; pair with label text or a functional line icon.",
        "",
        "## 3. Typography",
        "- Register: `%s`" % register,
        "- Families: heading `%s` / body `%s` / mono `%s`" % (reg["heading_font"], reg["body_font"], reg["mono_font"]),
        "- PPTX system fallback: %s" % reg["pptx_fonts"],
        "- Cross-media (08): slides %s / %s; documents %s / %s; motif `%s`; illustration %s, %s pt stroke, %s corners"
        % (MEDIA[register]["slides"] + MEDIA[register]["document"] + (MEDIA[register]["motif"],)
           + MEDIA[register]["illustration"]),
        "- Google Fonts CSS: `%s`" % reg["fonts_url"],
        "- Rejected defaults: %s" % reg["rejected"],
        "- Type scale (1.25 ratio, 16 px base): 12 · 14 · 16 · 20 · 25 · 31 · 39 · 49",
        "- Line length: 60-75 characters (`max-width: 68ch`); tabular figures (`font-variant-numeric: tabular-nums`) in tables and KPIs.",
        "- Weights: 400 body, 500-600 headings. Avoid 800-900 weights.",
        "",
        "## 4. Spacing, Radius, and Elevation",
        "- Spacing (4 px grid): 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96",
        "- Intra-group spacing <= half of inter-group spacing.",
        "- Radius: 0 (tables) · 6 (controls) · 12 (dialogs). Nested radius: `inner = outer - padding` (min 4).",
        "- Elevation: 0 (default) · 1 (dropdown, popover) · 2 (dialog). No drop shadows on static content cards.",
        "",
        "## 5. Motion",
        "- Durations: 120 ms (hover/focus) · 200 ms (small enter/exit) · 320 ms (panel/drawer).",
        "- Easing: `cubic-bezier(0.2, 0, 0, 1)` enter; `cubic-bezier(0.3, 0, 1, 1)` exit. Respect `prefers-reduced-motion`.",
        "",
        "## 6. Breakpoints",
        "390 (mobile) · 768 (tablet) · 1024 (small laptop) · 1440 (desktop)",
        "",
    ]
    return "\n".join(lines)


def render_css(register: str) -> str:
    reg = REGISTERS[register]
    light_lines = "\n".join("  %s: %s;" % (k, v) for k, v in reg["light"].items())
    dark_lines = "\n".join("  %s: %s;" % (k, v) for k, v in reg["dark"].items())
    return (
        "/* Generated by anti-slop-design-system (%s) */\n"
        ":root {\n"
        "  --font-heading: \"%s\", system-ui, sans-serif;\n"
        "  --font-body: \"%s\", system-ui, sans-serif;\n"
        "  --font-mono: \"%s\", monospace;\n"
        "%s\n"
        "}\n\n"
        "[data-theme=\"dark\"] {\n"
        "%s\n"
        "}\n"
    ) % (register, reg["heading_font"], reg["body_font"], reg["mono_font"], light_lines, dark_lines)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="scaffold_design.py",
        description="Scaffold a WCAG-verified DESIGN.md contract or CSS variables from 8 typography & color registers.",
    )
    ap.add_argument("--list", action="store_true", help="list available registers and exit")
    ap.add_argument("--register", choices=sorted(REGISTERS.keys()), default="technical-precision",
                    help="target design register (default: technical-precision)")
    ap.add_argument("--product", default="Product Name", help="product or project name")
    ap.add_argument("--summary", default="Concrete description of what this product does and for whom.",
                    help="one-sentence product summary")
    ap.add_argument("--lang", choices=("en-US", "id-ID"), default="en-US", help="locale for number formatting")
    ap.add_argument("--format", choices=("md", "css", "tokens"), default="md",
                    help="output format: DESIGN.md, CSS vars, or cross-media design-tokens.json (slides, documents)")
    ap.add_argument("--motif", choices=MOTIFS, help="background motif drawn from the world (tokens only; default per register)")
    for key in ("character", "world", "moment", "signature"):
        ap.add_argument("--" + key, default="", help="direction line %s (tokens only; 08 §2)" % key)
    ap.add_argument("--out", help="output file path (prints to stdout if omitted)")
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.list:
        for key, reg in REGISTERS.items():
            print("%-20s  %s / %s  (%s)" % (key, reg["heading_font"], reg["body_font"], reg["use_for"]))
        return 0
    if args.format == "tokens":
        direction = {k: getattr(args, k) for k in ("character", "world", "moment", "signature")}
        content = render_tokens(args.register, args.product, args.lang, direction, args.motif)
    elif args.format == "css":
        content = render_css(args.register)
    else:
        content = render_design_md(args.register, args.product, args.summary, args.lang)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(content, encoding="utf-8")
        print("Wrote %s (%s)" % (out_path, args.register))
    else:
        print(content)
    return 0


if __name__ == "__main__":
    sys.exit(main())
