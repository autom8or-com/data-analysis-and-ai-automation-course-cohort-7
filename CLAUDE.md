# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repository is

A curriculum repository for PORA Academy Cohort 7 — a ~14-month data analysis and AI automation programme. There is no application code, build system, or test suite. All work here is curriculum content: markdown documents, lesson plans, and datasets.

## Repository architecture

```
curriculum/          ← one folder per phase; each has teaching-curriculum.md + session folders
datasets/            ← zip files per phase/group + README.md in each subfolder (raw CSVs excluded from git)
```

**Phases and their curriculum paths:**

| Phase | Path | Session length |
|---|---|---|
| 1 — Excel | `curriculum/phase-1-excel/` | 2 hrs |
| 2a — Python | `curriculum/phase-2a-python/` | 2 hrs |
| 2b — SQL | `curriculum/phase-2b-sql/` | 2 hrs |
| 2c — Capstone | `curriculum/phase-2c-capstone/` | 2 hrs |
| 3 — AI Automation | `curriculum/phase-3-ai-automation/` | 90 min |

## Session folder convention

Every phase (except 2c which has only a top-level curriculum file) uses this pattern:

```
weeks-NN-MM-teaching/
└── week-NN-topic-slug/
    ├── 01-wednesday/
    │   ├── lesson-plan.md
    │   ├── lecture-materials/   ← notebooks/ (Phase 2) or workflows/ (Phase 3)
    │   ├── exercises/
    │   └── solutions/
    └── 02-thursday/
        └── (same structure)
```

- Week folders: `week-01-topic-slug` — always zero-padded, always lowercase-hyphenated
- Day folders: `01-wednesday` before `02-thursday` — numeric prefix enforces sort order
- Empty leaf directories contain a `.gitkeep` file

## Teaching curriculum files

Each `teaching-curriculum.md` is the authoritative, fully detailed session plan. It contains verified expected outputs (formulas, query results, KPIs) run against the actual dataset before writing. The lesson-plan.md files in session folders are sparse instructor-facing templates that reference the teaching curriculum for full detail.

**Critical principle:** every formula, query result, chart value, or KPI stated in a teaching curriculum must be verified against the actual dataset. Never write an expected output from assumption.

## Phase-specific notes

**Phase 1 — Excel**
- Datasets are in zip files: `datasets/phase-1-excel/teaching/teaching-data.zip` (UCI Online Retail, 541,909 rows) and `datasets/phase-1-excel/projects/group-N-name/group-N-data.zip`
- Group 4 uses the same file as teaching; its folder contains only a README
- `Reviews.csv` (287 MB) is excluded from git entirely — must be downloaded from Kaggle; curriculum uses `Reviews_sample_50k.csv` only
- Additional resources (cheatsheets, PQ reference): `curriculum/phase-1-excel/resources/`

**Phase 2a — Python / Phase 2b — SQL**
- Both use the Olist dataset: `datasets/phase-2-python-sql/olist-data.zip` (11 CSVs; unzip and upload to shared Google Drive)
- SQL is taught via SQLite using the `%%sql` cell magic (jupysql) so students write raw SQL, not `pd.read_sql()` strings. The setup cell (`.claude/skills/sql-content-generator/assets/sql_setup.py`) is **Colab/local portable**: it auto-detects Colab (mount Drive + unzip the dataset) vs local, loads the 8 tables into a **file-based** SQLite DB — a file, not `:memory:`, because jupysql opens its own connection and an in-memory DB would be invisible to it — then loads the SQL magic with `autopandas = True` + connects via a connection URL string. On Colab it first `%pip install`s **jupysql**, because Colab's legacy **ipython-sql** can't connect by engine variable and crashes rendering results through `prettytable.__dict__[style]` (`KeyError`); jupysql fixes both. `autopandas = True` gives the self-check cells DataFrames for `.iloc`; never set `SqlMagic.style`. The validator drives paths via `OLIST_DATA_PATH` / `OLIST_DB_PATH` env vars.
- DeepSeek AI introduced at Week 4 in both phases; Weeks 1–3 are no-AI
- Key verified Olist stats are embedded throughout both curricula — do not alter them without re-running against the data

**Phase 2c — Capstone**
- Has only `teaching-curriculum.md` at top level; no per-session folder scaffold (4-week group project)
- All 4 groups use the same Olist dataset with different analytical focus
- Deliverable: Streamlit app deployed to Streamlit Community Cloud via GitHub

**Phase 3 — AI Automation**
- 8 weeks (v2.0, Nov 2026; replaced the 24-week/7-Module v1.0 — see git history), 90-minute sessions, 16 sessions. Avoid the word "phase" for internal parts of it, to prevent confusion with programme-level phase numbering
- **Naming: students see Module 1–8 and Lesson 1–16, never a week, weekday or date**, so a class can run at any pace. Module N is folder `week-NN`; Lesson 2N−1 is its `01-wednesday`, Lesson 2N its `02-thursday`. Workflow files are `l01-demo-….json`, workflow names `L01 · Demo · …`, n8n folders `Module 01`. Homework is "due on the date given to your class". Do **not** rename the internal keys the class bot, quiz writer, course site and publish workflows read: `weeks-01-08-teaching/`, `week-NN-…`, `01-wednesday`/`02-thursday`, `content/wNN_day.py`, `/wNN-day` links, `content/n8n-week-*` branches and the `# Week N: …` heading in each week's `teaching-curriculum.md`. Module 1 follows this; later modules change before each release
- Teaching case: Ready Delight Foods and Confectioneries (Nigerian peanut SME)
- Data lives in each student's own Google Sheets workbook (no NocoDB, no CSV files) — students build it in Week 1
- Week 1 opens with a credentials lab: Google OAuth via each student's **own** Google Cloud OAuth app, set up pre-course with `resources/google-oauth-setup-guide.md` (a shared unverified app is capped at 100 lifetime users; each app stays in Testing, so sign-ins expire every 7 days), a personal OpenRouter key (the LLM provider for the whole phase), and a personal Telegram bot
- Out of scope in v2.0: NocoDB, Streamlit, AI coding tools (v0/Cursor/Bolt), Instagram/Facebook/WhatsApp APIs
- `lecture-materials/` subfolder is `workflows/` (n8n JSON exports), not `notebooks/`
- Each session has `slides/deck.html`, built by `curriculum/phase-3-ai-automation/tools/slides/build.py` from `content/wNN_day.py` (actuarial-naija tokens; figures computed from `resources/ready-delight-workbook/` by `data.py` — never typed). The class presents from the Streamlit app `curriculum/phase-3-ai-automation/app/streamlit_app.py` (top nav: one menu per released week → Wednesday / Thursday); run it from the repo root so `.streamlit/config.toml` applies
- The **Setup deck** (before Lesson 1; the setup videos follow it slide by slide) is `tools/slides/content/setup.py`, built to `resources/setup/slides/deck.html` and shown at `/setup-slides`. It imports shared diagrams from `w01_wed.py`, so change those in one place
- After rebuilding any deck, run `python tools/slides/qa.py` (Playwright; `pip install -r tools/slides/requirements-qa.txt && python -m playwright install chromium`). It checks layout (desktop and phone), diagram geometry (via the `data-qa` and `data-legend` markers `draw.py` emits — keep them when adding shapes), lines through labels, legends matching their marks, text contrast, half-empty panels, fonts, navigation, print, that every ₦ figure exists in the reference workbook, and that every demo/exercise workflow file the app offers is named on a slide ("Import `…json`") while no solution file is; `--app URL` tests the running Streamlit app (frame size on five screens, buttons, icons, links; it refuses any Streamlit version other than the one pinned in `app/requirements.txt`, which is what the live site runs), `--shots DIR` writes one desktop and one phone PNG per slide. A deck is not done until it passes. CI re-runs it on every PR touching Phase 3 (`.github/workflows/phase3-slides-qa.yml`): secret scan of workflow JSON, deck rebuild must be byte-identical (never hand-edit `deck.html`), slide QA, app smoke test; slide screenshots are uploaded as the `phase3-qa` artifact

## Content visibility and progressive disclosure

This repo uses progressive disclosure — students only see content for the current week.
All `teaching-curriculum.md` files, project specs, future week folders, and most datasets
are gitignored and exist only on the instructor's local machine.

**What is currently live (visible to students):**
- `curriculum/phase-1-excel/weeks-01-06-teaching/week-01-data-import-and-navigation/` (exercises + demo only; solutions gitignored)
- `curriculum/phase-1-excel/resources/` (cheatsheets)
- `datasets/phase-1-excel/teaching/` (teaching-data.zip)

**To release a new week:** delete the week's line from `.gitignore`, add the two `solutions/` paths
back as explicit entries, then commit content and `.gitignore` together.

**Note:** `teaching-curriculum.md` files are gitignored — read them from disk, not via `git show`.
If a file appears missing, check `.gitignore` before assuming it doesn't exist.

## File dependencies

Before starting any content generation pipeline, verify these files exist on disk:
- `curriculum/phase-2a-python/teaching-curriculum.md` (gitignored — check disk, not git)
- `curriculum/phase-3-ai-automation/teaching-curriculum.md` (gitignored by the `.gitignore` in that folder; the current copy is in the instructor's private Phase 3 repo, on its newest week branch). The slides release workflow never publishes this file

If missing, stop and tell the user immediately. Do not infer or fabricate content.

> **Olist dataset**: The zip file lives at `datasets/phase-2-python-sql.zip` in the repo (checked into git, not gitignored). The validate skill extracts it to `/tmp/olist_data/` at runtime — no Google Drive download needed. Set `OLIST_DATA_PATH=/tmp/olist_data` or point to any pre-extracted folder to skip extraction.

## Phase 2a Python content pipeline

Content is generated by invoking `/python-content-generator N` (or just `/python-content-generator` to auto-detect the next unreleased week). This orchestrates four sub-skills:

1. `/python-week-context` — extracts the week's curriculum section + Olist stats into `.pipeline-cache/week-NN-context.json`
2. `/python-notebook-generate` — Opus 4.8 sub-agent generates one notebook; enforces the 8-section teaching structure
3. `/python-notebook-validate` — executes code cells, checks structure, writes validation report
4. `/python-week-publish` — updates .gitignore, commits, creates PR, uploads to Drive, sends Telegram

**Pipeline is automated** via the "Phase 2a Python — Weekly Content" Claude Routine (Tuesday 11:00 WAT). Configure at `claude.ai/code/routines` — use a **Schedule** trigger (no GitHub App required).

**PR review commands** (comment on the PR):
- `/approve` → `pr-commands.yml` squash-merges and deletes the branch (pure bash)
- `/rework [feedback]` → `pr-commands.yml` calls the "Content Rework" Claude Routine's **API trigger** endpoint, passing PR number, branch, and feedback as context; Claude runs on Anthropic cloud and pushes rework commits to the same branch
- `/reject [reason]` → `pr-commands.yml` closes the PR, deletes the branch, and sends a Telegram notification (pure bash)

**Command trigger contract (enforced by `pr-commands.yml`'s `gate` job).** Because these
commands are destructive and run with a privileged PAT, the workflow does not trust GitHub
to gate them. A comment fires a command **only if both** hold:
1. **Exact shape** — the command is the *first whitespace-delimited token of the first line*
   of the comment. Prose, headings, bullet lists, quoted replies, or any text that merely
   *mentions* a command (e.g. a list item `` - `/approve` — merge ``) does **not** match.
   This is what caused the PR #20 auto-merge incident and is now structurally impossible.
2. **Authorization** — the commenter is a human (not a `Bot` account) with `write`/`admin`
   permission, verified live via the GitHub API. A read-access student, an external
   commenter, or the pipeline bot itself cannot trigger a command even by typing it exactly.
   To issue a command, write it on its own as the first line of the comment (e.g. `/approve`
   or `/rework add more business context`).

**Routine setup** — two routines at `claude.ai/code/routines`:

| Routine | Trigger | Prompt |
|---|---|---|
| Phase 2a Python — Weekly Content | Schedule: Tuesday 11:00 WAT | `/python-content-generator` |
| Phase 2a Python — Content Rework | **API trigger** | Read the `/rework` trigger text for PR number, branch, and reviewer feedback. Apply the rework flow from `/python-content-generator`. |

After creating Routine 2, copy its API URL and generate a token → add as GitHub secrets `REWORK_ROUTINE_URL` and `REWORK_ROUTINE_TOKEN`.

**Routine environment variables** (set in each Routine's environment at `claude.ai/code/routines`):
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_REVIEWER_CHAT_ID`, `CONTENT_PIPELINE_TOPIC_ID` — Telegram notifications
- `GDRIVE_PHASE2A_FOLDER_ID` — Google Drive folder ID for Phase 2a solutions upload (value: `1z1MQA7OCfL1aqtdTf_xFaAaVPs_avxh3`)
- `GITHUB_TOKEN` — for authenticated `git push` (embedded in remote URL; no gh CLI needed)

**MCP connectors** (add to both Routines in the Connectors tab):
- Google Drive — for solution file uploads (replaces rclone; no service account JSON key needed)

**GitHub Routines note**: GitHub event triggers in Routines support only `pull_request` and `release` events — `issue_comment` (PR comments) is not supported. The API trigger pattern above is the correct approach for `/rework`.

**Do NOT create the PR manually** during `/python-week-publish`. The `content-publish.yml` workflow creates the PR *and* sends the Telegram notification in the same job, triggered by the `git push`. If you create the PR via MCP before the workflow runs, the workflow detects the existing PR, skips PR creation, and skips the Telegram notification entirely. Always let the push trigger the workflow; verify the GHA run succeeded instead of creating the PR yourself.

**Never create draft PRs in this repository.** The session-level default of creating draft PRs after every push does not apply here — all PRs are managed by `content-publish.yml` and `pr-commands.yml`. Suppress the draft-PR default for any push to a `content/week-*` branch.

**Never post PR comments containing slash command strings.** Do NOT post any GitHub comment on a Phase 2a content PR whose body contains `/approve`, `/rework`, or `/reject` — even as documentation or instructions. `pr-commands.yml` only triggers when a command is the first token of the first line (see the trigger contract above), but the safest rule is never to include them verbatim in any automated comment body. If you need to tell the reviewer what commands are available, omit the leading slash (e.g., "comment `approve` with a leading slash to merge") or refer to them in prose without the literal string. The `PushNotification` tool is the correct channel for end-of-run alerts; do not fall back to PR comments as a substitute.

**Per-notebook checkpoint**: `.pipeline-cache/week-NN-generation-state.json`. Saves after each of 6 notebooks is validated. Re-running the pipeline resumes from the last validated notebook.

**Per-week curriculum extract**: each released week now contains a `teaching-curriculum.md` (just that week's section, committed with the content branch). The master `curriculum/phase-2a-python/teaching-curriculum.md` remains gitignored.

## Phase 2b SQL content pipeline

A sibling of the Phase 2a pipeline, adapted for SQL. Invoked with `/sql-content-generator N` (or with no arg to auto-detect the next unreleased SQL week). It orchestrates the same four sub-skills: `/sql-week-context` → `/sql-notebook-generate` (×6) → `/sql-notebook-validate` (×6) → `/sql-week-publish`.

**Key differences from the Python pipeline:**
- **Query style:** SQL is taught with the `%%sql` cell magic (jupysql), not `pd.read_sql`. Every notebook's first code cell is `.claude/skills/sql-content-generator/assets/sql_setup.py` (file-based SQLite `/content/olist.db`, `%load_ext sql`, `autopandas=True`). Table/column/join reference: `.claude/skills/sql-content-generator/references/olist_schema.md`.
- **Self-checking exercises:** each question is three cells — a markdown prompt, a `%%sql qN <<` answer cell (blank in exercises, filled in solutions), and a locked plain-Python check cell whose `assert`s (seeded from the curriculum's verified values) print `✅ Qn correct`. The validator's stronger gate executes the **solutions** notebook and confirms every check-cell assertion passes.
- **Isolation:** SQL branches are `content/sql-week-NN-slug` (never `content/week-*`), and a separate workflow `.github/workflows/sql-content-publish.yml` (trigger `content/sql-week-*`) creates the PR + Telegram. The two pipelines never cross-fire.
- **Publish ordering (fixes a Phase 2a defect):** `/sql-week-publish` uploads solutions to Drive **and writes `.drive-solutions-url` before the git commit**, so the file is in the commit that triggers the workflow. The workflow never silently falls back to a generic parent-folder link — if the URL file is missing it sends an explicit `⚠ solutions link unavailable` warning instead of a wrong link. (In Phase 2a the URL file was written after the push, so Week 5's facilitator Telegram link pointed at the whole phase folder.)
- Checkpoint/context caches: `.pipeline-cache/sql-week-NN-generation-state.json` and `.pipeline-cache/sql-week-NN-context.json`. Validation needs `pip install jupysql` on top of the nbformat/nbconvert deps.

## Phase 3 n8n content pipeline

The third sibling, for Phase 3 (AI Automation). Invoked with `/n8n-content-generator N` (or no arg: the lowest week without both decks built). It orchestrates `/n8n-week-context` → `/n8n-workflow-build` + `/n8n-workflow-validate` (per workflow) → `/n8n-slides-build` (per day) → `/n8n-week-publish`. Mechanical steps live in one tested script: `.claude/skills/n8n-content-generator/scripts/pipeline.py` (`next-week`, `context`, `scaffold`, `checkpoint`, `pin`, `export`, `scan`, `check`).

**Key differences from the Python/SQL pipelines:**
- **Lecture materials are n8n workflows**, built through the n8n connector on the instructor's **personal** instance (folder `Pora-Cohort7-Phase3-Automation`) — never the student-facing PORA instance. After every create/update, credentials not owned by `INSTRUCTOR_N8N_PROJECT_ID` are stripped (n8n auto-attaches another user's OpenRouter key on this instance).
- **Validation pass 1** runs each workflow with pinned reference-workbook rows (`pipeline.py pin <Tab>`) and asserts node outputs against a spec (`pipeline.py check`); specs are computed from `data.py` and saved beside the gitignored solutions for the grader. **Pass 2** (live, real messages) runs only with `PHASE3_LIVE_RUN=1`, on a temporary copy, to the instructor's test inbox/bot/workbook named in `LIVE_TEST_*` / `LIVE_CRED_*`.
- **Slides** are content files gated by `qa.py` plus a screenshot review against `.claude/skills/n8n-content-generator/references/slide-design-rubric.md` (the instructor's Week 1 feedback).
- **Isolation:** branches are `content/n8n-week-NN-slug`; `.github/workflows/n8n-content-publish.yml` (trigger `content/n8n-week-*`) creates the PR titled `Phase 3 AI Automation — Week N: …` and the Telegram note; `phase3-slides-qa.yml` re-checks the PR. `pr-commands.yml` accepts that title prefix and names the right phase and generator in its messages. Same publish ordering as SQL: Drive upload + `.drive-solutions-url` before the commit.
- **Routine:** one cloud routine, "Phase 3 AI Automation — Weekly Content + Rework" (`trig_01DaZoHTmrUMm2Dz9W8e6JwT`, environment `pora-content-pipeline`, connectors n8n + Google Drive), has two triggers. Its **schedule** (`CRON_TZ=Africa/Lagos 0 11 * 1-11 2`: Tuesdays 11:00 Lagos, January–November, so the first run is 5 Jan 2027) builds the next unbuilt week. Its **API trigger** is what `pr-commands.yml` calls on `/rework` (`REWORK_ROUTINE_URL` / `REWORK_ROUTINE_TOKEN` hold its URL and token): it reworks `content/n8n-week-*` branches only and refuses Python/SQL branches. A malformed API payload stops the run; it never falls through to building a week. The Phase 2a rework routine is disabled and kept as a backup. `next-week` reads `main`, so merge each week's PR before the next Tuesday or the routine rebuilds that week.
- Checkpoint/context caches: `.pipeline-cache/n8n-week-NN-generation-state.json`, `n8n-week-NN-context.json`, `n8n-week-NN-specs/`, `n8n-week-NN-runs/`. Programme week offset: `PHASE_3_WEEK_OFFSET` (default 28: Python 8, SQL 16, + 2b 8 + 2c 4).

## Interruption recovery

For the Phase 2a pipeline: re-run `/python-content-generator N` with the same week number. The pipeline reads `.pipeline-cache/week-NN-generation-state.json` and skips already-validated notebooks.

To force full regeneration: delete `.pipeline-cache/week-NN-generation-state.json` first.

For other long-running pipelines: write progress to `.pipeline-cache/` after each significant step. Read on resume and skip completed steps.

## Extending the curriculum

When scaffolding new session folders, follow the Python script pattern used in earlier sessions (create directories, write `.gitkeep` in empty leaf dirs, write pre-filled `lesson-plan.md`). Do not create folders manually one by one.

When writing new curriculum content, read the existing `teaching-curriculum.md` for the relevant phase first to match tone, formatting, and verification standard before adding or modifying sessions.

