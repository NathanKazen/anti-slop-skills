"""Vale and audit_slides.py must report the same rules on the same lines: python tests/test_vale_parity.py

The YAML rules in config/AntiSlop/ are the single source of truth for both engines. This test
writes every benchmark sentence as its own Markdown paragraph, runs Vale (RE2) and the Python
scanner, and compares the (line, rule) pairs. It catches regexes that behave differently in RE2
and Python, which a Python-only test suite cannot see.

Without a `vale` binary on PATH the test prints SKIP, unless REQUIRE_VALE=1 (set in CI).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "anti-slop-design-system"
sys.path.insert(0, str(SKILL / "scripts"))

import audit_slides  # noqa: E402

EXTRA = [
    "We ran a comprehensive survey of 120 papers.",
    "The attack works not only on AES-CBC but also on AES-CTR.",
    "It is not just a tool, but a movement.",
    "The model is not merely accurate but fast.",
    "This comprehensive and holistic platform is crucial and seamless for teams.",
    "Serangan ini berlaku bukan hanya pada AES-CBC, melainkan juga pada AES-CTR.",
    "Use robust standard errors (HC3) and report the effect size.",
    "Gateway checks verify 14 response headers before every deployment.",
    "Keamanan siber bukan pilihan, tapi mandatory investment.",
    "Security is no longer an option but a necessity.",
    "Opsi B bukan pilihan default, tetapi bisa diaktifkan di pengaturan.",
]


def main() -> int:
    vale = shutil.which("vale")
    if not vale:
        if os.environ.get("REQUIRE_VALE") == "1":
            print("FAIL: vale not found on PATH")
            return 1
        print("SKIP: vale not installed")
        return 0
    sentences = list(EXTRA)
    for name in ("slop_known.jsonl", "slop_heldout.jsonl"):
        sentences += [json.loads(x)["text"] for x in (ROOT / "bench" / "prose" / name).open(encoding="utf-8") if x.strip()]
    rules, _ = audit_slides.load_rules(SKILL / "config" / "AntiSlop")
    with tempfile.TemporaryDirectory() as td:
        md = Path(td) / "parity.md"
        with md.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n\n".join(sentences) + "\n")
        out = subprocess.run([vale, "--config", str(SKILL / "config" / ".vale.ini"), "--output", "JSON", str(md)],
                             capture_output=True, text=True, encoding="utf-8")
        if out.returncode not in (0, 1):
            print("FAIL: vale exited %d: %s" % (out.returncode, out.stderr.strip()))
            return 1
        alerts = json.loads(out.stdout or "{}")
    vale_hits = {(a["Line"], a["Check"]) for items in alerts.values() for a in items}
    py_hits = set()
    for i, sent in enumerate(sentences):
        line = 1 + 2 * i
        for f in audit_slides.scan_phrases(audit_slides.clean_inline(sent, keep_code=False), rules, "para", line=line):
            if f.code == "PHRASE":
                py_hits.add((line, f.message.split(":", 1)[0]))
    only_vale = sorted(vale_hits - py_hits)
    only_py = sorted(py_hits - vale_hits)
    for line, rule in only_vale:
        print("ONLY VALE  L%d %s | %s" % (line, rule, sentences[(line - 1) // 2]))
    for line, rule in only_py:
        print("ONLY PY    L%d %s | %s" % (line, rule, sentences[(line - 1) // 2]))
    print("VALE PARITY: %d shared hits, %d Vale-only, %d Python-only over %d sentences"
          % (len(vale_hits & py_hits), len(only_vale), len(only_py), len(sentences)))
    return 1 if only_vale or only_py else 0


if __name__ == "__main__":
    sys.exit(main())
