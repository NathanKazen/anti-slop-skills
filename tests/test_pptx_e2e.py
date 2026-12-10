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


def codes(path: Path, style: str = "phrase", deck_type: str = "academic"):
    slides = audit_slides.parse_pptx(path)
    fs, _ = audit_slides.audit_deck(slides, RULES, audit_slides.Options(title_style=style, deck_type=deck_type))
    return {(f.severity, f.code) for f in fs}


def _box(s, x, y, w, h, paras, size, name=None):
    """Text box with one paragraph per string (sizes in inches and pt)."""
    box = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    for i, t in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text, r.font.size, r.font.color.rgb = t, Pt(size), INK
    return box


BRIEF_NOTES = ("Tiga kasus ini membuka pola serangan berbeda. Estonia 2007 menyasar layanan publik, SolarWinds "
               "2020 menyusup lewat pembaruan perangkat lunak, Colonial Pipeline 2021 menghentikan pipa BBM.")


def build_briefing(path: Path, fixed: bool) -> None:
    """A briefing slide made with text boxes only (no title placeholder), raw or repaired."""
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    s = prs.slides.add_slide(prs.slide_layouts[0])
    _text(s.shapes.title, "Ruang Siber sebagai Medan Perang", 40)
    _text(s.placeholders[1], "Kuliah umum, Desember 2026", 22)
    if fixed:
        s = prs.slides.add_slide(prs.slide_layouts[5])
        _text(s.shapes.title, "Tiga Kasus Serangan Besar", 36)
    else:
        s = prs.slides.add_slide(prs.slide_layouts[6])  # blank: the title is a plain text box
        _box(s, 0.6, 0.35, 12.1, 0.9, ["TIGA KASUS SERANGAN BESAR"], 36)
    cases = [("Estonia 2007", "Serangan DDoS sekitar tiga minggu melumpuhkan situs pemerintah dan bank."),
             ("SolarWinds 2020", "Pembaruan Orion berisi backdoor; hingga 18.000 pelanggan mengunduhnya."),
             ("Colonial Pipeline 2021", "Ransomware menghentikan pipa BBM 5 hari; tebusan USD 4,4 juta dibayarkan.")]
    for i, (head, body) in enumerate(cases):
        x = 0.6 + i * 4.1
        _box(s, x, 1.6, 3.85, 0.6, [head if fixed else "• " + head], 24)
        _box(s, x, 2.3, 3.85, 2.2, [body if fixed or i else "Hingga **18.000** pelanggan terdampak."], 18)
    if fixed:
        _box(s, 0.6, 6.05, 12.1, 0.7, ["Sasaran bergeser: layanan publik (2007), rantai pasok (2020), pipa BBM (2021)."],
             18, name="Takeaway")
        _box(s, 0.6, 6.95, 12.1, 0.35, ["Sumber: NATO CCDCOE; SolarWinds Form 8-K (2020); kesaksian Senat AS (2021)"], 12)
    else:
        _box(s, 0.6, 3.9, 12.1, 0.7, ["Takeaway: pola serangan terus bergeser dari waktu ke waktu sehingga organisasi "
                                      "harus selalu siap menghadapi berbagai jenis ancaman yang muncul di masa depan nanti"],
             18, name="Takeaway")
        _box(s, 0.6, 6.95, 4.0, 0.3, ["catatan kaki kecil"], 8)
        s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(12.4), Inches(5.6), Inches(2.0), Inches(1.0))
    s.notes_slide.notes_text_frame.text = BRIEF_NOTES
    s = prs.slides.add_slide(prs.slide_layouts[5])
    _text(s.shapes.title, "Tiga Prioritas Investasi", 36)
    if fixed:
        _box(s, 0.6, 1.6, 12.1, 1.2, ["Uji mitigasi DDoS setiap semester dan periksa integritas pembaruan perangkat "
                                      "lunak pihak ketiga sebelum dipasang."], 18)
    else:
        _box(s, 0.6, 2.6, 12.1, 2.0, ["KEAMANAN SIBER BUKAN PILIHAN,", "TAPI KEHARUSAN"], 40)
    s.notes_slide.notes_text_frame.text = BRIEF_NOTES
    for title in ("Jalur Pelaporan Insiden", "Peran Unit Kerja"):  # four core slides in total
        s = prs.slides.add_slide(prs.slide_layouts[5])
        _text(s.shapes.title, title, 36)
        _box(s, 0.6, 1.6, 12.1, 1.2, ["Setiap unit melapor ke pusat operasi lewat formulir insiden dan "
                                      "menunjuk satu penghubung."], 18)
        s.notes_slide.notes_text_frame.text = BRIEF_NOTES
    prs.save(str(path))


fails = 0



def build_big_number(path: Path, size: int) -> None:
    """Cover plus one big-number slide: the number at `size` pt with its comparator underneath."""
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    prs.slides.add_slide(prs.slide_layouts[0]).shapes.title.text = "Ruang Siber sebagai Medan Perang"
    s = prs.slides.add_slide(prs.slide_layouts[5])
    s.shapes.title.text = "Notifikasi 2024 tanpa Penanganan"
    _box(s, 0.6, 1.7, 12, 2.6, ["574"], size)
    _box(s, 0.6, 4.5, 8, 1.5, ["notifikasi belum ditangani pada 2024",
                               "dari 1.367 notifikasi; respons naik dari 9% (2022) ke 58% (2024)"], 20)
    s.notes_slide.notes_text_frame.text = BRIEF_NOTES
    prs.save(str(path))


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

    build_briefing(td / "brief_raw.pptx", fixed=False)
    build_briefing(td / "brief_fixed.pptx", fixed=True)
    raw = codes(td / "brief_raw.pptx", deck_type="briefing")
    expect("briefing raw", raw, must=[
        ("WARNING", "TITLE-PLACEHOLDER"), ("WARNING", "TITLE-CASE"), ("WARNING", "MARKUP-LEFTOVER"),
        ("WARNING", "MANUAL-BULLET"), ("WARNING", "FONT-SMALL"), ("WARNING", "OFF-CANVAS"),
        ("WARNING", "SOURCE-MISSING"), ("WARNING", "TAKEAWAY-LONG"), ("INFO", "TAKEAWAY-VAGUE"),
        ("WARNING", "TAKEAWAY-POSITION"), ("ERROR", "PHRASE")],
        must_not=[("ERROR", "TITLE-MISSING"), ("WARNING", "TITLE-MISSING")])
    fixed = codes(td / "brief_fixed.pptx", deck_type="briefing")
    new_codes = {"TITLE-PLACEHOLDER", "MARKUP-LEFTOVER", "MANUAL-BULLET", "FONT-SMALL", "OFF-CANVAS",
                 "SOURCE-MISSING", "TAKEAWAY-LONG", "TAKEAWAY-VAGUE", "TAKEAWAY-POSITION", "PHRASE",
                 "DECK-LIMITATION", "DECK-STATS"}
    expect("briefing fixed", fixed, must_not=[f for f in fixed if f[1] in new_codes or f[0] == "ERROR"])
    build_big_number(td / "big.pptx", 120)
    build_big_number(td / "small.pptx", 40)
    expect("big number counts as evidence", codes(td / "big.pptx", deck_type="briefing"),
           must_not=[("WARNING", "NO-EVIDENCE")])
    expect("small number is not evidence", codes(td / "small.pptx", deck_type="briefing"),
           must=[("WARNING", "NO-EVIDENCE")])
    academic = codes(td / "brief_fixed.pptx")
    expect("academic deck type keeps limitation check", academic, must=[("WARNING", "DECK-LIMITATION")])

expect("example before-slop.pptx", codes(ROOT / "examples" / "pptx-anti-slop" / "before-slop.pptx"),
       must=[("ERROR", "TITLE-SENTENCE")])
after = codes(ROOT / "examples" / "pptx-anti-slop" / "after-antislop.pptx")
expect("example after-antislop.pptx", after, must_not=[f for f in after if f[0] in ("ERROR", "WARNING")])

print("PPTX E2E FAILURES:", fails)
sys.exit(1 if fails else 0)
