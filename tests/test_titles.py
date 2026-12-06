"""Title, subtitle, and narrative-sentence regression checks: python tests/test_titles.py <skill_dir>"""
import importlib.util
import sys

spec = importlib.util.spec_from_file_location("a", sys.argv[1] + "/scripts/audit_slides.py")
m = importlib.util.module_from_spec(spec)
sys.modules["a"] = m
spec.loader.exec_module(m)

PASS = [
    "Spektrum Hacker: Motif & Legalitas", "Apa itu Ethical Hacking?",
    "Ethical Hacker vs. Peretas: Perbedaan Mendasar", "Legalitas Hacking di Indonesia",
    "Dampak Hukum Lainnya: UU PDP", "Membangun Pagar Etis: Rules of Engagement",
    "Best Practice & Metodologi Industri", "Refleksi Etika Keamanan Siber",
    "Tiga Dokumen Acuan Audit", "Latensi Enkripsi AES-GCM vs. AES-CBC",
    "Desain Eksperimen 3 Mode AES", "Batas Payload 256 Byte pada ESP32",
    "Latar Belakang: Gateway IoT Kampus tanpa Enkripsi",
    "p95 Latency Before and After Caching", "Data Terenkripsi di Gateway",
    "Metrik Terukur per Tahap Audit", "Future work", "Word Sense Disambiguation",
    "Kesimpulan & Saran",
]
ERR = {
    "Perencanaan menghasilkan tiga dokumen yang menjadi pegangan tim selama audit.": "TITLE-SENTENCE",
    "Perencanaan menghasilkan tiga dokumen yang menjadi pegangan tim selama audit": "TITLE-SENTENCE",
    "Perencanaan Menghasilkan Tiga Dokumen yang Menjadi Pegangan Tim Selama Audit": "TITLE-SENTENCE",
    "AES-GCM mengenkripsi 1 MB dalam 38 ms, 2,7x lebih cepat dari AES-CBC": "TITLE-SENTENCE",
    "Latensi turun 60% setelah cache aktif": "TITLE-SENTENCE",
    "Latensi GCM 2,7x lebih rendah dari CBC": "TITLE-SENTENCE",
    "Slide ini menjelaskan arsitektur sistem": "TITLE-META",
    "RankSVM is the most robust baseline": "TITLE-SENTENCE",
}
WARN = {
    "Gateway Mengirim Data tanpa Enkripsi": "TITLE-SENTENCE",
    "Latar Belakang": "TITLE-GENERIC",
    "Hasil Pengujian": "TITLE-GENERIC",
    "tiga dokumen acuan audit": "TITLE-CASE",
    "TIGA DOKUMEN ACUAN AUDIT": "TITLE-CASE",
    "Legalitas Hacking Di Indonesia": "TITLE-CASE",
    "Menjelajahi Dunia Keamanan Data": "TITLE-VAGUE",
    "Membahas Arsitektur Sistem": "TITLE-META",
    "Komparasi Peretas vs Profesional, Tinjauan Hukum, dan Batasan Etis Uji Penetrasi": "TITLE-LONG",
}

fails = 0
for t in PASS:
    r = m.assess_title(t)
    if r:
        fails += 1
        print("FAIL pass:", t, r)
for t, code in ERR.items():
    if not any(sev == "ERROR" and c == code for sev, c, _ in m.assess_title(t)):
        fails += 1
        print("FAIL error:", t, m.assess_title(t))
for t, code in WARN.items():
    r = m.assess_title(t)
    if not any(sev == "WARNING" and c == code for sev, c, _ in r) or any(sev == "ERROR" for sev, _, _ in r):
        fails += 1
        print("FAIL warn:", t, r)

BODY_OK = [
    "Aset, proses, dan temuan audit sebelumnya",
    "Cakupan, kriteria, jadwal, dan pembagian tim",
    "Langkah uji per kontrol dan bukti yang diminta",
    "Status: Legal & Etis",
    "38 ms, 2,7x lebih cepat dari CBC",
    "Membutuhkan izin eksplisit dan tertulis dari pemilik sistem",
    "Sumber: Tahap Perencanaan, Paparan Audit (2026)",
    "“Praktik pengujian keamanan sistem yang dilakukan secara sah.”",
    "Pasal 30 UU ITE: Akses Ilegal",
    "Dilakukan oleh profesional tersertifikasi",
]
BODY_ERR = [
    "Ketiganya dipegang tim dari rapat pembuka sampai laporan akhir",
    "Data awal auditee disatukan: aset, proses, dan temuan audit sebelumnya",
    "Di Indonesia, segala bentuk hacking adalah tindak pidana jika dilakukan tanpa hak",
    "AES-GCM mengenkripsi 1 MB dalam 38 ms",
    "Perencanaan menghasilkan tiga dokumen yang menjadi pegangan tim",
]
BODY_WARN = ["Fokus utama pada penguatan postur pertahanan organisasi."]

for t in BODY_OK:
    if m.narrative_sentence(t):
        fails += 1
        print("FAIL body ok:", t, m.narrative_sentence(t))
for t in BODY_ERR:
    r = m.narrative_sentence(t)
    if not r or r[0] != "ERROR":
        fails += 1
        print("FAIL body error:", t, r)
for t in BODY_WARN:
    r = m.narrative_sentence(t)
    if not r or r[0] != "WARNING":
        fails += 1
        print("FAIL body warn:", t, r)


def md_deck(body):
    return "---\nmarp: true\n---\n\n# Sampul\n\n---\n\n" + body


SUBTITLE_CASES = [
    ("# Tiga Dokumen Acuan Audit\n\n## Ketiganya dipegang tim dari rapat pembuka sampai laporan akhir\n\n![Diagram](x.png)\n", "strong"),
    ("# Tiga Dokumen Acuan Audit\n\n*Ketiganya dipegang tim dari rapat pembuka sampai laporan akhir*\n\n![Diagram](x.png)\n", "strong"),
    ("# Tiga Dokumen Acuan Audit\n\nKetiganya dipegang tim dari rapat pembuka sampai laporan akhir\n\n![Diagram](x.png)\n", "weak"),
    ("# Best Practice & Metodologi Industri\n\nEthical Hacker profesional tidak menebak secara acak, melainkan memakai metodologi "
     "terstruktur yang diakui secara global untuk menjaga mutu dan keamanan pengujian.\n\n### PTES\n\nMetodologi tujuh "
     "tahap mulai dari pre-engagement hingga reporting.\n\n### OWASP Top 10\n\nStandar pengujian kerentanan aplikasi web.\n", None),
    ("# Tiga Dokumen Acuan Audit\n\n### Konsolidasi\n\nTim menyatukan data awal auditee: daftar aset, proses bisnis, dan temuan "
     "audit sebelumnya.\n\n### Audit Plan\n\nDokumen ini menetapkan cakupan, kriteria, jadwal, dan pembagian tim.\n", None),
]
for body, want in SUBTITLE_CASES:
    slides = m.parse_md_deck(md_deck(body))
    got = slides[1].subtitle[1] if slides[1].subtitle else None
    if got != want:
        fails += 1
        print("FAIL subtitle:", body[:60].replace("\n", " "), "got", got, "want", want)
    if want is None and slides[1].evidence == 0:
        fails += 1
        print("FAIL blocks not counted:", body[:50])

total = len(PASS) + len(ERR) + len(WARN) + len(BODY_OK) + len(BODY_ERR) + len(BODY_WARN) + len(SUBTITLE_CASES)
print("FAILURES:", fails, "of", total)
sys.exit(1 if fails else 0)
