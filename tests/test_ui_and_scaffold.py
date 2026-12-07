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

print("UI & SCAFFOLD FAILURES:", fails)
sys.exit(1 if fails else 0)
