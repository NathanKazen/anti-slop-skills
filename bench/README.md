# Gate Accuracy Benchmark

This folder measures the audit scripts instead of describing them. The latest numbers are in [`RESULTS.md`](RESULTS.md). CI reruns the benchmark on every push and fails when a threshold in [`thresholds.json`](thresholds.json) breaks.

```bash
python bench/run_bench.py                     # print the report
python bench/run_bench.py --check             # enforce thresholds.json (used in CI)
python bench/run_bench.py --baseline OLD_SKILL_DIR --write bench/RESULTS.md
```

## Data

| File | What it is | Source and license |
|---|---|---|
| `titles/sciduet_sample.csv` | 300 slide titles drawn with seed `20261207` from the 1,869-slide SciDuet train split, labeled `S` (sentence), `Q` (question), or `P` (phrase) | GEM/SciDuet on Hugging Face, Apache-2.0; labels follow `titles/CODEBOOK.md` |
| `prose/human_en_arxiv.jsonl` | 284 arXiv abstracts (cs.CR, cs.CL, cs.SE, cs.HC) submitted and last updated in 2019-2021 | arXiv metadata, CC0 1.0 |
| `prose/human_id_wiki.jsonl` | 216 Indonesian Wikipedia paragraphs from the last revision saved before 2022 | Wikipedia, CC BY-SA; see `prose/DATA-LICENSES.md` |
| `prose/slop_known.jsonl` | 36 sentences that use known slop patterns (development set) | Written for this benchmark |
| `prose/slop_heldout.jsonl` | 40 paraphrased slop sentences, frozen before any rule was run on them | Written for this benchmark |
| `ui/cases.jsonl` | 76 UI snippets in CSS, SCSS, Tailwind, HTML, JSX/TSX, and Flutter, each with its expected findings | Written for this benchmark |

The pre-2022 cutoff keeps the human corpora older than ChatGPT, so a hit there is a false positive or a cliche a person wrote, never AI slop.

## Rules for Changing the Benchmark

1. Never tune a rule against `slop_heldout.jsonl`. If a new paraphrase pattern deserves a rule, add example sentences to `slop_known.jsonl` and write a fresh held-out set for the next release.
2. Rebuild data only with the builder scripts (`titles/build_sample.py`, `prose/build_human_corpus.py`), so every row stays traceable to its source.
3. A second annotator fills `label_a2` in `titles/sciduet_sample.csv`. The report then switches to adjudicated labels and prints Cohen's kappa.
