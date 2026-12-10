#!/usr/bin/env python3
"""Measure how accurate the anti-slop gates are, on labeled and human-written data.

Three benchmarks, all offline:
  titles  SciDuet slide titles with human labels (bench/titles/sciduet_sample.csv):
          sentence-title prevalence with a Wilson 95% CI, and TITLE-SENTENCE precision/recall.
  prose   False positives on pre-2022 human prose (arXiv abstracts, Indonesian Wikipedia),
          recall on known slop patterns, and recall on a frozen held-out set of paraphrased slop.
  ui      Labeled UI snippets across CSS, Tailwind, JSX, Vue/HTML, and Flutter syntaxes.

Usage:
  python bench/run_bench.py                         # print the report
  python bench/run_bench.py --write bench/RESULTS.md
  python bench/run_bench.py --check                 # exit 1 if a threshold in bench/thresholds.json fails
  python bench/run_bench.py --skill /tmp/v1.0.0/skills/anti-slop-design-system   # measure another version
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH = ROOT / "bench"
UI_CODES = ("UI-GRADIENT-SLOP", "UI-TEXT-GRADIENT", "UI-GLOW-SLOP", "UI-GLASS-SLOP", "UI-WEIGHT-HEAVY",
            "UI-MOTION-SLOP", "UI-FONT-DEFAULT", "UI-DEFAULT-ACCENT")


def load_skill(skill_dir: Path):
    sys.path.insert(0, str(skill_dir / "scripts"))
    import audit_slides  # noqa: E402
    import audit_ui  # noqa: E402
    rules, _ = audit_slides.load_rules(skill_dir / "config" / "AntiSlop")
    return audit_slides, audit_ui, rules


def wilson(k: int, n: int, z: float = 1.96):
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denom
    return p, max(0.0, centre - half), min(1.0, centre + half)


def prf(tp: int, fp: int, fn: int):
    p = tp / (tp + fp) if tp + fp else 1.0
    r = tp / (tp + fn) if tp + fn else 1.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def cohen_kappa(a, b):
    labels = sorted(set(a) | set(b))
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[l] * cb[l] for l in labels) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


# ---------------------------------------------------------------------------

def bench_titles(slides) -> dict:
    rows = list(csv.DictReader((BENCH / "titles" / "sciduet_sample.csv").open(encoding="utf-8")))
    a1 = [r["label_a1"].strip() for r in rows]
    a2 = [r["label_a2"].strip() for r in rows]
    second = all(a2)
    if second:
        gold = [x if x == y else "?" for x, y in zip(a1, a2)]
    else:
        gold = a1
    keep = [i for i, g in enumerate(gold) if g in ("S", "Q", "P")]
    n = len(keep)
    counts = Counter(gold[i] for i in keep)
    tp = fp = fn = tp_err = fp_err = fn_err = 0
    q_flagged = 0
    errors = []
    for i in keep:
        res = slides.assess_title(rows[i]["slide_title"])
        any_hit = any(c == "TITLE-SENTENCE" for _, c, _ in res)
        err_hit = any(c == "TITLE-SENTENCE" and s == "ERROR" for s, c, _ in res)
        pos = gold[i] == "S"
        tp += pos and any_hit
        fp += (not pos) and any_hit
        fn += pos and not any_hit
        tp_err += pos and err_hit
        fp_err += (not pos) and err_hit
        fn_err += pos and not err_hit
        q_flagged += gold[i] == "Q" and any_hit
        if pos != any_hit:
            errors.append({"title": rows[i]["slide_title"], "gold": gold[i], "flagged": any_hit})
    s_rate = wilson(counts["S"], n)
    q_rate = wilson(counts["Q"], n)
    p_any, r_any, f_any = prf(tp, fp, fn)
    p_err, r_err, f_err = prf(tp_err, fp_err, fn_err)
    return {
        "n": n, "annotators": 2 if second else 1,
        "kappa": cohen_kappa(a1, a2) if second else None,
        "disagreements": sum(1 for g in gold if g == "?"),
        "counts": dict(counts), "sentence_rate": s_rate, "question_rate": q_rate,
        "detector_any": {"tp": tp, "fp": fp, "fn": fn, "precision": p_any, "recall": r_any, "f1": f_any},
        "detector_error": {"tp": tp_err, "fp": fp_err, "fn": fn_err, "precision": p_err, "recall": r_err,
                           "f1": f_err},
        "questions_flagged": q_flagged, "misclassified": errors,
    }


def _read_jsonl(path: Path):
    return [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]


def _scan(slides, rules, text):
    return slides.scan_phrases(slides.clean_inline(text, keep_code=False), rules, "para")


def bench_prose(slides, rules) -> dict:
    out = {}
    for name, fname in (("human_en", "human_en_arxiv.jsonl"), ("human_id", "human_id_wiki.jsonl")):
        path = BENCH / "prose" / fname
        if not path.exists():
            continue
        rows = _read_jsonl(path)
        gate = flag = 0
        per_rule = Counter()
        err_rule = Counter()
        for r in rows:
            fs = _scan(slides, rules, r["text"])
            if any(f.severity == "ERROR" for f in fs):
                gate += 1
            if fs:
                flag += 1
            for f in fs:
                rule = f.message.split(":", 1)[0]
                per_rule[rule] += 1
                if f.severity == "ERROR":
                    err_rule[rule] += 1
        out[name] = {"n": len(rows), "gate_fail": wilson(gate, len(rows)), "any_flag": wilson(flag, len(rows)),
                     "top_rules": per_rule.most_common(6), "error_rules": err_rule.most_common(6)}
    for name in ("slop_known", "slop_heldout"):
        rows = _read_jsonl(BENCH / "prose" / (name + ".jsonl"))
        gate = flag = 0
        missed = []
        by_lang = Counter()
        by_lang_gate = Counter()
        for r in rows:
            fs = _scan(slides, rules, r["text"])
            g = any(f.severity == "ERROR" for f in fs)
            gate += g
            flag += bool(fs)
            by_lang[r["lang"]] += 1
            by_lang_gate[r["lang"]] += g
            if not fs:
                missed.append(r["text"])
        out[name] = {"n": len(rows), "gate_fail": wilson(gate, len(rows)), "any_flag": wilson(flag, len(rows)),
                     "gate_by_lang": {k: "%d/%d" % (by_lang_gate[k], v) for k, v in by_lang.items()},
                     "missed_examples": missed[:6]}
    return out


def bench_ui(ui) -> dict:
    rows = _read_jsonl(BENCH / "ui" / "cases.jsonl")
    stats = {c: Counter() for c in UI_CODES}
    exact = 0
    wrong = []
    with tempfile.TemporaryDirectory() as td:
        for r in rows:
            p = Path(td) / ("case" + r["ext"])
            p.write_text(r["snippet"], encoding="utf-8")
            got = {f.code for f in ui.audit_ui_file(p, [], None)} & set(UI_CODES)
            want = set(r["expect"])
            exact += got == want
            if got != want:
                wrong.append({"id": r["id"], "want": sorted(want), "got": sorted(got)})
            for c in UI_CODES:
                key = ("tp" if c in got else "fn") if c in want else ("fp" if c in got else "tn")
                stats[c][key] += 1
    per_code = {}
    for c, s in stats.items():
        p, r_, f = prf(s["tp"], s["fp"], s["fn"])
        per_code[c] = {"tp": s["tp"], "fp": s["fp"], "fn": s["fn"], "precision": p, "recall": r_}
    return {"n": len(rows), "exact": exact, "per_code": per_code, "wrong": wrong}


# ---------------------------------------------------------------------------

def pct(x: float) -> str:
    return "%.1f%%" % (100 * x)


def ci(t) -> str:
    return "%s (95%% CI %s-%s)" % (pct(t[0]), pct(t[1]), pct(t[2]))


def _baseline_rows(res: dict, base: dict) -> list:
    def row(label, now, before):
        return "| %s | %s | %s |" % (label, before, now)

    L = ["## 0. Change Against the Previous Release", "",
         "Same data, measured with `--baseline` (%s)." % base.get("_version", "previous release"), "",
         "| Measure | Before | Now |", "|---|---|---|"]
    for k, label in (("human_en", "Human EN abstracts failing the gate"), ("human_id", "Human ID paragraphs failing the gate"),
                     ("slop_known", "Known slop patterns failing the gate"),
                     ("slop_heldout", "Held-out paraphrased slop failing the gate")):
        if k in res["prose"] and k in base["prose"]:
            L.append(row(label, pct(res["prose"][k]["gate_fail"][0]), pct(base["prose"][k]["gate_fail"][0])))
    L.append(row("UI snippets matching expected findings", "%d/%d" % (res["ui"]["exact"], res["ui"]["n"]),
                 "%d/%d" % (base["ui"]["exact"], base["ui"]["n"])))
    for c in ("UI-GRADIENT-SLOP", "UI-GLOW-SLOP"):
        now, before = res["ui"]["per_code"][c], base["ui"]["per_code"][c]
        L.append(row("`%s` precision / recall" % c, "%s / %s" % (pct(now["precision"]), pct(now["recall"])),
                     "%s / %s" % (pct(before["precision"]), pct(before["recall"]))))
    now, before = res["titles"]["detector_any"], base["titles"]["detector_any"]
    L.append(row("`TITLE-SENTENCE` precision / recall", "%s / %s" % (pct(now["precision"]), pct(now["recall"])),
                 "%s / %s" % (pct(before["precision"]), pct(before["recall"]))))
    if not base["ui"]["per_code"].get("UI-DEFAULT-ACCENT", {}).get("recall"):
        L += ["", "`UI-DEFAULT-ACCENT` is new in this release, so its baseline recall is 0 by construction."]
    return L + [""]


def render(res: dict, version: str, base: dict = None) -> str:
    t, pr, ui = res["titles"], res["prose"], res["ui"]
    L = ["# Benchmark Results", "",
         "Generated by `python bench/run_bench.py --write bench/RESULTS.md` against `%s`." % version,
         "Every number below is reproducible offline from the files in `bench/`.", ""]
    if base:
        L += _baseline_rows(res, base)
    L += ["## 1. Slide Titles (SciDuet, human labels)", "",
         "Seeded random sample of %d titles from the 1,869-slide SciDuet train split (Apache-2.0). "
         "Labels follow `bench/titles/CODEBOOK.md`; annotators: %d%s." % (
             t["n"], t["annotators"],
             ", Cohen's kappa %.2f, %d disagreements excluded" % (t["kappa"], t["disagreements"])
             if t["kappa"] is not None else " (second-annotator column still open)"), "",
         "| Measure | Value |", "|---|---|",
         "| Full-sentence titles (label S) | %d of %d = %s |" % (t["counts"].get("S", 0), t["n"], ci(t["sentence_rate"])),
         "| Question titles (label Q) | %d of %d = %s |" % (t["counts"].get("Q", 0), t["n"], ci(t["question_rate"])),
         "| `TITLE-SENTENCE` any severity vs label S | precision %s, recall %s (TP %d, FP %d, FN %d) |" % (
             pct(t["detector_any"]["precision"]), pct(t["detector_any"]["recall"]), t["detector_any"]["tp"],
             t["detector_any"]["fp"], t["detector_any"]["fn"]),
         "| `TITLE-SENTENCE` ERROR only vs label S | precision %s, recall %s (TP %d, FP %d, FN %d) |" % (
             pct(t["detector_error"]["precision"]), pct(t["detector_error"]["recall"]), t["detector_error"]["tp"],
             t["detector_error"]["fp"], t["detector_error"]["fn"]),
         "| Question titles flagged (corpus strips `?`) | %d of %d |" % (t["questions_flagged"], t["counts"].get("Q", 0)),
         ""]
    if t["misclassified"]:
        L += ["Disagreements between detector and label:", ""]
        L += ["- `%s` (label %s, flagged %s)" % (m["title"], m["gold"], "yes" if m["flagged"] else "no")
              for m in t["misclassified"][:12]]
        L.append("")
    L += ["## 2. Prose Rules", "",
          "| Corpus | n | Gate fails (>= 1 ERROR) | Any finding |", "|---|---|---|---|"]
    labels = {"human_en": "Human EN: arXiv abstracts 2019-2021 (CC0)",
              "human_id": "Human ID: Wikipedia revisions before 2022 (CC BY-SA)",
              "slop_known": "Slop, known patterns (development set)",
              "slop_heldout": "Slop, paraphrased held-out set (frozen)"}
    for k in ("human_en", "human_id", "slop_known", "slop_heldout"):
        if k in pr:
            L.append("| %s | %d | %s | %s |" % (labels[k], pr[k]["n"], ci(pr[k]["gate_fail"]), ci(pr[k]["any_flag"])))
    L.append("")
    for k in ("human_en", "human_id"):
        if k in pr:
            L.append("- %s, most frequent rules: %s. ERROR hits: %s." % (
                labels[k].split(":")[0], ", ".join("%s (%d)" % (n.replace("AntiSlop.", ""), c)
                                                   for n, c in pr[k]["top_rules"]) or "none",
                ", ".join("%s (%d)" % (n.replace("AntiSlop.", ""), c) for n, c in pr[k]["error_rules"]) or "none"))
    if "slop_heldout" in pr:
        L.append("- Held-out gate fails by language: %s. Unflagged examples: %s" % (
            ", ".join("%s %s" % kv for kv in sorted(pr["slop_heldout"]["gate_by_lang"].items())),
            "; ".join("\"%s\"" % m for m in pr["slop_heldout"]["missed_examples"][:3])))
    L += ["", "## 3. UI Rules", "",
          "%d labeled snippets; %d match their expected findings exactly." % (ui["n"], ui["exact"]), "",
          "| Code | Precision | Recall | TP | FP | FN |", "|---|---|---|---|---|---|"]
    for c, s in ui["per_code"].items():
        L.append("| `%s` | %s | %s | %d | %d | %d |" % (c, pct(s["precision"]), pct(s["recall"]), s["tp"], s["fp"], s["fn"]))
    if ui["wrong"]:
        L += ["", "Mismatches:", ""] + ["- `%s`: expected %s, got %s" % (w["id"], w["want"], w["got"]) for w in ui["wrong"]]
    L += ["", "## Limits", "",
          "- Title labels come from one annotator until `label_a2` is filled; treat the CI as a lower bound on uncertainty.",
          "- The slop sets were written by Claude (Opus 5.5) imitating generic AI marketing and academic filler. "
          "The held-out set was frozen before any rule saw it; rules must not be tuned against it.",
          "- The human corpora and the title sample doubled as development data: the `but also` exemption in "
          "FalseContrast and the interrogative-title rule were added after they exposed those two failure classes. "
          "Only the held-out slop set is untouched by development.",
          "- Regex rules are a lexical floor. The held-out recall is the honest estimate of what paraphrased slop "
          "slips past them; Stage 4 of the skill covers the rest with a manual review rubric.",
          "- UI snippets test syntax coverage, not taste: a deliberate purple brand stays legal when it is declared as a token. "
          "They were written alongside the detector, so the UI table is development accuracy, not a held-out estimate."]
    return "\n".join(L) + "\n"


def check(res: dict) -> list:
    th = json.loads((BENCH / "thresholds.json").read_text(encoding="utf-8"))
    fails = []
    pr, ui, t = res["prose"], res["ui"], res["titles"]
    if ui["exact"] < ui["n"] * th["ui_exact_min"]:
        fails.append("ui exact %d/%d below %.2f" % (ui["exact"], ui["n"], th["ui_exact_min"]))
    for k in ("human_en", "human_id"):
        if k in pr and pr[k]["gate_fail"][0] > th["human_gate_fail_max"]:
            fails.append("%s gate-fail rate %s above %s" % (k, pct(pr[k]["gate_fail"][0]), pct(th["human_gate_fail_max"])))
    if pr["slop_known"]["gate_fail"][0] < th["known_gate_recall_min"]:
        fails.append("known-slop gate recall %s below %s" % (pct(pr["slop_known"]["gate_fail"][0]),
                                                              pct(th["known_gate_recall_min"])))
    if t["detector_any"]["recall"] < th["title_recall_min"]:
        fails.append("title recall %s below %s" % (pct(t["detector_any"]["recall"]), pct(th["title_recall_min"])))
    if t["detector_any"]["precision"] < th["title_precision_min"]:
        fails.append("title precision %s below %s" % (pct(t["detector_any"]["precision"]), pct(th["title_precision_min"])))
    return fails


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", type=Path, default=ROOT / "skills" / "anti-slop-design-system")
    ap.add_argument("--write", type=Path, help="write the markdown report to this path")
    ap.add_argument("--json", action="store_true", help="print raw JSON instead of markdown")
    ap.add_argument("--check", action="store_true", help="fail when a threshold in bench/thresholds.json fails")
    ap.add_argument("--baseline", type=Path, help="skill folder of a previous release to compare against")
    args = ap.parse_args()
    slides, ui, rules = load_skill(args.skill.resolve())
    res = {"titles": bench_titles(slides), "prose": bench_prose(slides, rules), "ui": bench_ui(ui)}
    version = "audit_slides %s, audit_ui %s" % (slides.VERSION, getattr(ui, "VERSION", "?"))
    res["_version"] = version
    base = None
    if args.baseline:
        out = subprocess.run([sys.executable, "-I", "-X", "utf8", str(Path(__file__).resolve()), "--json",
                              "--skill", str(args.baseline.resolve())], capture_output=True, text=True,
                             encoding="utf-8", check=True)
        base = json.loads(out.stdout)
    if args.json:
        print(json.dumps(res, indent=2, default=list))
    else:
        report = render(res, version, base)
        if args.write:
            with args.write.open("w", encoding="utf-8", newline="\n") as fh:  # write_text(newline=) needs 3.10
                fh.write(report)
            print("wrote %s" % args.write)
        else:
            print(report)
    if args.check:
        fails = check(res)
        for f in fails:
            print("BENCH FAIL: %s" % f, file=sys.stderr)
        if fails:
            return 1
        print("Bench thresholds: PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
