#!/usr/bin/env python3
"""package_skills.py - build distributable .skill and .zip archives into dist/ for GitHub Releases."""
from __future__ import annotations

import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
SKILLS = ("anti-slop-design-system", "pptx-anti-slop")

DESC_LIMIT = 1024  # claude.ai rejects an upload whose SKILL.md description is longer


def description_length(skill_md: Path) -> int:
    """Length of the frontmatter description as a YAML parser sees it (folded >- block or one-line scalar)."""
    front = skill_md.read_text(encoding="utf-8").split("---", 2)[1]
    m = re.search(r"^description:[ \t]*(.*)$", front, re.M)
    if not m:
        return 0
    head = m.group(1).strip()
    if head in (">-", ">", "|", "|-"):
        lines = []
        for line in front[m.end():].splitlines()[1:]:
            if line and not line.startswith(" "):
                break
            lines.append(line.strip())
        return len(" ".join(x for x in lines if x))
    if head.startswith('"'):
        return len(json.loads(head))
    return len(head.strip("'"))


def check_descriptions(skill_dirs) -> int:
    bad = 0
    for d in skill_dirs:
        n = description_length(Path(d) / "SKILL.md")
        ok = n <= DESC_LIMIT
        bad += not ok
        print("%s description %d/%d chars: %s" % ("ok  " if ok else "FAIL", n, DESC_LIMIT, Path(d).name))
    return 1 if bad else 0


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
    skill_dirs = [ROOT / "skills" / name for name in SKILLS]
    if check_descriptions(skill_dirs):
        print("description too long for claude.ai upload; shorten it", file=sys.stderr)
        return 1
    if "--check" in sys.argv:
        return 0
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
