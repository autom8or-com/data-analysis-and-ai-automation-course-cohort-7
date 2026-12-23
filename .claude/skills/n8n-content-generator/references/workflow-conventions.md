# Phase 3 workflow conventions

Established in the Week 1 pilot (workflows `W01 …` in the n8n folder `Pora-Cohort7-Phase3-Automation`).

## Names
- Workflow: `WNN Day · Kind · Verb-first purpose` — e.g. `W02 Wed · Demo · Route orders by customer type`.
  Kind is `Demo`, `Solution`, `Exercise` or `Homework solution`.
- Nodes are named for what they do in this workflow: `Read Products tab`, `Email the stock report`,
  `Keep products below reorder level` — never `Gmail1`, `Set`, `If`.
- Every workflow gets a 1–2 sentence `description` that says what it does and why it exists in the
  session (the teaching point).

## Settings
- `timezone`: `Africa/Lagos` on every workflow with a schedule.
- `executionOrder`: `v1`.
- Teaching workflows stay **inactive** (never published) on the personal instance.

## Placeholders (students replace them; validation pins around them)
| Placeholder | Meaning |
|---|---|
| `YOUR_GMAIL_ADDRESS` | the student's own Gmail |
| `YOUR_TELEGRAM_CHAT_ID` | from the Week 1 chat-ID exercise |
| Sheets document `mode: list`, `value: ""`, `cachedResultName: "Ready Delight Workbook"` | the student picks their workbook |
| Sheet by `mode: name` with the tab name (`Products`, `Orders`, …) | matches the workbook tabs exactly |

## Credentials
- Build with `newCredential('<Service> – my …')` labels; n8n will still auto-attach a stored one.
- **After every create/update:** read the workflow, and for any node whose credential is not owned by
  the instructor's project, remove it (replace the node without credentials). Report what was removed.
- Never use a credential for a live run unless it is named in the `LIVE_CRED_*` environment variables.

## The workbook is the database
- Tabs and columns are exactly those of `resources/ready-delight-workbook/*.csv` (see `data.COLUMNS`).
- Read a tab once per run; join and filter inside n8n. Never a Sheets call per item in a loop.
- Compare numbers as numbers (`Number(...)` or a Number-type condition) — the Week 1 text-comparison
  trap silently drops PRD-004.

## Patterns the course has already taught (reuse, don't reinvent)
- Read → shape (Edit Fields) → **Aggregate** → notify. One message, not one per item.
- An empty Filter result needs **Always Output Data** + an IF with an explicit "nothing to report" branch.
- Human approval before anything customer-facing (Telegram *Send and Wait*), from Week 2 on.
- An error workflow attached from Week 2 on.

## Export
`python .claude/skills/n8n-content-generator/scripts/pipeline.py export RAW OUT --name NAME`
- `RAW` is the saved output of `get_workflow_details` (or a bare workflow).
- Strips credentials and pin data, keeps `executionOrder`/`timezone`, refuses to write anything that
  looks like a secret.
- Paths: demo → `<day>/lecture-materials/workflows/wNN-<day>-demo-<slug>.json`,
  exercise → `<day>/exercises/wNN-<day>-exercise-<slug>.json`,
  solution → `<day>/solutions/wNN-<day>-solution-<slug>.json` (gitignored; Drive only).
