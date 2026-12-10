#!/usr/bin/env python3
"""make_doc_template.py - write a styles-first Word template (.docx) for formal documents.

Usage:
    python scripts/make_doc_template.py --kind report --tokens design-tokens.json --out laporan.docx
    python scripts/make_doc_template.py --kind letter --out surat-dinas.docx
    python scripts/make_doc_template.py --list

Kinds (references/09-formal-documents.md §5):
    report      A4; fonts and accent from the tokens; title page, document control, TOC, numbered headings
    letter      naskah dinas korespondensi: A4, Arial 12, ANRI 5/2021 margins, first-page letterhead
    regulation  naskah dinas pengaturan: F4, Bookman Old Style 12, ANRI 5/2021 margins
    thesis      skripsi/tesis: A4, Times New Roman 12, 1.5 spacing, 4-3-3-3 cm (replace with the faculty guide)
    memo        A4 internal memo with to/from/date/subject block

Every style the document needs is defined (Normal, Title, Heading 1-3, Caption, source line, callout,
table, header, footer, TOC), so content added later inherits it. Bracketed text marks fields to fill.
Standard library only (Python 3.8+).
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
import zipfile
from pathlib import Path
from typing import Dict, List, Optional
from xml.sax.saxutils import escape

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scaffold_design import MEDIA, REGISTERS  # noqa: E402

VERSION = "1.0.0"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
CM = 567  # twips per centimeter

PAGES = {"A4": (11906, 16838), "F4": (12189, 18709)}  # F4 = 215 x 330 mm

# kind -> page, margins (top, right, bottom, left) in cm, fixed fonts (None = from tokens), body pt, line (240 = single)
KINDS: Dict[str, dict] = {
    "report": {"page": "A4", "margins": (2.5, 2.5, 2.5, 3.0), "fonts": None, "body": 11, "line": 300,
               "numbered": True, "first": "blank", "ink": None},
    "letter": {"page": "A4", "margins": (2.0, 2.0, 2.5, 3.0), "fonts": ("Arial", "Arial"), "body": 12, "line": 276,
               "numbered": False, "first": "kop", "ink": "000000"},
    "regulation": {"page": "F4", "margins": (2.0, 2.0, 2.5, 3.0), "fonts": ("Bookman Old Style", "Bookman Old Style"),
                   "body": 12, "line": 276, "numbered": False, "first": "kop", "ink": "000000"},
    "thesis": {"page": "A4", "margins": (3.0, 3.0, 3.0, 4.0), "fonts": ("Times New Roman", "Times New Roman"),
               "body": 12, "line": 360, "numbered": True, "first": "blank", "ink": "000000"},
    "memo": {"page": "A4", "margins": (2.5, 2.5, 2.5, 2.5), "fonts": None, "body": 11, "line": 300,
             "numbered": False, "first": None, "ink": None},
}


def hexc(value: str) -> str:
    return value.lstrip("#").upper()


def load_theme(tokens: Optional[Path], register: str) -> dict:
    """Colors and document fonts from a design-tokens.json, or from a register's defaults."""
    if tokens:
        data = json.loads(tokens.read_text(encoding="utf-8"))
        light, fonts = data["color"]["light"], data["type"]["document"]
        return {"ink": hexc(light["text"]), "muted": hexc(light["text_muted"]), "accent": hexc(light["brand"]),
                "tint": hexc(light["surface"]), "rule": hexc(light["border_strong"]),
                "heading": fonts["heading"], "body": fonts["body"], "lang": data.get("lang", "id-ID")}
    reg, med = REGISTERS[register], MEDIA[register]
    light = reg["light"]
    return {"ink": hexc(light["--color-text"]), "muted": hexc(light["--color-text-muted"]),
            "accent": hexc(light["--color-brand"]), "tint": hexc(light["--color-surface"]),
            "rule": hexc(light["--color-border-strong"]), "heading": med["document"][0], "body": med["document"][1],
            "lang": "id-ID"}


# ---------------------------------------------------------------- run and paragraph builders
def run(text: str, b: bool = False, i: bool = False, sz: Optional[float] = None, color: Optional[str] = None,
        caps: bool = False) -> str:
    props = ("<w:b/>" if b else "") + ("<w:i/>" if i else "") + ("<w:caps/>" if caps else "")
    props += ('<w:color w:val="%s"/>' % color) if color else ""
    props += ('<w:sz w:val="%d"/><w:szCs w:val="%d"/>' % (sz * 2, sz * 2)) if sz else ""
    rpr = "<w:rPr>%s</w:rPr>" % props if props else ""
    parts = text.split("\t")
    body = '<w:tab/>'.join('<w:t xml:space="preserve">%s</w:t>' % escape(p) for p in parts)
    return "<w:r>%s%s</w:r>" % (rpr, body)


def para(content: str = "", style: Optional[str] = None, jc: Optional[str] = None, ind_left: Optional[int] = None,
         page_break_before: bool = False, keep_next: bool = False, extra: str = "") -> str:
    ppr = ""
    if style:
        ppr += '<w:pStyle w:val="%s"/>' % style
    if keep_next:
        ppr += "<w:keepNext/>"
    if page_break_before:
        ppr += "<w:pageBreakBefore/>"
    ppr += extra
    if ind_left is not None:
        ppr += '<w:ind w:left="%d"/>' % ind_left
    if jc:
        ppr += '<w:jc w:val="%s"/>' % jc
    return "<w:p>%s%s</w:p>" % ("<w:pPr>%s</w:pPr>" % ppr if ppr else "", content)


def text_para(text: str, style: Optional[str] = None, **kw) -> str:
    return para(run(text), style=style, **kw)


def toc_field() -> str:
    return ('<w:p><w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            '<w:r><w:t>[Daftar isi: klik kanan di sini, pilih Update Field]</w:t></w:r>'
            '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')


def table(rows: List[List[str]], widths: List[int]) -> str:
    """Table in the AntiSlopTable style; the first row repeats on every page."""
    grid = "".join('<w:gridCol w:w="%d"/>' % w for w in widths)
    out = ['<w:tbl><w:tblPr><w:tblStyle w:val="AntiSlopTable"/><w:tblW w:w="%d" w:type="dxa"/>'
           '<w:tblLook w:val="0420" w:firstRow="1" w:lastRow="0" w:firstColumn="0" w:lastColumn="0" '
           'w:noHBand="1" w:noVBand="1"/></w:tblPr><w:tblGrid>%s</w:tblGrid>' % (sum(widths), grid)]
    for n, cells in enumerate(rows):
        trpr = "<w:trPr><w:tblHeader/></w:trPr>" if n == 0 else ""
        tcs = "".join('<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/></w:tcPr>%s</w:tc>' % (w, text_para(c, "TableText"))
                      for c, w in zip(cells, widths))
        out.append("<w:tr>%s%s</w:tr>" % (trpr, tcs))
    out.append("</w:tbl>")
    return "".join(out)


# ---------------------------------------------------------------- document bodies per kind
def body_report(t: dict, text_w: int) -> List[str]:
    band = ('<w:pBdr><w:top w:val="single" w:sz="48" w:space="12" w:color="%s"/></w:pBdr>' % t["accent"])
    cw = [text_w // 5] * 5
    return [
        para("", extra='<w:spacing w:before="2400"/>'),
        para(run("[Judul Laporan]"), "Title", extra=band),
        text_para("[Nama Instansi]", "CoverMeta"),
        text_para("Nomor: [nomor dokumen]\tVersi [1.0]", "CoverMeta"),
        text_para("[Kota], [tanggal bulan tahun]", "CoverMeta"),
        text_para("Klasifikasi: [Biasa / Terbatas / Rahasia]", "CoverMeta"),
        para(run("Kendali Dokumen"), "HeadingUnnumbered", page_break_before=True),
        table([["Versi", "Tanggal", "Penyusun", "Pemeriksa", "Penyetuju"],
               ["[1.0]", "[tanggal]", "[nama]", "[nama]", "[nama]"]], cw),
        para(run("Daftar Isi"), "HeadingUnnumbered"),
        toc_field(),
        para(run("Pendahuluan"), "Heading1", page_break_before=True),
        text_para("[Satu paragraf yang menyatakan tujuan laporan, ruang lingkup, dan untuk siapa laporan ini ditulis. "
                  "Paragraf dipisah oleh spasi setelah paragraf, bukan baris kosong.]"),
        para(run("Latar Belakang"), "Heading2"),
        para(run("[Isi. Istilah asing ditulis miring, misalnya ") + run("ransomware", i=True)
             + run("; frasa kunci boleh ditebalkan secukupnya.]")),
        text_para("Tabel 1.1 [Judul tabel yang menyebut isi dan periode]", "Caption", keep_next=True),
        table([["Kategori", "2023", "2024"], ["[baris]", "[angka]", "[angka]"], ["[baris]", "[angka]", "[angka]"]],
              [text_w // 2, text_w // 4, text_w // 4]),
        text_para("Sumber: [penerbit, judul, tahun]", "SourceLine"),
        para(run("Temuan"), "Heading1"),
        para(run("[Subjudul temuan]"), "Heading2"),
        text_para("[Isi temuan dengan angka dan pembandingnya.]"),
        text_para("[Gambar: grafik atau diagram vektor, lebar penuh kolom teks]", "FigurePlaceholder"),
        text_para("Gambar 2.1 [Judul gambar]", "Caption"),
        text_para("Sumber: [penerbit, judul, tahun]", "SourceLine"),
        para(run("Catatan: ", b=True) + run("[satu catatan penting per halaman, paling banyak]"), "Callout"),
        para(run("Rekomendasi"), "Heading1"),
        text_para("[Rekomendasi bernomor, masing-masing dengan penanggung jawab dan tenggat.]"),
        para(run("Lampiran"), "HeadingUnnumbered", page_break_before=True),
        text_para("[Lampiran 1. Judul lampiran]"),
    ]


def body_letter(t: dict, text_w: int) -> List[str]:
    half = text_w // 2
    return [
        para(run("[Kota], [tanggal bulan tahun]"), jc="right"),
        text_para("Nomor\t: [kategori klasifikasi keamanan]/[kode klasifikasi]/[nomor]/[tahun]", "LetterField"),
        text_para("Sifat\t: [Biasa / Segera]", "LetterField"),
        text_para("Lampiran\t: [jumlah]", "LetterField"),
        text_para("Hal\t: [pokok surat]", "LetterField"),
        para("", extra='<w:spacing w:after="0"/>'),
        text_para("Yth. [jabatan penerima]", extra='<w:spacing w:after="0"/>'),
        text_para("[alamat penerima]", extra='<w:spacing w:after="0"/>'),
        para(""),
        text_para("[Paragraf pembuka: dasar atau rujukan surat.]", jc="both"),
        text_para("[Paragraf isi: maksud surat, dengan angka dan tenggat bila ada.]", jc="both"),
        text_para("[Paragraf penutup.]", jc="both"),
        para(""),
        text_para("[Nama Jabatan],", ind_left=half),
        para("", ind_left=half), para("", ind_left=half), para("", ind_left=half),
        text_para("[Nama Lengkap]", ind_left=half),
        para(""),
        text_para("Tembusan:", extra='<w:spacing w:after="0"/>'),
        text_para("1. [jabatan]", extra='<w:spacing w:after="0"/>'),
        text_para("2. [jabatan]", extra='<w:spacing w:after="0"/>'),
    ]


def body_regulation(t: dict, text_w: int) -> List[str]:
    c = "center"
    return [
        text_para("PERATURAN [JABATAN PENETAP]", jc=c),
        text_para("NOMOR [nomor] TAHUN [tahun]", jc=c),
        text_para("TENTANG", jc=c),
        text_para("[JUDUL PERATURAN]", jc=c),
        para(""),
        text_para("[JABATAN PENETAP],", jc=c),
        para(""),
        text_para("Menimbang\t: a.\t[pertimbangan pertama];", "LetterField"),
        text_para("\t  b.\t[pertimbangan kedua];", "LetterField"),
        text_para("Mengingat\t: 1.\t[dasar hukum pertama];", "LetterField"),
        para(""),
        text_para("MEMUTUSKAN:", jc=c),
        text_para("Menetapkan\t: [JUDUL PERATURAN].", "LetterField"),
        para(""),
        text_para("BAB I", jc=c),
        text_para("KETENTUAN UMUM", jc=c),
        text_para("Pasal 1", jc=c),
        text_para("[Isi pasal.]", jc="both"),
    ]


def body_thesis(t: dict, text_w: int) -> List[str]:
    c = "center"
    return [
        para("", extra='<w:spacing w:before="1200"/>'),
        para(run("[JUDUL SKRIPSI]", b=True), jc=c),
        para(""),
        text_para("SKRIPSI", jc=c),
        text_para("[Diajukan untuk memenuhi salah satu syarat memperoleh gelar ...]", jc=c),
        para(""),
        text_para("[Nama Mahasiswa]", jc=c),
        text_para("[NPM]", jc=c),
        para(""),
        text_para("[PROGRAM STUDI]", jc=c),
        text_para("[NAMA PERGURUAN TINGGI]", jc=c),
        text_para("[KOTA] [TAHUN]", jc=c),
        para(run("PENDAHULUAN"), "Heading1", page_break_before=True),
        para(run("Latar Belakang"), "Heading2"),
        text_para("[Isi bab, rata kiri-kanan sesuai pedoman fakultas.]", jc="both"),
        para(run("Rumusan Masalah"), "Heading2"),
        text_para("[Isi.]", jc="both"),
        text_para("Tabel 1.1 [Judul tabel]", "Caption", keep_next=True),
        table([["Variabel", "Definisi", "Ukuran"], ["[...]", "[...]", "[...]"]], [text_w // 3] * 3),
        text_para("Sumber: [penulis, tahun]", "SourceLine"),
        para(run("TINJAUAN PUSTAKA"), "Heading1", page_break_before=True),
    ]


def body_memo(t: dict, text_w: int) -> List[str]:
    return [
        para(run("MEMO"), "Title"),
        text_para("Kepada\t: [nama, jabatan]", "LetterField"),
        text_para("Dari\t: [nama, jabatan]", "LetterField"),
        text_para("Tanggal\t: [tanggal bulan tahun]", "LetterField"),
        text_para("Hal\t: [pokok memo]", "LetterField", extra='<w:pBdr><w:bottom w:val="single" w:sz="6" '
                  'w:space="6" w:color="%s"/></w:pBdr>' % t["rule"]),
        text_para("[Paragraf pertama berisi permintaan atau keputusan yang dibutuhkan, dengan tenggat.]"),
        text_para("[Paragraf kedua berisi alasan dan angka pendukung.]"),
    ]


BODIES = {"report": body_report, "letter": body_letter, "regulation": body_regulation,
          "thesis": body_thesis, "memo": body_memo}


# ---------------------------------------------------------------- package parts
def styles_xml(t: dict, k: dict, text_w: int) -> str:
    head, body = k["fonts"] or (t["heading"], t["body"])
    ink = k["ink"] or t["ink"]
    accent = t["accent"] if not k["ink"] else ink
    muted = t["muted"] if not k["ink"] else "404040"
    tint = t["tint"] if not k["ink"] else "F2F2F2"
    sz = k["body"] * 2
    official = k["kind"] in ("letter", "regulation", "thesis")
    h = {"report": (32, 26, 24), "memo": (28, 24, 22), "thesis": (28, 24, 24)}.get(k["kind"], (sz, sz, sz))

    def font(name: str) -> str:
        return '<w:rFonts w:ascii="%s" w:hAnsi="%s" w:eastAsia="%s" w:cs="%s"/>' % (name, name, name, name)

    def heading(level: int, size: int, before: int, after: int, extra_ppr: str = "", extra_rpr: str = "") -> str:
        num = ('<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="1"/></w:numPr>' % (level - 1)) if k["numbered"] else ""
        return ('<w:style w:type="paragraph" w:styleId="Heading%d"><w:name w:val="heading %d"/>'
                '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="9"/><w:qFormat/>'
                '<w:pPr><w:keepNext/><w:keepLines/>%s%s<w:spacing w:before="%d" w:after="%d"/>%s'
                '<w:outlineLvl w:val="%d"/></w:pPr><w:rPr>%s<w:b/><w:bCs/><w:color w:val="%s"/>'
                '<w:sz w:val="%d"/><w:szCs w:val="%d"/>%s</w:rPr></w:style>'
                % (level, level, num, extra_ppr, before, after,
                   '<w:jc w:val="center"/>' if (k["kind"] == "thesis" and level == 1) else "",
                   level - 1, font(head), ink, size, size, extra_rpr))

    h1_rule = ('<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="%s"/></w:pBdr>' % accent
               if not official else "")
    rule = k["line"]
    parts = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<w:styles xmlns:w="%s">' % W_NS,
        '<w:docDefaults><w:rPrDefault><w:rPr>%s<w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/>'
        '<w:lang w:val="%s" w:eastAsia="en-US" w:bidi="ar-SA"/></w:rPr></w:rPrDefault>'
        '<w:pPrDefault><w:pPr><w:spacing w:after="%d" w:line="%d" w:lineRule="auto"/></w:pPr></w:pPrDefault>'
        '</w:docDefaults>' % (font(body), ink, sz, sz, t["lang"], 120, rule),
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/>'
        '<w:pPr><w:widowControl/></w:pPr></w:style>',
        '<w:style w:type="character" w:default="1" w:styleId="DefaultParagraphFont">'
        '<w:name w:val="Default Paragraph Font"/><w:uiPriority w:val="1"/><w:semiHidden/><w:unhideWhenUsed/></w:style>',
        '<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="10"/><w:qFormat/><w:pPr><w:spacing w:after="240" w:line="240" '
        'w:lineRule="auto"/></w:pPr><w:rPr>%s<w:b/><w:bCs/><w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/>'
        '</w:rPr></w:style>' % (font(head), ink, 56 if k["kind"] == "report" else 36, 56 if k["kind"] == "report" else 36),
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="CoverMeta"><w:name w:val="Cover Meta"/>'
        '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:tabs><w:tab w:val="right" w:pos="%d"/></w:tabs>'
        '<w:spacing w:after="60"/></w:pPr><w:rPr><w:color w:val="%s"/></w:rPr></w:style>' % (text_w, muted),
        heading(1, h[0], 360, 160, h1_rule),
        heading(2, h[1], 240, 80),
        heading(3, h[2], 200, 60),
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="HeadingUnnumbered"><w:name w:val="Heading Unnumbered"/>'
        '<w:basedOn w:val="Heading1"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:numPr><w:ilvl w:val="0"/>'
        '<w:numId w:val="0"/></w:numPr><w:outlineLvl w:val="9"/></w:pPr></w:style>',
        '<w:style w:type="paragraph" w:styleId="Caption"><w:name w:val="caption"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="35"/><w:qFormat/><w:pPr><w:spacing w:before="120" w:after="60"/>'
        '</w:pPr><w:rPr><w:b/><w:bCs/><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr></w:style>' % (sz - 2, sz - 2),
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="SourceLine"><w:name w:val="Source Line"/>'
        '<w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="60" w:after="200"/>'
        '</w:pPr><w:rPr><w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr></w:style>'
        % (muted, sz - 4, sz - 4),
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="Callout"><w:name w:val="Callout"/>'
        '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="%s"/>'
        '<w:spacing w:before="160" w:after="160"/><w:ind w:left="170" w:right="170"/></w:pPr></w:style>' % tint,
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="FigurePlaceholder"><w:name w:val="Figure Placeholder"/>'
        '<w:basedOn w:val="Normal"/><w:pPr><w:keepNext/><w:pBdr><w:top w:val="dashed" w:sz="4" w:space="24" '
        'w:color="%s"/><w:bottom w:val="dashed" w:sz="4" w:space="24" w:color="%s"/></w:pBdr><w:spacing w:before="240" '
        'w:after="0"/><w:jc w:val="center"/></w:pPr><w:rPr><w:color w:val="%s"/></w:rPr></w:style>' % (muted, muted, muted),
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="LetterField"><w:name w:val="Letter Field"/>'
        '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:tabs><w:tab w:val="left" w:pos="1701"/>'
        '<w:tab w:val="left" w:pos="2155"/></w:tabs><w:spacing w:after="0"/><w:ind w:left="2155" w:hanging="2155"/>'
        '</w:pPr></w:style>',
        '<w:style w:type="paragraph" w:customStyle="1" w:styleId="TableText"><w:name w:val="Table Text"/>'
        '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:before="40" w:after="40" w:line="240" '
        'w:lineRule="auto"/></w:pPr><w:rPr><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr></w:style>' % (sz - 2, sz - 2),
        '<w:style w:type="paragraph" w:styleId="TOCHeading"><w:name w:val="TOC Heading"/>'
        '<w:basedOn w:val="HeadingUnnumbered"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/>'
        '<w:unhideWhenUsed/><w:qFormat/></w:style>',
        '<w:style w:type="paragraph" w:styleId="TOC1"><w:name w:val="toc 1"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:spacing w:after="60"/></w:pPr>'
        '<w:rPr><w:b/></w:rPr></w:style>',
        '<w:style w:type="paragraph" w:styleId="TOC2"><w:name w:val="toc 2"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:spacing w:after="40"/>'
        '<w:ind w:left="284"/></w:pPr></w:style>',
        '<w:style w:type="paragraph" w:styleId="TOC3"><w:name w:val="toc 3"/><w:basedOn w:val="Normal"/>'
        '<w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:spacing w:after="40"/>'
        '<w:ind w:left="567"/></w:pPr></w:style>',
        '<w:style w:type="paragraph" w:styleId="Header"><w:name w:val="header"/><w:basedOn w:val="Normal"/>'
        '<w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="right" w:pos="%d"/></w:tabs>'
        '<w:spacing w:after="0"/></w:pPr><w:rPr><w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr>'
        '</w:style>' % (text_w, muted, sz - 4, sz - 4),
        '<w:style w:type="paragraph" w:styleId="Footer"><w:name w:val="footer"/><w:basedOn w:val="Normal"/>'
        '<w:uiPriority w:val="99"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="right" w:pos="%d"/></w:tabs>'
        '<w:spacing w:after="0"/></w:pPr><w:rPr><w:color w:val="%s"/><w:sz w:val="%d"/><w:szCs w:val="%d"/></w:rPr>'
        '</w:style>' % (text_w, muted, sz - 4, sz - 4),
        '<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/>'
        '<w:uiPriority w:val="99"/><w:semiHidden/><w:unhideWhenUsed/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/>'
        '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/>'
        '<w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>',
        '<w:style w:type="table" w:customStyle="1" w:styleId="AntiSlopTable"><w:name w:val="Anti-slop Table"/>'
        '<w:basedOn w:val="TableNormal"/><w:uiPriority w:val="40"/><w:qFormat/><w:tblPr><w:tblBorders>'
        '<w:top w:val="single" w:sz="8" w:space="0" w:color="%s"/><w:bottom w:val="single" w:sz="8" w:space="0" '
        'w:color="%s"/></w:tblBorders><w:tblCellMar><w:top w:w="57" w:type="dxa"/><w:left w:w="85" w:type="dxa"/>'
        '<w:bottom w:w="57" w:type="dxa"/><w:right w:w="85" w:type="dxa"/></w:tblCellMar></w:tblPr>'
        '<w:tblStylePr w:type="firstRow"><w:rPr><w:b/><w:bCs/></w:rPr><w:tcPr><w:tcBorders>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="%s"/></w:tcBorders>'
        '<w:shd w:val="clear" w:color="auto" w:fill="%s"/></w:tcPr></w:tblStylePr></w:style>'
        % (ink, ink, accent, tint),
        '</w:styles>',
    ]
    return "".join(parts)


def numbering_xml(kind: str) -> str:
    if kind == "thesis":
        lv = [("upperRoman", "BAB %1", 0, 0, False), ("decimal", "%1.%2", 709, 709, True),
              ("decimal", "%1.%2.%3", 851, 851, True)]
    else:
        lv = [("decimal", "%1", 567, 567, False), ("decimal", "%1.%2", 709, 709, False),
              ("decimal", "%1.%2.%3", 851, 851, False)]
    lvls = []
    for n, (fmt, text, left, hanging, legal) in enumerate(lv):
        suff = '<w:suff w:val="space"/>' if kind == "thesis" and n == 0 else ""
        ind = '<w:pPr><w:ind w:left="%d" w:hanging="%d"/></w:pPr>' % (left, hanging) if left else ""
        lvls.append('<w:lvl w:ilvl="%d"><w:start w:val="1"/><w:numFmt w:val="%s"/><w:pStyle w:val="Heading%d"/>%s%s'
                    '<w:lvlText w:val="%s"/><w:lvlJc w:val="left"/>%s</w:lvl>'
                    % (n, fmt, n + 1, "<w:isLgl/>" if legal else "", suff, text, ind))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="%s">'
            '<w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="multilevel"/>%s</w:abstractNum>'
            '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>' % (W_NS, "".join(lvls)))


def header_footer(tag: str, paras: List[str]) -> str:
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:%s xmlns:w="%s" xmlns:r="%s">%s</w:%s>'
            % (tag, W_NS, R_NS, "".join(paras), tag))


def field(instr: str, placeholder: str) -> str:
    return '<w:fldSimple w:instr=" %s "><w:r><w:t>%s</w:t></w:r></w:fldSimple>' % (instr, placeholder)


def build(kind: str, theme: dict, title: str) -> Dict[str, str]:
    k = dict(KINDS[kind], kind=kind)
    pw, ph = PAGES[k["page"]]
    top, right, bottom, left = (round(v * CM) for v in k["margins"])
    text_w = pw - left - right
    body = BODIES[kind](theme, text_w)

    rels = [("rId1", "styles", "styles.xml"), ("rId2", "settings", "settings.xml"),
            ("rId3", "numbering", "numbering.xml"), ("rId4", "header", "header1.xml"),
            ("rId5", "footer", "footer1.xml")]
    parts = {
        "word/header1.xml": header_footer("hdr", [para(run("[Judul singkat dokumen]\t[KLASIFIKASI]"), "Header")]
                                          if kind in ("report", "memo") else [para("", "Header")]),
        "word/footer1.xml": header_footer("ftr", [para(run("[Nomor dokumen]\t") + run("Halaman ") +
                                                       field("PAGE", "1") + run(" dari ") + field("NUMPAGES", "1"),
                                                       "Footer")] if kind == "report"
                                          else [para(field("PAGE", "1"), "Footer", jc="center")]),
    }
    first = ""
    if k["first"]:
        kop_line = ('<w:pBdr><w:bottom w:val="thickThinSmallGap" w:sz="18" w:space="6" w:color="000000"/></w:pBdr>'
                    '<w:spacing w:after="480"/>')
        parts["word/header2.xml"] = header_footer("hdr", [
            para(run("[LAMBANG NEGARA ATAU LOGO]", sz=9), jc="center"),
            para(run("[NAMA INSTANSI]", b=True, sz=14), jc="center"),
            para(run("[Alamat, telepon, laman, pos-el]", sz=10), jc="center", extra=kop_line),
        ] if k["first"] == "kop" else [para("", "Header")])  # "blank": cover page without header or footer
        parts["word/footer2.xml"] = header_footer("ftr", [para("", "Footer")])
        rels += [("rId6", "header", "header2.xml"), ("rId7", "footer", "footer2.xml")]
        first = ('<w:headerReference w:type="first" r:id="rId6"/><w:footerReference w:type="first" r:id="rId7"/>')
    sect = ('<w:sectPr><w:headerReference w:type="default" r:id="rId4"/>%s<w:footerReference w:type="default" r:id="rId5"/>'
            '<w:pgSz w:w="%d" w:h="%d"/><w:pgMar w:top="%d" w:right="%d" w:bottom="%d" w:left="%d" w:header="709" '
            'w:footer="567" w:gutter="0"/><w:pgNumType w:fmt="decimal"/>%s</w:sectPr>'
            % (first.replace('<w:footerReference w:type="first" r:id="rId7"/>', ""), pw, ph, top, right, bottom, left,
               "<w:titlePg/>" if k["first"] else ""))
    if k["first"]:  # schema order: all headerReference, then footerReference
        sect = sect.replace('<w:footerReference w:type="default" r:id="rId5"/>',
                            '<w:footerReference w:type="default" r:id="rId5"/>'
                            '<w:footerReference w:type="first" r:id="rId7"/>')
    parts["word/document.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                                  '<w:document xmlns:w="%s" xmlns:r="%s"><w:body>%s%s</w:body></w:document>'
                                  % (W_NS, R_NS, "".join(body), sect))
    parts["word/styles.xml"] = styles_xml(theme, k, text_w)
    parts["word/numbering.xml"] = numbering_xml(kind)
    parts["word/settings.xml"] = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="%s">'
                                  '<w:defaultTabStop w:val="709"/><w:characterSpacingControl w:val="doNotCompress"/>'
                                  '%s<w:compat><w:compatSetting w:name="compatibilityMode" '
                                  'w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat></w:settings>'
                                  % (W_NS, "<w:updateFields w:val=\"true\"/>" if kind == "report" else ""))
    rel_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
    parts["word/_rels/document.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>'
        % "".join('<Relationship Id="%s" Type="%s%s" Target="%s"/>' % (i, rel_type, t, f) for i, t, f in rels))
    ct = "application/vnd.openxmlformats-officedocument.wordprocessingml."
    overrides = [("/word/document.xml", ct + "document.main+xml"), ("/word/styles.xml", ct + "styles+xml"),
                 ("/word/settings.xml", ct + "settings+xml"), ("/word/numbering.xml", ct + "numbering+xml"),
                 ("/word/header1.xml", ct + "header+xml"), ("/word/footer1.xml", ct + "footer+xml"),
                 ("/docProps/core.xml", "application/vnd.openxmlformats-package.core-properties+xml"),
                 ("/docProps/app.xml", "application/vnd.openxmlformats-officedocument.extended-properties+xml")]
    if k["first"]:
        overrides += [("/word/header2.xml", ct + "header+xml"), ("/word/footer2.xml", ct + "footer+xml")]
    parts["[Content_Types].xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>%s</Types>'
        % "".join('<Override PartName="%s" ContentType="%s"/>' % o for o in overrides))
    parts["_rels/.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="%sofficeDocument" Target="word/document.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/'
        'core-properties" Target="docProps/core.xml"/>'
        '<Relationship Id="rId3" Type="%sextended-properties" Target="docProps/app.xml"/></Relationships>'
        % (rel_type, rel_type))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    parts["docProps/core.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>%s</dc:title>'
        '<dc:creator>anti-slop-design-system</dc:creator>'
        '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
        '<dcterms:modified xsi:type="dcterms:W3CDTF">%s</dcterms:modified></cp:coreProperties>'
        % (escape(title), now, now))
    parts["docProps/app.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        '<Application>anti-slop-design-system make_doc_template %s</Application></Properties>' % VERSION)
    return parts


def write_docx(parts: Dict[str, str], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    order = ["[Content_Types].xml", "_rels/.rels"] + sorted(p for p in parts if p not in ("[Content_Types].xml", "_rels/.rels"))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name in order:
            z.writestr(name, parts[name])


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kind", choices=sorted(KINDS), default="report")
    ap.add_argument("--tokens", type=Path, help="design-tokens.json from scaffold_design.py --format tokens")
    ap.add_argument("--register", choices=sorted(REGISTERS), default="civic-institutional",
                    help="register used when --tokens is not given")
    ap.add_argument("--title", default="Templat dokumen")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--list", action="store_true", help="list kinds and exit")
    a = ap.parse_args(argv)
    if a.list:
        for name, k in KINDS.items():
            fonts = " / ".join(k["fonts"]) if k["fonts"] else "fonts from tokens"
            print("%-11s %s, %s, body %d pt, margins T/R/B/L %s cm" % (name, k["page"], fonts, k["body"],
                                                                      "/".join("%g" % m for m in k["margins"])))
        return 0
    if not a.out:
        ap.error("--out is required")
    theme = load_theme(a.tokens, a.register)
    write_docx(build(a.kind, theme, a.title), a.out)
    print("Wrote %s (%s)" % (a.out, a.kind))
    return 0


if __name__ == "__main__":
    sys.exit(main())
