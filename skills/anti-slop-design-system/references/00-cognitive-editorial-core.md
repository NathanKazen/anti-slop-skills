# 00 · Cognitive & Editorial Core

Always read across all domains. Domain modules `01`-`05` add medium-specific layout and tooling rules; this file governs information architecture, prose cohesion, pruning, and reader-centric verification.

## Contents

1. Seven empirical research pillars -> execution rules
2. Four-part anti-slop taxonomy (visual, structural, rhetorical, microcopy) + linter mapping
3. Sentence cohesion and argument architecture (Gopen-Swan, Minto, Toulmin)
4. 20-30% pruning protocol
5. Rhythm and sentence variation
6. Numbers, units, and comparators
7. Skeptic Reader Pass
8. References

---

## 1. Seven Research Pillars -> Execution Rules

Every pillar follows **Basis** (empirical finding), **Rules** (what you execute), and **Test** (how you verify compliance).

### 1.1 Cognitive Load Theory (Sweller, 1988)

**Basis.** Working memory holds only a few novel elements simultaneously. *Intrinsic* load stems from domain complexity, *extraneous* load from poor presentation, and *germane* load from schema building. Good design eliminates extraneous load and sequences intrinsic load.

**Rules.**
- **Deletion test.** For every box, icon, divider line, intro sentence, and animation: if deleted, does the reader lose information or comprehension speed? If not, delete it.
- **Sequence intrinsic load.** Define components and terms before explaining interactions. Limit to one new concept per slide, screen, or tutorial step.
- **Eliminate split attention.** Place tightly coupled artifacts side-by-side (code alongside output, callouts directly on diagram nodes) rather than across separate slides or tabs.
- **Guide germane load.** Provide a complete worked example before asking learners to solve or predict.

**Test.** Every non-data element on screen has a specific communicative function explainable in one clause. Anything present "to make it look less plain" is cut.

### 1.2 Cognitive Theory of Multimedia Learning (Mayer, 2001; 2021)

**Basis.** Humans integrate verbal and visual channels better when neither channel is overloaded by redundant or decorative stimuli.

**Rules.**
- **Coherence.** Strip generic stock photos, rocket/shield/sparkle icons, motivational quotes, and non-informational illustrations.
- **Spatial contiguity.** Anchor numeric labels and annotations directly onto chart lines, bars, and diagram paths. Use separate legends only when > 3 series would collide.
- **Temporal contiguity.** Present visual builds alongside the spoken explanation covering each part.
- **Redundancy.** In live talks, never project full narration paragraphs on screen. Present headline phrase + labeled concise blocks, keeping spoken narration in speaker notes.
- **Signaling.** Establish a < 1 second visual entry point via scale and contrast. Cap typography hierarchy at 3 distinct levels per viewport. Use numbered lists only when sequence matters.
- **Segmenting & pre-training.** Break dense content into learner-controlled chunks and define critical terms beforehand.

**Test.** Cover all text except the largest headline and highlighted visual cue. The primary claim must still land.

### 1.3 Graphical Perception, Data-Ink & Gestalt (Tufte, 1983; Cleveland & McGill, 1984)

**Basis.** Quantitative accuracy follows a strict perceptual hierarchy: position along a common scale is read far more accurately than length, angle, area, or color saturation. Visual proximity creates grouping without heavy borders.

**Rules.**
- **Maximize data-ink.** Lighten or remove chart gridlines; strip borders, drop shadows, 3D effects, and textured backgrounds.
- **Encoding accuracy order:** position on common scale > position on non-aligned scales > length > direction/angle > area > volume > color saturation/hue. Prefer dot plots, bar charts, line charts, and slope charts over pies or bubbles.
- **Prohibited chart types:** multi-segment pie/donut charts and radar charts without an explicit written analytical justification.
- **Proximity over enclosure.** Group via whitespace (intra-group spacing <= half inter-group spacing). Reserve hairline borders or containers for dense tables and interactive units.

**Test.** Temporarily hide container borders in a mockup. If groupings remain obvious from spacing alone, drop the borders.

### 1.4 Information Foraging & Screen Scanning (Pirolli & Card, 1999; Nielsen Norman Group)

**Basis.** Screen readers follow *information scent* and scan in layer-cake patterns across headings rather than reading sequentially top-to-bottom.

**Rules.**
- Headings must read consecutively as a coherent outline.
- **Front-loading:** Place concrete nouns or action verbs in the first 2-3 words of headings, buttons, and links.

<!-- vale off -->
| Weak | Strong |
|---|---|
| Exploring the World of Data Security | AES-256 Encryption for Patient Records |
| Overview of Our Features | Export Audit Reports to PDF and CSV |
| Unlocking the Power of Analytics | Filter Transactions by Merchant and Date |
<!-- vale on -->

- Open every section with its core takeaway in sentence 1.

**Test.** Read only headings from top to bottom. The full logic must hold without body paragraphs.

### 1.5 Slide Titles (House Convention) & Visual Evidence (Alley & Neeley, 2005; Garner & Alley, 2013)

**Basis, evidence half.** Experiments by Garner & Alley (2013) found that slides built on visual evidence improved audience comprehension over bullet-list slides. This skill adopts that half: the slide body is labeled content blocks or annotated visuals, never a bullet wall.

**Basis, title half.** The same authors recommend full-sentence headlines. This skill departs from that recommendation on purpose and says so: phrase titles are a house style, chosen because the maintainer's audience (Indonesian academic and government talks) reads sentence titles as machine-written, and because they match what human presenters write. The second claim is descriptive, not a comprehension result. In a seeded sample of 300 titles from the human-authored SciDuet corpus (Sun et al., 2021), annotators labeled 2.7% as full sentences (95% CI 1.4-5.2%) and 5.3% as questions; the rest are phrases (`bench/RESULTS.md`, labels independent of `audit_slides.py`). Teams that follow Alley's assertion titles can switch the gate with `--title-style assertion`.

**Rules.** Core slide titles and panel headings are **2-6 word headline phrases** naming the content specifically (`Three Audit Reference Documents`, `Encryption Latency: AES-GCM vs. AES-CBC`), never full narrative sentences and never bare section labels (`Results`, `Perencanaan`). Do not place subtitle kickers between a title and content; place short explanatory sentences inside labeled content blocks and highlight key metrics directly on charts (`-38% after caching`). Details and conversion tables live in `03` §2-§3.

### 1.6 Prose Cohesion & Argument Structure (Gopen & Swan, 1990; Minto; Toulmin)

**Basis.** Readers expect known context in the sentence opening (*topic position*) and new emphasis at the sentence end (*stress position*). Top-down pyramid answers and explicit claim/data/warrant separation speed critical evaluation. See §3.

### 1.7 Diataxis & Worked Example Effect (Procida; Sweller & Cooper, 1985)

**Basis.** Technical docs serve four distinct intents (learning, task completion, fact lookup, conceptual understanding). Novices learn faster from annotated worked examples than unguided problem solving. See `05`.

---

## 2. Anti-Slop Taxonomy

The "bad" examples below sit inside `vale off` markers intentionally.

<!-- vale off -->

### A. Visual Slop

| Pattern | Why It Fails | Replace With |
|---|---|---|
| Purple-pink or neon gradients without brand basis | Primary AI generator signature; lowers text contrast | Role tokens in `DESIGN.md`; solid neutral backgrounds |
| Card-itis: wrapping every section in identical bordered grids | Visual enclosure clutter, flat hierarchy | Whitespace and typography; cards only for actionable discrete objects |
| Overlapping, clipped, or overflowed text | Lost content; proof output was never rendered | Inspect rendered pixels in Stage 4 |
| Decorative icons next to every title or bullet | Violates coherence; adds zero information | Line icons strictly for status, actions, or file types |
| Over-saturated prints; low-contrast slides | Glare on paper; washed-out projection | Low-saturation fills (`12-20%` tint); >= 7:1 text contrast on slides |
| Heavy drop shadows, glassmorphism, 3D bevels | Chartjunk | Flat surfaces; max 2 elevation tiers |
| Generic stock photos (smiling laptops, handshakes, neon padlocks) | Zero informational value | Real product screenshots, real charts, diagrams, field photos |
| Gradient text, colored glows, blurred ambient blobs | Disperses visual energy into chrome instead of content | Calm chrome; reserve richness for 1-2 content moments (`07` §1) |
| Emoji icons/labels (`✨` for AI, `New ✨` badges) | Template marker across generic LLM outputs | Single consistent line-icon stroke set or text only |
| All-caps tracked labels (`NAVIGASI`, `FEATURES`); 800-900 heading weights | Visual shouting without hierarchy | Sentence case; hierarchy via scale and weight 500-600 |
| Unmotivated looping motion (`animate-pulse`, breathing glow, `hover:scale` on cards) | Distracts eye from data | Motion reserved for state changes and action feedback (`07` §4 pass 9) |

### B. Structural Slop

| Pattern | Example | Replace With |
|---|---|---|
| Forced rule of three | 3 equal feature cards; 3 bullets per slide; "fast, secure, and scalable" | Count matches reality: 2, 4, 5, or asymmetric grid |
| Robotic paragraph rhythm | Every paragraph exactly 3 sentences; repeated `**Bold Lead**: 15-word sentence.` lists | Vary sentence and paragraph length naturally (§5) |
| Causal bullet lists | "• Traffic spiked • Latency rose • Users churned" | Connected prose: "Traffic tripled, pushing p95 latency past 2s and dropping checkout completion by 18%." Or a flow diagram. |
| Forced column symmetry | Padding thin columns with filler to match tall siblings | Let column span and length reflect actual content |
| Nested empty headings | H2 -> H3 -> single sentence | Collapse heading depth |
| Summary recap closings | "In conclusion, X, Y, and Z are crucial." | End with a concrete implication, decision, or next action |

### C. Rhetorical & Lexical Slop (Hard Blocklist)

**C1. False contrast.** Denies an unstated strawman to inflate a simple claim.

| Pattern | Rewrite As |
|---|---|
| "It's not just a tool, it's an ecosystem." | State what it does: "Syncs schedules, attendance, and grades into one SQLite store." |
| "Not only fast, but also secure." | Two verifiable claims: "Encrypts 1 GB in 2.1s using AES-256-GCM with HSM-backed keys." |
| "Bukan sekadar dashboard, melainkan pusat komando." | State the mechanism directly without negative framing. |

*Exception:* Genuine factual corrections ("Data comes from local cache, not the origin server.") are valid.

**C2. Throat-clearing openings.** Open sentence 1 directly with facts, metrics, or a concrete problem.

| English Blocklist | Indonesian Blocklist |
|---|---|
| In today's fast-paced digital landscape... | Di era transformasi digital... / Dewasa ini... |
| As technology continues to evolve... | Seiring berkembangnya teknologi... |
| It is important to note that... / Worth noting... | Penting untuk dipahami bahwa... / Perlu dicatat... |
| Needless to say... / At the end of the day... | Tidak dapat dipungkiri bahwa... / Sebagaimana kita ketahui... |
| Let's dive deep into... / Imagine a world where... | Mari kita selami... / Slide ini menjelaskan... |

**C3. Inflated buzzwords.** Big adjectives with zero testable criteria. Replace with mechanisms, units, or baselines:
`comprehensive / komprehensif`, `holistic / holistik`, `seamless / mulus`, `revolutionary / revolusioner`, `cutting-edge / mutakhir`, `game-changer`, `digital landscape / lanskap digital`, `empower / memberdayakan`, `transformative / transformatif`, `crucial / krusial`, `pivotal`, `paramount`, `delve / menyelami`, `synergy / sinergi`, `world-class / kelas dunia`, `unlock potential`, `supercharge`.
*(Contextual technical terms like `robust regression` or `state-of-the-art baseline` trigger warnings rather than errors and may be suppressed inline with justification.)*

**C4. AI sentence connectors.** `Notably,`, `Moreover,`, `Furthermore,`, `Additionally,`, `Ultimately,`, `In essence,`, `Menariknya,`, `Intinya,`. Delete or replace with exact causal/contrastive words.

**C5. Excessive em dashes.** > 2 em dashes (`—`) per paragraph. Replace with periods, commas, colons, or parentheses.

### D. Microcopy, Metrics & UI Copy Slop

| Pattern | Bad | Good |
|---|---|---|
| Explaining the obvious | "Use the form below to sign into your account." | Heading "Sign in", then fields. |
| Blind link text | "Click here to download." | "Download Q3 Report (PDF, 2.4 MB)" |
| Generic button verbs | OK, Submit, Yes, Continue | "Save Changes", "Delete 3 Sessions", "Submit Leave Request" |
| Generic errors | "Something went wrong. Please try again later." | "Upload paused: network dropped at 14:02. Draft saved locally. [Retry]" |
| Orphan metrics | "98.4%" | "98.4% (+4.2 pts vs. Q3; 95% SLA)" |
| Overstuffed tooltips | 3-sentence tooltip | <= 1 sentence (<= 12 words); move detail to panel/docs |
| Empty greetings | "Welcome back, Alex! 👋" | Page or period title: "November 2026" |
| Unverified social proof | "Loved by 10,000+ teams worldwide!" | Cite real verifiable adoption ("Used by 14 municipalities since 2025") or remove |

### Deterministic Linter Mapping

| Category | `config/AntiSlop/` Rule or Script | Level |
|---|---|---|
| C1 False contrast | `FalseContrast.yml` (rhetorical "not just X, but Y") / `FalseContrastAdditive.yml` ("not only X but also Y") | ERROR / WARNING |
| C2 Throat-clearing | `ThroatClearing.yml` | ERROR |
| C3 Hype idioms | `InflatedFuzz.yml` | ERROR |
| C3 LLM-overused words with real meanings | `ExcessVocabulary.yml`, `ContextualFuzz.yml`; 3+ per paragraph escalate via `SlopDensity.yml` | WARNING / ERROR |
| C4 AI connectors | `AIConnectors.yml` | WARNING |
| C5 Em-dash density | `EmDashDensity.yml` | WARNING |
| B Triplet adjectives | `TripletAdjectives.yml` | WARNING |
| D Microcopy, greetings, exclamations | `ObviousMicrocopy.yml`, `VagueMicrocopy.yml`, `GreetingHeadline.yml`, `Exclamation.yml` | ERROR / WARNING |
| A UI visuals, fonts, contrast, spacing, motion, emoji | `scripts/audit_ui.py` | ERROR / WARNING |
| B/D Rhythm, bold-lead, causal bullets, orphan metrics, slide titles | `scripts/audit_slides.py` | ERROR / WARNING |

<!-- vale on -->

---

## 3. Prose Cohesion & Argument Architecture

### 3.1 Gopen & Swan: Topic Position, Stress Position

- **Topic position (opening):** Link back to familiar/prior context.
- **Stress position (closing):** Place new findings, numbers, and emphasis at the end.
- **Keep subject and verb close.** Move long parenthetical clauses into separate sentences.
- **Use active verbs** instead of nominalizations (`analyze`, not `perform an analysis of`).

**Example (EN):**
- *Before:* "The proposed scheduler, which was evaluated on a 64-node cluster under workload mixes drawn from production traces, reduces tail latency by 41% relative to the default Linux scheduler."
- *After:* "We evaluated the scheduler on a 64-node cluster using production workload traces. Under these mixes, it cut p99 latency by 41% compared with the default Linux scheduler."

**Example (ID):**
- *Before:* "Pada penelitian ini, dengan menggunakan dataset CIC-IDS2017 yang terdiri dari 2,8 juta aliran jaringan dan telah melalui pra-pemrosesan, model LSTM mencapai akurasi 97,1%."
- *After:* "Setelah pra-pemrosesan, dataset CIC-IDS2017 memuat 2,8 juta aliran jaringan. Pada dataset ini, model LSTM mencapai akurasi 97,1%, unggul 3,7 poin dari baseline CNN."

### 3.2 Minto: SCQA & MECE

Use **SCQA** for executive summaries, abstracts, pitches, and talk openings:
- **Situation:** Stable fact accepted by the audience.
- **Complication:** Constraint or failure making the status quo untenable.
- **Question:** Implicit or explicit question raised by the complication.
- **Answer:** Core claim (answer-first for executives; end of opening act for academic talks).

Check **MECE** across supporting points: mutually exclusive (no overlap) and collectively exhaustive (no gap).

### 3.3 Toulmin Argument Structure

Every technical claim paragraph needs at least **Claim**, **Data**, **Warrant**, and **Qualifier** (plus **Backing** and **Rebuttal** where applicable):
*"ASCON-128 fits IoT message authentication on ESP32 (claim). Across 1,000 64-byte packets, mean overhead is 6.3 ms with SD 0.4 ms (data), staying well below the 50 ms operator latency budget (warrant). This holds at 240 MHz for payloads <= 256 bytes (qualifier); larger payloads remain untested (rebuttal)."*

---

## 4. 20-30% Pruning Protocol

1. Measure baseline word count: `python "$SKILL_DIR/scripts/audit_slides.py" --doc file.md`.
2. Strip sequentially:
   1. Opening sentences repeating the heading.
   2. Closing sentences summarizing what was just said.
   3. Stacked hedges ("might possibly tend to" -> single hedge or numerical bound).
   4. Nominalizations -> direct verbs.
   5. Filler phrases (`in order to` -> `to`, `due to the fact that` -> `because`, `merupakan suatu` -> `adalah`/delete, `dalam hal ini` -> delete).
   6. Unquantified intensifiers (`very`, `really`, `sangat`).
   7. Redundant second examples when the first suffices.
3. Re-measure. Target **20-30% reduction**. Below 20%, run pass 2 again. Above 40%, verify no metrics, conditions, or safety warnings were lost.

---

## 5. Rhythm & Variation

- Mix short 5-10 word sentences with 20-30 word analytical sentences (comfortable technical average: 15-22 words). Blocks of >= 5 identically sized sentences indicate machine pacing (`FLAT-RHYTHM`).
- Match paragraph length to one idea (1 sentence or 6 sentences as needed; `UNIFORM-PARAS` flags consecutive 3-5 sentence blocks).
- Reserve `**Bold Phrase**: explanation` lists for glossaries (`BOLD-LEAD` warns on 3+ consecutive items).
- Vary list lengths to match real data (`RULE-OF-THREE` warns when >= 60% of lists hit 3 items).

---

## 6. Numbers, Units & Comparators

- **KPI formula:** value + delta + baseline/comparator + period or threshold (`98.4%, +4.2 pts vs. Q3 2026; 95% SLA`).
- **Percentage points vs relative percent:** State which one (`94.2% -> 98.4%` is `+4.2 percentage points` or `+4.5% relative`).
- **Locale consistency:** English uses decimal point and comma thousands (`98.4`, `1,200`); Indonesian uses decimal comma and dot thousands (`98,4`, `1.200`). Follow publisher templates where required.
- **Precision:** Match measurement resolution (`97.12345%` on n=200 is false precision).
- **Statistics:** Always include `n`, spread (`SD`, `SE`, or `95% CI`), test statistic, `p`, and effect size (`04` §5).

---

## 7. Skeptic Reader Pass

Run after rendering in Stage 4 across every screen, slide, figure, or docs page:

1. **Adopt the skeptic role:** thesis examiner hunting methodology gaps, buyer comparing competing tabs, or journal reviewer reading only figures and captions.
2. **5-second test:** Look at the render for 5 seconds and write the single takeaway that lands. Must match Stage 1 `GOAL`.
3. **Re-read check:** Flag any sentence requiring two passes (distant verb, undefined acronym, ambiguous pronoun, unitless number).
4. **Ornament check:** State the concrete information carried by each visual element. Delete elements with no answer.
5. **AI-tell check:** Inspect for symptoms missed by linters (`00` §2 and `07` §5).
6. **Template swap check (`07` §7):** Swap the product or thesis title with a peer's. If the artifact still fits, sharpen domain nouns, world visual, and signature detail.
7. **Objection check (talks & arguments):** Write the 2-4 sharpest likely questions and point to the exact slide or paragraph answering each.

```text
SKEPTIC PASS - <artifact>
5s takeaway : "<sentence>" | matches GOAL: yes/no
Re-read     : <location> | <cause> | <fix>
Ornament/AI : <element> | <action>
Template    : <swapped name> | still fits: yes/no | <sharpened detail>
Objections  : <question> | answered at <location> / missing
```

---

## 8. References

Rule-by-rule sources and the strength of each link live in `evidence-map.md`. Journal metadata below was checked against OpenAlex on 2026-12-07. Titles are quoted as published, so the list sits inside `vale off`.

<!-- vale off -->

- Alley, M., & Neeley, K. A. (2005). Rethinking the design of presentation slides: A case for sentence headlines and visual evidence. *Technical Communication, 52*(4), 417-426.
- Cleveland, W. S., & McGill, R. (1984). Graphical perception: Theory, experimentation, and application to the development of graphical methods. *JASA, 79*(387), 531-554. https://doi.org/10.1080/01621459.1984.10478080
- Garner, J. K., & Alley, M. P. (2013). How the design of presentation slides affects audience comprehension: A case for the assertion-evidence approach. *IJEE, 29*(6), 1564-1579.
- Gopen, G. D., & Swan, J. A. (1990). The science of scientific writing. *American Scientist, 78*(6), 550-558.
- Kobak, D., González-Márquez, R., Horvát, E.-Á., & Lause, J. (2025). Delving into LLM-assisted writing in biomedical publications through excess vocabulary. *Science Advances*. https://doi.org/10.1126/sciadv.adt3813
- Liang, W., Izzo, Z., Zhang, Y., Lepp, H., et al. (2024). Monitoring AI-modified content at scale: A case study on the impact of ChatGPT on AI conference peer reviews. *ICML 2024*. https://doi.org/10.48550/arXiv.2403.07183
- Mayer, R. E. (2021). *Multimedia Learning* (3rd ed.). Cambridge University Press.
- Minto, B. (2009). *The Pyramid Principle* (3rd ed.). Pearson.
- Pernice, K. (2019). Text scanning patterns: Eyetracking evidence. Nielsen Norman Group.
- Pirolli, P., & Card, S. (1999). Information foraging. *Psychological Review, 106*(4), 643-675. https://doi.org/10.1037/0033-295X.106.4.643
- Procida, D. Diataxis: A systematic approach to technical documentation authoring. https://diataxis.fr
- Sun, E., Hou, Y., Wang, D., Zhang, Y., & Wang, N. X. R. (2021). D2S: Document-to-slide generation via query-based text summarization. *NAACL-HLT 2021*, 1405-1418. https://doi.org/10.18653/v1/2021.naacl-main.111
- Sweller, J. (1988). Cognitive load during problem solving: Effects on learning. *Cognitive Science, 12*(2), 257-285. https://doi.org/10.1207/s15516709cog1202_4
- Sweller, J., & Cooper, G. A. (1985). The use of worked examples as a substitute for problem solving in learning algebra. *Cognition and Instruction, 2*(1), 59-89. https://doi.org/10.1207/s1532690xci0201_3
- Toulmin, S. (1958). *The Uses of Argument*. Cambridge University Press.
- Tufte, E. R. (1983). *The Visual Display of Quantitative Information*. Graphics Press.

<!-- vale on -->
