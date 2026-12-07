# Contributing

Thank you for improving the gates. A rule change here changes what every user's agent blocks, so each change needs evidence that it catches more slop than human text.

## Set Up

- Python 3.8 or newer. The skills use the standard library only.
- Optional: `pip install ruff python-pptx` for lint and the `.pptx` end-to-end test; Vale 3.x for the parity test.
- Run every gate before you push: `python scripts/check_all.py`.

## Rule Changes

Each pull request that adds or edits a rule in `config/AntiSlop/`, `audit_slides.py`, or `audit_ui.py` lists five things in its description:

| Item | What to include |
|---|---|
| True positives | At least 2 slop examples the change now catches, in each language it touches |
| False-positive guard | At least 2 human sentences that look similar and must still pass |
| Tests | The examples above added to `tests/test_rules_v11.py` (or the matching suite) |
| Benchmark | The before and after rows of `python bench/run_bench.py`; the change may not raise the human gate-fail rate |
| Level | Why the rule is an ERROR (hype idiom or template with no plain meaning) or a WARNING (a word with a real sense) |

## Data Rules

- **Never tune against `bench/prose/slop_heldout.jsonl`.** It is frozen. If you add rules after reading it, the held-out number stops meaning anything. New slop examples go to `slop_known.jsonl`.
- New human text must predate 2022 and carry a license that allows redistribution. Record the source and license in `bench/prose/DATA-LICENSES.md`.
- Regenerate `bench/RESULTS.md` with `python bench/run_bench.py --write bench/RESULTS.md` and commit it with the rule change.

## Shared Files

`config/AntiSlop/`, `config/.vale.ini`, and `scripts/audit_slides.py` exist in both skills. Edit them under `skills/anti-slop-design-system/`, then run `python scripts/sync_shared.py`. CI fails when the copies differ.

## Vale Parity

The YAML rules run in Vale and in the Python fallback inside `audit_slides.py`. Vale uses RE2, so patterns cannot use lookahead or backreferences. Write the pattern so both engines accept it, then run `python tests/test_vale_parity.py` with Vale on your `PATH`.

## Writing Style for Docs

README, SKILL.md files, references, and this file pass `audit_slides.py --doc` and Vale with 0 errors in CI. Quote slop examples inside `<!-- vale off -->` ... `<!-- vale on -->`.
