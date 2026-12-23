---
name: n8n-week-publish
description: >
  Publish one built Phase 3 week: secret-scan the exports, remove .gitkeep
  placeholders, keep solutions gitignored and upload them (with their validation
  specs) to Google Drive, write .drive-solutions-url BEFORE committing, then commit
  and push content/n8n-week-*. The push triggers n8n-content-publish.yml, which
  opens the PR and sends the Telegram note; phase3-slides-qa.yml re-checks the
  decks on the PR. Idempotent via the checkpoint. Used by /n8n-content-generator.
---

# n8n Week Publish

Run every step in one go (P1 → P7). Read the checkpoint first; skip steps already `true` in
`publishing`. Week path: `curriculum/phase-3-ai-automation/weeks-01-08-teaching/<week-slug>`.

## Prerequisite
Every workflow is `validated` or `needs_human_review`, and both decks are `qa_pass` or
`needs_human_review`. Lesson plans written.

### P1 — Solutions stay private
Ensure `.gitignore` has both lines (add if missing):
```
<week path>/01-wednesday/solutions/
<week path>/02-thursday/solutions/
```
Phase 3 week folders are never whole-folder ignored: they exist only on the content branch until the
PR merges, and merging is the release. → `publishing.gitignore_updated = true`

### P2 — Clean placeholders and scan
```bash
find <week path> -name .gitkeep -not -path '*/solutions/*' -delete
python .claude/skills/n8n-content-generator/scripts/pipeline.py scan <week path>
```
The scan must pass. → `publishing.gitkeep_removed = true`

### P3 — Rebuild check
```bash
cd curriculum/phase-3-ai-automation/tools/slides && python build.py && python qa.py --app http://localhost:8601
```
Both must pass on the committed content files (CI will fail the PR otherwise). Start the app as in
`/n8n-slides-build`; if it cannot run here, drop `--app` and say so in the summary.

### P4 — Drive upload and `.drive-solutions-url` (BEFORE the commit)
Same ordering contract as the SQL pipeline: the push triggers the workflow that reads
`<week path>/.drive-solutions-url`, so the file must be in the commit.
1. Find or create the Drive folder `Phase 3 AI Automation` (its id is `GDRIVE_PHASE3_FOLDER_ID`), then
   `Week NN - <Topic>`, then `wednesday-solutions` and `thursday-solutions`.
2. Upload every solution JSON and every spec under `solutions/specs/` (mime `application/json`,
   no conversion).
3. Write the week folder URL to `<week path>/.drive-solutions-url`.
If Drive is unavailable, do **not** write the file (the workflow then warns instead of linking).
→ `publishing.drive_uploaded = true`, `publishing.drive_url_written = true`

### P5 — Commit and push
```bash
git config user.email "pipeline@pora.academy"
git config user.name "PORA Content Pipeline"
git add <week path>/ .gitignore curriculum/phase-3-ai-automation/tools/slides/content/ \
        curriculum/phase-3-ai-automation/resources/
git status --porcelain <week path>/.drive-solutions-url   # must be staged when P4 wrote it
git commit -m "Phase 3 AI Automation — Week N: <Topic>

Workflows validated on the personal n8n with pinned reference data; decks pass qa.py.
Solutions and validation specs on Google Drive.
Branch: content/n8n-<week-slug>"
git remote set-url origin "https://x-access-token:${GITHUB_TOKEN}@github.com/autom8or-com/data-analysis-and-ai-automation-course-cohort-7.git"
git push -u origin "content/n8n-<week-slug>"
```
→ `publishing.git_committed = true`, `publishing.git_pushed = true`

### P6 — PR and Telegram (GitHub Actions)
`n8n-content-publish.yml` opens the PR titled `Phase 3 AI Automation — Week N: <Topic>` and notifies
the reviewer group. **Never create the PR yourself**, never as a draft, never comment command strings.
→ `publishing.pr_created = "handled_by_gha"`, `publishing.telegram_sent = "handled_by_gha"`

### P7 — Summary
Branch, workflows (validated / flagged), decks (QA, attempts), live run (done / skipped), Drive folder,
and: "PR + Telegram from n8n-content-publish.yml; phase3-slides-qa.yml re-checks the decks on the PR."

## Errors
- Push rejected (branch exists): `git push --force-with-lease` on the content branch only.
- PR missing after a minute: check the `n8n-content-publish.yml` run; re-trigger with an empty commit.
- Re-running this skill resumes from the first step not marked done.
