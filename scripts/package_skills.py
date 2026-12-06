#!/usr/bin/env python3
"""package_skills.py - build distributable .skill and .zip archives into dist/ for GitHub Releases."""
from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SKILLS = ("anti-slop-design-system", "pptx-anti-slop")

EXCLUDE_NAMES = {"__pycache__", ".DS_Store", "Thumbs.db", "node_modules", "render", "unpacked"}


def build_zip(src_dir: Path, out_zip: Path) -> None:
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(src_dir.rglob("*")):
            if not p.is_file():
                continue
            if any(part in EXCLUDE_NAMES or part.endswith(".pyc") for part in p.parts):
                continue
            arc = Path(src_dir.name) / p.relative_to(src_dir)
            zf.write(p, arc.as_posix())


def main() -> int:
    DIST.mkdir(parents=True, exist_ok=True)
    for name in SKILLS:
        src = ROOT / "skills" / name
        if not (src / "SKILL.md").is_file():
            print("missing skill: %s" % src, file=sys.stderr)
            return 2
        zip_path = DIST / f"{name}.zip"
        skill_path = DIST / f"{name}.skill"
        build_zip(src, zip_path)
        shutil.copy2(zip_path, skill_path)
        print("packaged: %s & %s (%d bytes)" % (zip_path.name, skill_path.name, zip_path.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
