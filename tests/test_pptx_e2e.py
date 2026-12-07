"""End-to-end .pptx tests: build decks with python-pptx, audit them, check the codes.

python tests/test_pptx_e2e.py

Needs python-pptx (installed in CI). Without it the suite prints SKIP and exits 0, because the
audit scripts themselves never import python-pptx.
"""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "pptx-anti-slop" / "scripts"))

try:
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt
except ImportError:
    print("SKIP: python-pptx not installed")
    sys.exit(0)

import audit_slides  # noqa: E402

RULES, _ = audit_slides.load_rules(ROOT / "skills" / "pptx-anti-slop" / "config" / "AntiSlop")
CARDS = [("Konsolidasi", "Tim menyatukan data awal auditee: daftar aset, proses bisnis, dan temuan audit sebelumnya. "
                         "Hasilnya menjadi dasar penentuan cakupan."),
         ("Audit Plan", "Dokumen ini menetapkan cakupan, kriteria, jadwal, dan pembagian tim. Auditee menerimanya "
                        "sebelum rapat pembuka."),
         ("Program Kerja Audit", "Berisi langkah uji untuk setiap kontrol beserta bukti yang diminta. Auditor "
                                 "membawanya ke lapangan.")]
NOTES = ("Perencanaan menghasilkan tiga dokumen. Konsolidasi menyatukan data awal auditee. Audit plan menetapkan "
         "cakupan, kriteria, jadwal, dan tim. Program kerja audit merinci langkah uji per kontrol. Slide berikutnya "
         "membahas jadwal pelaksanaan.")


INK = RGBColor(0x1A, 0x1A, 0x1A)


def _text(box, s, size, color=INK):
    tf = box.text_frame
    tf.word_wrap = True
    tf.text = s
    for p in tf.paragraphs:
        for r in p.runs:
            r.font.size, r.font.color.rgb = Pt(size), color


def build(path: Path, title: str, lead: str = None, notes: bool = True) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    s = prs.slides.add_slide(prs.slide_layouts[0])
    _text(s.shapes.title, "Audit Keamanan Informasi: Tahap Perencanaan", 40)
    _text(s.placeholders[1], "Paparan internal tim audit, Desember 2026", 22)
    s = prs.slides.add_slide(prs.slide_layouts[5])
    t = s.shapes.title
    t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.75), Inches(12.1), Inches(0.9)
    _text(t, title, 36)
    y = Inches(1.95)
    if lead:
        _text(s.shapes.add_textbox(Inches(0.6), y, Inches(12.1), Inches(0.6)), lead, 22)
        y = Inches(2.6)
    w, gap = Inches(3.85), Inches(0.275)
    for i, (head, body) in enumerate(CARDS):
        x = Inches(0.6) + i * (w + gap)
        box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, Inches(3.6))
        box.fill.solid()
        box.fill.fore_color.rgb = RGBColor(0xF2, 0xF5, 0xF8)
        box.line.fill.background()
        _text(s.shapes.add_textbox(x + Inches(0.3), y + Inches(0.4), w - Inches(0.6), Inches(0.6)), head, 24)
        _text(s.shapes.add_textbox(x + Inches(0.3), y + Inches(1.2), w - Inches(0.6), Inches(1.9)), body, 18)
    _text(s.shapes.add_textbox(Inches(0.6), Inches(6.95), Inches(12.1), Inches(0.4)),
          "Sumber: Tahap Perencanaan, paparan internal (2026)", 12)
    if notes:
        s.notes_slide.notes_text_frame.text = NOTES
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _text(s.shapes.title, "Terima Kasih", 40)
    prs.save(str(path))


def codes(path: Path, style: str = "phrase"):
    slides = audit_slides.parse_pptx(path)
    fs, _ = audit_slides.audit_deck(slides, RULES, audit_slides.Options(title_style=style))
    return {(f.severity, f.code) for f in fs}


fails = 0


def expect(name, got, must=(), must_not=()):
    global fails
    missing = [c for c in must if c not in got]
    extra = [c for c in must_not if c in got]
    if missing or extra:
        fails += 1
        print("FAIL %s: missing %s, unexpected %s, got %s" % (name, missing, extra, sorted(got)))


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    build(td / "sentence.pptx", "Perencanaan menghasilkan tiga dokumen yang menjadi pegangan tim selama audit.")
    build(td / "lead.pptx", "Tiga Dokumen Acuan Audit", "Ketiganya dipegang tim dari rapat pembuka sampai laporan akhir")
    build(td / "clean.pptx", "Tiga Dokumen Acuan Audit")
    build(td / "assertion.pptx", "Perencanaan menghasilkan tiga dokumen yang dipegang tim selama audit")
    build(td / "no_notes.pptx", "Tiga Dokumen Acuan Audit", notes=False)

    expect("sentence title", codes(td / "sentence.pptx"), must=[("ERROR", "TITLE-SENTENCE")])
    expect("subtitle kicker", codes(td / "lead.pptx"), must=[("ERROR", "SUBTITLE")],
           must_not=[("ERROR", "TITLE-SENTENCE")])
    clean = codes(td / "clean.pptx")
    expect("clean deck", clean, must_not=[(s, c) for s, c in clean if s == "ERROR"]
           + [("WARNING", "SUBTITLE"), ("WARNING", "TITLE-SENTENCE"), ("WARNING", "NO-EVIDENCE")])
    expect("assertion style accepts sentence", codes(td / "assertion.pptx", "assertion"),
           must_not=[("ERROR", "TITLE-SENTENCE"), ("WARNING", "TITLE-ASSERTION")])
    expect("assertion style flags phrase", codes(td / "clean.pptx", "assertion"),
           must=[("WARNING", "TITLE-ASSERTION")])
    expect("missing notes", codes(td / "no_notes.pptx"), must=[("WARNING", "NO-NOTES")])

expect("example before-slop.pptx", codes(ROOT / "examples" / "pptx-anti-slop" / "before-slop.pptx"),
       must=[("ERROR", "TITLE-SENTENCE")])
after = codes(ROOT / "examples" / "pptx-anti-slop" / "after-antislop.pptx")
expect("example after-antislop.pptx", after, must_not=[f for f in after if f[0] in ("ERROR", "WARNING")])

print("PPTX E2E FAILURES:", fails)
sys.exit(1 if fails else 0)
