#!/usr/bin/env python3
"""sync_shared.py - keep shared config/AntiSlop/ and audit_slides.py identical across both skills.

Usage:
  python scripts/sync_shared.py          # copy canonical files from anti-slop-design-system -> pptx-anti-slop
  python scripts/sync_shared.py --check  # exit 1 if any shared file diverges (used in CI)
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path
from typing import List, Tuple

ROOT = Path(__file__).resolve().parent.parent
SRC_SKILL = ROOT / "skills" / "anti-slop-design-system"
DST_SKILL = ROOT / "skills" / "pptx-anti-slop"


def shared_pairs() -> List[Tuple[Path, Path]]:
    pairs: List[Tuple[Path, Path]] = [
        (SRC_SKILL / "config" / ".vale.ini", DST_SKILL / "config" / ".vale.ini"),
        (SRC_SKILL / "scripts" / "audit_slides.py", DST_SKILL / "scripts" / "audit_slides.py"),
    ]
    for yml in sorted((SRC_SKILL / "config" / "AntiSlop").glob("*.yml")):
        pairs.append((yml, DST_SKILL / "config" / "AntiSlop" / yml.name))
    return pairs


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="verify files match without modifying")
    args = ap.parse_args()

    pairs = shared_pairs()
    drifts = []
    for src, dst in pairs:
        if not src.is_file():
            print("missing source: %s" % src, file=sys.stderr)
            return 2
        if args.check:
            if not dst.is_file() or sha256(src) != sha256(dst):
                drifts.append((src.relative_to(ROOT), dst.relative_to(ROOT)))
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print("synced: %s" % dst.relative_to(ROOT))

    if args.check:
        if drifts:
            for s, d in drifts:
                print("DRIFT: %s != %s" % (s, d), file=sys.stderr)
            print("Run `python scripts/sync_shared.py` to resync.", file=sys.stderr)
            return 1
        print("OK: %d shared files match across both skills." % len(pairs))
    return 0


if __name__ == "__main__":
    sys.exit(main())
