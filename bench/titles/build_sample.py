#!/usr/bin/env python3
"""Draw the seeded SciDuet title sample used for the human-labeled title benchmark.

SciDuet (Sun et al., NAACL 2021) is distributed by GEM on Hugging Face under Apache-2.0.
The train split has 1,869 slides. This script sorts them by gem_id, draws a fixed random
sample, and writes sciduet_sample.csv with an empty label column for annotators.

Usage:
  python bench/titles/build_sample.py                  # fetch rows from the HF datasets-server
  python bench/titles/build_sample.py --cache DIR      # reuse saved datasets-server pages (train_*.json)

Network access is used only here, never by the audit scripts. The committed CSV already holds
the sample, so the benchmark runs offline.
"""
from __future__ import annotations

import argparse
import csv
import json
import random
import sys
import urllib.request
from pathlib import Path

SEED = 20261207
SAMPLE_SIZE = 300
API = "https://datasets-server.huggingface.co/rows?dataset=GEM/SciDuet&config=default&split=train&offset=%d&length=100"
OUT = Path(__file__).resolve().parent / "sciduet_sample.csv"


def load_rows(cache: Path = None):
    rows = []
    if cache:
        for f in sorted(cache.glob("train_*.json")):
            rows += [r["row"] for r in json.loads(f.read_text(encoding="utf-8"))["rows"]]
        return rows
    offset, total = 0, None
    while total is None or offset < total:
        with urllib.request.urlopen(API % offset, timeout=60) as resp:  # noqa: S310 - fixed https URL
            page = json.loads(resp.read().decode("utf-8"))
        total = page["num_rows_total"]
        rows += [r["row"] for r in page["rows"]]
        offset += 100
    return rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, help="folder with saved datasets-server pages")
    args = ap.parse_args()
    rows = load_rows(args.cache)
    titled = sorted((r for r in rows if r["slide_title"].strip()), key=lambda r: r["gem_id"])
    sample = random.Random(SEED).sample(titled, SAMPLE_SIZE)
    sample.sort(key=lambda r: r["gem_id"])
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["gem_id", "slide_title", "label_a1", "label_a2", "note"])
        for r in sample:
            w.writerow([r["gem_id"], " ".join(r["slide_title"].split()), "", "", ""])
    print("population %d titled slides; wrote %d rows to %s" % (len(titled), len(sample), OUT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
