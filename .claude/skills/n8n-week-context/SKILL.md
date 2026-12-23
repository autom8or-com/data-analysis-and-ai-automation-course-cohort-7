---
name: n8n-week-context
description: >
  Extract one week of the Phase 3 (AI Automation) curriculum into a structured
  context bundle for the n8n content pipeline: both sessions' objectives, content,
  live demo, student practice, questions and homework, plus the reference-workbook
  facts every figure must come from. Writes .pipeline-cache/n8n-week-NN-context.json
  and the per-week teaching-curriculum.md extract. Used by /n8n-content-generator;
  can be run alone to inspect a week before building it.
---

# n8n Week Context

## Run
```bash
python .claude/skills/n8n-content-generator/scripts/pipeline.py context N
python .claude/skills/n8n-content-generator/scripts/pipeline.py checkpoint set N context true
```

## What the bundle holds
- `topic_name`, `week_slug`, `branch_name`, `week_path`
- `sessions.wed` / `sessions.thu`: `title`, `objectives`, `homework`, and `sections` — the raw markdown of
  *Learning Objectives*, *Content*, *Live Demo*, *Student Practice*, *Wednesday Practice Questions* and
  *Homework*, exactly as written in `teaching-curriculum.md`
- `workbook`: tab row counts and columns, the low-stock products and the total stock value — computed
  by `tools/slides/data.py`, never typed

## After running, read it and decide
1. **Workflow list** — one demo per session (from *Live Demo*) and one solution per session (from
   *Student Practice*); Thursday homework solutions where the homework is precise enough to test.
   Write the list into the checkpoint: `workflows.<key> = {"status":"pending","day":"wed","kind":"demo","purpose":"…"}`.
2. **Data needs** — which workbook tabs each workflow reads. If a session needs a tab the reference
   workbook doesn't have yet (Leads, Content_Library, Run_Log, Delivery_Zones, Feedback, Agent_Log),
   add a deterministic seed CSV to `resources/ready-delight-workbook/`, update its README, and extend
   `data.py` — **in the same commit**, so every later figure stays sourced.
3. **Out-of-scope signals** — Week 6 builds n8n **Agents** (first-class, not workflows): plan those
   with the `n8n-skills:n8n-agents-official` skill and note that they export differently. Weeks 7–8
   are capstone sessions: mostly slides; flag any session with nothing to build.

## Checks
- If the week heading is missing, stop and report — never invent a week.
- If a session has no *Live Demo*, flag it in the checkpoint rather than inventing one.
