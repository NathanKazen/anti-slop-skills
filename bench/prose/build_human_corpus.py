#!/usr/bin/env python3
"""Build the pre-2022 human-written prose corpora used to measure false positives.

English: arXiv abstracts (cs.CR, cs.CL, cs.SE, cs.HC) submitted AND last updated before
2022-01-01, i.e. before ChatGPT. arXiv descriptive metadata, abstracts included, is CC0 1.0.
Indonesian: paragraphs from Indonesian Wikipedia articles, taken from the last revision saved
before 2022-01-01. Wikipedia text is CC BY-SA; see bench/prose/DATA-LICENSES.md.

Usage:
  python bench/prose/build_human_corpus.py [all|en|id]   # writes human_en_arxiv.jsonl / human_id_wiki.jsonl

Network access happens only in this builder. The committed JSONL files make the benchmark offline.
"""
from __future__ import annotations

import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "bench-fetch/1.0 (python urllib; research benchmark)"}
ARXIV = "https://export.arxiv.org/api/query?"
CATEGORIES = {"cs.CR": "03", "cs.CL": "06", "cs.SE": "09", "cs.HC": "11"}  # category -> sampled month
YEARS = (2019, 2020, 2021)
PER_WINDOW = 25
CUTOFF = "2022-01-01"
WIKI_API = "https://id.wikipedia.org/w/api.php?"
WIKI_TITLES = [
    "Kriptografi", "Keamanan komputer", "Enkripsi", "Advanced Encryption Standard", "Jaringan komputer",
    "Internet", "Sistem operasi", "Basis data", "Kecerdasan buatan", "Pemelajaran mesin", "Algoritma",
    "Perangkat lunak", "Rekayasa perangkat lunak", "Virus komputer", "Tembok api", "Kata sandi",
    "Tanda tangan digital", "Fungsi hash kriptografi", "RSA", "Protokol Internet",
    "Protokol Transfer Hiperteks", "Komputasi awan", "Internet untuk Segala", "Mahadata",
    "Badan Siber dan Sandi Negara", "Undang-Undang Informasi dan Transaksi Elektronik", "Linux",
    "Python (bahasa pemrograman)", "Statistika", "Rekayasa sosial (keamanan)",
]
MAX_PARAS_PER_ARTICLE = 10
MIN_WORDS = 25


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:  # noqa: S310 - fixed https endpoints
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 503) or attempt == 5:
                raise
            time.sleep(15 * (attempt + 1))
        except (TimeoutError, urllib.error.URLError):
            if attempt == 5:
                raise
            time.sleep(15 * (attempt + 1))
    raise RuntimeError("unreachable")


def build_arxiv() -> list:
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out, seen = [], set()
    for cat, month in CATEGORIES.items():
        for year in YEARS:
            lo, hi = "%d%s010000" % (year, month), "%d%s282359" % (year, month)
            q = "cat:%s AND submittedDate:[%s TO %s]" % (cat, lo, hi)
            url = ARXIV + urllib.parse.urlencode({"search_query": q, "start": 0, "max_results": PER_WINDOW,
                                                  "sortBy": "submittedDate", "sortOrder": "ascending"})
            root = ET.fromstring(_get(url))
            for e in root.findall("a:entry", ns):
                aid = e.findtext("a:id", "", ns).rsplit("/", 1)[-1]
                updated = e.findtext("a:updated", "", ns)
                published = e.findtext("a:published", "", ns)
                if aid in seen or updated[:10] >= CUTOFF:
                    continue
                seen.add(aid)
                text = " ".join(e.findtext("a:summary", "", ns).split())
                out.append({"id": "arXiv:" + aid, "category": cat, "published": published[:10],
                            "updated": updated[:10], "text": text})
            time.sleep(5)
    return out


def _wiki(params: dict) -> dict:
    params = dict(params, format="json", formatversion="2")
    return json.loads(_get(WIKI_API + urllib.parse.urlencode(params)).decode("utf-8"))


def build_wiki() -> list:
    out = []
    for title in WIKI_TITLES:
        q = _wiki({"action": "query", "prop": "revisions", "titles": title, "rvlimit": 1,
                   "rvstart": CUTOFF + "T00:00:00Z", "rvdir": "older", "rvprop": "ids|timestamp"})
        pages = q.get("query", {}).get("pages", [])
        if not pages or "revisions" not in pages[0]:
            print("skip (no pre-2022 revision): %s" % title, file=sys.stderr)
            continue
        rev = pages[0]["revisions"][0]
        parsed = _wiki({"action": "parse", "oldid": rev["revid"], "prop": "text"})
        body = parsed.get("parse", {}).get("text", "")
        kept = 0
        for para in re.findall(r"<p>(.*?)</p>", body, re.S):
            text = re.sub(r"<sup[^>]*>.*?</sup>", "", para, flags=re.S)
            text = html.unescape(re.sub(r"<[^>]+>", "", text))
            text = " ".join(text.split())
            if len(text.split()) < MIN_WORDS:
                continue
            out.append({"id": "idwiki:%s@%d" % (title, rev["revid"]), "revision_time": rev["timestamp"],
                        "text": text})
            kept += 1
            if kept >= MAX_PARAS_PER_ARTICLE:
                break
        time.sleep(1.0)
    return out


def write_jsonl(path: Path, rows: list) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("wrote %d rows to %s" % (len(rows), path))


def main() -> int:
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "id"):
        write_jsonl(HERE / "human_id_wiki.jsonl", build_wiki())
    if which in ("all", "en"):
        write_jsonl(HERE / "human_en_arxiv.jsonl", build_arxiv())
    return 0


if __name__ == "__main__":
    sys.exit(main())
