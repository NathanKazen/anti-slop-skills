# Title Labeling Codebook

Each SciDuet slide title gets one label. Judge the title text alone; the corpus strips punctuation, so read `How Much Data Do We Need` as a question even without `?`.

| Label | Meaning | Examples from the sample |
|---|---|---|
| `S` | Full clause: a subject plus a finite verb that states a claim or fact | `RankSVM is the most robust baseline`, `Human evaluation confirms the quality of generated summaries`, `But Target Domains Are Diverse` |
| `Q` | Question, including verbless questions, `How to ...` phrases, and labels followed by an embedded question | `How Much Data Do We Need`, `Why Partial Annotations`, `How to measure difficulty`, `RQ1 How does performance vary` |
| `P` | Phrase: noun phrase, gerund or participle phrase, section label, or imperative instruction without a subject | `Speed Results`, `Learning Pipeline Revisited`, `Filtering out short words`, `Divide and treat` |

Decision rules:

1. A participle inside a noun phrase does not make a clause: `Top Features Learnt from Unlabelled Data` is `P`.
2. An imperative has no subject, so it is `P`: `Task split a document into coherent sections` is `P`.
3. When a title reads two ways, pick the reading a presenter most likely meant and write the other reading in `note`.
4. `S` is the only label the `TITLE-SENTENCE` rule should flag. `Q` and `P` are both acceptable titles under the skill.

## Annotators

- `label_a1`: Claude (Opus 5.5), labeled on 2026-12-07 from the title text alone, before the detector was run on this sample.
- `label_a2`: open for a second human annotator. Fill the column, then rerun `python bench/titles/eval_titles.py` to get agreement (Cohen's kappa) and adjudicated numbers.

Until `label_a2` is filled, the benchmark reports single-annotator numbers and says so in its output.
