---
name: n8n-content-generator
description: >
  Generate one complete week of Phase 3 (AI Automation) content — n8n workflows
  (demo, exercise starter, solution) built and tested on the instructor's
  personal n8n through the n8n connector, two slide decks built from content
  files and checked by Playwright (qa.py), lesson plans, and publishing to a
  content/n8n-week-* branch whose push opens the PR and sends the Telegram note.
  Orchestrates /n8n-week-context → /n8n-workflow-build → /n8n-workflow-validate
  → /n8n-slides-build → /n8n-week-publish, with a resumable checkpoint.
  Triggered by the "Phase 3 AI Automation — Weekly Content" Claude Routine
  (Tuesday 11:00 WAT) or invoked manually with a week number argument.
---

# n8n Content Generator — Orchestrator (Phase 3)

Builds one week of Phase 3 content end to end. Sibling of `/python-content-generator` and
`/sql-content-generator`, adapted for n8n: the lecture materials are **workflows**, not notebooks,
and every session has a **slide deck** presented from the Streamlit app.

All mechanical steps go through one script (run from the repo root):
`python .claude/skills/n8n-content-generator/scripts/pipeline.py <command>` — see its docstring.

## Quick start

```
/n8n-content-generator 2      # build Week 2
/n8n-content-generator        # auto-detect: lowest week without both decks built
```

## Non-negotiables (read before every run)

1. **Numbers come from the reference workbook.** Every figure on a slide and every expected value
   in a validation spec is computed by `curriculum/phase-3-ai-automation/tools/slides/data.py` from
   `resources/ready-delight-workbook/`. Never type a figure. `qa.py` fails any ₦ figure it cannot trace.
2. **Build and test only on the instructor's personal n8n**, in the folder
   `Pora-Cohort7-Phase3-Automation`. Never on the PORA student instance. Never import student work.
3. **Credentials:** n8n auto-attaches the most recently edited credential of a type — on this instance
   that has picked **another user's** OpenRouter key, and removing/re-adding the node does not stop it.
   After every create/update, pin an instructor-owned credential (`INSTRUCTOR_N8N_PROJECT_ID`) with
   `setNodeCredential`; where none exists, record the foreign attachment and block the live run
   (`/n8n-workflow-build` step 5). Exports never carry credentials (`pipeline.py export` refuses).
4. **No live side effects without the live-run switch.** Validation pass 1 pins every credentialed node.
   Pass 2 (real email, Telegram, OpenRouter spend) runs only when `PHASE3_LIVE_RUN=1`, only to the
   instructor's test inbox, test bot and test workbook (see `/n8n-workflow-validate`).
5. **A deck is not done until `qa.py` passes** and its screenshots pass the design self-review
   (`references/slide-design-rubric.md`).
6. **Publishing rules from CLAUDE.md apply unchanged:** never create the PR yourself (the push does),
   never open draft PRs, never write the review commands (approve / rework / reject with a leading
   slash) in any automated comment, and Claude never merges.
7. Use the n8n skills (`n8n-skills:*`) before any n8n tool call when the plugin is installed. A cloud
   Routine only has it if the plugin is added to the repo's Claude settings; otherwise follow the n8n
   connector's own instructions (SDK reference and best practices before writing code).

## Workflow

### Step 0 — Week number
No argument → `pipeline.py next-week`. With an argument, use it (1–8). Weeks 7–8 are mostly capstone
sessions: build what the curriculum asks for and mark slides-only sessions in the checkpoint.

### Step 1 — Checkpoint
`pipeline.py checkpoint init N` (no-op if it exists). If `pipeline_status = in_progress`, print what is
done and **resume at the first item not finished** — never restart from Step 0. The checkpoint
(`.pipeline-cache/n8n-week-NN-generation-state.json`) is the source of truth; update it after every
state change with `pipeline.py checkpoint set N <dotted.key> <json>`.

### Step 2 — Branch
```bash
git checkout main && git pull origin main
git checkout -b content/n8n-<week-slug> 2>/dev/null || git checkout content/n8n-<week-slug>
```
Branch names are `content/n8n-week-NN-<slug>` — never `content/week-*` (Python) or
`content/sql-week-*` (SQL); each pipeline's workflows listen only on their own prefix.

### Step 3 — Context
Call `/n8n-week-context N` → `.pipeline-cache/n8n-week-NN-context.json` + the per-week
`teaching-curriculum.md` extract in the week folder. Then `pipeline.py scaffold N`.

### Step 4 — Workflows (per day: demo, solution, exercise starter)
For each session in the context bundle, in order wed → thu:
1. `/n8n-workflow-build` the **demo** (from *Live Demo*) and the **solution** (from *Student Practice*).
2. `/n8n-workflow-validate` each one. Pass → export. Fail → rework with the validator's notes;
   after **2 failed attempts** mark `needs_human_review`, write `NEEDS_HUMAN_REVIEW.md` in the week
   folder, and continue with the rest (never abort the run).
3. Derive the **exercise starter** from the validated solution (blank the parts the student builds,
   add a TODO note on the node) and export it.
Thursday's homework workflows are built as **solutions only** (gitignored; the grader reuses them
and their specs) when the curriculum describes them precisely enough; otherwise skip and note it.

**Do not stop between workflows.** Only write output when every workflow is validated or flagged.

### Step 5 — Slides
`/n8n-slides-build` for wed and thu. Up to **3 attempts** per deck; then `needs_human_review`.

### Step 6 — Lesson plans
Write `lesson-plan.md` for each day (format: the Week 1 lesson plans). Slide numbers must match the
built decks; expected results must come from the validation specs that passed.

### Step 7 — Publish
`/n8n-week-publish N`. Then set `pipeline_status = complete` and print the summary:
workflows (validated / flagged), decks (QA pass, attempts), live run (done / skipped), branch, and
"PR + Telegram are created by n8n-content-publish.yml from the push".

## Rework flow (from the Content Rework Routine)

The `/rework` trigger text carries the PR number, branch and reviewer feedback. If the branch starts
with `content/n8n-week-`:
1. `git checkout <branch>`; read the checkpoint for that week.
2. Map the feedback to targets: workflows (by name/day), slides (by slide title or number), lesson plans.
3. Rebuild only those targets through the same skills (validate / qa still gate them).
4. Commit `Rework: <summary>` and push to the same branch. The PR updates itself.
5. Comment on the PR with a one-line summary of what changed — **no command strings in the comment.**

## Prerequisites

| Need | Where |
|---|---|
| `curriculum/phase-3-ai-automation/teaching-curriculum.md` | on disk, not in this public repo: copy it from the instructor's private Phase 3 repo. If it is missing, stop and say so |
| n8n connector to the **personal** instance | Routine → Connectors |
| Google Drive connector (solutions upload) | Routine → Connectors |
| `INSTRUCTOR_N8N_PROJECT_ID` | Routine env — the instructor's personal project id |
| `GDRIVE_PHASE3_FOLDER_ID` | Routine env — Drive parent for Phase 3 solutions |
| `GITHUB_TOKEN` | Routine env — authenticated `git push` |
| `PHASE3_LIVE_RUN`, `LIVE_TEST_GMAIL`, `LIVE_TEST_TELEGRAM_CHAT_ID`, `LIVE_TEST_SHEET_URL`, `LIVE_CRED_*` | Routine env — only to enable validation pass 2 |
| Python + `pip install -r curriculum/phase-3-ai-automation/tools/slides/requirements-qa.txt -r curriculum/phase-3-ai-automation/app/requirements.txt` and `python -m playwright install --with-deps chromium` | Routine setup step |

## References
- `references/workflow-conventions.md` — naming, folder, placeholders, credentials, settings, export.
- `references/slide-design-rubric.md` — the design rules distilled from the instructor's Week 1 feedback.
- `scripts/pipeline.py` — context, scaffold, checkpoint, pin data, export, secret scan, run checks.
