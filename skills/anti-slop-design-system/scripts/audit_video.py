#!/usr/bin/env python3
"""audit_video.py - deterministic gate for rendered explainer and short-form video (references/10-motion-video.md).

Standard library plus the ffmpeg and ffprobe programs; no Python packages.

  python audit_video.py video.mp4
  python audit_video.py video.mp4 --safe-zone video.safe-zone.json --sheet sheet.png
  python audit_video.py video.mp4 --audio required --max-length 60 --format github

Checks: H.264 in yuv420p with TV range, a standard size and frame rate, the longest run of identical frames
(end hold excluded), the end hold, cuts and median shot length, loudness and true peak when audio is present,
and the safe-zone report written by render_video.mjs. Exit code 1 when any ERROR is found, 2 when ffmpeg is missing.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import statistics
import subprocess
import sys
from typing import List, NamedTuple, Optional

VERSION = "1.0.0"
# Mean absolute luma change per frame on a copy scaled to 480 px on the long side (0-255 scale).
DEAD, MOVE, CUT = 0.05, 1.2, 9.0
SIZES = {(1080, 1920), (1920, 1080), (720, 1280), (1280, 720), (1080, 1080), (1080, 1350), (2160, 3840), (3840, 2160)}
RATES = (23.976, 24.0, 25.0, 29.97, 30.0, 50.0, 59.94, 60.0)


class Finding(NamedTuple):
    level: str
    code: str
    msg: str


def run(cmd: List[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def probe(path: str) -> dict:
    res = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    if res.returncode != 0:
        raise SystemExit("ffprobe failed on %s: %s" % (path, res.stderr.strip()[:300]))
    return json.loads(res.stdout)


def frame_rate(stream: dict) -> float:
    num, _, den = (stream.get("avg_frame_rate") or stream.get("r_frame_rate") or "0/1").partition("/")
    try:
        return float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        return 0.0


def frame_diffs(path: str, width: int, height: int) -> List[float]:
    scale = 480.0 / max(width, height)
    sw, sh = max(2, int(round(width * scale / 2)) * 2), max(2, int(round(height * scale / 2)) * 2)
    vf = ("scale=%d:%d:flags=area,format=yuv420p,tblend=all_mode=difference,signalstats,"
          "metadata=mode=print:key=lavfi.signalstats.YAVG:file=-" % (sw, sh))
    res = run(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-an", "-f", "null", "-"])
    return [float(v) for v in re.findall(r"YAVG=([0-9.]+)", res.stdout)]


def loudness(path: str):
    res = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"])
    tail = res.stderr[res.stderr.rfind("Summary:"):] if "Summary:" in res.stderr else res.stderr
    i = re.search(r"I:\s+(-?[0-9.]+|-inf) LUFS", tail)
    p = re.search(r"Peak:\s+(-?[0-9.]+|-inf) dBFS", tail)
    to_f = (lambda m: float(m.group(1)) if m and m.group(1) != "-inf" else None)
    return to_f(i), to_f(p)


def audit(path: str, args: argparse.Namespace):
    info = probe(path)
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    out: List[Finding] = []
    if video is None:
        return [Finding("ERROR", "VIDEO-MISSING", "no video stream")], {}
    w, h = int(video.get("width", 0)), int(video.get("height", 0))
    fps = frame_rate(video)
    dur = float(info.get("format", {}).get("duration") or video.get("duration") or 0)
    metrics = {"size": "%dx%d" % (w, h), "fps": round(fps, 3), "duration_s": round(dur, 2),
               "codec": video.get("codec_name"), "pix_fmt": video.get("pix_fmt"), "color_range": video.get("color_range")}

    if video.get("codec_name") != "h264":
        out.append(Finding("WARNING", "VIDEO-CODEC", "codec %s; H.264 plays everywhere" % video.get("codec_name")))
    if video.get("pix_fmt") != "yuv420p":
        out.append(Finding("ERROR", "VIDEO-PIXFMT", "pixel format %s; use yuv420p (players and platforms expect it)" % video.get("pix_fmt")))
    if video.get("color_range") == "pc":
        out.append(Finding("WARNING", "VIDEO-RANGE", "full color range; encode TV range (scale=in_range=full:out_range=limited)"))
    if (w, h) not in SIZES:
        out.append(Finding("WARNING", "VIDEO-SIZE", "%dx%d is not a standard delivery size (1080x1920, 1920x1080, ...)" % (w, h)))
    if not any(abs(fps - r) < 0.02 for r in RATES):
        out.append(Finding("WARNING", "VIDEO-FPS", "%.3f fps is not a standard frame rate" % fps))
    if args.max_length and dur > args.max_length:
        out.append(Finding("WARNING", "VIDEO-LENGTH", "%.1f s exceeds --max-length %.0f s" % (dur, args.max_length)))

    d = frame_diffs(path, w, h)
    if d:
        moving = [i for i, v in enumerate(d) if v > MOVE]
        last = moving[-1] if moving else -1
        end_hold = (len(d) - 1 - last) / fps if fps else 0.0
        run_len = best = 0
        for v in d[: last + 1]:   # the end hold is measured separately, not as a dead stretch
            run_len = run_len + 1 if v < DEAD else 0
            best = max(best, run_len)
        cuts = [i for i, v in enumerate(d) if v > CUT]
        edges = [0] + cuts + [len(d)]
        shots = [(b - a) / fps for a, b in zip(edges, edges[1:]) if b > a] if fps else []
        metrics.update({"longest_static_run": best, "end_hold_s": round(end_hold, 2), "cuts": len(cuts),
                        "median_shot_s": round(statistics.median(shots), 2) if shots else None,
                        "motion_pct": round(100.0 * sum(1 for v in d if v > DEAD) / len(d), 1)})
        if best > args.max_static:
            out.append(Finding("ERROR", "VIDEO-STATIC", "%d identical frames in a row before the end (max %d): dead air" % (best, args.max_static)))
        if not (args.hold_min <= end_hold <= args.hold_max):
            out.append(Finding("WARNING", "VIDEO-END-HOLD", "end hold %.2f s; aim for %.1f-%.1f s after the last landing"
                               % (end_hold, args.hold_min, args.hold_max)))

    if audio is None:
        metrics["audio"] = None
        if args.audio == "required":
            out.append(Finding("ERROR", "AUDIO-MISSING", "no audio stream, but --audio required"))
    else:
        integrated, peak = loudness(path)
        metrics["audio"] = {"codec": audio.get("codec_name"), "integrated_lufs": integrated, "true_peak_dbtp": peak}
        if args.audio == "none":
            out.append(Finding("WARNING", "AUDIO-PRESENT", "audio stream present, but --audio none (silent cut expected)"))
        if peak is not None and peak > -1.0:
            out.append(Finding("WARNING", "AUDIO-PEAK", "true peak %.1f dBTP; keep at or below -1 dBTP" % peak))
        if integrated is not None and abs(integrated - args.lufs) > 4:
            out.append(Finding("WARNING", "AUDIO-LOUDNESS", "integrated %.1f LUFS; target about %.0f LUFS" % (integrated, args.lufs)))

    if args.safe_zone:
        with open(args.safe_zone, encoding="utf-8") as fh:
            data = json.load(fh)
        viol = data.get("violations", data) if isinstance(data, dict) else data
        metrics["safe_zone_violations"] = len(viol)
        for v in viol[:10]:
            out.append(Finding("ERROR", "SAFE-ZONE", 't=%s "%s" outside the text safe zone' % (v.get("t"), v.get("text", ""))))

    if args.sheet and dur > 0:
        cols = 9
        rows = max(1, int(math.ceil(dur / 2.0 / cols)))
        res = run(["ffmpeg", "-v", "error", "-y", "-i", path, "-vf", "fps=1/2,scale=216:-2,tile=%dx%d:padding=8:color=0x555555" % (cols, rows),
                   "-frames:v", "1", args.sheet])
        metrics["sheet"] = args.sheet if res.returncode == 0 else "failed: " + res.stderr.strip()[:200]
    return out, metrics


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--safe-zone", help="safe-zone report from render_video.mjs (<video>.safe-zone.json)")
    ap.add_argument("--sheet", help="write a contact sheet PNG, one frame every 2 seconds")
    ap.add_argument("--audio", choices=["optional", "required", "none"], default="optional")
    ap.add_argument("--max-static", type=int, default=3, help="longest allowed run of identical frames (default 3)")
    ap.add_argument("--hold-min", type=float, default=0.6)
    ap.add_argument("--hold-max", type=float, default=1.4)
    ap.add_argument("--max-length", type=float, default=0, help="warn above this many seconds")
    ap.add_argument("--lufs", type=float, default=-14.0, help="integrated loudness target (default -14)")
    ap.add_argument("--format", choices=["text", "github", "json"], default="text")
    ap.add_argument("--version", action="version", version="audit_video.py " + VERSION)
    args = ap.parse_args(argv)
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        print("audit_video.py needs ffmpeg and ffprobe on PATH", file=sys.stderr)
        return 2
    errors = warnings = 0
    results = []
    for path in args.videos:
        findings, metrics = audit(path, args)
        errors += sum(f.level == "ERROR" for f in findings)
        warnings += sum(f.level == "WARNING" for f in findings)
        results.append({"file": path, "metrics": metrics, "findings": [f._asdict() for f in findings]})
        if args.format == "github":
            for f in findings:
                print("::%s file=%s::%s %s" % ("error" if f.level == "ERROR" else "warning", path, f.code, f.msg))
        elif args.format == "text":
            m = metrics
            print("== %s  [video]  %s, %s fps, %s s, %s %s" % (path, m.get("size"), m.get("fps"), m.get("duration_s"), m.get("codec"), m.get("pix_fmt")))
            print("  static run %s, end hold %s s, cuts %s, median shot %s s, motion %s%%, audio %s"
                  % (m.get("longest_static_run"), m.get("end_hold_s"), m.get("cuts"), m.get("median_shot_s"), m.get("motion_pct"),
                     "none" if not m.get("audio") else "%s LUFS / %s dBTP" % (m["audio"]["integrated_lufs"], m["audio"]["true_peak_dbtp"])))
            for f in findings:
                print("  [%s] %s %s" % (f.level, f.code, f.msg))
            if not findings:
                print("  (no findings)")
    if args.format == "json":
        print(json.dumps(results, indent=2))
    else:
        print("\nSummary: %d error, %d warning. Gate: %s" % (errors, warnings, "FAILED" if errors else "PASSED"))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
