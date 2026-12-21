---
name: n8n-workflow-validate
description: >
  Validate one Phase 3 teaching workflow on the instructor's personal n8n. Pass 1
  runs it with pinned reference-workbook rows (no credentials, no side effects) and
  asserts node outputs against a spec of expected values computed from the workbook.
  Pass 2, only when PHASE3_LIVE_RUN=1, runs a temporary copy live to the
  instructor's test inbox, bot and workbook. Writes the spec and the result into the
  checkpoint; returns rework notes on failure. Used by /n8n-content-generator.
---

# n8n Workflow Validate

## Pass 1 — pinned reference data (always)

1. **Write the spec first**, at `.pipeline-cache/n8n-week-NN-specs/<key>.json`:
   ```json
   {"workflow": "<name>", "pinned": {"Read Products tab": "Products"},
    "checks": [
      {"node": "Combine lines into one item", "items": 1, "field": "line", "length": 3,
       "contains": ["Roasted Groundnut 500g"], "excludes": ["Party Pack Mix"]},
      {"node": "Email low-stock report", "ran": true},
      {"node": "Email all-healthy note", "ran": false}
    ]}
   ```
   Every expected value is computed from the workbook — run Python against
   `curriculum/phase-3-ai-automation/tools/slides/data.py` and paste the computed result; never type
   a number from memory. Include at least one **trap** check where the curriculum names one (e.g.
   a product that must be excluded). For workflows with branches, write a second spec with altered
   pinned rows that drives the other branch (e.g. all stock healthy).
2. **Pin data:** trigger node → a small timestamp item; each Sheets read → 
   `python .claude/skills/n8n-content-generator/scripts/pipeline.py pin <Tab>`; every credentialed or
   sending node (Gmail, Telegram, OpenRouter model, HTTP) → a minimal success item. Run the
   `n8n-workflow-lifecycle-official` skill's testing guidance first. Do not run a test where an unpinned
   node has a side effect (Code writing files, Execute Command, sub-workflows that send) — pin it.
3. `test_workflow` with that pin data → `get_workflow_execution` with `includeData: true` and
   `nodeNames` set to **every node named in the spec, including the `"ran": false` ones** (a node you
   did not ask for is absent either way, so a `ran: false` check on it would pass vacuously) → save the
   result to `.pipeline-cache/n8n-week-NN-runs/<key>-<executionId>.json`.
4. Assert:
   ```bash
   python .claude/skills/n8n-content-generator/scripts/pipeline.py check \
     .pipeline-cache/n8n-week-NN-runs/<key>-<id>.json .pipeline-cache/n8n-week-NN-specs/<key>.json
   ```
5. Result:
   - **pass** → checkpoint `workflows.<key>.validation = {"pass1":"pass","execution":"<id>","spec":"<path>"}`;
     copy the spec next to the solution (`<day>/solutions/specs/<key>.json`, gitignored) so the grader
     can reuse it.
   - **fail** → return `rework_notes`: each FAIL line from `check`, plus what the node actually
     produced. The orchestrator rebuilds (max 2 attempts).

## Pass 2 — live run (only when `PHASE3_LIVE_RUN=1`)

Real messages are sent and OpenRouter credit is spent, so the guard rails are strict:
1. Duplicate the workflow as `LIVE TEST · <name>` (create from the same code) in the same folder.
2. Replace placeholders with `LIVE_TEST_GMAIL`, `LIVE_TEST_TELEGRAM_CHAT_ID` and the
   `LIVE_TEST_SHEET_URL` workbook; attach only the credentials named in `LIVE_CRED_OPENROUTER`,
   `LIVE_CRED_TELEGRAM`, `LIVE_CRED_SHEETS`, `LIVE_CRED_GMAIL`. If any is missing, skip pass 2 and say so.
3. `execute_workflow` (manual mode) → read the execution → it must be `success` and the nodes the spec
   names must have run.
4. `archive_workflow` on the copy. Record `validation.pass2 = {"status":…,"execution":…}`.
Never run pass 2 against a student, a customer address or the student-facing PORA instance.

## Report
Return `pass` / `fail`, the execution id(s), and rework notes. Never mark a workflow validated on a
run whose checks you did not execute.
