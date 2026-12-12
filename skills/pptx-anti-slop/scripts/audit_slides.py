#!/usr/bin/env python3
"""audit_slides.py - audit cognitive load, headline slide titles (phrases, not sentences), and anti-slop prose.

Supported formats:
  * .pptx                     PowerPoint decks (read via zipfile + ElementTree)
  * .md .markdown .mdx .txt   Markdown decks (Marp, Slidev, reveal.js, Pandoc) or
                              prose documents (--doc mode, auto-detected or explicit)
  * .tex                      LaTeX Beamer decks

Phrase rules load from config/AntiSlop/*.yml (shared with Vale for a single source of truth).
Both English and Indonesian (including EYD V title capitalization) are supported out of the box.

Examples:
  python audit_slides.py deck.pptx
  python audit_slides.py slides.md --wpm 120
  python audit_slides.py --doc README.md docs/
  python audit_slides.py --json deck.pptx > audit.json
  python audit_slides.py --list-rules

Exit codes: 0 = no ERROR; 1 = ERROR present (or WARNING with --strict);
2 = unreadable input or invalid rules.

Uses Python 3.8+ standard library only (PyYAML is used when installed, with a built-in fallback).
"""
from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import statistics
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, FrozenSet, List, Optional, Sequence, Set, Tuple

VERSION = "2.3.0"
SKILL_DIR = Path(__file__).resolve().parent.parent
DEFAULT_RULES_DIR = SKILL_DIR / "config" / "AntiSlop"
STYLE_NAME = "AntiSlop"

SEVERITIES = ("ERROR", "WARNING", "INFO")
VALE_LEVELS = {"error": "ERROR", "warning": "WARNING", "suggestion": "INFO"}
MAX_PART_BYTES = 64 * 1024 * 1024
TEXT_EXTS = {".md", ".markdown", ".mdx", ".txt"}
DECK_EXTS = {".pptx", ".tex"}


class AuditInputError(Exception):
    """Input tidak bisa dibaca."""


class RuleError(Exception):
    """File aturan tidak valid."""


# ---------------------------------------------------------------------------
# Temuan
# ---------------------------------------------------------------------------

@dataclass
class Finding:
    severity: str
    code: str
    message: str
    slide: Optional[int] = None
    line: Optional[int] = None
    part: str = ""

    def where(self) -> str:
        if self.slide is not None:
            return "s%d" % self.slide
        if self.line is not None:
            return "L%d" % self.line
        return "-"

    def to_dict(self) -> dict:
        return {"severity": self.severity, "code": self.code, "message": self.message,
                "slide": self.slide, "line": self.line, "part": self.part}


def _gh_escape(text: str, prop: bool = False) -> str:
    out = text.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A")
    if prop:
        out = out.replace(":", "%3A").replace(",", "%2C")
    return out


def github_annotation(path: str, f: Finding) -> str:
    """Format a finding as a GitHub Actions workflow command (shows inline on pull requests)."""
    level = {"ERROR": "error", "WARNING": "warning"}.get(f.severity, "notice")
    props = ["file=%s" % _gh_escape(str(path).replace("\\", "/"), True)]
    if f.line:
        props.append("line=%d" % f.line)
    props.append("title=%s" % _gh_escape(f.code, True))
    where = " (slide %d)" % f.slide if f.slide is not None else ""
    return "::%s %s::%s%s" % (level, ",".join(props), _gh_escape(f.message), where)


# ---------------------------------------------------------------------------
# Aturan Vale (subset existence + occurrence + substitution)
# ---------------------------------------------------------------------------

@dataclass
class Rule:
    name: str
    kind: str
    level: str
    message: str
    regex: "re.Pattern[str]"
    max_count: int = 0
    swap: Optional[List[Tuple["re.Pattern[str]", str]]] = None


_DQ_ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "/": "/"}
_RE2_UNSUPPORTED = [
    (r"\(\?=", "lookahead"), (r"\(\?!", "negative lookahead"),
    (r"\(\?<=", "lookbehind"), (r"\(\?<!", "negative lookbehind"),
    (r"\\[1-9]", "backreference"), (r"\(\?P=", "named backreference"),
    (r"\(\?>", "atomic group"),
]


def _parse_scalar(text: str, where: str):
    t = text.strip()
    if t.startswith("'"):
        buf, i = [], 1
        while i < len(t):
            if t[i] == "'":
                if i + 1 < len(t) and t[i + 1] == "'":
                    buf.append("'")
                    i += 2
                    continue
                rest = t[i + 1:].strip()
                if rest and not rest.startswith("#"):
                    raise RuleError("%s: teks setelah string berkutip tunggal" % where)
                return "".join(buf)
            buf.append(t[i])
            i += 1
        raise RuleError("%s: string berkutip tunggal tidak ditutup" % where)
    if t.startswith('"'):
        buf, i = [], 1
        while i < len(t):
            c = t[i]
            if c == "\\" and i + 1 < len(t):
                buf.append(_DQ_ESCAPES.get(t[i + 1], "\\" + t[i + 1]))
                i += 2
                continue
            if c == '"':
                return "".join(buf)
            buf.append(c)
            i += 1
        raise RuleError("%s: string berkutip ganda tidak ditutup" % where)
    t = re.split(r"\s+#", t, maxsplit=1)[0].strip()
    low = t.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    if re.fullmatch(r"-?\d+", t):
        return int(t)
    return t


def parse_simple_yaml(text: str, source: str = "") -> dict:
    """Parser YAML minimal untuk file aturan Vale: skalar, list, dan map satu tingkat."""
    data: dict = {}
    current: Optional[str] = None
    for lineno, line in enumerate(text.splitlines(), 1):
        where = "%s:%d" % (source, lineno)
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if not line[0].isspace():
            m = re.match(r"^([A-Za-z_][\w.-]*)\s*:(.*)$", line)
            if not m:
                raise RuleError("%s: baris tidak dikenali" % where)
            key, rest = m.group(1), m.group(2).strip()
            if not rest or rest.startswith("#"):
                data[key] = None
                current = key
            elif rest[0] in "|>":
                raise RuleError("%s: block scalar tidak didukung parser cadangan" % where)
            else:
                data[key] = _parse_scalar(rest, where)
                current = None
            continue
        if current is None:
            raise RuleError("%s: indentasi tanpa kunci induk" % where)
        if stripped.startswith("- ") or stripped == "-":
            if data[current] is None:
                data[current] = []
            if not isinstance(data[current], list):
                raise RuleError("%s: campuran list dan map" % where)
            data[current].append(_parse_scalar(stripped[1:], where))
            continue
        m = re.match(r"^(\"[^\"]*\"|'(?:[^']|'')*'|[^:]+?)\s*:\s+(.*)$", stripped)
        if not m:
            raise RuleError("%s: entri map tidak dikenali" % where)
        if data[current] is None:
            data[current] = {}
        if not isinstance(data[current], dict):
            raise RuleError("%s: campuran list dan map" % where)
        data[current][str(_parse_scalar(m.group(1), where))] = _parse_scalar(m.group(2), where)
    return data


def _load_yaml(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if os.environ.get("AUDIT_FORCE_MINI_YAML") != "1":
        try:
            import yaml  # type: ignore
        except ImportError:
            yaml = None
        if yaml is not None:
            try:
                data = yaml.safe_load(text)
            except Exception as exc:  # pragma: no cover - pesan dari PyYAML
                raise RuleError("%s: YAML tidak valid (%s)" % (path.name, exc)) from exc
            if not isinstance(data, dict):
                raise RuleError("%s: isi bukan mapping" % path.name)
            return data
    return parse_simple_yaml(text, path.name)


def re2_issues(pattern: str) -> List[str]:
    return [label for rx, label in _RE2_UNSUPPORTED if re.search(rx, pattern)]


def load_rules(rules_dir: Path) -> Tuple[List[Rule], List[str]]:
    if not rules_dir.is_dir():
        raise RuleError("rules folder not found: %s" % rules_dir)
    files = sorted(list(rules_dir.glob("*.yml")) + list(rules_dir.glob("*.yaml")))
    if not files:
        raise RuleError("no *.yml rule files found in %s" % rules_dir)
    rules: List[Rule] = []
    notes: List[str] = []
    for path in files:
        data = _load_yaml(path)
        name = "%s.%s" % (STYLE_NAME, path.stem)
        kind = str(data.get("extends", "")).strip()
        level = VALE_LEVELS.get(str(data.get("level", "warning")).lower(), "WARNING")
        message = str(data.get("message", name))
        flags = re.IGNORECASE if data.get("ignorecase") else 0
        try:
            if kind == "existence":
                tokens = [str(t) for t in (data.get("tokens") or [])]
                if not tokens:
                    raise RuleError("%s: empty tokens" % path.name)
                for tok in tokens:
                    for issue in re2_issues(tok):
                        notes.append("%s: pattern uses %s (unsupported by RE2/Vale): %s" % (name, issue, tok))
                body = "|".join("(?:%s)" % t for t in tokens)
                pattern = body if data.get("nonword") else r"\b(?:%s)\b" % body
                rules.append(Rule(name, kind, level, message, re.compile(pattern, flags)))
            elif kind == "occurrence":
                token = str(data.get("token", ""))
                if not token:
                    raise RuleError("%s: empty token" % path.name)
                rules.append(Rule(name, kind, level, message, re.compile(token, flags),
                                  max_count=int(data.get("max", 0))))
            elif kind == "substitution":
                swap = data.get("swap") or {}
                pairs = [(re.compile(r"\b(?:%s)\b" % k, flags), str(v)) for k, v in swap.items()]
                if not pairs:
                    raise RuleError("%s: empty swap map" % path.name)
                union = re.compile("|".join("(?:%s)" % p.pattern for p, _ in pairs), flags)
                rules.append(Rule(name, kind, level, message, union, swap=pairs))
            else:
                notes.append("%s: type '%s' skipped (only existence, occurrence, substitution supported)" % (name, kind))
        except re.error as exc:
            raise RuleError("%s: invalid regex (%s)" % (path.name, exc)) from exc
    return rules, notes


# ---------------------------------------------------------------------------
# Utilitas teks
# ---------------------------------------------------------------------------

WORD_RE = re.compile(r"\w+(?:[-'\u2019.,/]\w+)*%?", re.UNICODE)
MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]*)\)")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]*\)")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
HTML_TAG_RE = re.compile(r"<[^>]+>")
INLINE_CODE_RE = re.compile(r"`([^`]*)`")
ABBREVIATIONS = ("mis.", "dll.", "dsb.", "dst.", "e.g.", "i.e.", "vs.", "No.", "no.", "Fig.", "fig.",
                 "Gbr.", "et al.", "Dr.", "Prof.", "hlm.", "Tab.", "Eq.", "Sec.", "pp.", "cf.", "approx.",
                 "S.T.", "M.T.", "S.Kom.", "M.Kom.", "Ir.", "Jl.", "a.n.", "u.p.")
VALE_MARKER_RE = re.compile(r"<!--\s*vale\s+(off|on|[\w.]+\s*=\s*(?:NO|YES))\s*-->", re.I)
AUDIT_MARKER_RE = re.compile(r"(?:<!--\s*audit\s*:\s*([\w-]+)\s*-->|\[audit:\s*([\w-]+)\])", re.I)


def words(text: str) -> List[str]:
    return WORD_RE.findall(text)


def word_count(text: str) -> int:
    return len(WORD_RE.findall(text))


def clean_inline(text: str, keep_code: bool = True) -> str:
    t = HTML_COMMENT_RE.sub(" ", text)
    t = MD_IMAGE_RE.sub(" ", t)
    t = MD_LINK_RE.sub(r"\1", t)
    t = INLINE_CODE_RE.sub((lambda m: m.group(1)) if keep_code else (lambda m: " "), t)
    t = HTML_TAG_RE.sub(" ", t)
    t = re.sub(r"\\([\\`*_{}\[\]()#+\-.!|])", r"\1", t)
    t = re.sub(r"(\*\*|__|~~)", "", t)
    t = re.sub(r"(?<!\w)[*_](?=\S)|(?<=\S)[*_](?!\w)", "", t)
    return re.sub(r"\s+", " ", t).strip()


def split_sentences(text: str) -> List[str]:
    t = text
    for ab in ABBREVIATIONS:
        t = t.replace(ab, ab.replace(".", "\u2024"))
    parts = re.split(r"(?<=[.!?])\s+(?=[\"\u201c(\[]?[A-Z0-9])", t)
    return [p.replace("\u2024", ".").strip() for p in parts if p.strip()]


def shorten(text: str, limit: int = 70) -> str:
    t = re.sub(r"\s+", " ", text).strip()
    return t if len(t) <= limit else t[: limit - 3] + "..."


def fmt_num(x: float, digits: int = 1) -> str:
    return "%.*f" % (digits, x)


def line_states(lines: Sequence[str]) -> List[Tuple[bool, FrozenSet[str]]]:
    """Status Vale per baris: (vale off?, aturan yang dimatikan)."""
    off = False
    in_fence = False
    disabled: Set[str] = set()
    out: List[Tuple[bool, FrozenSet[str]]] = []
    for line in lines:
        if re.match(r"^\s*(?:`{3,}|~{3,})", line):
            in_fence = not in_fence
        if in_fence:
            out.append((off, frozenset(disabled)))
            continue
        # Penanda di dalam kode inline bukan komentar HTML; Vale juga mengabaikannya.
        for m in VALE_MARKER_RE.finditer(INLINE_CODE_RE.sub(" ", line)):
            tok = m.group(1)
            if tok.lower() == "off":
                off = True
            elif tok.lower() == "on":
                off = False
            else:
                rule, val = re.split(r"\s*=\s*", tok)
                if val.upper() == "NO":
                    disabled.add(rule)
                else:
                    disabled.discard(rule)
        out.append((off, frozenset(disabled)))
    return out


def rule_disabled(rule: Rule, disabled: FrozenSet[str]) -> bool:
    return any(rule.name == d or rule.name.startswith(d + ".") for d in disabled)


def scan_phrases(text: str, rules: Sequence[Rule], part: str, slide: Optional[int] = None,
                 line: Optional[int] = None, off: bool = False,
                 disabled: FrozenSet[str] = frozenset()) -> List[Finding]:
    if off or not text.strip():
        return []
    found: List[Finding] = []
    for rule in rules:
        if rule_disabled(rule, disabled):
            continue
        if rule.kind == "existence":
            for m in rule.regex.finditer(text):
                msg = rule.message.replace("%s", shorten(m.group(0)), 1)
                found.append(Finding(rule.level, "PHRASE", "%s: %s" % (rule.name, msg), slide, line, part))
        elif rule.kind == "occurrence":
            n = len(rule.regex.findall(text))
            if n > rule.max_count:
                found.append(Finding(rule.level, "PHRASE", "%s: %s (%d times)" % (rule.name, rule.message, n),
                                     slide, line, part))
        elif rule.kind == "substitution" and rule.swap:
            for m in rule.regex.finditer(text):
                hit = m.group(0)
                repl = next((r for p, r in rule.swap if p.fullmatch(hit)), "?")
                msg = rule.message.replace("%s", repl, 1).replace("%s", hit, 1)
                found.append(Finding(rule.level, "PHRASE", "%s: %s" % (rule.name, msg), slide, line, part))
    if rules and not any(d in ("AntiSlop", EMOJI_RULE) for d in disabled):
        hits = sorted(set(EMOJI_RE.findall(text)))
        if hits:
            found.append(Finding("WARNING", "EMOJI",
                                 "Emoji used as icon or decoration (%s). Use a single line-icon set, "
                                 "or remove if it carries no information (07 §5)." % " ".join(hits[:6]),
                                 slide, line, part))
    return found


# Emoji piktograf dan simbol yang sering dipakai sebagai hiasan label: ✨ ⭐ ⚡ ⚠ ✅ ❌ ❤ 🚀 👋 dst.
# Panah, tanda centang biasa, dan simbol matematika tidak termasuk.
EMOJI_RULE = "AntiSlop.Emoji"
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF✨⭐⚡⚠✅❌❤⬆⬇⏰⌛☔☕]")


# ---------------------------------------------------------------------------
# Angka yatim (orphaned metrics)
# ---------------------------------------------------------------------------

# Persen dan pengali ("2,7x lebih cepat"). Dimensi seperti 1440x900 atau 48x48 bukan metrik.
METRIC_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?\s?(?:%|persen\b|percent\b|\u00d7(?!\s?\d)|x\b(?!\s?\d))", re.I)
COMPARATOR_RE = re.compile(
    r"\b(?:vs\.?|versus|dibanding(?:kan)?|daripada|baseline|acuan|target|sla|ambang|threshold|"
    r"naik|turun|meningkat|menurun|bertambah|berkurang|selisih|than|compared|relative|"
    r"sebelum(?:nya)?|previous(?:ly)?|prior|rata-rata|means?|median|cis?|interval|sejak|since|"
    r"q[1-4]|(?:19|20)\d\d|periode|period|tahun|bulan|minggu|hari|year|month|week|day|"
    r"batas|limit|maks(?:imal|imum)?|min(?:imal|imum)?|max(?:imum)?|increase[sd]?|decrease[sd]?|"
    r"rose|fell|grew|dropped|cuts?|lowered|raised|halved|doubled|tripled|memangkas|dipangkas|"
    r"reduc\w*|improv\w*|lebih|kurang|hingga|sampai|di\s+(?:bawah|atas)|below|above|under|over|"
    r"at\s+least|setidaknya|paling\s+(?:sedikit|banyak)|"
    r"(?:dari|from|out\s+of|of)\s+[\d.,]+)\b|[\u00b1\u2192\u2191\u2193]|[+\u2212-]\s?\d|\bn\s*=|\bp\s*[<=>]|"
    r"\d+(?:[.,]\d+)?\s?[\u2013-]\s?\d+(?:[.,]\d+)?\s?%",
    re.I)


def orphan_metrics(text: str) -> List[str]:
    """Angka persen/pengali tanpa pembanding dalam kalimat yang sama. Kode inline diabaikan."""
    text = INLINE_CODE_RE.sub(" ", text)
    out = []
    for sent in split_sentences(text) or [text]:
        hits = METRIC_RE.findall(sent)
        if hits and not COMPARATOR_RE.search(sent):
            out.append(hits[0].strip())
    return out


# ---------------------------------------------------------------------------
# Heuristik judul slide: judul adalah frasa yang menamai isi slide, bukan kalimat
# ---------------------------------------------------------------------------

ID_STOPWORDS = {"yang", "dan", "di", "ke", "dari", "untuk", "dengan", "pada", "ini", "itu", "dalam",
                "tidak", "atau", "oleh", "sebagai", "lebih", "karena", "sehingga", "adalah", "akan"}
EN_STOPWORDS = {"the", "and", "of", "to", "in", "for", "with", "on", "is", "are", "by", "than",
                "from", "that", "this", "a", "an", "as", "at", "or", "its", "our"}

ID_BARE_VERBS = {"adalah", "merupakan", "naik", "turun", "tumbuh", "jatuh", "gagal", "lolos", "mampu",
                 "dapat", "bisa", "perlu", "harus", "butuh", "punya", "ada", "unggul", "kalah", "hilang",
                 "muncul", "pulih", "selesai", "bocor", "rusak", "rentan", "tahan", "cukup", "tetap",
                 "terbukti", "terdapat", "terjadi"}
ID_WEAK = {"tidak", "tak", "belum", "sudah", "masih", "akan", "sedang", "telah", "lebih", "kurang",
           "paling", "hampir", "hanya", "sama", "setara"}
ID_PREPOSITIONAL = {"menggunakan", "memakai", "memanfaatkan", "melalui", "menuju", "mengenai", "menurut",
                    "berbasis", "berdasarkan", "terhadap", "tentang", "berbantuan", "bertema", "berjudul",
                    "menggunakannya", "terkait", "termasuk", "tertentu", "tersebut", "terutama", "terakhir",
                    "terbaru", "ternyata", "terkadang", "tersendiri", "terlebih", "berbagai", "beragam",
                    "bermacam", "berupa", "berikut", "berikutnya", "bersama", "bersamaan", "berkelanjutan",
                    "berlapis", "bertingkat", "berkala", "berulang", "berturut", "beserta", "melainkan",
                    "meskipun", "memang", "mereka", "menurutnya", "bersih", "berani", "berat", "berita",
                    "beras", "berkas", "beranda", "berlian", "dibanding", "dibandingkan", "diantara",
                    "dimana", "disini", "disana", "terdekat", "terjauh", "terdahulu", "sebelumnya"}
ID_NOT_VERB_PREFIXES = (
    "metod", "metho", "media", "medi", "meka", "mecha", "memor", "menu", "mesin", "meja", "menta",
    "metri", "meter", "membe", "mento", "merek", "mean", "meta", "messa", "measu", "mesh", "menit",
    "menenga", "mega", "meeting", "merc", "melod", "meteo", "metro", "merah", "mekan", "merit",
    "digit", "diagra", "dialo", "diskus", "dist", "dinami", "dimens", "diri", "dini", "direk",
    "direc", "divis", "diet", "diod", "disk", "divers", "dilem", "diplom", "diagno", "diferen", "differ",
    "diffic", "difus", "diffie", "diges", "dicti", "disp", "disc", "disast", "disert", "diskon",
    "diskrit", "dinas", "dinding", "dingin", "dikoto",
    "termin", "teori", "terapi", "termal", "ternak", "terus", "teras", "terra", "terms", "territ",
    "terro", "tertiar",
    "bernoulli", "bernstein", "berkeley", "berlin", "bert", "merg",
)
ID_SUPERLATIVE_ROOTS = {"baik", "tinggi", "rendah", "besar", "kecil", "cepat", "lambat", "lama", "baru",
                        "banyak", "sedikit", "penting", "kuat", "lemah", "aman", "mudah", "sulit", "murah",
                        "mahal", "jauh", "dekat", "akhir", "awal", "utama", "panjang", "pendek", "luas",
                        "sempit", "berat", "ringan", "efektif", "efisien", "optimal", "akurat", "populer",
                        "umum", "kini", "lengkap", "sederhana"}
# Bentuk ter- yang sering berfungsi sebagai adjektiva di judul label ("Data Terenkripsi",
# "Sistem Terdistribusi"). Dihitung sebagai sinyal lemah: butuh angka atau perbandingan.
ID_TER_WEAK_ROOTS = {"kenal", "pilih", "integrasi", "distribusi", "struktur", "enkripsi", "pusat", "standar",
                     "verifikasi", "kendali", "batas", "buka", "tutup", "jamin", "percaya", "lindungi",
                     "otomatisasi", "sentralisasi", "desentralisasi", "isolasi", "autentikasi", "ukur", "padu",
                     "kini", "jadwal", "arah", "latih", "sedia", "daftar", "sertifikasi", "kelola", "otorisasi",
                     "sembunyi", "lindung", "pisah", "hubung", "pantau", "tulis", "larang", "sandi"}
ID_RELATIVE_MARKERS = {"yang", "untuk", "guna", "agar", "supaya", "dalam", "sambil"}
# Bentuk me-/ber- yang di judul hampir selalu berfungsi sebagai adjektiva ("Perbedaan Mendasar",
# "Konfigurasi Berbahaya"). Tidak dihitung sebagai predikat.
ID_ADJ_AFFIXED = {"mendasar", "menyeluruh", "menarik", "mendesak", "mendalam", "menonjol", "memadai",
                  "mencolok", "mendatang", "menengah", "memuaskan", "mengesankan", "membingungkan",
                  "mengkhawatirkan", "menyenangkan", "menakutkan", "merata", "berbahaya", "berharga",
                  "berguna", "bermakna", "berisiko", "berkualitas", "bertahap", "berbeda", "berskala",
                  "berganda", "berpasangan", "bermasalah", "berprioritas"}

EN_AUX_ANYCASE = {"is", "are", "was", "were", "has", "have", "had", "does", "do", "did", "isn't",
                  "aren't", "wasn't", "weren't", "hasn't", "haven't", "hadn't", "doesn't", "don't",
                  "didn't"}
EN_AUX_LOWER = {"can", "cannot", "could", "will", "would", "should", "must", "may", "might", "shall",
                "can't", "couldn't", "won't", "wouldn't", "shouldn't", "mustn't"}
EN_LEMMAS = set("""achieve add affect allow appear attain authenticate avoid beat become block boost
break bring bypass capture catch cause change classify compress confirm consume contain contribute
converge correlate correspond crack create cut decline decrease decrypt defeat degrade deliver
demonstrate depend detect determine differ diverge dominate double drive drop eliminate enable encrypt
ensure escalate exceed exploit expose extend fail fall filter find fit flag force forge gain generalize
generalise generate grow halve handle hide hit hold identify improve increase indicate inject intercept
introduce keep lack lag lead leak learn let lift limit lose lower make match meet misclassify miss
mitigate need offer outpace outperform outscore outweigh overfit pay plateau predict prevent produce
protect prove provide raise reach recover reduce reject rely remain remove replace replay require resist
restore retain return reveal rise route run saturate save scale see seem send shift show shrink sign
slow solve speed spend spike spoof stabilize stabilise stall stay stop store succeed suffer support
surpass survive sustain take tend track trail train transmit trigger triple turn undermine underfit use
vary verify violate win withstand work yield explain present describe discuss summarize summarise
outline cover review illustrate""".split())
EN_NOUNISH = {"change", "increase", "decrease", "drop", "need", "use", "work", "run", "match", "limit",
              "support", "lead", "show", "turn", "store", "train", "route", "sign", "scale", "filter",
              "flag", "track", "hit", "spike", "cut", "fall", "rise", "return", "gain", "lack", "yield",
              "shift", "catch", "offer", "review", "cover", "outline", "trail", "lag", "save", "block",
              "leak", "hold", "stop", "stay", "speed", "attack"}
EN_IRREGULAR_PAST = {"rose", "fell", "grew", "took", "became", "broke", "found", "gave", "made", "kept",
                     "held", "met", "paid", "sent", "spent", "won", "ran", "came", "went", "saw",
                     "brought", "caught", "hid", "shrank", "drove", "overtook", "undercut", "outran"}
EN_ADJ_PARTICIPLES = {"proposed", "related", "selected", "given", "based", "used", "existing",
                      "advanced", "detailed", "distributed", "embedded", "encrypted", "supervised",
                      "unsupervised", "integrated", "automated", "connected", "limited", "applied",
                      "combined", "improved", "enhanced", "optimized", "optimised", "learned", "trained"}
EN_DETERMINERS = {"the", "a", "an", "our", "their", "its", "this", "these", "those", "of", "for", "to",
                  "with", "on", "in", "by", "and", "or", "that", "which", "who"}
EN_COMPARATIVES = {"more", "less", "fewer", "faster", "slower", "higher", "lower", "better", "worse",
                   "smaller", "larger", "cheaper", "greater", "longer", "shorter", "than", "no", "not",
                   "only", "never"}
DESCRIPTIVE_VERBS = {"membahas", "menjelaskan", "memperkenalkan", "menyajikan", "menguraikan",
                     "menggambarkan", "memaparkan", "meninjau", "merangkum", "explain", "explains",
                     "present", "presents", "describe", "describes", "discuss", "discusses",
                     "introduce", "introduces", "outline", "outlines", "cover", "covers", "summarize",
                     "summarizes", "summarise", "summarises", "review", "reviews", "illustrate",
                     "illustrates", "overview"}
META_TITLE_RE = re.compile(
    r"^(?:(?:slide|bagian|grafik|gambar|tabel|diagram|halaman)\s+(?:ini|berikut)\b|"
    r"(?:this|the\s+following|next)\s+(?:slide|figure|chart|table|diagram|section)\b)|"
    r"\b(?:slide|gambar|grafik|tabel)\s+(?:ini|berikut)\s+(?:menunjukkan|menjelaskan|memperlihatkan|"
    r"menyajikan|membahas)\b", re.I)
# Kata hubung yang membuka anak kalimat. Jika muncul (huruf kecil) di judul, judulnya kalimat.
TITLE_CONNECTORS = {"bahwa", "sehingga", "karena", "agar", "supaya", "ketika", "jika", "apabila", "namun",
                    "tetapi", "sedangkan", "sebab", "maka", "padahal", "walaupun", "meskipun", "because",
                    "therefore", "while", "whereas", "although", "but"}
# Kata tugas: boleh ditulis kecil di tengah judul (EYD V, gaya judul bahasa Inggris).
ID_TITLE_FUNCTION = {"di", "ke", "dari", "dan", "yang", "untuk", "pada", "dengan", "atau", "dalam", "oleh",
                     "bagi", "tentang", "terhadap", "sebagai", "antara", "serta", "tanpa", "per", "hingga",
                     "sampai", "sejak", "demi", "atas", "akan", "pun", "si", "sang", "para", "ini", "itu",
                     "melalui", "menuju", "menurut", "secara", "agar", "bahwa", "karena", "sehingga",
                     "daripada", "maupun", "beserta", "kepada"}
EN_TITLE_FUNCTION = {"a", "an", "the", "and", "or", "nor", "but", "of", "in", "on", "at", "to", "for", "by",
                     "with", "from", "as", "into", "onto", "over", "via", "vs", "versus", "per", "than", "et",
                     "al"}
TITLE_FUNCTION = ID_TITLE_FUNCTION | EN_TITLE_FUNCTION
# Kata tugas pendek yang wajib kecil bila tidak di awal judul.
# EYD V (Huruf Kapital, rule 21): every non-initial kata tugas stays lowercase in a title.
# Demonstratives (ini, itu) stay optional because they often head a noun phrase.
TITLE_MUST_LOWER = (ID_TITLE_FUNCTION - {"ini", "itu"}) | {"a", "an", "the", "and", "or", "of", "in", "on", "at",
                                                           "to", "for", "by", "vs"}
UNIT_TOKENS = {"ms", "us", "ns", "s", "kb", "mb", "gb", "tb", "kib", "mib", "gib", "kbps", "mbps", "gbps",
               "hz", "khz", "mhz", "ghz", "px", "pt", "db", "x", "n", "p", "e", "g", "i"}
# Nama bagian yang tidak menyebut isi slide. Tempatnya di overline atau slide pembatas.
GENERIC_TITLES = {
    "latar belakang", "pendahuluan", "rumusan masalah", "masalah", "permasalahan", "tujuan",
    "tujuan penelitian", "manfaat", "manfaat penelitian", "batasan", "batasan masalah", "ruang lingkup",
    "landasan teori", "tinjauan pustaka", "penelitian terkait", "penelitian terdahulu", "metodologi",
    "metodologi penelitian", "metode", "metode penelitian", "perancangan", "perancangan sistem",
    "desain sistem", "arsitektur", "arsitektur sistem", "implementasi", "pengujian", "hasil",
    "hasil pengujian", "hasil penelitian", "hasil dan pembahasan", "pembahasan", "analisis", "evaluasi",
    "perencanaan", "pelaksanaan", "pelaporan", "tindak lanjut", "gambaran umum",
    "keterbatasan", "introduction", "background", "motivation", "problem", "problem statement",
    "objectives", "goals", "related work", "method", "methods", "methodology", "approach", "design",
    "system design", "architecture", "implementation", "experiments", "experimental setup", "evaluation",
    "results", "experimental results", "analysis", "contributions", "limitations"}
TITLE_SEG_RE = re.compile(r"\s*[:\u2013\u2014]\s*|\s+-\s+")
TITLE_LETTER_RE = re.compile(r"[A-Za-z\u00c0-\u024f]+(?:['\u2019][A-Za-z]+)?")
TITLE_STRIP = "\"'()[]{}.,;!?\u201c\u201d\u2018\u2019*_`"
TITLE_IDEAL_WORDS = 6
TITLE_MAX_WORDS = 8
TITLE_MAX_CHARS = 60
TITLE_HARD_WORDS = 12


def _en_forms(lemma: str) -> Tuple[Set[str], Set[str]]:
    """Kembalikan (bentuk -s, bentuk -ed) untuk satu lemma bahasa Inggris."""
    if lemma.endswith("y") and len(lemma) > 2 and lemma[-2] not in "aeiou":
        return {lemma[:-1] + "ies"}, {lemma[:-1] + "ied"}
    if lemma.endswith(("s", "x", "z", "ch", "sh", "o")):
        return {lemma + "es"}, {lemma + "ed"}
    if lemma.endswith("e"):
        return {lemma + "s"}, {lemma + "d"}
    eds = {lemma + "ed"}
    if re.search(r"[^aeiou][aeiou][bdgmnprt]$", lemma) and len(lemma) <= 5:
        eds.add(lemma + lemma[-1] + "ed")
    return {lemma + "s"}, eds


EN_S_FORMS: Dict[str, str] = {}
EN_ED_FORMS: Set[str] = set()
for _lemma in EN_LEMMAS:
    _s, _ed = _en_forms(_lemma)
    for _form in _s:
        EN_S_FORMS[_form] = _lemma
    EN_ED_FORMS |= _ed


def _lang_of(tokens: Sequence[str]) -> str:
    low = [t.lower() for t in tokens]
    idn = sum(1 for t in low if t in ID_STOPWORDS)
    en = sum(1 for t in low if t in EN_STOPWORDS)
    if idn > en:
        return "id"
    if en > idn:
        return "en"
    return "mixed"


EN_NOUN_SUFFIXES = ("tion", "sion", "ment", "ness", "ity", "ance", "ence", "ism", "ous", "ive", "ics", "ing",
                    "ure", "ary", "ory", "ent", "ant")


def _id_affixed_verb(w: str) -> bool:
    if len(w) < 5 or w in ID_PREPOSITIONAL:
        return False
    if w.endswith(EN_NOUN_SUFFIXES):     # "Mention", "Disambiguation", "Detection"
        return False
    if w.startswith(ID_NOT_VERB_PREFIXES):
        return False
    if w.startswith("ter") and w[3:] in ID_SUPERLATIVE_ROOTS:
        return False
    return bool(re.match(r"^(?:me|ber|di|ter|memper|diper)[a-z]{3,}$", w))


def _verb_kind(raw: str, prev: str, idx: int, lang: str) -> Optional[str]:
    """'strong' jika token kemungkinan predikat, 'weak' untuk sinyal lemah (adverbia, komparatif,
    partisip), 'nounish' untuk kata yang di judul lebih mungkin kata benda ("Future work"), None
    jika bukan kata kerja."""
    w = raw.lower().replace("\u2019", "'")
    if len(raw) >= 2 and raw.isupper():
        return None
    if lang in ("id", "mixed"):
        if w in ID_ADJ_AFFIXED:
            return None
        if w.startswith("ter") and w[3:] in ID_TER_WEAK_ROOTS:
            return "weak"
        if w in ID_BARE_VERBS or _id_affixed_verb(w):
            return "strong"
        if w in ID_WEAK:
            return "weak"
    if lang in ("en", "mixed"):
        if w in EN_AUX_ANYCASE or (w in EN_AUX_LOWER and raw.islower()):
            return "strong"
        if w in EN_IRREGULAR_PAST:
            return "strong"
        if w in EN_S_FORMS and idx > 0:
            return "nounish" if EN_S_FORMS[w] in EN_NOUNISH else "strong"
        if w in EN_LEMMAS and idx > 0 and raw.islower() and prev not in EN_DETERMINERS:
            return "nounish" if w in EN_NOUNISH else "strong"
        if w in EN_ED_FORMS and w not in EN_ADJ_PARTICIPLES and prev not in EN_DETERMINERS:
            return "weak"
        if w in EN_COMPARATIVES:
            return "weak"
    return None


def _title_segments(title: str) -> List[str]:
    """Pisahkan judul pada titik dua atau tanda pisah: 'Spektrum Hacker: Motif & Legalitas'."""
    return [s for s in TITLE_SEG_RE.split(title) if s.strip()]


def title_clause_signals(title: str) -> Dict[str, List[str]]:
    """Kumpulkan tanda bahwa judul adalah kalimat, bukan frasa.

    Kata pertama setiap segmen dilewati: kata kerja di awal frasa judul ("Membangun Pagar Etis",
    "Tahap 2: Mengukur Latensi") menamai kegiatan, bukan predikat dari subjek di depannya.
    """
    sig: Dict[str, List[str]] = {"lower": [], "cap": [], "rel": [], "weak": [], "conn": []}
    for seg in _title_segments(title):
        tokens = TITLE_LETTER_RE.findall(seg)
        lang = _lang_of(tokens)
        for i, raw in enumerate(tokens):
            low = raw.lower()
            if raw.islower() and low in TITLE_CONNECTORS:
                sig["conn"].append(raw)
                continue
            if i == 0:
                continue
            prev = tokens[i - 1].lower()
            kind = _verb_kind(raw, prev, i, lang)
            if kind is None or kind == "nounish":
                continue
            after_rel = prev in ("yang", "that", "which", "who")
            if kind == "strong":
                if after_rel:
                    sig["rel"].append(raw)
                elif raw.islower():
                    sig["lower"].append(raw)
                else:
                    sig["cap"].append(raw)
            elif raw.islower():
                sig["weak"].append(raw)
    return sig


def _mixed_case(word: str) -> bool:
    return any(ch.isupper() for ch in word[1:]) and not word.isupper()


def title_case_issues(title: str) -> Tuple[List[str], List[str]]:
    """Huruf kapital judul menurut EYD V: (kata isi yang ditulis kecil, kata tugas yang ditulis kapital).

    Setiap kata diawali huruf kapital, kecuali kata tugas (di, ke, dari, dan, yang, untuk, ...) yang
    tidak berada di awal. Akronim, kata berangka (p95, ESP32), merek (eBPF, iOS), dan satuan dilewati.
    """
    lower: List[str] = []
    cap: List[str] = []
    for si, seg in enumerate(_title_segments(title)):
        toks = [w.strip(TITLE_STRIP) for w in seg.split()]
        toks = [w for w in toks if w]
        for i, w in enumerate(toks):
            head = re.split(r"[-/]", w)[0]
            if not head or not head[0].isalpha() or any(ch.isdigit() for ch in head):
                continue
            lw = head.lower()
            if lw in UNIT_TOKENS or _mixed_case(head):
                continue
            if i == 0:
                if head[0].islower() and not (si > 0 and lw in TITLE_FUNCTION):
                    lower.append(head)
                continue
            if lw in TITLE_MUST_LOWER:
                if head[0].isupper() and not head.isupper():
                    cap.append(head)
                continue
            if lw in TITLE_FUNCTION:
                continue
            if head[0].islower():
                lower.append(head)
    return lower, cap


# EYD V, Penulisan Kata, Kata Turunan 1b-1d: a bound form is written attached to its base
# (antarlembaga, pascainsiden, nonaktif); a hyphen is used only before a capitalized base or an
# italic foreign word (non-ASN, pasca-Orde Baru, multi-*platform*).
EYD_BOUND = ("antar", "pasca", "pra", "swa", "tuna", "purna", "semi", "multi", "non", "sub", "anti", "inter",
             "intra", "infra", "ultra", "kontra", "dwi", "eka", "trans", "super")
EYD_BOUND_RE = re.compile(r"\b(" + "|".join(EYD_BOUND) + r")[\s-]([a-z]{3,})\b")
EYD_BOUND_SKIP = {"anti": {"terhadap", "pada", "dengan", "sekali"}, "antar": {"jemput", "barang", "makanan", "paket"},
                  "super": {"sekali"}, "non": {"stop"}, "eka": set(), "trans": set()}
EYD_EN_HINT_RE = re.compile(r"(?:tion|sion|ing|ity|ness|ment|ed|ware|side|core|base|user|cloud|layer|line|"
                            r"thread|tenant|factor|modal|class|stage|step|level|hop|head|task|touch|site|party)$")
EYD_PREP_RE = re.compile(
    r"\b(di)(mana|sini|sana|situ|atas|bawah|dalam|luar|samping|belakang|depan|antara|sekitar|tengah|seluruh)(nya)?\b"
    r"|\b(ke)(mana|sini|sana|situ|atas|bawah|dalam|samping|belakang|depan|tengah)(nya)?\b", re.I)
EYD_DI_VERB_RE = re.compile(
    r"\bdi\s+(lakukan|gunakan|berikan|terapkan|implementasikan|jalankan|tampilkan|tambahkan|kirimkan|sampaikan|"
    r"jelaskan|dapatkan|butuhkan|perlukan|harapkan|kembangkan|hasilkan|rekomendasikan|sarankan|tentukan|tetapkan|"
    r"sebutkan|tuliskan|laksanakan|selesaikan|ajukan|lampirkan|pastikan|aktifkan|nonaktifkan|konfigurasikan|buat|"
    r"tulis|baca|kirim|ambil|pakai|lihat|temukan|cek|periksa|unduh|unggah|simpan|hapus|ubah|isi|klik|pilih|"
    r"instal|pasang)\b", re.I)
EYD_RP_RE = re.compile(r"\bRp(?:\.\s?|\s+)(\d[\d.,]*)")
EYD_PERCENT_RE = re.compile(r"(?<![\d.,])(\d[\d.,]*)\s+%")


def eyd_prose_issues(text: str) -> List[Tuple[str, str]]:
    """EYD V spelling slips in Indonesian prose: (matched text, correction hint)."""
    out: List[Tuple[str, str]] = []
    for m in EYD_PREP_RE.finditer(text):
        prep = m.group(1) or m.group(4)
        rest = (m.group(2) or m.group(5)) + (m.group(3) or m.group(6) or "")
        out.append((m.group(0), "kata depan ditulis terpisah: '%s %s'" % (prep, rest)))
    for m in EYD_DI_VERB_RE.finditer(text):
        out.append((m.group(0), "awalan di- ditulis serangkai: 'di%s'" % m.group(1)))
    for m in EYD_BOUND_RE.finditer(text):
        bound, base = m.group(1).lower(), m.group(2)
        if base in EYD_BOUND_SKIP.get(bound, set()) or EYD_EN_HINT_RE.search(base) or base in EN_LEMMAS:
            continue
        out.append((m.group(0), "bentuk terikat ditulis serangkai: '%s%s'" % (bound, base)))
    for m in EYD_RP_RE.finditer(text):
        out.append((m.group(0), "lambang mata uang tanpa titik dan spasi: 'Rp%s'" % m.group(1).rstrip(".,")))
    for m in EYD_PERCENT_RE.finditer(text):
        out.append((m.group(0), "lambang persen ditulis rapat dengan angka: '%s%%'" % m.group(1)))
    return out


def eyd_title_issues(title: str) -> List[str]:
    """EYD V title slips beyond capitalization: full reduplication and hyphenated bound forms."""
    out: List[str] = []
    for raw in title.split():
        w = raw.strip(TITLE_STRIP)
        parts = w.split("-")
        if len(parts) == 2 and parts[0] and parts[1]:
            a, b = parts
            if a.lower() == b.lower() and a[0].isupper() and b[0].islower():
                out.append("capitalize both parts of a full reduplication: '%s-%s'" % (a, b[0].upper() + b[1:]))
            elif a.lower() in EYD_BOUND and b[0].isupper() and b[1:].islower() and not any(ch.isdigit() for ch in b):
                out.append("write bound form attached unless '%s' is a proper noun: '%s%s'" % (b, a, b.lower()))
    return out


def _title_lang(title: str) -> str:
    """Bahasa judul untuk cek kapital. Judul bahasa Inggris boleh Title Case atau sentence case."""
    tokens = TITLE_LETTER_RE.findall(title)
    lang = _lang_of(tokens)
    if lang == "mixed" and any(t.lower().endswith(EN_NOUN_SUFFIXES[:5]) or t.lower() in EN_LEMMAS
                               or t.lower() in EN_S_FORMS for t in tokens):
        return "en"
    return lang


def _generic_title(title: str) -> bool:
    nt = re.sub(r"\s+", " ", _norm_title(title))
    return nt in GENERIC_TITLES or nt.replace("&", "dan").replace("  ", " ") in GENERIC_TITLES \
        or nt.replace("&", "and").replace("  ", " ") in GENERIC_TITLES


INTERROGATIVES = {
    "how", "why", "what", "which", "when", "where", "who", "whom", "whose", "can", "could", "does", "do",
    "did", "is", "are", "was", "were", "will", "would", "should", "shall", "might", "has", "have",
    "apa", "apakah", "mengapa", "kenapa", "bagaimana", "bagaimanakah", "siapa", "siapakah", "kapan",
    "kapankah", "berapa", "berapakah", "manakah", "bisakah", "dapatkah", "mampukah", "perlukah", "adakah",
}


def _interrogative_title(title: str) -> bool:
    """A question title whose '?' was dropped: 'How Much Data Do We Need', 'RQ1: How Does Recall Vary'.

    The title (or one of its colon segments) opens with an interrogative word, optionally after a short
    label such as 'RQ1' or 'Q2'. Titles ending with '.' or '!' are never questions.
    """
    if title.rstrip().endswith((".", "!")):
        return False
    for seg in _title_segments(title):
        toks = [w.strip(TITLE_STRIP) for w in seg.split()]
        toks = [w for w in toks if w]
        if not toks:
            continue
        first = toks[0].lower()
        if first in INTERROGATIVES or (first == "di" and len(toks) > 1 and toks[1].lower() == "mana"):
            return True
        label = any(ch.isdigit() for ch in toks[0]) or (toks[0].isupper() and len(toks[0]) <= 5)
        if label and len(toks) > 1 and toks[1].lower() in INTERROGATIVES:
            return True
    return False


ASSERTION_MAX_WORDS = 15
ASSERTION_HARD_WORDS = 20


def assess_title(title: str, style: str = "phrase") -> List[Tuple[str, str, str]]:
    """Assess one core slide title. Returns a list of (severity, code, message).

    style="phrase" (default): titles are 2-6 word headline phrases naming the slide content
    ('Encryption Latency: AES-GCM vs. AES-CBC'), not narrative sentences.
    style="assertion": assertion-evidence titles (Alley & Neeley, 2005) are full-sentence claims of at
    most two lines; phrase titles get TITLE-ASSERTION instead.
    """
    if style == "assertion":
        return _assess_assertion_title(title)
    out: List[Tuple[str, str, str]] = []
    t = title.strip()
    n_words = word_count(t)
    fix = ("Write a 2-%d word phrase naming the slide content (e.g., 'Three Audit Reference Documents'); "
           "move explanatory sentences into content blocks, chart annotations, or speaker notes." % TITLE_IDEAL_WORDS)
    if META_TITLE_RE.search(t):
        out.append(("ERROR", "TITLE-META", 'Title "%s" talks about the slide rather than its content. %s'
                    % (shorten(t, 60), fix)))
        return out
    first = (TITLE_LETTER_RE.findall(t) or [""])[0].lower()
    if first in DESCRIPTIVE_VERBS:
        out.append(("WARNING", "TITLE-META", 'Title opens with presenter verb ("%s"). Name the object directly, '
                    "e.g. 'IoT Gateway Architecture' rather than 'Discussing IoT Gateway Architecture'." % first))
    elif VAGUE_HEADING_RE.match(t):
        out.append(("WARNING", "TITLE-VAGUE", 'Title "%s" opens with a vague teaser. Open with the concrete object: '
                    "'AES-256 Encryption for Medical Records', not 'Exploring the World of Encryption'."
                    % shorten(t, 60)))
    question = t.endswith("?") or _interrogative_title(t)
    sentence = False
    if not question:
        sig = title_clause_signals(t)
        ends = t.endswith("!") or (t.endswith(".") and not re.search(r"\b(?:vs|dll|dsb|dst|et al|No|Inc)\.$", t))
        low_words, _ = title_case_issues(t)
        shape = n_words >= 4 and len(low_words) >= 2
        score = (2 * bool(sig["lower"]) + bool(sig["cap"]) + bool(sig["rel"]) + bool(sig["weak"])
                 + 2 * bool(sig["conn"]) + (n_words > TITLE_MAX_WORDS))
        cues = sig["lower"] + sig["conn"] + sig["rel"] + sig["cap"] + sig["weak"]
        cue_txt = ", ".join("'%s'" % c for c in cues[:3])
        if ends or sig["lower"] or sig["conn"] or (sig["weak"] and shape) or score >= 3:
            why = "ends with sentence punctuation" if ends else "contains predicate/connector: %s" % cue_txt
            out.append(("ERROR", "TITLE-SENTENCE", 'Title "%s" is a narrative sentence (%s). %s'
                        % (shorten(t, 60), why, fix)))
            sentence = True
        elif sig["cap"] or sig["rel"]:
            out.append(("WARNING", "TITLE-SENTENCE", 'Title "%s" reads like a clause (%s). Convert to a noun phrase, '
                        "e.g. 'Gateway Sends Unencrypted Data' -> 'Unencrypted Gateway Telemetry'."
                        % (shorten(t, 60), cue_txt)))
    if sentence:
        return out
    if n_words > TITLE_HARD_WORDS:
        out.append(("ERROR", "TITLE-LONG", "Title is %d words. Keep titles 2-%d words on one line; move details "
                    "into content blocks or notes." % (n_words, TITLE_IDEAL_WORDS)))
    elif n_words > TITLE_MAX_WORDS or len(t) > TITLE_MAX_CHARS:
        out.append(("WARNING", "TITLE-LONG", "Title is %d words / %d chars and may wrap past one line. "
                    "Tighten to 2-%d words (<= %d chars)." % (n_words, len(t), TITLE_IDEAL_WORDS,
                                                                 TITLE_MAX_CHARS)))
    if _generic_title(t):
        out.append(("WARNING", "TITLE-GENERIC", 'Title "%s" is only a generic section label. Put the section label in '
                    "a small overline and name the slide content (e.g., 'Three Audit Reference Documents'). If a template "
                    "requires the section prefix, use 'Section: Content'." % shorten(t, 40)))
    letters = re.sub(r"[^A-Za-z\u00c0-\u024f]", "", t)
    if n_words >= 3 and letters and letters.isupper():
        out.append(("WARNING", "TITLE-CASE", "Title is ALL CAPS. Use title case (EYD V for Indonesian); all-caps reads as shouting."))
    elif n_words >= 2 and _title_lang(t) != "en":
        low_words, cap_words = title_case_issues(t)
        extra = eyd_title_issues(t)
        if low_words or cap_words or extra:
            parts = []
            if low_words:
                parts.append("capitalize: %s" % ", ".join(low_words[:5]))
            if cap_words:
                parts.append("lowercase function words: %s" % ", ".join(cap_words[:5]))
            parts += extra[:3]
            out.append(("WARNING", "TITLE-CASE", "Indonesian title casing violates EYD V (capitalize content words; "
                        "keep non-initial function words like di, ke, dari, dan, yang, untuk lowercase); %s." % "; ".join(parts)))
    return out


def _assess_assertion_title(title: str) -> List[Tuple[str, str, str]]:
    """Assertion-evidence mode: the title states the slide's claim as one sentence of at most two lines."""
    out: List[Tuple[str, str, str]] = []
    t = title.strip()
    n_words = word_count(t)
    if META_TITLE_RE.search(t):
        out.append(("ERROR", "TITLE-META", 'Title "%s" talks about the slide rather than its content. State the '
                    "slide's claim, e.g. 'AES-GCM encrypts 1 MB 2.7x faster than AES-CBC on ESP32'." % shorten(t, 60)))
        return out
    question = t.endswith("?") or _interrogative_title(t)
    sig = title_clause_signals(t)
    is_sentence = bool(sig["lower"] or sig["cap"] or sig["conn"] or sig["rel"] or sig["weak"]) \
        or t.endswith((".", "!"))
    if not question and not is_sentence and not _generic_title(t):
        out.append(("WARNING", "TITLE-ASSERTION", 'Title "%s" is a phrase. Assertion-evidence style states the claim '
                    "as a sentence (Alley & Neeley, 2005), e.g. 'Caching reduces p95 latency from 210 ms to 80 ms'."
                    % shorten(t, 60)))
    if n_words > ASSERTION_HARD_WORDS:
        out.append(("ERROR", "TITLE-LONG", "Assertion title is %d words. Keep it to two lines (<= %d words)."
                    % (n_words, ASSERTION_MAX_WORDS)))
    elif n_words > ASSERTION_MAX_WORDS:
        out.append(("WARNING", "TITLE-LONG", "Assertion title is %d words and may run past two lines. Tighten to "
                    "<= %d words." % (n_words, ASSERTION_MAX_WORDS)))
    if _generic_title(t):
        out.append(("WARNING", "TITLE-GENERIC", 'Title "%s" is only a section label. State the slide\'s claim.'
                    % shorten(t, 40)))
    letters = re.sub(r"[^A-Za-z\u00c0-\u024f]", "", t)
    if n_words >= 3 and letters and letters.isupper():
        out.append(("WARNING", "TITLE-CASE", "Title is ALL CAPS. Use sentence case for assertion titles."))
    return out


QUOTE_STARTS = ('"', "“", "‘", "«", "'")
SOURCE_LINE_RE = re.compile(r"^(?:sumber|source|data|catatan|note|keterangan|ket)\s*[:.]", re.I)


def narrative_sentence(text: str) -> Optional[Tuple[str, str]]:
    """Kembalikan (severity, alasan) jika teks di layar berbentuk kalimat naratif.

    Teks di layar paparan berupa frasa: judul, label, isi kartu, anotasi. Kalimat dengan subjek dan
    predikat ("Ketiganya dipegang tim dari rapat pembuka ...") pindah ke speaker notes. Kutipan
    bertanda petik dan baris sumber dikecualikan; frasa yang hanya diberi titik cukup WARNING.
    """
    t = text.strip()
    if not t or t.startswith(QUOTE_STARTS) or SOURCE_LINE_RE.match(t):
        return None
    n = word_count(t)
    if n < 4:
        return None
    sig = title_clause_signals(t)
    cues = sig["lower"] + sig["conn"]
    if cues:
        return "ERROR", "predikat/kata hubung: %s" % ", ".join("'%s'" % c for c in cues[:3])
    if t.endswith((".", "!")) and not re.search(r"\b(?:vs|dll|dsb|dst|et al|No|Inc)\.$", t):
        return "WARNING", "diakhiri titik"
    return None


# ---------------------------------------------------------------------------
# Model slide
# ---------------------------------------------------------------------------

@dataclass
class Para:
    text: str
    bullet: bool = False
    level: int = 0
    line: Optional[int] = None
    off: bool = False
    disabled: FrozenSet[str] = frozenset()


@dataclass
class Slide:
    index: int
    title: str = ""
    title_line: Optional[int] = None
    title_off: bool = False
    title_disabled: FrozenSet[str] = frozenset()
    paras: List[Para] = field(default_factory=list)
    labels: List[Para] = field(default_factory=list)
    notes: List[Para] = field(default_factory=list)
    tables: List[Tuple[int, int, List[str]]] = field(default_factory=list)
    images: int = 0
    icons: int = 0
    charts: int = 0
    diagrams: int = 0
    codes: int = 0
    stats: int = 0                                   # PPTX: angka besar (>= 60 pt) sebagai bukti, mis. slide angka besar
    connectors: int = 0
    shapes: int = 0
    hidden: bool = False
    layout: str = ""
    markers: Set[str] = field(default_factory=set)
    title_page: bool = False
    subtitle: Optional[Tuple[str, str]] = None      # (teks, "strong" | "weak")
    seq: List[Tuple[str, str, str]] = field(default_factory=list)   # Markdown: (jenis, teks, mentah) sesudah judul
    blocks: int = 0                                  # blok isi berlabel (subjudul ###, item **Label**)
    title_inferred: bool = False                     # PPTX: judul dibaca dari kotak teks biasa, bukan placeholder
    takeaway: Optional[str] = None                   # PPTX: bentuk bernama "Takeaway" (pita kesimpulan bawah)
    takeaway_top: Optional[float] = None             # posisi atas pita, relatif tinggi slide (0-1)
    min_font: Optional[float] = None                 # PPTX: ukuran huruf terkecil yang tertulis eksplisit (pt)
    width_scale: float = 1.0                         # lebar slide / 13,333 in, untuk menskalakan ambang ukuran huruf
    off_canvas: int = 0                              # PPTX: jumlah bentuk yang keluar dari kanvas
    layout_findings: List[Tuple[str, str, str]] = field(default_factory=list)  # (severity, code, pesan)
    chart_formats: List[Tuple[str, float]] = field(default_factory=list)       # (formatCode label data, nilai maks)
    joined: List[str] = field(default_factory=list)  # PPTX: teks utuh kotak berparagraf >= 2, untuk frasa lintas baris

    @property
    def evidence(self) -> int:
        return self.images + self.charts + self.diagrams + self.codes + len(self.tables) + self.blocks + self.stats

    @property
    def body_words(self) -> int:
        return sum(word_count(p.text) for p in self.paras)

    @property
    def notes_words(self) -> int:
        return sum(word_count(p.text) for p in self.notes)


# ---------------------------------------------------------------------------
# Parser Markdown (blok) - dipakai mode deck dan mode doc
# ---------------------------------------------------------------------------

FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})\s*([\w+-]*)")
BULLET_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+(.*?)\s*#*\s*$")
TABLE_SEP_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?\s*$")
HR_RE = re.compile(r"^\s*(?:-{3,}|\*{3,}|_{3,})\s*$")
DIAGRAM_LANGS = {"mermaid", "plantuml", "dot", "graphviz", "vega", "vega-lite", "d2", "tikz", "chart"}
MARP_DIRECTIVES = {"theme", "paginate", "header", "footer", "class", "backgroundcolor", "backgroundimage",
                   "backgroundposition", "backgroundrepeat", "backgroundsize", "color", "size", "style",
                   "headingdivider", "math", "lang", "marp", "transition", "layout", "title", "author",
                   "description", "image", "url", "inlinesvg"}
SLIDEV_KEYS = {"layout", "class", "background", "transition", "clicks", "clicksstart", "hideintoc", "level",
               "routealias", "src", "title", "preload", "zoom", "dragpos", "image", "url", "theme",
               "highlighter", "info", "drawings", "mdc", "hide", "disabled"}


@dataclass
class Block:
    kind: str
    start: int
    lines: List[str]
    items: List[Tuple[int, str, int]] = field(default_factory=list)
    level: int = 0
    lang: str = ""
    off: bool = False
    disabled: FrozenSet[str] = frozenset()


def strip_front_matter(lines: List[str]) -> Tuple[List[str], int, Dict[str, str]]:
    meta: Dict[str, str] = {}
    if not lines or lines[0].strip() != "---":
        return lines, 0, meta
    for j in range(1, min(len(lines), 120)):
        if lines[j].strip() in ("---", "..."):
            block = lines[1:j]
            if all(not ln.strip() or re.match(r"^[\w-]+\s*:", ln) or ln[:1] in (" ", "\t", "-", "#")
                   for ln in block):
                for ln in block:
                    m = re.match(r"^([\w-]+)\s*:\s*(.*)$", ln)
                    if m:
                        meta[m.group(1).lower()] = m.group(2).strip()
                return lines[j + 1:], j + 1, meta
            break
    return lines, 0, meta


def parse_md_blocks(lines: List[str], first_line: int = 1) -> List[Block]:
    states = line_states(lines)
    blocks: List[Block] = []
    i, n = 0, len(lines)

    def mk(kind: str, idx: int, content: List[str], **kw) -> Block:
        off, disabled = states[idx]
        return Block(kind, first_line + idx, content, off=off, disabled=disabled, **kw)

    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fm = FENCE_RE.match(line)
        if fm:
            fence = fm.group(1)[:3]
            j = i + 1
            while j < n and not lines[j].strip().startswith(fence):
                j += 1
            blocks.append(mk("code", i, lines[i + 1:j], lang=fm.group(2).lower()))
            i = j + 1
            continue
        if line.lstrip().startswith("<!--"):
            j = i
            while j < n and "-->" not in lines[j]:
                j += 1
            blocks.append(mk("comment", i, lines[i:j + 1]))
            i = j + 1
            continue
        hm = HEADING_RE.match(line)
        if hm:
            blocks.append(mk("heading", i, [hm.group(2)], level=len(hm.group(1))))
            i += 1
            continue
        if HR_RE.match(line):
            i += 1
            continue
        if "|" in line and i + 1 < n and TABLE_SEP_RE.match(lines[i + 1]):
            j = i + 2
            while j < n and lines[j].strip() and "|" in lines[j]:
                j += 1
            blocks.append(mk("table", i, [lines[i]] + lines[i + 2:j]))
            i = j
            continue
        if BULLET_RE.match(line):
            items: List[List] = []
            j = i
            while j < n:
                cur = lines[j]
                if not cur.strip():
                    k = j + 1
                    while k < n and not lines[k].strip():
                        k += 1
                    if k < n and (BULLET_RE.match(lines[k]) or (lines[k][:1] in (" ", "\t") and items)):
                        j = k
                        continue
                    break
                bm = BULLET_RE.match(cur)
                if bm:
                    items.append([first_line + j, bm.group(2), len(bm.group(1).expandtabs(4))])
                elif FENCE_RE.match(cur) or HEADING_RE.match(cur) or cur.lstrip().startswith("<!--"):
                    break
                elif items:
                    items[-1][1] += " " + cur.strip()
                j += 1
            blocks.append(mk("list", i, lines[i:j], items=[(a, b, c) for a, b, c in items]))
            i = j
            continue
        if line.lstrip().startswith(">"):
            j = i
            buf = []
            while j < n and lines[j].lstrip().startswith(">"):
                buf.append(lines[j].lstrip()[1:].strip())
                j += 1
            blocks.append(mk("para", i, buf))
            i = j
            continue
        if re.match(r"^\s*<(?!!--)[a-zA-Z/]", line):
            j = i
            while j < n and lines[j].strip():
                j += 1
            blocks.append(mk("html", i, lines[i:j]))
            i = j
            continue
        j = i
        buf = []
        while j < n and lines[j].strip():
            cur = lines[j]
            if j > i and (FENCE_RE.match(cur) or HEADING_RE.match(cur) or BULLET_RE.match(cur)
                          or cur.lstrip().startswith("<!--") or HR_RE.match(cur)):
                break
            buf.append(cur.strip())
            j += 1
        blocks.append(mk("para", i, buf))
        i = j
    return blocks


def table_shape(rows: List[str]) -> Tuple[int, int, List[str]]:
    cells_text: List[str] = []
    cols = 0
    for row in rows:
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        cols = max(cols, len(cells))
        cells_text.extend(cells)
    return len(rows), cols, cells_text


def _image_is_icon(alt: str, attrs: str = "") -> bool:
    m = re.search(r"\b(?:w|width)\s*[:=]\s*[\"']?(\d+)", alt + " " + attrs)
    return bool(m and int(m.group(1)) <= 80)


# ---------------------------------------------------------------------------
# Deck Markdown
# ---------------------------------------------------------------------------

def looks_like_md_deck(text: str) -> bool:
    lines = text.splitlines()
    rest, _, meta = strip_front_matter(lines)
    if any(k in meta for k in ("marp", "theme", "transition", "layout", "revealjs", "highlighter")):
        return True
    if meta.get("format", "").startswith(("revealjs", "beamer", "pptx")):
        return True
    in_fence = False
    seps = 0
    for ln in rest:
        if FENCE_RE.match(ln):
            in_fence = not in_fence
        elif not in_fence and re.match(r"^\s*---\s*$", ln):
            seps += 1
    return seps >= 2


def _split_md_slides(lines: List[str], offset: int) -> List[List[Tuple[int, str]]]:
    chunks: List[List[Tuple[int, str]]] = [[]]
    in_fence = False
    for idx, ln in enumerate(lines):
        number = offset + idx + 1
        if FENCE_RE.match(ln):
            in_fence = not in_fence
        if not in_fence and re.match(r"^\s*---\s*$", ln):
            chunks.append([])
            continue
        chunks[-1].append((number, ln))
    chunks = [c for c in chunks if any(t.strip() for _, t in c)]
    # Slidev: blok frontmatter per slide (hanya "key: value") digabung ke slide berikutnya.
    merged: List[List[Tuple[int, str]]] = []
    for c in chunks:
        body = [t for _, t in c if t.strip()]
        keys = [re.match(r"^([\w-]+)\s*:\s*\S", t) for t in body]
        if body and len(body) <= 8 and all(k and k.group(1).lower() in SLIDEV_KEYS for k in keys):
            continue
        merged.append(c)
    if len(merged) > 1:
        return merged
    # Tanpa pemisah ---: pecah per heading level 1-2.
    out: List[List[Tuple[int, str]]] = []
    in_fence = False
    for idx, ln in enumerate(lines):
        number = offset + idx + 1
        if FENCE_RE.match(ln):
            in_fence = not in_fence
        if not in_fence and re.match(r"^\s{0,3}#{1,2}\s+\S", ln):
            out.append([])
        if not out:
            out.append([])
        out[-1].append((number, ln))
    return [c for c in out if any(t.strip() for _, t in c)]


def parse_md_deck(text: str) -> List[Slide]:
    lines = text.splitlines()
    rest, offset, _ = strip_front_matter(lines)
    slides: List[Slide] = []
    for chunk in _split_md_slides(rest, offset):
        slide = Slide(index=len(slides) + 1)
        numbers = [num for num, _ in chunk]
        content = [ln for _, ln in chunk]
        # Catatan pembicara: "::: notes", "Note:"/"Notes:" (reveal.js), "???" (remark).
        notes_lines: List[Tuple[int, str]] = []
        keep: List[str] = []
        mode = None
        for num, ln in zip(numbers, content):
            s = ln.strip()
            if mode is None and re.match(r"^:::+\s*\{?\.?notes\}?\s*$", s):
                mode = "div"
                keep.append("")
                continue
            if mode == "div" and re.match(r"^:::+\s*$", s):
                mode = None
                keep.append("")
                continue
            if mode is None and (re.match(r"^Notes?:", s) or s == "???"):
                mode = "tail"
                tail = re.sub(r"^Notes?:\s*|^\?\?\?$", "", s)
                if tail:
                    notes_lines.append((num, tail))
                keep.append("")
                continue
            if mode in ("div", "tail"):
                notes_lines.append((num, ln))
                keep.append("")
                continue
            keep.append(ln)
        for m in AUDIT_MARKER_RE.finditer("\n".join(keep)):
            slide.markers.add((m.group(1) or m.group(2)).lower())
        for block in parse_md_blocks(keep, first_line=numbers[0] if numbers else 1):
            _md_block_into_slide(slide, block)
        subs = sum(1 for k, _, _ in slide.seq if k == "heading")
        if subs >= 2:
            slide.blocks += subs
        slide.subtitle = _md_subtitle(slide)
        if notes_lines:
            nb = parse_md_blocks([ln for _, ln in notes_lines], first_line=notes_lines[0][0])
            for b in nb:
                txt = clean_inline(" ".join(b.lines if b.kind != "list" else [it[1] for it in b.items]))
                if txt:
                    slide.notes.append(Para(txt, line=b.start, off=b.off, disabled=b.disabled))
        slides.append(slide)
    return slides


def _md_block_into_slide(slide: Slide, b: Block) -> None:
    if b.kind == "heading":
        if not slide.title and b.level <= 3:
            slide.title = clean_inline(b.lines[0])
            slide.title_line = b.start
            slide.title_off, slide.title_disabled = b.off, b.disabled
        else:
            slide.paras.append(Para(clean_inline(b.lines[0]), line=b.start, off=b.off, disabled=b.disabled))
            if slide.title:
                slide.seq.append(("heading", clean_inline(b.lines[0]), b.lines[0]))
        return
    if b.kind == "code":
        if b.lang in DIAGRAM_LANGS:
            slide.diagrams += 1
        else:
            slide.codes += 1
        return
    if b.kind == "comment":
        raw = "\n".join(b.lines)
        inner = re.sub(r"^\s*<!--|-->\s*$", "", raw.strip()).strip()
        if AUDIT_MARKER_RE.search(raw) or VALE_MARKER_RE.search(raw):
            return
        m = re.match(r"^_?([\w-]+)\s*:\s*.*$", inner)
        if m and "\n" not in inner and m.group(1).lower() in MARP_DIRECTIVES:
            return
        txt = clean_inline(inner)
        if txt:
            slide.notes.append(Para(txt, line=b.start, off=b.off, disabled=b.disabled))
        return
    if b.kind == "table":
        rows, cols, cells = table_shape(b.lines)
        slide.tables.append((rows, cols, [clean_inline(c) for c in cells]))
        return
    raw_lines = b.lines if b.kind != "list" else [it[1] for it in b.items]
    joined = " ".join(raw_lines)
    for alt, src in MD_IMAGE_RE.findall(joined):
        if _image_is_icon(alt):
            slide.icons += 1
        else:
            slide.images += 1
    for tag in re.findall(r"<(img|svg|figure|iframe|video|canvas)\b([^>]*)>", joined, re.I):
        if tag[0].lower() == "img" and _image_is_icon("", tag[1]):
            slide.icons += 1
        else:
            slide.images += 1
    if b.kind == "list":
        if slide.title:
            slide.seq.append(("list", clean_inline(joined), "\n".join(raw_lines)))
            n_bold = sum(1 for it in b.items if BOLD_LABEL_RE.match(it[1]))
            if n_bold >= 2:
                slide.blocks += n_bold
        base = min((it[2] for it in b.items), default=0)
        for ln, txt, indent in b.items:
            clean = clean_inline(txt)
            if clean:
                slide.paras.append(Para(clean, bullet=True, level=1 if indent > base else 0, line=ln,
                                        off=b.off, disabled=b.disabled))
        return
    clean = clean_inline(joined)
    if clean:
        slide.paras.append(Para(clean, line=b.start, off=b.off, disabled=b.disabled))
        if slide.title:
            slide.seq.append(("para", clean, joined))


BOLD_LABEL_RE = re.compile(r"^\s*(?:\*\*|__)[^*_]{1,80}?(?:\*\*|__)")
EMPH_LINE_RE = re.compile(r"^\s*(\*\*|__|\*|_)(?=\S).+?(?<=\S)\1\s*$", re.S)


def _md_subtitle(slide: Slide) -> Optional[Tuple[str, str]]:
    """Kalimat yang berdiri sebagai subjudul tepat di bawah judul Markdown.

    Subjudul heading (##/###) atau baris yang seluruhnya tebal/miring = "strong". Paragraf biasa
    pendek (<= 15 kata) yang disusul isi lain = "weak", karena bisa juga paragraf penjelasan.
    """
    if not slide.title or not slide.seq:
        return None
    kind, text, raw = slide.seq[0]
    if kind == "list" or word_count(text) > 25 or not narrative_sentence(text):
        return None
    if kind == "heading" or EMPH_LINE_RE.match(raw.strip()):
        return text, "strong"
    if word_count(text) <= 15 and (len(slide.seq) > 1 or slide.evidence):
        return text, "weak"
    return None


# ---------------------------------------------------------------------------
# Deck PPTX
# ---------------------------------------------------------------------------

def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _ns_attr(el: ET.Element, name: str) -> Optional[str]:
    for k, v in el.attrib.items():
        if k.startswith("{") and _local(k) == name:
            return v
    return None


def _child(el: ET.Element, name: str) -> Optional[ET.Element]:
    for c in el:
        if _local(c.tag) == name:
            return c
    return None


def _first(el: ET.Element, name: str) -> Optional[ET.Element]:
    for d in el.iter():
        if _local(d.tag) == name:
            return d
    return None


def _para_text(p: ET.Element) -> str:
    parts: List[str] = []
    for d in p.iter():
        ln = _local(d.tag)
        if ln == "t" and d.text:
            parts.append(d.text)
        elif ln == "br":
            parts.append(" ")
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def _para_bullet(p: ET.Element, default: bool) -> Tuple[bool, int]:
    ppr = _child(p, "pPr")
    lvl = 0
    if ppr is not None:
        try:
            lvl = int(ppr.get("lvl", "0"))
        except ValueError:
            lvl = 0
        names = {_local(c.tag) for c in ppr}
        if "buNone" in names:
            return False, lvl
        if names & {"buChar", "buAutoNum", "buBlip"}:
            return True, lvl
    return default, lvl


class PptxPackage:
    def __init__(self, path: Path):
        try:
            self.zip = zipfile.ZipFile(str(path))
        except zipfile.BadZipFile:
            raise AuditInputError("%s bukan file .pptx yang valid (zip rusak)" % path.name) from None
        self.names = set(self.zip.namelist())

    def xml(self, part: str) -> ET.Element:
        if part not in self.names:
            raise AuditInputError("bagian %s tidak ada di paket" % part)
        if self.zip.getinfo(part).file_size > MAX_PART_BYTES:
            raise AuditInputError("bagian %s terlalu besar" % part)
        try:
            return ET.fromstring(self.zip.read(part))
        except ET.ParseError as exc:
            raise AuditInputError("XML rusak di %s (%s)" % (part, exc)) from exc

    def rels(self, part: str) -> Dict[str, Tuple[str, str]]:
        folder, base = posixpath.split(part)
        rel_part = posixpath.join(folder, "_rels", base + ".rels")
        if rel_part not in self.names:
            return {}
        out: Dict[str, Tuple[str, str]] = {}
        for r in self.xml(rel_part):
            if _local(r.tag) != "Relationship" or r.get("TargetMode") == "External":
                continue
            target = r.get("Target", "")
            full = target.lstrip("/") if target.startswith("/") else posixpath.normpath(
                posixpath.join(folder, target))
            out[r.get("Id", "")] = (r.get("Type", ""), full)
        return out


def _walk_shapes(el: ET.Element, visit) -> None:
    for c in el:
        name = _local(c.tag)
        if name == "AlternateContent":
            choice = _child(c, "Choice")
            if choice is not None:
                _walk_shapes(choice, visit)
            continue
        if name == "grpSp":
            _walk_shapes(c, visit)
            continue
        if name in ("sp", "pic", "graphicFrame", "cxnSp"):
            visit(c)


def _shape_ph(shape: ET.Element) -> Optional[ET.Element]:
    for c in shape:
        if _local(c.tag).startswith("nv") and _local(c.tag).endswith("Pr"):
            return _first(c, "ph")
    return None


def _shape_area(shape: ET.Element) -> Optional[int]:
    xfrm = _first(shape, "xfrm")
    if xfrm is None:
        return None
    ext = _child(xfrm, "ext")
    if ext is None:
        return None
    try:
        return int(ext.get("cx", "0")) * int(ext.get("cy", "0"))
    except ValueError:
        return None


CARD_GEOMS = {"rect", "roundRect", "snipRoundRect", "round2SameRect", "snip1Rect"}


def _shape_box(shape: ET.Element) -> Optional[Tuple[int, int, int, int]]:
    xfrm = _first(shape, "xfrm")
    if xfrm is None:
        return None
    off, ext = _child(xfrm, "off"), _child(xfrm, "ext")
    if off is None or ext is None:
        return None
    try:
        return (int(off.get("x", "0")), int(off.get("y", "0")), int(ext.get("cx", "0")), int(ext.get("cy", "0")))
    except ValueError:
        return None


def _has_fill(shape: ET.Element) -> bool:
    sppr = _child(shape, "spPr")
    if sppr is not None:
        kids = {_local(k.tag) for k in sppr}
        if kids & {"solidFill", "gradFill", "pattFill", "blipFill"}:
            return True
        if "noFill" in kids:
            return False
    ref = _first(shape, "fillRef")
    return ref is not None and ref.get("idx", "0") != "0"


def _card_grid(boxes: List[Tuple[int, int, int, int]], width: int, height: int) -> bool:
    """Dua kartu atau lebih berukuran sama dan sejajar (satu baris atau satu kolom)."""
    for i, (x1, y1, w1, h1) in enumerate(boxes):
        for x2, y2, w2, h2 in boxes[i + 1:]:
            same = abs(w1 - w2) <= 0.12 * max(w1, w2) and abs(h1 - h2) <= 0.12 * max(h1, h2)
            aligned = abs(y1 - y2) <= 0.04 * height or abs(x1 - x2) <= 0.04 * width
            if same and aligned:
                return True
    return False


STAT_RE = re.compile(r"[<>~±+-]?\d[\d.,]*\s*(?:%|x|×|kali|juta|miliar|ribu|[KMB]|million|billion)?")


def _shape_font_size(shape: ET.Element) -> Optional[float]:
    sizes = []
    for el in shape.iter():
        if _local(el.tag) in ("rPr", "defRPr", "endParaRPr") and el.get("sz"):
            try:
                sizes.append(int(el.get("sz")) / 100.0)
            except ValueError:
                pass
    return max(sizes) if sizes else None


def _shape_min_font(shape: ET.Element) -> Optional[float]:
    """Ukuran huruf terkecil dari run yang berisi teks dan punya atribut sz eksplisit."""
    sizes = []
    for r in shape.iter():
        if _local(r.tag) not in ("r", "fld"):
            continue
        t = _child(r, "t")
        rpr = _child(r, "rPr")
        if t is None or not (t.text or "").strip() or rpr is None or not rpr.get("sz"):
            continue
        try:
            sizes.append(int(rpr.get("sz")) / 100.0)
        except ValueError:
            pass
    return min(sizes) if sizes else None


def _shape_name(shape: ET.Element) -> str:
    for c in shape:
        if _local(c.tag).startswith("nv") and _local(c.tag).endswith("Pr"):
            cnv = _first(c, "cNvPr")
            if cnv is not None:
                return cnv.get("name", "")
    return ""


MARKUP_LEFT_RE = re.compile(r"\*\*|==|\^\^|!!|__\S")
MANUAL_BULLET_CHARS = ("\u2022", "\u00b7", "\u25aa", "\u25cf", "\u25e6", "\u2023")
EMU_PER_IN = 914400
WIDE_W = 12192000                                   # 13,333 in, ukuran acuan ambang huruf
OFF_TOL = int(0.1 * EMU_PER_IN)               # bleed tolerance before OFF-CANVAS


def _chart_formats(pkg: "PptxPackage", part: str) -> List[Tuple[str, float]]:
    """Format angka label data dan nilai terbesar di satu bagian chart."""
    try:
        root = pkg.xml(part)
    except AuditInputError:
        return []
    fmts = set()
    for d in root.iter():
        if _local(d.tag) == "dLbls":
            shown = _child(d, "showVal")
            if shown is None or shown.get("val", "1") not in ("1", "true"):
                continue                   # label tersembunyi: formatnya tidak pernah tampil
            nf = _first(d, "numFmt")
            if nf is not None and nf.get("formatCode"):
                fmts.add(nf.get("formatCode"))
    top = 0.0
    for d in root.iter():
        if _local(d.tag) == "val":
            for v in d.iter():
                if _local(v.tag) == "v" and v.text:
                    try:
                        top = max(top, abs(float(v.text)))
                    except ValueError:
                        pass
    return [(f, top) for f in sorted(fmts)]


def _infer_title(records: list, slide_w: int, slide_h: int):
    """Judul dari kotak teks biasa: kotak teratas di 25% atas yang hurufnya besar (1-14 kata).

    Teratas, bukan terbesar: angka KPI di bawah judul sering memakai huruf lebih besar dari judul.
    Kicker/overline kecil di atas judul gugur karena ambang ukuran.
    """
    scale = slide_w / float(WIDE_W)
    sizes = [r[1] for r in records if r[1]]
    med = statistics.median(sizes) if len(sizes) >= 2 else 0.0
    cands = []
    for rec in records:
        box, size, text = rec[0], rec[1], rec[2]
        if box is None or size is None:
            continue
        x, y, w, h = box
        if y + h / 2.0 > 0.25 * slide_h or not 1 <= word_count(text) <= 14:
            continue
        if size < 18 * scale or (med and size < 1.25 * med):
            continue
        cands.append(rec)
    return min(cands, key=lambda r: r[0][1]) if cands else None


def _pptx_subtitle(title_box, text_shapes, card_boxes, slide_h) -> Optional[Tuple[str, str]]:
    """Baris kalimat tunggal di antara judul dan isi (di luar kartu).

    Lebih besar dari teks badan = "strong". Seukuran teks badan = paragraf penjelasan, dibiarkan.
    Ukuran tidak diketahui dan <= 15 kata = "weak".
    """
    for box, ph_type, text, n_paras, size in text_shapes:
        if ph_type == "subTitle" and narrative_sentence(text):
            return text, "strong"
    if title_box is None:
        return None
    tx, ty, tw, th = title_box
    below = []
    for item in text_shapes:
        box, ph_type, text, n_paras, size = item
        if box is None or n_paras != 1:
            continue
        x, y, w, h = box
        if y < ty + th * 0.5:
            continue
        if any(cx <= x and cy <= y and x + w <= cx + cw and y + h <= cy + ch for cx, cy, cw, ch in card_boxes):
            continue
        below.append(item)
    if not below:
        return None
    box, ph_type, text, n_paras, size = min(below, key=lambda it: it[0][1])
    if box[1] - (ty + th) > 0.2 * slide_h or word_count(text) > 25 or not narrative_sentence(text):
        return None
    others = [it[4] for it in text_shapes if it[2] != text and it[4] and word_count(it[2]) >= 7]
    if size:
        if others:
            med = statistics.median(others)
            if size >= med * 1.15:
                return text, "strong"
            if size <= med * 1.05:
                return None
        elif size >= 20:
            return text, "strong"
    return (text, "weak") if word_count(text) <= 15 else None


def parse_pptx(path: Path) -> List[Slide]:
    pkg = PptxPackage(path)
    pres_part = "ppt/presentation.xml"
    pres = pkg.xml(pres_part)
    pres_rels = pkg.rels(pres_part)
    sld_sz = _first(pres, "sldSz")
    slide_w, slide_h = 12192000, 6858000
    if sld_sz is not None:
        try:
            slide_w, slide_h = int(sld_sz.get("cx")), int(sld_sz.get("cy"))
        except (TypeError, ValueError):
            pass
    slide_area = slide_w * slide_h
    slide_parts: List[str] = []
    id_lst = _first(pres, "sldIdLst")
    if id_lst is not None:
        for sid in id_lst:
            rid = _ns_attr(sid, "id")
            if rid and rid in pres_rels:
                slide_parts.append(pres_rels[rid][1])
    if not slide_parts:
        slide_parts = sorted((n for n in pkg.names if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                             key=lambda n: int(re.search(r"(\d+)", n.rsplit("/", 1)[-1]).group(1)))
    slides: List[Slide] = []
    for idx, part in enumerate(slide_parts, 1):
        root = pkg.xml(part)
        slide = Slide(index=idx, hidden=root.get("show") == "0")
        rels = pkg.rels(part)
        for rtype, target in rels.values():
            if rtype.endswith("/slideLayout") and target in pkg.names:
                slide.layout = pkg.xml(target).get("type", "")
            elif rtype.endswith("/notesSlide") and target in pkg.names:
                slide.notes = _pptx_notes(pkg.xml(target))
        tree = _first(root, "spTree")
        label_candidates: List[Para] = []
        card_boxes: List[Tuple[int, int, int, int]] = []
        title_box: List[Optional[Tuple[int, int, int, int]]] = []
        text_shapes: List[tuple] = []
        records: List[tuple] = []          # (box, ukuran terbesar, teks, paragraf, daftar tujuan)
        slide.width_scale = slide_w / float(WIDE_W)

        def visit(shape: ET.Element, slide=slide, label_candidates=label_candidates,
                  card_boxes=card_boxes, title_box=title_box, text_shapes=text_shapes,
                  records=records, rels=rels) -> None:
            kind = _local(shape.tag)
            ph = _shape_ph(shape)
            ph_type = (ph.get("type") or "obj") if ph is not None else None
            box = _shape_box(shape)
            if box is not None and (box[0] < -OFF_TOL or box[1] < -OFF_TOL or box[0] + box[2] > slide_w + OFF_TOL
                                    or box[1] + box[3] > slide_h + OFF_TOL):
                slide.off_canvas += 1
            if kind == "cxnSp":
                slide.connectors += 1
                return
            if kind == "pic":
                area = _shape_area(shape)
                if area is not None and area < 0.04 * slide_area:
                    slide.icons += 1
                else:
                    slide.images += 1
                return
            if kind == "graphicFrame":
                gd = _first(shape, "graphicData")
                uri = gd.get("uri", "") if gd is not None else ""
                if uri.endswith("/chart") or "chart" in uri:
                    slide.charts += 1
                    ref = _first(shape, "chart")
                    rid = _ns_attr(ref, "id") if ref is not None else None
                    if rid and rid in rels:
                        slide.chart_formats.extend(_chart_formats(pkg, rels[rid][1]))
                elif uri.endswith("/table"):
                    tbl = _first(shape, "tbl")
                    rows = [r for r in tbl.iter() if _local(r.tag) == "tr"] if tbl is not None else []
                    cols = [c for c in tbl.iter() if _local(c.tag) == "gridCol"] if tbl is not None else []
                    cells = [_para_text(p) for p in (tbl.iter() if tbl is not None else []) if _local(p.tag) == "p"]
                    slide.tables.append((len(rows), len(cols), [c for c in cells if c]))
                elif "diagram" in uri:
                    slide.diagrams += 1
                else:
                    slide.images += 1
                return
            # p:sp
            geom = _first(shape, "prstGeom")
            prst = geom.get("prst", "") if geom is not None else ""
            if "Arrow" in prst or prst in ("line", "straightConnector1"):
                slide.connectors += 1
            if ph is None and prst in CARD_GEOMS and _has_fill(shape):
                box = _shape_box(shape)
                if box is not None and box[2] * box[3] >= 0.03 * slide_area:
                    card_boxes.append(box)
            tx = _child(shape, "txBody")
            paras = [p for p in tx if _local(p.tag) == "p"] if tx is not None else []
            texts = [(p, _para_text(p)) for p in paras]
            texts = [(p, t) for p, t in texts if t]
            if ph_type in ("sldNum", "dt", "ftr", "hdr", "sldImg"):
                return
            if texts:
                mf = _shape_min_font(shape)
                if mf is not None and (slide.min_font is None or mf < slide.min_font):
                    slide.min_font = mf
                joined = " ".join(t for _, t in texts)
                if MARKUP_LEFT_RE.search(joined):
                    slide.layout_findings.append(("WARNING", "MARKUP-LEFTOVER", "Unrendered markup in \"%s\". "
                                                  "Remove ** == ^^ !! __ from slide text." % shorten(joined, 50)))
                for _, t in texts:
                    if t.lstrip().startswith(MANUAL_BULLET_CHARS):
                        slide.layout_findings.append(("WARNING", "MANUAL-BULLET", "Typed bullet character in \"%s\". "
                                                      "Use the paragraph bullet option, or drop the bullet."
                                                      % shorten(t, 40)))
                        break
                if _shape_name(shape).lower().startswith("takeaway") and box is not None:
                    slide.takeaway = joined
                    slide.takeaway_top = box[1] / float(slide_h)
            if ph_type in ("title", "ctrTitle"):
                if texts:
                    slide.title = " ".join(t for _, t in texts)
                    title_box.append(_shape_box(shape))
                return
            if not texts:
                if prst:
                    slide.shapes += 1
                return
            text_shapes.append((_shape_box(shape), ph_type, " ".join(t for _, t in texts), len(texts),
                                _shape_font_size(shape)))
            default_bullet = ph_type in ("body", "obj") and ph_type != "subTitle"
            shape_paras = []
            for p, t in texts:
                bullet, lvl = _para_bullet(p, default_bullet)
                shape_paras.append(Para(t, bullet=bullet, level=lvl))
            if len(texts) >= 2:
                slide.joined.append(" ".join(t for _, t in texts))
            if ph is None and prst and sum(word_count(x.text) for x in shape_paras) <= 6:
                slide.shapes += 1
                label_candidates.extend(shape_paras)
                records.append((_shape_box(shape), _shape_font_size(shape), text_shapes[-1][2], shape_paras,
                                label_candidates))
            else:
                slide.paras.extend(shape_paras)
                records.append((_shape_box(shape), _shape_font_size(shape), text_shapes[-1][2], shape_paras,
                                slide.paras))

        if tree is not None:
            _walk_shapes(tree, visit)
        # Satu angka besar (>= 60 pt) adalah bukti visual (slide angka besar, KPI); pembandingnya dicek ORPHAN-METRIC.
        slide.stats = sum(1 for _box, _ph, txt, _n, size in text_shapes if size and size >= 60 and STAT_RE.fullmatch(txt.strip()))
        if not slide.title:
            found = _infer_title(records, slide_w, slide_h)
            if found is not None:
                fbox, fsize, ftext, fparas, home = found
                slide.title = ftext
                slide.title_inferred = True
                title_box.append(fbox)
                for fp in fparas:
                    if fp in home:
                        home.remove(fp)
                text_shapes[:] = [t for t in text_shapes if not (t[0] == fbox and t[2] == ftext)]
        # Diagram: konektor di antara bentuk, atau kartu sejajar berukuran sama (agenda, spektrum, tahapan).
        if (slide.connectors >= 2 or (slide.shapes >= 3 and slide.connectors >= 1)
                or _card_grid(card_boxes, slide_w, slide_h)):
            slide.diagrams += 1
            slide.labels.extend(label_candidates)
        else:
            slide.paras.extend(label_candidates)
        slide.subtitle = _pptx_subtitle(title_box[0] if title_box else None, text_shapes, card_boxes, slide_h)
        notes_text = " ".join(p.text for p in slide.notes)
        for m in AUDIT_MARKER_RE.finditer(notes_text):
            slide.markers.add((m.group(1) or m.group(2)).lower())
        if slide.markers:
            slide.notes = [Para(AUDIT_MARKER_RE.sub(" ", p.text).strip()) for p in slide.notes]
            slide.notes = [p for p in slide.notes if p.text]
        slides.append(slide)
    return slides


def _pptx_notes(root: ET.Element) -> List[Para]:
    out: List[Para] = []
    tree = _first(root, "spTree")
    if tree is None:
        return out
    for shape in tree.iter():
        if _local(shape.tag) != "sp":
            continue
        ph = _shape_ph(shape)
        if ph is None or (ph.get("type") or "") != "body":
            continue
        tx = _child(shape, "txBody")
        if tx is None:
            continue
        for p in tx:
            if _local(p.tag) == "p":
                t = _para_text(p)
                if t:
                    out.append(Para(t))
    return out


# ---------------------------------------------------------------------------
# Deck Beamer
# ---------------------------------------------------------------------------

def _read_group(s: str, i: int, open_ch: str, close_ch: str) -> Tuple[Optional[str], int]:
    j = i
    while j < len(s) and s[j] in " \t\r\n":
        j += 1
    if j >= len(s) or s[j] != open_ch:
        return None, i
    depth, k = 0, j
    while k < len(s):
        c = s[k]
        if c == "\\":
            k += 2
            continue
        if c == open_ch:
            depth += 1
        elif c == close_ch:
            depth -= 1
            if depth == 0:
                return s[j + 1:k], k + 1
        k += 1
    return None, i


def latex_to_text(s: str) -> str:
    t = s
    for env in ("tikzpicture", "axis", "lstlisting", "minted", "verbatim", "equation", "equation*",
                "align", "align*", "tabular", "tabular*", "tabularx"):
        t = re.sub(r"\\begin\{%s\}.*?\\end\{%s\}" % (re.escape(env), re.escape(env)), " ", t, flags=re.S)
    t = re.sub(r"\$\$.*?\$\$|\\\[.*?\\\]", " MATH ", t, flags=re.S)
    t = re.sub(r"(?<!\\)\$[^$]*\$", " MATH ", t)
    t = re.sub(r"\\href\{[^}]*\}\{([^}]*)\}", r" \1 ", t)
    t = re.sub(r"\\(?:includegraphics|input|include|label|ref|eqref|cite|citep|citet|url|vspace|hspace|"
               r"pause|centering|raggedright|newline|linebreak|titlepage|maketitle|tableofcontents|note)"
               r"\*?(?:<[^>]*>)?(?:\[[^\]]*\])?(?:\{[^{}]*\})?", " ", t)
    t = re.sub(r"\\(?:begin|end)\{[^}]*\}(?:\[[^\]]*\])?(?:\{[^}]*\})?", " ", t)
    t = t.replace("\\%", "%").replace("\\&", "&").replace("\\\\", " ").replace("~", " ")
    t = re.sub(r"\\[a-zA-Z@]+\*?(?:<[^>]*>)?(?:\[[^\]]*\])?", " ", t)
    t = t.replace("{", " ").replace("}", " ")
    return re.sub(r"\s+", " ", t).strip()


def parse_beamer(text: str) -> List[Slide]:
    src = re.sub(r"(?<!\\)%.*", "", text)
    frames = list(re.finditer(r"\\begin\{frame\}(.*?)\\end\{frame\}", src, re.S))
    slides: List[Slide] = []
    for idx, fm in enumerate(frames, 1):
        body = fm.group(1)
        line_no = src.count("\n", 0, fm.start()) + 1
        slide = Slide(index=idx, title_line=line_no)
        pos = 0
        _, pos = _read_group(body, pos, "<", ">")
        opts, pos = _read_group(body, pos, "[", "]")
        title, pos2 = _read_group(body, pos, "{", "}")
        if title is not None:
            pos = pos2
            _, pos = _read_group(body, pos, "{", "}")
        rest = body[pos:]
        ft = re.search(r"\\frametitle(?:<[^>]*>)?(?:\[[^\]]*\])?", rest)
        if ft:
            t2, end = _read_group(rest, ft.end(), "{", "}")
            if t2 is not None:
                title = t2
                rest = rest[:ft.start()] + rest[end:]
        slide.title = latex_to_text(title or "")
        if re.search(r"\\(?:titlepage|maketitle)\b", rest) or (opts and "plain" in opts and not slide.title):
            slide.title_page = True
        if re.search(r"\\tableofcontents\b", rest):
            slide.markers.add("structural")
        # catatan: di dalam frame, plus \note di antara frame ini dan frame berikutnya
        note_src = rest
        nxt = frames[idx].start() if idx < len(frames) else len(src)
        note_src += " " + src[fm.end():nxt]
        for nm in re.finditer(r"\\note(?:<[^>]*>)?(?:\[[^\]]*\])?", note_src):
            nt, _ = _read_group(note_src, nm.end(), "{", "}")
            if nt:
                txt = latex_to_text(nt)
                for m in AUDIT_MARKER_RE.finditer(txt):
                    slide.markers.add((m.group(1) or m.group(2)).lower())
                txt = AUDIT_MARKER_RE.sub(" ", txt).strip()
                if txt:
                    slide.notes.append(Para(txt))
        rest = re.sub(r"\\note(?:<[^>]*>)?(?:\[[^\]]*\])?\{(?:[^{}]|\{[^{}]*\})*\}", " ", rest)
        for gm in re.finditer(r"\\includegraphics(?:<[^>]*>)?(?:\[([^\]]*)\])?", rest):
            w = re.search(r"width\s*=\s*([\d.]+)\s*\\(?:linewidth|textwidth|columnwidth)", gm.group(1) or "")
            if w and float(w.group(1)) < 0.15:
                slide.icons += 1
            else:
                slide.images += 1
        slide.diagrams += len(re.findall(r"\\begin\{tikzpicture\}", rest))
        slide.charts += len(re.findall(r"\\begin\{axis\}|\\addplot", rest)) and 1 or 0
        slide.images += len(re.findall(r"\\input\{", rest))
        slide.codes += len(re.findall(r"\\begin\{(?:lstlisting|minted|verbatim)\}", rest))
        for tm in re.finditer(r"\\begin\{tabular[x*]?\}(.*?)\\end\{tabular[x*]?\}", rest, re.S):
            content = tm.group(1)
            rows = [r for r in re.split(r"\\\\", content) if latex_to_text(r).strip()]
            cols = max((r.count("&") + 1 for r in rows), default=0)
            slide.tables.append((len(rows), cols, [latex_to_text(r) for r in rows]))
        chunks = re.split(r"\\item\b(?:\[[^\]]*\])?", rest)
        lead = latex_to_text(chunks[0]) if chunks else ""
        if lead:
            for para in re.split(r"\n\s*\n", chunks[0]):
                pt = latex_to_text(para)
                if pt:
                    slide.paras.append(Para(pt))
        for item in chunks[1:]:
            it = latex_to_text(item)
            if it:
                slide.paras.append(Para(it, bullet=True))
        slides.append(slide)
    return slides


# ---------------------------------------------------------------------------
# Audit deck
# ---------------------------------------------------------------------------

STRUCTURAL_FULL = {
    "agenda", "outline", "daftar isi", "kerangka", "kerangka paparan", "kerangka presentasi", "overview",
    "roadmap", "terima kasih", "thank you", "thanks", "q&a", "q & a", "tanya jawab", "sesi tanya jawab",
    "pertanyaan", "questions", "any questions", "diskusi", "discussion", "referensi", "references",
    "daftar pustaka", "pustaka", "bibliography", "lampiran", "appendix", "backup", "cadangan",
    "slide cadangan", "backup slides", "kontak", "contact",
}
BACKUP_STARTERS = ("terima kasih", "thank you", "thanks", "q&a", "q & a", "tanya jawab", "sesi tanya jawab",
                   "referensi", "references", "daftar pustaka", "bibliography", "lampiran", "appendix",
                   "backup", "cadangan", "slide cadangan")
LIMITATION_RE = re.compile(r"\b(?:keterbatasan|limitations?|threats?\s+to\s+validity|ancaman\s+validitas|"
                           r"batasan\s+penelitian|kelemahan)\b", re.I)
STATS_RE = re.compile(r"\bn\s*=\s*\d|\bp\s*[<=>]\s*0?[.,]\d|\bbaseline\b|\bpembanding\b|\bvs\.?\s|"
                      r"\bdibanding(?:kan)?\b|\bCI\b|\binterval\s+kepercayaan\b", re.I)


def _norm_title(t: str) -> str:
    return re.sub(r"[^\w&\s]", "", t.lower()).strip()


def classify_slides(slides: List[Slide]) -> Dict[int, str]:
    roles: Dict[int, str] = {}
    backup = False
    for s in slides:
        nt = _norm_title(s.title)
        if s.hidden:
            roles[s.index] = "hidden"
            continue
        if "skip" in s.markers:
            roles[s.index] = "skip"
            continue
        if "core" in s.markers:
            roles[s.index] = "core"
            continue
        if "backup" in s.markers or backup:
            roles[s.index] = "backup"
            continue
        starts_backup = any(nt == b or nt.startswith(b + " ") for b in BACKUP_STARTERS)
        if starts_backup:
            backup = True
            roles[s.index] = "structural"
            continue
        if (s.index == 1 or s.title_page or s.layout in ("title", "secHead") or "structural" in s.markers
                or nt in STRUCTURAL_FULL):
            roles[s.index] = "structural"
            continue
        if s.title and not s.paras and not s.evidence and not s.tables and word_count(s.title) <= 6:
            roles[s.index] = "structural"
            continue
        roles[s.index] = "core"
    return roles


@dataclass
class Options:
    max_words: int = 110
    hard_words: int = 150
    wpm: int = 130
    phrases: bool = True
    title_style: str = "phrase"
    deck_type: str = "academic"
    min_font: float = 12.0


NUMERIC_CLAIM_RE = re.compile(
    r"\d+(?:[.,]\d+)?\s?%|(?:\bRp|\bUSD|\bIDR|\$|\u20ac)\s?\d|\b\d{1,3}(?:[.,]\d{3})+\b|"
    r"\b\d+(?:[.,]\d+)?\s?(?:juta|miliar|triliun|ribu|million|billion|trillion|thousand)\b", re.I)
TAKEAWAY_RE = re.compile(r"^(?:takeaway|intinya|kesimpulan|pesan\s+utama|so\s+what)\s*[:\-\u2013]\s*", re.I)


def audit_deck(slides: List[Slide], rules: Sequence[Rule], opts: Options) -> Tuple[List[Finding], dict]:
    roles = classify_slides(slides)
    findings: List[Finding] = []
    core = [s for s in slides if roles[s.index] == "core"]
    visible = [s for s in slides if roles[s.index] not in ("hidden", "skip")]

    for s in visible:
        role = roles[s.index]
        if opts.phrases:
            findings += scan_phrases(s.title, rules, "title", slide=s.index, off=s.title_off,
                                     disabled=s.title_disabled)
            own: List[Finding] = []
            for p in s.paras + s.labels:
                own += scan_phrases(p.text, rules, "body", slide=s.index, off=p.off, disabled=p.disabled)
                own += eyd_findings(p.text, "body", slide=s.index, off=p.off, disabled=p.disabled)
            # A phrase broken over two lines of one text box ("BUKAN PILIHAN," / "TAPI ...") is still one phrase.
            seen = {(f.code, f.message) for f in own}
            for joined in s.joined:
                own += [f for f in scan_phrases(joined, rules, "body", slide=s.index)
                        if (f.code, f.message) not in seen]
            findings += own
            for rows, cols, cells in s.tables:
                findings += scan_phrases(" | ".join(cells), rules, "table", slide=s.index)
            for p in s.notes:
                findings += scan_phrases(p.text, rules, "notes", slide=s.index, off=p.off, disabled=p.disabled)
        for sev, code, msg in s.layout_findings:
            findings.append(Finding(sev, code, msg, s.index, None, "body"))
        if s.off_canvas:
            findings.append(Finding("WARNING", "OFF-CANVAS", "%d shape(s) extend past the slide edge; they are cut "
                                    "off when projected and printed." % s.off_canvas, s.index, None, "body"))
        if s.min_font is not None and s.min_font < opts.min_font * s.width_scale - 0.05:
            findings.append(Finding("WARNING", "FONT-SMALL", "Smallest text is %s pt; below %s pt it is unreadable "
                                    "from the back row (scaled to this slide width). Enlarge it or move it to notes."
                                    % (fmt_num(s.min_font), fmt_num(opts.min_font * s.width_scale)),
                                    s.index, None, "body"))
        if role == "backup":
            if s.body_words > opts.hard_words:
                findings.append(Finding("INFO", "WORDS", "Backup slide has %d words; keep concise for quick "
                                        "lookup during Q&A." % s.body_words, s.index, None, "body"))
            continue
        if role != "core":
            continue

        # Title
        if not s.title:
            findings.append(Finding("WARNING", "TITLE-MISSING", "Core slide lacks a title. Add a 2-6 word headline "
                                    "phrase naming the slide content, or mark <!-- audit: skip --> if image-only.",
                                    s.index, None, "title"))
        elif not s.markers & {"title-ok", "assertion-ok"}:
            for sev, code, msg in assess_title(s.title, opts.title_style):
                findings.append(Finding(sev, code, msg, s.index, None, "title"))
        if s.title_inferred:
            findings.append(Finding("WARNING", "TITLE-PLACEHOLDER", 'Title "%s" is a plain text box. PowerPoint\'s '
                                    "accessibility checker, screen readers, and the outline view treat the slide as "
                                    "untitled; put the title in the layout's title placeholder." % shorten(s.title, 40),
                                    s.index, None, "title"))

        # Subtitle line between title and content
        if s.subtitle and not s.markers & {"subtitle-ok", "sentence-ok"}:
            text, strength = s.subtitle
            if strength == "strong":
                findings.append(Finding("ERROR", "SUBTITLE", 'Subtitle sentence between title and content: "%s". '
                                        "Delete this line; go straight from title to content blocks (sentences belong inside blocks)."
                                        % shorten(text, 60), s.index, None, "body"))
            else:
                findings.append(Finding("WARNING", "SUBTITLE", 'Short sentence directly under title: "%s". Delete if '
                                        "this is a summary kicker; add <!-- audit: subtitle-ok --> if it is an explanatory body paragraph."
                                        % shorten(text, 60), s.index, None, "body"))

        # Text budget
        bw = s.body_words
        if bw >= opts.hard_words:
            findings.append(Finding("ERROR", "WORDS", "%d words on slide body (budget %d, wall-of-text >= %d). "
                                    "Split into two slides or trim blocks to 15-35 words."
                                    % (bw, opts.max_words, opts.hard_words),
                                    s.index, None, "body"))
        elif bw > opts.max_words:
            findings.append(Finding("WARNING", "WORDS", "%d words on slide body (budget %d). Trim content blocks "
                                    "to 15-35 words or split slide." % (bw, opts.max_words), s.index, None, "body"))
        for p in s.paras:
            if word_count(p.text) >= 45 or len(split_sentences(p.text)) >= 4:
                findings.append(Finding("WARNING", "PARAGRAPH", "Explanation block too dense (%d words): \"%s\". "
                                        "Split into labeled blocks of 15-35 words."
                                        % (word_count(p.text), shorten(p.text, 50)), s.index, p.line, "body"))
                break
        top_bullets = [p for p in s.paras if p.bullet and p.level == 0]
        if len(top_bullets) >= 5:
            findings.append(Finding("WARNING", "BULLETS", "%d bullets on one slide. Keep <= 4 discrete items "
                                    "or replace with visual evidence." % len(top_bullets), s.index, None, "body"))
        if s.evidence == 0:
            extra = " (%d bullets with no visual)" % len(top_bullets) if top_bullets else ""
            findings.append(Finding("WARNING", "NO-EVIDENCE", "Slide body lacks visual evidence%s. Add an annotated "
                                    "chart, diagram, cropped screenshot, or compact table." % extra,
                                    s.index, None, "body"))
        if s.icons >= 3:
            findings.append(Finding("WARNING", "ICONS", "%d small icon/logo images. Decorative icons violate "
                                    "coherence; keep only functional ones." % s.icons, s.index, None, "body"))
        for rows, cols, cells in s.tables:
            if rows * cols > 20:
                findings.append(Finding("WARNING", "TABLE", "Table %dx%d (%d cells) exceeds 20 cells (e.g. 4x5). "
                                        "Keep only rows/columns supporting this slide's message; move full table to backup."
                                        % (rows, cols, rows * cols), s.index, None, "table"))
        for text, part in [(s.title, "title")] + [(p.text, "body") for p in s.paras]:
            for metric in orphan_metrics(text):
                findings.append(Finding("WARNING", "ORPHAN-METRIC", "Metric '%s' has no comparator (baseline, "
                                        "period, threshold, or n)." % metric, s.index, None, part))

        # Sources: every number the audience sees needs a source line on the same slide
        on_slide = [s.title] + [p.text for p in s.paras + s.labels]
        has_source = any(SOURCE_LINE_RE.match(t.strip()) for t in on_slide)
        claims = s.charts or s.tables or any(NUMERIC_CLAIM_RE.search(t) for t in on_slide
                                             if not SOURCE_LINE_RE.match(t.strip()))
        if claims and not has_source and "source-ok" not in s.markers:
            findings.append(Finding("WARNING", "SOURCE-MISSING", "Slide shows data (chart, table, or figures) but no "
                                    "'Sumber:' / 'Source:' line. Cite the origin under the evidence, or add "
                                    "<!-- audit: source-ok --> for the speaker's own measurements.",
                                    s.index, None, "body"))

        # Bottom takeaway band (optional): one checkable sentence at the end of the reading path
        bands = [(s.takeaway, s.takeaway_top)] if s.takeaway else []
        bands += [(TAKEAWAY_RE.sub("", p.text), None) for p in s.paras if TAKEAWAY_RE.match(p.text)]
        for band, top in bands:
            if word_count(band) > 20:
                findings.append(Finding("WARNING", "TAKEAWAY-LONG", "Takeaway band has %d words (max 20): \"%s\"."
                                        % (word_count(band), shorten(band, 50)), s.index, None, "body"))
            if not re.search(r"\d", band):
                findings.append(Finding("INFO", "TAKEAWAY-VAGUE", "Takeaway \"%s\" carries no number. Add the "
                                        "figure or mechanism that makes it checkable." % shorten(band, 50),
                                        s.index, None, "body"))
            if top is not None and top < 0.55:
                findings.append(Finding("WARNING", "TAKEAWAY-POSITION", "Takeaway band sits in the upper half; "
                                        "under the title it reads as a subtitle. Move it to the bottom of the slide.",
                                        s.index, None, "body"))

    # Speaker notes and pacing
    core_with_notes = [s for s in core if s.notes_words > 0]
    if core and not core_with_notes:
        findings.append(Finding("WARNING", "NO-NOTES", "No speaker notes found on %d core slides. Write spoken cues, "
                                "key metrics, and slide transitions." % len(core)))
    else:
        for s in core:
            if s.notes_words == 0:
                findings.append(Finding("WARNING", "NO-NOTES", "Core slide lacks speaker notes.", s.index, None,
                                        "notes"))
    for s in core_with_notes:
        minutes = s.notes_words / float(opts.wpm)
        if minutes < 1.5 or minutes > 2.5:
            findings.append(Finding("INFO", "PACING", "Notes %d words = ~%s min at %d wpm (target "
                                    "1.5-2.5 min per core slide)." % (s.notes_words, fmt_num(minutes), opts.wpm),
                                    s.index, None, "notes"))

    # Deck-level patterns
    with_bullets = [s for s in core if sum(1 for p in s.paras if p.bullet and p.level == 0) >= 2]
    threes = [s for s in with_bullets if sum(1 for p in s.paras if p.bullet and p.level == 0) == 3]
    if len(with_bullets) >= 3 and len(threes) / float(len(with_bullets)) >= 0.6:
        findings.append(Finding("WARNING", "RULE-OF-THREE", "%d of %d bulleted slides have exactly 3 bullets. "
                                "Item count should follow the data." % (len(threes), len(with_bullets))))
    deck_text = " ".join([s.title for s in visible] + [p.text for s in visible for p in s.paras + s.notes])
    academic = opts.deck_type == "academic"
    if academic and len(core) >= 4 and not LIMITATION_RE.search(deck_text):
        findings.append(Finding("WARNING", "DECK-LIMITATION", "No limitations slide detected. "
                                "Academic talks should state boundary conditions and threats to validity "
                                "(use --deck-type briefing for lectures and institutional briefings)."))
    slide_text = " ".join([s.title for s in visible] + [p.text for s in visible for p in s.paras])
    if _lang_of(TITLE_LETTER_RE.findall(slide_text)) == "id":
        for s in visible:
            risky = sorted({f for f, top in s.chart_formats if "," in f and top >= 1000})
            if risky:
                findings.append(Finding("WARNING", "CHART-LOCALE", "Chart labels use format '%s': PowerPoint draws "
                                        "1650 as '1,650' on English systems while Indonesian text writes '1.650'. "
                                        "Pick a unit that keeps values under 1.000, or draw the labels as text."
                                        % risky[0], s.index, None, "body"))
    if academic and len(core) >= 4 and not STATS_RE.search(deck_text):
        findings.append(Finding("INFO", "DECK-STATS", "No n, p, baseline, or comparator mentioned across the deck. "
                                "Experimental evidence slides require statistical context."))

    est_notes = sum(s.notes_words for s in core) / float(opts.wpm)
    stats = {
        "slides": len(slides),
        "core_slides": len(core),
        "hidden_slides": sum(1 for s in slides if s.hidden),
        "backup_slides": sum(1 for s in slides if roles[s.index] == "backup"),
        "minutes_from_notes": round(est_notes, 1),
        "minutes_budget_range": [round(len(core) * 1.5, 1), round(len(core) * 2.5, 1)],
        "roles": {str(k): v for k, v in roles.items()},
    }
    return findings, stats


# ---------------------------------------------------------------------------
# Audit prosa (mode doc)
# ---------------------------------------------------------------------------

BOLD_LEAD_RE = re.compile(r"^\s*(?:\*\*|__)[^*_]{1,80}?(?:\*\*|__)\s*[:\uff1a\u2013\u2014-]|^\s*(?:\*\*|__)[^*_]{1,80}?[:\uff1a](?:\*\*|__)")
CAUSAL_RE = re.compile(r"\b(?:karena|sehingga|akibatnya|menyebabkan|mengakibatkan|oleh\s+karena\s+itu|maka|"
                       r"berdampak|memicu|because|therefore|thus|hence|so\s+that|leads?\s+to|results?\s+in|"
                       r"causes?|caused\s+by|due\s+to)\b", re.I)
VAGUE_HEADING_RE = re.compile(
    r"^(?:menjelajahi|mengenal|memahami|sekilas|mengungkap|menguak|rahasia|perjalanan|kekuatan|keajaiban|"
    r"menyelami|membuka|seni\s|dunia\s|era\s|exploring|understanding|unlocking|unleashing|discovering|"
    r"demystifying|journey|the\s+power|a\s+deep\s+dive|deep\s+dive|the\s+art|the\s+magic|the\s+secret|"
    r"introducing|welcome|everything\s+you\s+need)\b", re.I)


EYD_RULE = "AntiSlop.EYD"
EVIDENCE_RULES = ("AntiSlop.ExcessVocabulary", "AntiSlop.ContextualFuzz", "AntiSlop.InflatedFuzz")


def eyd_findings(text: str, part: str, slide: Optional[int] = None, line: Optional[int] = None,
                 off: bool = False, disabled: FrozenSet[str] = frozenset()) -> List[Finding]:
    """EYD V spelling checks for Indonesian text only (silence with <!-- vale AntiSlop.EYD = NO -->)."""
    if off or not text.strip() or any(d in ("AntiSlop", EYD_RULE) for d in disabled):
        return []
    if _lang_of(TITLE_LETTER_RE.findall(text)) != "id":
        return []
    return [Finding("WARNING", "EYD", "EYD V: '%s' -> %s." % (hit, hint), slide, line, part)
            for hit, hint in eyd_prose_issues(text)]


def evidence_thin(raw: str, text: str, hits: Sequence[Finding]) -> bool:
    """INFO signal: a paragraph that evaluates (hype or overused words) but carries no checkable fact."""
    if word_count(text) < 25 or "`" in raw or re.search(r"\d", text):
        return False
    if not any(f.message.startswith(EVIDENCE_RULES) for f in hits):
        return False
    for sent in split_sentences(text):
        toks = TITLE_LETTER_RE.findall(sent)
        if any(w[0].isupper() for w in toks[1:]) or any(len(w) >= 2 and w.isupper() for w in toks):
            return False
    return True


def audit_doc(text: str, rules: Sequence[Rule], opts: Options) -> Tuple[List[Finding], dict]:
    lines = text.splitlines()
    rest, offset, _ = strip_front_matter(lines)
    blocks = parse_md_blocks(rest, first_line=offset + 1)
    findings: List[Finding] = []
    total_words = 0
    para_sentence_counts: List[int] = []
    sentence_lengths: List[int] = []
    list_sizes: List[int] = []

    for b in blocks:
        if b.kind in ("code", "comment"):
            continue
        if b.kind == "heading":
            h = clean_inline(b.lines[0])
            total_words += word_count(h)
            if opts.phrases:
                findings += scan_phrases(clean_inline(b.lines[0], keep_code=False), rules, "heading",
                                         line=b.start, off=b.off, disabled=b.disabled)
            if not b.off and VAGUE_HEADING_RE.match(h):
                findings.append(Finding("WARNING", "HEADING-SCENT", "Heading \"%s\" is not front-loaded. Put concrete "
                                        "nouns or verbs in the first 2-3 words." % shorten(h, 60), None, b.start,
                                        "heading"))
            continue
        if b.kind == "table":
            rows, cols, cells = table_shape(b.lines)
            cell_text = " | ".join(clean_inline(c) for c in cells)
            total_words += word_count(cell_text)
            if opts.phrases:
                findings += scan_phrases(" | ".join(clean_inline(c, keep_code=False) for c in cells), rules,
                                         "table", line=b.start, off=b.off, disabled=b.disabled)
            continue
        if b.kind == "list":
            base = min((it[2] for it in b.items), default=0)
            top = [it for it in b.items if it[2] == base]
            if not b.off:
                list_sizes.append(len(top))
            run = 0
            run_start = None
            reported_bold = False
            causal = 0
            for ln, raw, indent in b.items:
                txt = clean_inline(raw)
                total_words += word_count(txt)
                if opts.phrases:
                    findings += scan_phrases(clean_inline(raw, keep_code=False), rules, "list", line=ln,
                                             off=b.off, disabled=b.disabled)
                findings += eyd_findings(clean_inline(raw, keep_code=False), "list", line=ln, off=b.off,
                                         disabled=b.disabled)
                if BOLD_LEAD_RE.match(raw):
                    run += 1
                    run_start = run_start or ln
                    if run >= 3 and not reported_bold and not b.off:
                        findings.append(Finding("WARNING", "BOLD-LEAD", "Repeated '**Phrase**: explanation' list. "
                                                "Use flowing prose, or a table when items share >= 2 attributes.",
                                                None, run_start, "list"))
                        reported_bold = True
                else:
                    run, run_start = 0, None
                if CAUSAL_RE.search(txt):
                    causal += 1
                if not b.off:
                    for metric in orphan_metrics(clean_inline(raw, keep_code=False)):
                        findings.append(Finding("WARNING", "ORPHAN-METRIC", "Metric '%s' has no comparator "
                                                "(baseline, period, threshold, n)." % metric, None, ln, "list"))
            if causal >= 2 and not b.off:
                findings.append(Finding("WARNING", "CAUSAL-BULLETS", "%d bullets express cause-and-effect. "
                                        "Write connected prose or draw a flow diagram." % causal, None, b.start,
                                        "list"))
            continue
        # para / html
        raw = " ".join(b.lines)
        txt = clean_inline(raw)
        if not txt:
            continue
        total_words += word_count(txt)
        para_hits: List[Finding] = []
        if opts.phrases:
            para_hits = scan_phrases(clean_inline(raw, keep_code=False), rules, "para", line=b.start,
                                     off=b.off, disabled=b.disabled)
            findings += para_hits
        findings += eyd_findings(clean_inline(raw, keep_code=False), "para", line=b.start, off=b.off,
                                 disabled=b.disabled)
        if b.off:
            continue
        if evidence_thin(raw, txt, para_hits):
            findings.append(Finding("INFO", "EVIDENCE-THIN", "Paragraph has evaluative words but no number, name, "
                                    "unit, or code. Add the fact that makes the claim checkable, or cut it.",
                                    None, b.start, "para"))
        sents = [s for s in split_sentences(txt) if word_count(s) >= 3]
        if sents and (len(sents) >= 2 or word_count(txt) >= 15):
            para_sentence_counts.append(len(sents))
        sentence_lengths += [word_count(s) for s in sents]
        for metric in orphan_metrics(clean_inline(raw, keep_code=False)):
            findings.append(Finding("WARNING", "ORPHAN-METRIC", "Metric '%s' has no comparator (baseline, period, "
                                    "threshold, n)." % metric, None, b.start, "para"))

    if len(para_sentence_counts) >= 4:
        common, freq = Counter(para_sentence_counts).most_common(1)[0]
        share = freq / float(len(para_sentence_counts))
        best_run, best_val, run, prev = 0, None, 0, None
        for c in para_sentence_counts:
            run = run + 1 if c == prev else 1
            prev = c
            if run > best_run:
                best_run, best_val = run, c
        # 2-sentence paragraphs are normal in instructions; 3-5 uniform paragraphs signal machine rhythm.
        if share >= 0.75 and common in (3, 4, 5):
            findings.append(Finding("WARNING", "UNIFORM-PARAS", "%d of %d paragraphs contain exactly %d sentences. "
                                    "Let paragraph length follow the idea." % (freq, len(para_sentence_counts),
                                                                                common)))
        elif best_run >= 4 and best_val in (3, 4, 5):
            findings.append(Finding("WARNING", "UNIFORM-PARAS", "%d consecutive paragraphs contain exactly %d sentences. "
                                    "Let paragraph length follow the idea." % (best_run, best_val)))
    cv = None
    if len(sentence_lengths) >= 8:
        mean = statistics.mean(sentence_lengths)
        cv = statistics.pstdev(sentence_lengths) / mean if mean else 0.0
        if cv < 0.30:
            findings.append(Finding("WARNING", "FLAT-RHYTHM", "Uniform sentence lengths (avg %s words, "
                                    "CV %s). Mix short and long sentences."
                                    % (fmt_num(mean), fmt_num(cv, 2))))
    multi = [n for n in list_sizes if n >= 2]
    if len(multi) >= 3:
        threes = sum(1 for n in multi if n == 3)
        if threes / float(len(multi)) >= 0.6:
            findings.append(Finding("WARNING", "RULE-OF-THREE", "%d of %d lists contain exactly 3 items. Item "
                                    "count should follow the data." % (threes, len(multi))))
    stats = {"words": total_words, "sentences": len(sentence_lengths),
             "sentence_length_cv": round(cv, 2) if cv is not None else None}
    return findings, stats


# ---------------------------------------------------------------------------
# Orkestrasi
# ---------------------------------------------------------------------------

def collect_paths(paths: Sequence[str], mode: str) -> List[Path]:
    exts = TEXT_EXTS if mode == "doc" else TEXT_EXTS | DECK_EXTS
    out: List[Path] = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            out += sorted(f for f in path.rglob("*") if f.is_file() and f.suffix.lower() in exts
                          and not any(part.startswith(".") for part in f.parts[len(path.parts):]))
        else:
            out.append(path)
    return out


def audit_file(path: Path, rules: Sequence[Rule], opts: Options, mode: str) -> dict:
    if not path.exists():
        raise AuditInputError("file not found: %s" % path)
    ext = path.suffix.lower()
    if ext == ".pptx":
        if mode == "doc":
            raise AuditInputError("%s: --doc mode only accepts text (.md/.txt)" % path.name)
        findings, stats = audit_deck(parse_pptx(path), rules, opts)
        return {"file": str(path), "mode": "deck-pptx", "findings": findings, "stats": stats}
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        text = path.read_text(encoding="latin-1")
    if ext == ".tex":
        if mode == "doc":
            raise AuditInputError("%s: --doc mode does not support .tex" % path.name)
        slides = parse_beamer(text)
        if not slides:
            raise AuditInputError("%s: no \\begin{frame} found" % path.name)
        findings, stats = audit_deck(slides, rules, opts)
        return {"file": str(path), "mode": "deck-beamer", "findings": findings, "stats": stats}
    if ext not in TEXT_EXTS:
        raise AuditInputError("%s: unsupported format (use .pptx, .md, .txt, .tex)" % path.name)
    use_doc = mode == "doc" or (mode == "auto" and not looks_like_md_deck(text))
    if use_doc:
        findings, stats = audit_doc(text, rules, opts)
        return {"file": str(path), "mode": "doc", "findings": findings, "stats": stats}
    findings, stats = audit_deck(parse_md_deck(text), rules, opts)
    return {"file": str(path), "mode": "deck-md", "findings": findings, "stats": stats}


def _sort_key(f: Finding):
    return (f.slide if f.slide is not None else 10 ** 6, f.line if f.line is not None else 10 ** 6,
            SEVERITIES.index(f.severity), f.code)


def print_text_report(results: List[dict], notes: List[str], strict: bool) -> None:
    totals = Counter()
    for res in results:
        fs: List[Finding] = sorted(res["findings"], key=_sort_key)
        st = res["stats"]
        if res["mode"].startswith("deck"):
            head = "%d slides, %d core" % (st["slides"], st["core_slides"])
            if st.get("backup_slides"):
                head += ", %d backup" % st["backup_slides"]
            if st.get("hidden_slides"):
                head += ", %d hidden" % st["hidden_slides"]
            lo, hi = st["minutes_budget_range"]
            head += "; notes pacing ~%s min (budget %s-%s min)" % (
                fmt_num(st["minutes_from_notes"]), fmt_num(lo), fmt_num(hi))
        else:
            head = "%d words, %d sentences" % (st["words"], st["sentences"])
            if st.get("sentence_length_cv") is not None:
                head += ", sentence length CV %s" % fmt_num(st["sentence_length_cv"], 2)
        print("== %s  [%s]  %s" % (res["file"], res["mode"], head))
        for f in fs:
            totals[f.severity] += 1
            print("  %-7s %-5s %-6s %-15s %s" % (f.severity, f.where(), f.part or "-", f.code, f.message))
        if not fs:
            print("  (no findings)")
        print()
    for n in notes:
        print("rule note: %s" % n)
    failed = totals["ERROR"] > 0 or (strict and totals["WARNING"] > 0)
    print("Summary: %d error, %d warning, %d info. Gate: %s" % (
        totals["ERROR"], totals["WARNING"], totals["INFO"],
        "FAILED" if failed else "PASSED"))


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        prog="audit_slides.py",
        description="Audit cognitive load, headline slide titles (phrases, not sentences), and anti-slop prose "
                    "for decks (PPTX, Markdown, Beamer) and Markdown docs.")
    ap.add_argument("paths", nargs="*", help="files or folders")
    ap.add_argument("--doc", action="store_true", help="treat .md/.txt as prose (same as --mode doc)")
    ap.add_argument("--mode", choices=("auto", "deck", "doc"), default="auto",
                    help="auto (default): deck if Markdown has Marp/Slidev front matter or >= 2 --- separators")
    ap.add_argument("--rules", default=str(DEFAULT_RULES_DIR), help="Vale rules folder (default: config/AntiSlop)")
    ap.add_argument("--max-words", type=int, default=110, help="body words per slide before WARNING (default 110)")
    ap.add_argument("--hard-words", type=int, default=150, help="body words per slide for ERROR (default 150)")
    ap.add_argument("--wpm", type=int, default=130, help="speaking rate for duration estimate (default 130)")
    ap.add_argument("--no-phrases", action="store_true", help="skip phrase scanning (e.g., Vale already ran)")
    ap.add_argument("--strict", action="store_true", help="fail gate on WARNING as well")
    ap.add_argument("--title-style", choices=("phrase", "assertion"), default="phrase",
                    help="phrase (default): 2-6 word headline titles; assertion: sentence titles (Alley & Neeley)")
    ap.add_argument("--deck-type", choices=("academic", "briefing"), default="academic",
                    help="academic (default) also asks for limitations and statistics; briefing skips both "
                         "(lectures, institutional briefings, training)")
    ap.add_argument("--min-font", type=float, default=12.0,
                    help="smallest readable text in pt on a 13.333 in wide slide (default 12, scaled by width)")
    ap.add_argument("--format", choices=("text", "json", "github"), default="text",
                    help="output format; github prints workflow annotations for pull requests")
    ap.add_argument("--json", action="store_true", help="same as --format json")
    ap.add_argument("--list-rules", action="store_true", help="list loaded rules and exit")
    ap.add_argument("--version", action="version", version="%(prog)s " + VERSION)
    return ap


def main(argv: Optional[Sequence[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[attr-defined]
    except Exception:
        pass
    args = build_parser().parse_args(argv)
    mode = "doc" if args.doc else args.mode
    try:
        rules, notes = load_rules(Path(args.rules))
    except (RuleError, OSError) as exc:
        print("audit_slides: failed to load rules: %s" % exc, file=sys.stderr)
        return 2
    if args.list_rules:
        for r in rules:
            extra = " (max %d per paragraph)" % r.max_count if r.kind == "occurrence" else ""
            print("%-30s %-11s %-7s%s" % (r.name, r.kind, r.level, extra))
        for n in notes:
            print("note: %s" % n)
        return 0
    if not args.paths:
        build_parser().print_usage(sys.stderr)
        print("audit_slides: provide at least one file or folder", file=sys.stderr)
        return 2
    opts = Options(max_words=args.max_words, hard_words=args.hard_words, wpm=max(1, args.wpm),
                   phrases=not args.no_phrases, title_style=args.title_style, deck_type=args.deck_type,
                   min_font=args.min_font)
    fmt = "json" if args.json else args.format
    results: List[dict] = []
    errors: List[str] = []
    for path in collect_paths(args.paths, mode):
        try:
            results.append(audit_file(path, rules, opts, mode))
        except AuditInputError as exc:
            errors.append(str(exc))
    for e in errors:
        print("audit_slides: %s" % e, file=sys.stderr)
    if not results:
        return 2
    if fmt == "github":
        totals = Counter(f.severity for r in results for f in r["findings"])
        for r in results:
            for f in sorted(r["findings"], key=_sort_key):
                print(github_annotation(r["file"], f))
        failed = totals["ERROR"] > 0 or (args.strict and totals["WARNING"] > 0)
        print("Summary: %d error, %d warning, %d info. Gate: %s" % (
            totals["ERROR"], totals["WARNING"], totals["INFO"], "FAILED" if failed else "PASSED"))
    elif fmt == "json":
        totals = Counter(f.severity for r in results for f in r["findings"])
        payload = {
            "version": VERSION,
            "files": [{"file": r["file"], "mode": r["mode"], "stats": r["stats"],
                       "findings": [f.to_dict() for f in sorted(r["findings"], key=_sort_key)]} for r in results],
            "rule_notes": notes,
            "input_errors": errors,
            "summary": {"error": totals["ERROR"], "warning": totals["WARNING"], "info": totals["INFO"]},
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_text_report(results, notes, args.strict)
    n_err = sum(1 for r in results for f in r["findings"] if f.severity == "ERROR")
    n_warn = sum(1 for r in results for f in r["findings"] if f.severity == "WARNING")
    if errors:
        return 2
    if n_err or (args.strict and n_warn):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
