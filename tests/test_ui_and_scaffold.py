"""Regression tests for audit_ui.py and scaffold_design.py: python tests/test_ui_and_scaffold.py"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT / "skills" / "anti-slop-design-system" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import audit_slides  # noqa: E402
import audit_ui  # noqa: E402
import scaffold_design  # noqa: E402

fails = 0
rules, _ = audit_slides.load_rules(ROOT / "skills" / "anti-slop-design-system" / "config" / "AntiSlop")

# 1. before.html must trigger concrete UI and copy errors/warnings
before_html = ROOT / "examples" / "web-unslop" / "before.html"
bf = audit_ui.audit_ui_file(before_html, rules, None)
b_codes = {f.code for f in bf}
expected_before = {
    "UI-FONT-DEFAULT", "UI-GRADIENT-SLOP", "UI-TEXT-GRADIENT", "UI-GLOW-SLOP",
    "UI-GLASS-SLOP", "UI-WEIGHT-HEAVY", "UI-MOTION-SLOP", "UI-SPACING-ARBITRARY",
    "EMOJI", "PHRASE", "UI-SOCIAL-PROOF",
}
missing = expected_before - b_codes
if missing:
    fails += 1
    print("FAIL before.html missing codes:", missing, "got:", b_codes)

# 2. after.html must pass with 0 findings
after_html = ROOT / "examples" / "web-unslop" / "after.html"
af = audit_ui.audit_ui_file(after_html, rules, None)
if af:
    fails += 1
    print("FAIL after.html unexpected findings:", af)

# 3. Every scaffolded register must pass audit_design_md with 0 findings
with tempfile.TemporaryDirectory() as td:
    for reg in scaffold_design.REGISTERS:
        md = scaffold_design.render_design_md(reg, "AuditTool", "Inspects packet captures for latency spikes.", "en-US")
        p = Path(td) / f"DESIGN-{reg}.md"
        p.write_text(md, encoding="utf-8")
        df = audit_ui.audit_design_md(p, rules)
        if df:
            fails += 1
            print(f"FAIL scaffold register {reg}:", df)
        if "- Page scope:" not in md:
            fails += 1
            print(f"FAIL scaffold register {reg} missing Page scope field")

# 4. Low-contrast DESIGN.md must fail with UI-CONTRAST-FAIL
bad_design = (
    "# DESIGN.md - Broken\n"
    "| Token | Light | Dark | Role | Contrast |\n"
    "|---|---|---|---|---|\n"
    "| --color-bg | #FFFFFF | #0F1115 | bg | - |\n"
    "| --color-text | #CCCCCC | #222222 | text | 1.6 |\n"
)
with tempfile.TemporaryDirectory() as td:
    bp = Path(td) / "DESIGN.md"
    bp.write_text(bad_design, encoding="utf-8")
    bf2 = audit_ui.audit_design_md(bp, rules)
    if not any(f.code == "UI-CONTRAST-FAIL" and f.severity == "ERROR" for f in bf2):
        fails += 1
        print("FAIL bad contrast not caught:", bf2)

# 5. Cross-media tokens: every register gives readable ink, a usable accent, and a faint motif color
import json  # noqa: E402
import zipfile  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402

import make_doc_template  # noqa: E402

for reg in scaffold_design.REGISTERS:
    tok = json.loads(scaffold_design.render_tokens(reg, "X", "id-ID", {"world": "ruang server"}, None))
    light, dark = tok["color"]["light"], tok["color"]["dark"]
    checks = {
        "format": tok["format"] == "anti-slop-tokens/1",
        "media fonts": all(tok["type"][m]["heading"] and tok["type"][m]["body"] for m in ("web", "slides", "document")),
        "ink >= 7:1": scaffold_design.contrast_ratio(light["text"], light["bg"]) >= 7,
        "muted >= 4.5:1": scaffold_design.contrast_ratio(light["text_muted"], light["bg"]) >= 4.5,
        "on_brand >= 4.5:1": scaffold_design.contrast_ratio(light["on_brand"], light["brand"]) >= 4.5,
        "dark accent >= 4.5:1": scaffold_design.contrast_ratio(dark["brand"], dark["bg"]) >= 4.5,
        "motif faint": 1.1 <= scaffold_design.contrast_ratio(dark["border"], dark["bg"]) <= 1.6,
        "motif known": tok["motif"] in scaffold_design.MOTIFS,
        "direction kept": tok["direction"]["world"] == "ruang server",
    }
    bad = [k for k, ok in checks.items() if not ok]
    if bad:
        fails += 1
        print(f"FAIL tokens {reg}:", bad)

# 6. Formal document templates: well-formed parts, mandated page setup, styles present
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
theme = make_doc_template.load_theme(None, "technical-precision")
expect_page = {  # kind -> (width, height, top, right, bottom, left) in twips, body font
    "letter": ((11906, 16838, 1134, 1134, 1418, 1701), "Arial"),
    "regulation": ((12189, 18709, 1134, 1134, 1418, 1701), "Bookman Old Style"),
    "thesis": ((11906, 16838, 1701, 1701, 1701, 2268), "Times New Roman"),
    "report": ((11906, 16838, 1418, 1418, 1418, 1701), theme["body"]),
    "memo": ((11906, 16838, 1418, 1418, 1418, 1418), theme["body"]),
}
with tempfile.TemporaryDirectory() as td:
    for kind, (page, font) in expect_page.items():
        out = Path(td) / f"{kind}.docx"
        make_doc_template.write_docx(make_doc_template.build(kind, theme, kind), out)
        with zipfile.ZipFile(out) as z:
            try:
                parts = {n: ET.fromstring(z.read(n)) for n in z.namelist() if n.endswith((".xml", ".rels"))}
            except ET.ParseError as e:
                fails += 1
                print(f"FAIL doc {kind}: malformed XML", e)
                continue
        doc, styles = parts["word/document.xml"], parts["word/styles.xml"]
        sz, mar = doc.find(f".//{W}pgSz"), doc.find(f".//{W}pgMar")
        got = tuple(int(x) for x in (sz.get(f"{W}w"), sz.get(f"{W}h"), mar.get(f"{W}top"), mar.get(f"{W}right"),
                                     mar.get(f"{W}bottom"), mar.get(f"{W}left")))
        ids = {s_.get(f"{W}styleId") for s_ in styles.iter(f"{W}style")}
        body_font = styles.find(f".//{W}docDefaults//{W}rFonts").get(f"{W}ascii")
        footer = b"".join(ET.tostring(v) for k, v in parts.items() if "footer" in k)
        problems = []
        if got != page:
            problems.append(f"page {got} != {page}")
        if body_font != font:
            problems.append(f"font {body_font} != {font}")
        if not {"Heading1", "Heading2", "Caption", "SourceLine", "AntiSlopTable", "Header", "Footer"} <= ids:
            problems.append("missing styles")
        if b"PAGE" not in footer:
            problems.append("no PAGE field in footer")
        if problems:
            fails += 1
            print(f"FAIL doc {kind}:", problems)

print("UI & SCAFFOLD FAILURES:", fails)
sys.exit(1 if fails else 0)
