"""Summarize the house style of a reference deck so a new deck can match it.

Usage:
    python scripts/analyze_deck.py reference.pptx [--json]

Reads a .pptx or .potx someone else made (an institution's template, last year's briefing)
and prints what a new deck should copy: slide size, theme fonts and colors, the fonts and
sizes text actually uses, the colors shapes and text use most, layouts in use, and words,
pictures, charts, and tables per slide. It reports; it does not judge. Run audit_slides.py
for the anti-slop verdict. Standard library only (defusedxml is used when installed).
"""

import argparse
import json
import re
import statistics
import sys
import zipfile
from collections import Counter
from pathlib import Path

try:  # reference decks come from other people: prefer the hardened parser when present
    from defusedxml.ElementTree import fromstring
except ImportError:  # pragma: no cover - stdlib fallback
    from xml.etree.ElementTree import fromstring

A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
EMU = 914400.0


def _slide_order(z: zipfile.ZipFile) -> list:
    """Slide part names in presentation order (falls back to file-name order)."""
    try:
        pres = fromstring(z.read("ppt/presentation.xml"))
        rels = fromstring(z.read("ppt/_rels/presentation.xml.rels"))
        target = {r.get("Id"): "ppt/" + r.get("Target").lstrip("/").replace("ppt/", "", 1) for r in rels.iter(f"{PR}Relationship")}
        order = [target.get(s.get(f"{R}id")) for s in pres.iter(f"{P}sldId")]
        return [o for o in order if o and o in z.namelist()]
    except (KeyError, SyntaxError):
        names = [n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)]
        return sorted(names, key=lambda n: int(re.findall(r"\d+", n)[-1]))


def _layout_name(z: zipfile.ZipFile, slide: str) -> str:
    rel = slide.replace("slides/", "slides/_rels/") + ".rels"
    if rel not in z.namelist():
        return "-"
    for r in fromstring(z.read(rel)).iter(f"{PR}Relationship"):
        if r.get("Type", "").endswith("/slideLayout"):
            part = "ppt/slideLayouts/" + Path(r.get("Target")).name
            if part in z.namelist():
                cs = fromstring(z.read(part)).find(f"{P}cSld")
                return (cs.get("name") if cs is not None else None) or Path(part).stem
    return "-"


def analyze(path: Path) -> dict:
    with zipfile.ZipFile(path) as z:
        out = {"file": str(path)}
        pres = fromstring(z.read("ppt/presentation.xml"))
        sz = pres.find(f"{P}sldSz")
        if sz is not None:
            out["slide_size_in"] = [round(int(sz.get("cx")) / EMU, 3), round(int(sz.get("cy")) / EMU, 3)]
        themes = sorted(n for n in z.namelist() if re.match(r"ppt/theme/theme\d+\.xml$", n))
        if themes:
            th = fromstring(z.read(themes[0]))
            maj, mnr = th.find(f".//{A}majorFont/{A}latin"), th.find(f".//{A}minorFont/{A}latin")
            out["theme_fonts"] = {"major": maj.get("typeface") if maj is not None else None,
                                  "minor": mnr.get("typeface") if mnr is not None else None}
            scheme = th.find(f".//{A}clrScheme")
            colors = {}
            if scheme is not None:
                for slot in scheme:
                    c = slot.find(f"{A}srgbClr")
                    s = slot.find(f"{A}sysClr")
                    colors[slot.tag.replace(A, "")] = (c.get("val") if c is not None
                                                       else s.get("lastClr") if s is not None else None)
            out["theme_colors"] = colors

        fonts, sizes, colors, layouts = Counter(), Counter(), Counter(), Counter()
        slides = []
        for i, part in enumerate(_slide_order(z), 1):
            root = fromstring(z.read(part))
            words = 0
            for run in root.iter(f"{A}r"):
                t = run.find(f"{A}t")
                text = (t.text or "") if t is not None else ""
                n = len(text.split())
                if not n:
                    continue
                words += n
                rpr = run.find(f"{A}rPr")
                if rpr is not None:
                    latin = rpr.find(f"{A}latin")
                    if latin is not None and latin.get("typeface"):
                        fonts[latin.get("typeface")] += n
                    if rpr.get("sz"):
                        sizes[int(rpr.get("sz")) / 100] += n
            for c in root.iter(f"{A}srgbClr"):
                colors[c.get("val", "").upper()] += 1
            name = _layout_name(z, part)
            layouts[name] += 1
            slides.append({
                "slide": i, "layout": name, "words": words,
                "pictures": sum(1 for _ in root.iter(f"{P}pic")),
                "charts": sum(1 for g in root.iter(f"{A}graphicData") if g.get("uri", "").endswith("/chart")),
                "tables": sum(1 for _ in root.iter(f"{A}tbl")),
                "notes": f"ppt/notesSlides/notesSlide{re.findall(r'[0-9]+', part)[-1]}.xml" in z.namelist(),
            })
        out["fonts_by_words"] = fonts.most_common(8)
        out["sizes_pt_by_words"] = sorted(sizes.most_common(10))
        out["colors_srgb"] = colors.most_common(10)
        out["layouts"] = layouts.most_common()
        out["slides"] = slides
        ws = [s["words"] for s in slides]
        out["words_per_slide"] = {"median": statistics.median(ws) if ws else 0, "max": max(ws) if ws else 0}
        return out


def report(d: dict) -> str:
    lines = [f"== {d['file']}"]
    if "slide_size_in" in d:
        w, h = d["slide_size_in"]
        tag = "LAYOUT_WIDE" if abs(w - 13.333) < 0.01 else "LAYOUT_16x9" if abs(w - 10) < 0.01 else "custom"
        lines.append(f"Slide size   : {w} x {h} in ({tag})")
    if d.get("theme_fonts"):
        lines.append(f"Theme fonts  : title {d['theme_fonts']['major']} / body {d['theme_fonts']['minor']}")
    if d.get("theme_colors"):
        lines.append("Theme colors : " + ", ".join(f"{k}={v}" for k, v in d["theme_colors"].items() if v))
    lines.append("Run fonts    : " + (", ".join(f"{f} ({n} words)" for f, n in d["fonts_by_words"]) or "theme only"))
    lines.append("Sizes (pt)   : " + (", ".join(f"{s:g} ({n})" for s, n in d["sizes_pt_by_words"]) or "inherited"))
    lines.append("Colors       : " + (", ".join(f"{c} x{n}" for c, n in d["colors_srgb"]) or "theme colors only"))
    lines.append("Layouts      : " + ", ".join(f"{n} x{k}" for n, k in d["layouts"]))
    wp = d["words_per_slide"]
    lines.append(f"Words/slide  : median {wp['median']:g}, max {wp['max']}")
    lines.append("")
    lines.append(" #  words  pic  chart  table  notes  layout")
    for s in d["slides"]:
        lines.append(f"{s['slide']:>2}  {s['words']:>5}  {s['pictures']:>3}  {s['charts']:>5}  {s['tables']:>5}  "
                     f"{'yes' if s['notes'] else 'no':>5}  {s['layout']}")
    lines.append("")
    lines.append("Copy the size, fonts, colors, and layouts when the venue requires them; the anti-slop rules "
                 "(phrase titles, word budget, sources, notes) still apply inside them.")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    p = Path(a.deck)
    if not p.is_file():
        print(f"error: {p} not found", file=sys.stderr)
        return 2
    try:
        d = analyze(p)
    except (zipfile.BadZipFile, KeyError) as e:
        print(f"error: not a readable .pptx/.potx ({e})", file=sys.stderr)
        return 2
    print(json.dumps(d, ensure_ascii=False, indent=2) if a.json else report(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
