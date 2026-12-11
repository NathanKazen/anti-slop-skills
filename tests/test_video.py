"""Regression tests for audit_video.py and the video runtime: python tests/test_video.py

Needs ffmpeg and ffprobe; skipped (exit 0) when they are missing. The browser smoke test runs only when Node 22+
and Chrome, Chromium, or Edge are found (set CHROME_PATH to point at one).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "anti-slop-design-system" / "scripts"
sys.path.insert(0, str(SCRIPTS))

if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
    print("skip: ffmpeg/ffprobe not installed")
    sys.exit(0)

import audit_video  # noqa: E402

fails = 0


def make(path, vf="", pix="yuv420p", size="270x480", seconds=2, extra=()):
    src = "testsrc2=size=%s:rate=30:duration=%s" % (size, seconds)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src]
    if vf:
        cmd += ["-vf", vf]
    cmd += list(extra) + ["-c:v", "libx264", "-pix_fmt", pix, str(path)]
    subprocess.run(cmd, check=True)


def codes(path, *flags):
    args = audit_video.argparse.Namespace(safe_zone=None, sheet=None, audio="optional", max_static=3, hold_min=0.6,
                                          hold_max=1.4, max_length=0, lufs=-14.0, format="text")
    for k, v in flags:
        setattr(args, k, v)
    findings, metrics = audit_video.audit(str(path), args)
    return {f.code for f in findings}, metrics


def check(name, got, want_in=(), want_out=()):
    global fails
    missing = [c for c in want_in if c not in got]
    extra = [c for c in want_out if c in got]
    if missing or extra:
        fails += 1
        print("FAIL %s: missing %s, unexpected %s, got %s" % (name, missing, extra, sorted(got)))


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    # 1. Moving picture, then a 1 s end hold: passes static and end-hold checks; small size is flagged only as a warning.
    good = td / "good.mp4"
    make(good, vf="tpad=stop_mode=clone:stop_duration=1")
    got, m = codes(good)
    check("good", got, want_in=["VIDEO-SIZE"], want_out=["VIDEO-STATIC", "VIDEO-END-HOLD", "VIDEO-PIXFMT"])
    if not (0.8 <= (m.get("end_hold_s") or 0) <= 1.2):
        fails += 1
        print("FAIL good: end hold %s, expected about 1.0" % m.get("end_hold_s"))

    # 2. Half a second frozen at the start is dead air before the end: VIDEO-STATIC.
    frozen = td / "frozen.mp4"
    make(frozen, vf="tpad=start_mode=clone:start_duration=0.5,tpad=stop_mode=clone:stop_duration=1")
    check("frozen", codes(frozen)[0], want_in=["VIDEO-STATIC"])

    # 3. A 3 s hold on the last frame is too long: VIDEO-END-HOLD.
    long_hold = td / "long_hold.mp4"
    make(long_hold, vf="tpad=stop_mode=clone:stop_duration=3")
    check("long hold", codes(long_hold)[0], want_in=["VIDEO-END-HOLD"], want_out=["VIDEO-STATIC"])

    # 4. Pixel format other than yuv420p is an error.
    p444 = td / "p444.mp4"
    make(p444, pix="yuv444p", vf="tpad=stop_mode=clone:stop_duration=1")
    check("yuv444p", codes(p444)[0], want_in=["VIDEO-PIXFMT"])

    # 5. Safe-zone report with a violation is an error; audio policy "required" flags a silent file.
    report = td / "sz.json"
    report.write_text(json.dumps({"violations": [{"t": 1.0, "text": "Headline"}]}), encoding="utf-8")
    check("safe zone", codes(good, ("safe_zone", str(report)), ("audio", "required"))[0], want_in=["SAFE-ZONE", "AUDIO-MISSING"])

    # 6. CLI exit codes: 1 on errors, 0 when clean apart from warnings.
    rc_bad = subprocess.run([sys.executable, str(SCRIPTS / "audit_video.py"), str(frozen)], capture_output=True).returncode
    rc_ok = subprocess.run([sys.executable, str(SCRIPTS / "audit_video.py"), str(good)], capture_output=True).returncode
    if (rc_bad, rc_ok) != (1, 0):
        fails += 1
        print("FAIL exit codes: frozen %s (want 1), good %s (want 0)" % (rc_bad, rc_ok))

    # 7. Browser smoke test: render one still of the template when Node and a Chromium browser are available.
    node = shutil.which("node")
    major = 0
    if node:
        out = subprocess.run([node, "-p", "process.versions.node.split('.')[0]"], capture_output=True, text=True).stdout.strip()
        major = int(out) if out.isdigit() else 0
    if major >= 22:
        work = td / "video"
        shutil.copytree(SCRIPTS / "video", work)
        res = subprocess.run([node, str(work / "render_video.mjs"), str(work / "template.html"), "--stills", "1.5"],
                             capture_output=True, text=True, env=dict(os.environ))
        if "not found" in (res.stderr + res.stdout) and res.returncode != 0:
            print("skip: browser smoke test (no Chrome/Chromium/Edge)")
        elif res.returncode != 0 or not (work / "still-1_5.jpg").is_file():
            fails += 1
            print("FAIL render_video.mjs stills:", res.stdout[-500:], res.stderr[-800:])
    else:
        print("skip: browser smoke test (Node 22+ not found)")

print("video tests: %d failure(s)" % fails)
sys.exit(1 if fails else 0)
