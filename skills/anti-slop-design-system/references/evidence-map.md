# Evidence Map: Rule, Source, Link Strength

This table names the source behind each rule and how strongly the source supports it. Read it before quoting a rule as "research-backed".

## Link Strength Scale

| Strength | Meaning |
|---|---|
| **Experimental** | A controlled study measured the effect this rule relies on |
| **Corpus** | Counts over a real text or slide corpus support the rule; no causal test |
| **Standard** | An official standard or specification defines the rule (WCAG, EYD V) |
| **Expert** | A recognized practitioner's guidance; argued, not measured |
| **Convention** | A house choice made for consistency; no source claims it is better |

## Slides and Visual Evidence

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Body of a core slide is visual evidence or labeled blocks, not a bullet list | Garner & Alley (2013); Alley & Neeley (2005) | Students shown assertion-evidence slides scored higher on comprehension than students shown topic-bullet slides | Experimental |
| Words and graphics together, extraneous decoration removed | Mayer (2021) | Coherence, signaling, and contiguity effects across many learning experiments | Experimental |
| Core slide title is a 2-6 word phrase, no subtitle line | SciDuet sample in `bench/titles/` (Sun et al., 2021 dataset); reference deck | In 300 hand-labeled conference slide titles, 2.7% were sentences (95% CI 1.4-5.2%) and 93% of all 1,869 titles had 6 words or fewer | Corpus (descriptive); a stated departure from Alley's sentence headlines |
| `--title-style assertion` mode | Alley & Neeley (2005); Garner & Alley (2013) | The original assertion-evidence design uses sentence headlines | Experimental, for the combined design |
| Word budget per slide, speaker notes carry the narrative | Mayer (2021), redundancy principle | Narration plus identical on-screen text lowers retention | Experimental |

## Charts and Figures

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Position on a common scale before length, angle, area; no 3D, few pies | Cleveland & McGill (1984) | Ranked accuracy of elementary perceptual judgments | Experimental |
| Remove non-data ink, direct labels over legends | Tufte (1983) | Argued design principle | Expert |
| Okabe-Ito palette with redundant marker or dash | Okabe & Ito, Color Universal Design | Palette chosen to stay distinguishable under common color-vision deficiencies | Expert |

## Prose and Documents

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Front-load the key word of headings, links, and lead sentences | Pirolli & Card (1999); Pernice (2019) | Readers forage by information scent; eye-tracking shows scanning patterns that read the start of lines | Experimental (eye-tracking), Expert (application) |
| Old information in topic position, new in stress position | Gopen & Swan (1990) | Argued from reader expectations in scientific prose | Expert |
| Worked example before practice in tutorials | Sweller & Cooper (1985) | Worked-example groups solved algebra problems faster with fewer errors | Experimental |
| Cut extraneous material that does not serve the task | Sweller (1988) | Means-ends problem solving consumes working memory needed for schema learning | Experimental |
| Separate tutorials, how-to guides, reference, and explanation | Procida, Diataxis | Documentation framework | Expert |
| SCQA and MECE structure for reports | Minto (2009) | Consulting practice | Expert |
| Claim, data, warrant structure | Toulmin (1958) | Philosophical model of argument | Expert |

## Lexical Gates (`config/AntiSlop/`)

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| `ExcessVocabulary` (warning) and `SlopDensity` (error at 3+ per paragraph) | Kobak et al. (2025); Liang et al. (2024) | The frequency of a small set of style words (the ones listed in `ExcessVocabulary.yml`) rose sharply in 2023-2024 biomedical abstracts and AI-conference peer reviews compared with pre-LLM baselines | Corpus |
| Single words stay warnings, not errors | `bench/RESULTS.md` | The same words occur in pre-2022 human arXiv abstracts and Indonesian Wikipedia; blocking them alone produced false failures on human text | Corpus (this repository's measurement) |
| `InflatedFuzz`, `FalseContrast`, `ThroatClearing`, `ContextualFuzz` (errors) | Style convention; false-positive rate measured in `bench/RESULTS.md` | Hype idioms and rhetorical templates rarely carry information; the remaining human-text hits are clichés kept on purpose | Convention, with measured error rate |
| `FalseContrastAdditive` (warning) | Same benchmark | `not only X but also Y` is common in human academic prose | Corpus |
| Paraphrased slop needs a human pass | `bench/prose/slop_heldout.jsonl` | Lexical rules flag only a small share of paraphrased slop the rules were not tuned on | Corpus (this repository's measurement) |

## Interface Gates (`audit_ui.py`)

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Text contrast >= 4.5:1, large text and UI parts >= 3:1 | WCAG 2.2, SC 1.4.3 and 1.4.11 | Normative accessibility standard | Standard |
| Touch target >= 24x24 px | WCAG 2.2, SC 2.5.8 | Normative accessibility standard | Standard |
| Purple-blue gradient, glow shadow, gradient text, default Tailwind indigo/violet accent | `unslop` and `typography-expert` catalogs; syntax coverage measured in `bench/ui/cases.jsonl` | Catalogued as frequent in generated interfaces; the benchmark measures detection across CSS, Tailwind, JSX, and Flutter, not how users perceive the design | Expert (catalog) plus measured detector accuracy |
| One goal per non-overview UI page; include only page-required components (`01` §4.0) | Sweller (1988); Mayer (2021) coherence principle | Removing extraneous elements unrelated to the immediate task reduces working-memory load; restricting multi-signal views to the overview dashboard is a structural boundary rule | Experimental (removing extraneous elements); Convention (overview-dashboard exception) |
| 4 px spacing grid | `01` §2, `07` §3 | Consistency choice shared with most design systems | Convention |

## Indonesian Spelling (EYD V)

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Title capitalization: every word capitalized except non-initial function words; both halves of a full reduplication (`Hak-Hak`) | EYD V, Huruf Kapital, rule 21 | Official rule with examples | Standard |
| Bound forms attached (`antarlembaga`, `pascasarjana`); hyphen only before a capitalized base (`pasca-Reformasi`) | EYD V, Penulisan Kata, Kata Turunan 1b-1d | Official rule with examples | Standard |
| `di`/`ke` as prepositions written apart (`di mana`, `ke sana`); `di-` as a verb prefix written attached (`dilakukan`) | EYD V, Kata Depan; Kata Turunan | Official rule with examples | Standard |
| `Rp5.000,00` and `5%` without a space | EYD V, Angka dan Bilangan examples | Official examples | Standard |

## Motion and Video (`10`)

| Rule | Source | What the source shows | Strength |
|---|---|---|---|
| Short moves, decelerating arrivals, accelerating exits, little overshoot, transforms over fades, hard cuts on motion, 0.6-1.4 s end hold | `motionmaxxing` frame-by-frame analysis (53 moments, 4,288 moves) | Counts of what professional motion pieces do; no test of viewer response | Corpus |
| Page chrome, typed headlines, and slide layouts in motion read as generated | `motionmaxxing` slop list; `unslop` catalog | Catalogued as frequent in generated motion; not measured on viewers | Expert (catalog) |
| On-screen text and close or medium framing | Ling et al. (2022), 400 TikTok videos | Text on screen and shot scale were associated with views; follower count was the strongest predictor | Corpus (correlational) |
| Hook with a high-arousal question or claim | Berger & Milkman (2012) | Content evoking awe, anger, or anxiety was shared more than low-arousal content | Corpus (correlational, news articles) |
| Keep on-screen text to key words when narration runs | Mayer (2021), redundancy principle | Narration plus identical on-screen text lowers retention | Experimental |
| 5% graphics-safe margin in 16:9 | EBU R 95 | Broadcast safe-area recommendation | Standard |
| Vertical text safe zone x 60-940, y 280-1540 at 1080x1920 | Platform interface overlays (captions, top bar, action buttons) | House measurement of where interface elements sit; changes with app versions | Convention |
| About -14 LUFS integrated, true peak at or below -1 dBTP | Common streaming and social normalization targets | Practitioner target; platforms do not publish one shared figure | Expert |
| Reading time of 1 s plus about 0.3 s per word on screen | House rule | Check with a first-time viewer | Convention |

## Source Links

Full citations with DOIs are in `00-cognitive-editorial-core.md` §8. EYD V rules: https://ejaan.kemendikdasmen.go.id. WCAG 2.2: https://www.w3.org/TR/WCAG22/. Benchmark method and numbers: `bench/README.md` and `bench/RESULTS.md` in the repository.
