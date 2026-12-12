# 05 · Learning Modules, Playbooks, SOPs & Technical Documentation

Read after `00` for educational or operational artifacts: LMS modules, training workshops, SOPs, incident playbooks, READMEs, and system docs. For the Word or PDF file around them (page setup, styles, captions, naskah dinas formats), read `09`.

## Contents

1. Diataxis: one page, one intent
2. Page templates per Diataxis type
3. Worked examples and fading
4. Callouts and safety warnings
5. SOPs and incident playbooks
6. README architecture
7. LMS modules and training units
8. Code examples
9. Verification and checklist

---

## 1. Diataxis: One Page, One Intent

| Type | Reader Intent | Format | Voice | Prohibited |
|---|---|---|---|---|
| **Tutorial** | Learn by doing (beginner) | Numbered steps toward a visible artifact | "We will create...", "Run..." | Deep theory, alternate branches, full config tables |
| **How-To** | Solve a specific task (experienced) | Numbered steps from start state to goal | "To rotate the API key..." | Concept essays, history intros |
| **Reference** | Look up exact facts | Tables, parameter specs, schemas | Neutral, terse, complete | Step tutorials, opinions |
| **Explanation** | Understand design rationale | Prose, trade-off tables, diagrams | "Why...", "Trade-off..." | Step-by-step commands |

Label each page directly below its heading (`> Page type: How-To · Time: 10 min · Prerequisites: admin access`) and link deep theory out to an Explanation page.

## 2. Page Templates

```markdown
<!-- Tutorial -->
# <Concrete artifact the reader builds>
> Page type: Tutorial · Time: <min> · Prerequisites: <tool, version>

By the end of this tutorial you will have <working artifact you can run>.

## 1. <Verb + Object>
<command>
Expected output: <exact visible result>

## Verify Result
<check that everything works>
```

```markdown
<!-- How-To -->
# <Verb + Object: "Rotate API Keys Without Downtime">
> Page type: How-To · Audience: <role> · Prerequisites: <access, version>

1. <One concrete action per step.>
   Result: <observable outcome>

**On failure:** <symptom> -> <cause> -> <fix>
**Rollback:** <steps to restore prior state>
```

```markdown
<!-- Reference -->
# <Component / CLI / Config Name>
> Page type: Reference · Version: <x.y>

| Parameter | Type | Default | Range | Description |
|---|---|---|---|---|
```

```markdown
<!-- Explanation -->
# <Concept or decision: "Why the Gateway Verifies Tags Before Forwarding">
> Page type: Explanation

<Problem> -> <Options considered> -> <Decision> -> <Trade-offs and boundaries>
```

## 3. Worked Examples & Fading

Follow Sweller & Cooper (1985) and Renkl & Atkinson (2003) for procedural training:
1. **Annotated worked example:** Complete realistic problem showing *why* behind each step, not just *what*.
2. **Faded example:** Parallel problem with final step(s) left for the learner.
3. **Independent exercise:** Fresh scenario.
4. **Answer key with failure modes:** Explain why wrong paths fail and how to recognize them.

## 4. Callouts & Warnings

| Level | When | Required Content |
|---|---|---|
| Note | Helpful side context | One sentence |
| Warning | Risk of broken config or failed run | Real consequence + prevention |
| Danger | Data loss, security exposure, cost, legal impact | Real consequence + prevention + recovery |

<!-- vale off -->
- Bad: `⚠️ Be careful running this command!`
- Good: `**Danger:** DROP TABLE users deletes 12,000 accounts with no confirmation and no undo. Run pg_dump -t users > users.sql first.`
<!-- vale on -->

Cap callouts at <= 1 per reading screen (unless multiple Danger notices apply).

## 5. SOPs & Playbooks

```markdown
# SOP <id>: <Verb + Object>
> Owner: <role> · Version: <x> · Effective: <date> · Review by: <date>

**Purpose:** <one-sentence outcome>
**Trigger:** <event starting this SOP>
**Prerequisites:** <access, tools, inputs>

| Step | Action | Role | Expected Evidence | Escalation / Fallback |
|---|---|---|---|---|
| 1 | <one action> | <role> | <verifiable proof> | <next path> |

**Rollback:** <restore steps>
**Audit log:** <where actions and timestamps are recorded>
```

Incident playbooks add severity tiers, role-based escalation contacts (never personal contact leaks), phase SLAs, and stakeholder message templates.

## 6. README Structure

1. **Name + 1-sentence value proposition** (what it does, for whom; zero hype words).
2. **Proof / visual preview** (only if visual/CLI output demonstrates immediate value).
3. **Copy-paste Quickstart** (< 5 min to working output, showing expected terminal/rendered output).
4. **Common workflows** (2-5 concrete examples).
5. **Configuration / CLI Reference** table.
6. **Troubleshooting** (`symptom -> cause -> fix`).
7. **License, upstream credits, and contributing.**

## 7. LMS & Training Modules

- Measurable learning objectives with observable Bloom verbs (`configure`, `calculate`, `compare`, `diagnose`; avoid `understand` or `know`).
- **Focused delivery view (`01` §4.0):** Keep each learning screen locked to one goal and only the components needed for it. A PPT/slide material screen displays the material viewer, explanation text, and prev/next navigation only; route course KPIs, badges, and multi-module summaries to the overview dashboard.
- 2-3 prerequisite check items linking back to foundations.
- Segment into 5-15 minute single-objective units; pre-teach key terms before procedures.
- End every unit with retrieval practice (generation, not recognition) + annotated answer keys.

## 8. Code Examples

- Complete and runnable as printed; specify runtime and library versions.
- Show expected output immediately below the command block.
- Mark placeholders clearly (`<API_KEY>`); never commit real tokens or private host paths.
- Label shell differences (`PowerShell` vs `bash`).

## 9. Verification & Checklist

```bash
vale --config "$SKILL_DIR/config/.vale.ini" docs/
python "$SKILL_DIR/scripts/audit_slides.py" --doc docs/*.md
```

Checklist:
- [ ] Every page declares one Diataxis type; no theory detours inside How-To steps.
- [ ] Each delivery screen serves one goal and includes only required elements (`01` §4.0).
- [ ] Every step contains one action + observable outcome.
- [ ] Worked examples precede exercises; faded steps included for tutorials.
- [ ] Callouts state concrete consequences; <= 1 per screen.
- [ ] Code examples tested in a clean shell with expected output shown.
- [ ] Passes Vale and `audit_slides.py --doc` with 0 errors; Skeptic Pass completed (`00` §7).
