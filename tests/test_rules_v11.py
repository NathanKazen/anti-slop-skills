"""Regression tests for the v1.1 fixes: python tests/test_rules_v11.py

Covers the review findings (solid purple is not a gradient; hsl/oklch/JSX/Dart coverage; prose
tiers; additive vs rhetorical contrast), the extra fixes (multi-line gradients, interrogative
titles, EYD V spelling, assertion title mode), and the GitHub annotation format.
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "anti-slop-design-system" / "scripts"))

import audit_slides  # noqa: E402
import audit_ui  # noqa: E402

RULES, _ = audit_slides.load_rules(ROOT / "skills" / "anti-slop-design-system" / "config" / "AntiSlop")
fails = 0
total = 0


def check(name, ok, detail=""):
    global fails, total
    total += 1
    if not ok:
        fails += 1
        print("FAIL %s %s" % (name, detail))


def ui_codes(snippet, ext=".css"):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / ("x" + ext)
        p.write_text(snippet, encoding="utf-8")
        return {(f.severity, f.code) for f in audit_ui.audit_ui_file(p, [], None)}


def prose(text):
    fs = audit_slides.scan_phrases(audit_slides.clean_inline(text, keep_code=False), RULES, "para")
    return {(f.severity, f.message.split(":", 1)[0]) for f in fs}


# --- UI: review findings -------------------------------------------------------------------------
for s in (".btn { background: #6366f1; }", ".card { border: 1px solid #0d0828; }", ".a { color: #7c3aed; }"):
    got = ui_codes(s)
    check("solid purple is not a gradient: " + s, ("ERROR", "UI-GRADIENT-SLOP") not in got, got)
check("raw Tailwind indigo is a warning", ("WARNING", "UI-DEFAULT-ACCENT") in ui_codes(".btn { background: #6366f1; }"))
check("declared brand token is fine", not ui_codes(":root { --brand: #6366f1; }\n.btn { background: var(--brand); }"))
for s in ("linear-gradient(135deg, hsl(270 80% 60%), hsl(320 80% 60%))",
          "linear-gradient(135deg, hsla(265, 89%, 66%, 1), hsla(330, 81%, 60%, 1))",
          "linear-gradient(135deg, oklch(0.6 0.25 295), oklch(0.65 0.25 350))",
          "linear-gradient(135deg, #a78bfa, #f472b6)"):
    got = ui_codes(".hero { background: %s; }" % s)
    check("gradient caught: " + s[:40], ("ERROR", "UI-GRADIENT-SLOP") in got, got)
check("multi-line gradient", ("ERROR", "UI-GRADIENT-SLOP") in ui_codes(
    ".hero {\n  background: linear-gradient(\n    135deg,\n    #8b5cf6,\n    #ec4899\n  );\n}"))
for s, code in (("const s = { backdropFilter: 'blur(12px)' };", "UI-GLASS-SLOP"),
                ("const s = { fontWeight: 800 };", "UI-WEIGHT-HEAVY"),
                ("const s = { WebkitBackgroundClip: 'text' };", "UI-TEXT-GRADIENT")):
    got = {c for _, c in ui_codes(s, ".tsx")}
    check("JSX camelCase %s" % code, code in got, got)
dart = ("final d = BoxDecoration(gradient: LinearGradient(colors: [Color(0xFF8B5CF6), Color(0xFFEC4899)]));\n"
        "final t = TextStyle(fontWeight: FontWeight.w900);\n"
        "final g = BackdropFilter(filter: ImageFilter.blur(sigmaX: 12, sigmaY: 12), child: x);\n")
got = {c for _, c in ui_codes(dart, ".dart")}
check("Flutter gradient/weight/glass", {"UI-GRADIENT-SLOP", "UI-WEIGHT-HEAVY", "UI-GLASS-SLOP"} <= got, got)
check("focus ring is not a glow", not ui_codes(".i:focus { box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.5); }"))
check("blue-to-cyan gradient passes", not ui_codes(".h { background: linear-gradient(90deg, #2563eb, #06b6d4); }"))
# OKLCH hue 300 is a violet whose sRGB/HSL hue lands near 268 degrees (the two hue scales differ).
check("color parser oklch hue", 250 <= audit_ui.parse_color("oklch(0.6 0.25 300)")[0] <= 290,
      audit_ui.parse_color("oklch(0.6 0.25 300)"))
check("color parser hsl round trip", abs(audit_ui.parse_color("hsl(270 80% 60%)")[0] - 270) < 1)

# --- Prose tiers ----------------------------------------------------------------------------------
for text in ("We ran a comprehensive survey of 120 papers.", "Kami melakukan tinjauan komprehensif terhadap 120 makalah.",
             "Key rotation is crucial because a leaked key exposes every past session.",
             "The attack works not only on AES-CBC but also on AES-CTR.",
             "Serangan ini berlaku bukan hanya pada AES-CBC, melainkan juga pada AES-CTR.",
             "It is not just beneficial for parsing, but also for tagging."):
    got = prose(text)
    check("legitimate usage is not an error: " + text[:40], not any(s == "ERROR" for s, _ in got), got)
    check("legitimate usage still warns: " + text[:40], any(s == "WARNING" for s, _ in got), got)
for text, rule in (("This comprehensive, holistic, and pivotal framework is crucial.", "AntiSlop.SlopDensity"),
                   ("It is not just a tool, but a movement.", "AntiSlop.FalseContrast"),
                   ("Bukan sekadar aplikasi, melainkan solusi.", "AntiSlop.FalseContrast"),
                   ("Delve into the tapestry of modern cryptography.", "AntiSlop.InflatedFuzz"),
                   ("Our tool goes beyond simple scanning to transform how you work.", "AntiSlop.InflatedFuzz"),
                   ("Dalam era yang serba cepat ini, keamanan menjadi prioritas.", "AntiSlop.ThroatClearing"),
                   # v1.2 slogan closers
                   ("Keamanan siber bukan pilihan, tapi mandatory investment.", "AntiSlop.FalseContrast"),
                   ("Literasi digital bukan lagi sekadar pilihan, melainkan keharusan.", "AntiSlop.FalseContrast"),
                   ("Security is no longer an option but a necessity.", "AntiSlop.FalseContrast"),
                   ("Zero trust is not a luxury, but a baseline.", "AntiSlop.FalseContrast"),
                   ("Pelatihan ini bukan lagi pilihan bagi pegawai baru.", "AntiSlop.InflatedFuzz"),
                   ("For banks, encryption is no longer a luxury.", "AntiSlop.InflatedFuzz")):
    got = prose(text)
    check("slop is an error: " + text[:40], ("ERROR", rule) in got, got)
# factual uses of "pilihan" / "option" stay clean
for text in ("Opsi B bukan pilihan default, tetapi bisa diaktifkan di pengaturan.",
             "Pilihan algoritme bergantung pada panjang kunci.",
             "This flag is not an option in version 2; use --mode instead."):
    got = prose(text)
    check("factual option sentence is not an error: " + text[:40], not any(s == "ERROR" for s, _ in got), got)

# --- Titles ---------------------------------------------------------------------------------------
for t in ("How Much Data Do We Need", "RQ1 How Does Performance Vary", "Bagaimana Audit Dimulai", "Apa itu Ethical Hacking?"):
    got = [c for _, c, _ in audit_slides.assess_title(t)]
    check("question title not a sentence: " + t, "TITLE-SENTENCE" not in got, got)
check("sentence title still caught", any(c == "TITLE-SENTENCE" for _, c, _ in audit_slides.assess_title(
    "Perencanaan menghasilkan tiga dokumen yang menjadi pegangan tim")))
for t in ("Hak-hak Asasi Manusia", "Kerja Sama Antar-Lembaga", "Peran Si Penyerang", "Tinjauan Terhadap UU PDP"):
    got = [c for _, c, _ in audit_slides.assess_title(t)]
    check("EYD V title: " + t, "TITLE-CASE" in got, got)
for t in ("Hak-Hak Asasi Manusia", "Kerja Sama Antarlembaga", "Kebijakan Non-ASN", "Legalitas Hacking di Indonesia"):
    got = [c for _, c, _ in audit_slides.assess_title(t)]
    check("EYD V title passes: " + t, "TITLE-CASE" not in got, got)
check("assertion mode accepts sentences", not audit_slides.assess_title(
    "Caching reduces p95 latency from 210 ms to 80 ms", "assertion"))
check("assertion mode flags phrases", any(c == "TITLE-ASSERTION" for _, c, _ in audit_slides.assess_title(
    "Encryption Latency: AES-GCM vs. AES-CBC", "assertion")))

# --- EYD V prose ------------------------------------------------------------------------------------
eyd = audit_slides.eyd_findings("Data disimpan dimana saja dan di lakukan oleh tim antar lembaga dengan biaya "
                                "Rp. 5.000 atau 10 % dari anggaran.", "para")
check("EYD prose catches five slips", len(eyd) == 5, [f.message for f in eyd])
clean = audit_slides.eyd_findings("Sistem keluar dari jaringan di antara server, layanan antar jemput tetap jalan, "
                                  "dan multi-factor authentication aktif dengan biaya Rp5.000 atau 10%.", "para")
check("EYD prose leaves correct text alone", not clean, [f.message for f in clean])
check("EYD skips English text", not audit_slides.eyd_findings("Data is stored dimana in the cloud.", "para"))

# --- GitHub annotations -------------------------------------------------------------------------------
ann = audit_slides.github_annotation("docs\\a,b.md", audit_slides.Finding("ERROR", "PHRASE", "50% hype: x\ny", None, 3))
check("github annotation", ann == "::error file=docs/a%2Cb.md,line=3,title=PHRASE::50%25 hype: x%0Ay", ann)

print("V1.1 RULE FAILURES:", fails, "of", total)
sys.exit(1 if fails else 0)
