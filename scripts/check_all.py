#!/usr/bin/env python3
"""check_all.py - run every local gate CI runs, in one command: python scripts/check_all.py

Optional tools (ruff, vale, python-pptx) are used when present and reported as skipped otherwise.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY = [sys.executable, "-X", "utf8"]
STEPS = [
    ("description length <= 1024", PY + ["scripts/package_skills.py", "--check"]),
    ("shared files in sync", PY + ["scripts/sync_shared.py", "--check"]),
    ("title tests (design system)", PY + ["tests/test_titles.py", "skills/anti-slop-design-system"]),
    ("title tests (pptx)", PY + ["tests/test_titles.py", "skills/pptx-anti-slop"]),
    ("v1.1 rule regressions", PY + ["tests/test_rules_v11.py"]),
    ("UI and scaffold tests", PY + ["tests/test_ui_and_scaffold.py"]),
    ("pptx end-to-end", PY + ["tests/test_pptx_e2e.py"]),
    ("video gates", PY + ["tests/test_video.py"]),
    ("Vale parity", PY + ["tests/test_vale_parity.py"]),
    ("benchmark thresholds", PY + ["bench/run_bench.py", "--check"]),
    ("README self-audit", PY + ["skills/anti-slop-design-system/scripts/audit_slides.py", "--doc", "README.md",
                                "CONTRIBUTING.md"]),
]


def main() -> int:
    steps = list(STEPS)
    if shutil.which("ruff"):
        steps.insert(0, ("ruff", ["ruff", "check", "."]))
    elif importlib.util.find_spec("ruff"):
        steps.insert(0, ("ruff", [sys.executable, "-m", "ruff", "check", "."]))
    else:
        print("skip: ruff not installed")
    env = dict(os.environ, PYTHONUTF8="1")
    failed = []
    for name, cmd in steps:
        res = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        last = (res.stdout.strip().splitlines() or [""])[-1]
        status = "ok  " if res.returncode == 0 else "FAIL"
        print("%s %-28s %s" % (status, name, last[:90]))
        if res.returncode != 0:
            failed.append(name)
            print(res.stdout[-2000:] + res.stderr[-1000:])
    print("\nAll gates passed." if not failed else "\nFailed: %s" % ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
