---
name: n8n-workflow-build
description: >
  Build one Phase 3 teaching workflow (demo, solution or homework solution) on the
  instructor's personal n8n through the n8n connector, following the course
  conventions, then strip any credential not owned by the instructor. Also derives
  the student exercise starter from a validated solution. Used by
  /n8n-content-generator; can be called alone to rebuild one workflow with rework notes.
---

# n8n Workflow Build

## Inputs
Week number, day (`wed`/`thu`), kind (`demo` | `solution` | `homework-solution` | `exercise`),
the workflow's purpose from the checkpoint, the context bundle, and optional rework notes.

## Before any n8n call
1. If the `n8n-skills:*` plugin is available, invoke `n8n-skills:using-n8n-skills-official`, then
   `n8n-skills:n8n-workflow-lifecycle-official` and the topic skills the workflow touches. If it is not
   (a cloud Routine without the plugin), follow the n8n connector's own instructions and call
   `get_workflow_sdk_reference` / `get_workflow_best_practices` before writing any code.
2. `get_user_preferences`, then `get_instance_context`. Resolve the folder
   `Pora-Cohort7-Phase3-Automation` in the instructor's project with `search_folders`.
3. Read `.claude/skills/n8n-content-generator/references/workflow-conventions.md`.

## Build (demo / solution / homework solution)
1. **Plan from the curriculum text, not memory.** The *Live Demo* or *Student Practice* section is the
   spec. Reuse patterns the course has already taught (see conventions).
2. If the workflow already exists (resume or rework), `update_workflow`; otherwise
   `get_workflow_sdk_reference` → `get_workflow_best_practices` for the technique → `search_nodes` →
   `get_node_types` → write SDK code → `validate_workflow` → `create_workflow_from_code` in the folder,
   with a description and version name.
3. `update_workflow` → `setWorkflowSettings` `{timezone: "Africa/Lagos"}` when it has a schedule.
4. `get_workflow_details` and verify the `connections` object matches the plan (validation alone misses
   dropped wires).
5. **Credential hygiene.** n8n auto-attaches the most recently edited credential of each type, and on
   this instance that is another user's OpenRouter key. Removing and re-adding the node does **not**
   help — it was re-attached in the Week 1 pilot. Instead, for every node with a `credentials` block:
   - look up the credential's `homeProject.id` with `list_credentials`;
   - if it is not `INSTRUCTOR_N8N_PROJECT_ID` and an instructor-owned credential of the same type
     exists, pin that one with `update_workflow` → `setNodeCredential`;
   - if no instructor-owned credential of that type exists, leave it, record
     `workflows.<key>.foreign_credentials = [{"node":…,"type":…,"owner":…}]` in the checkpoint, and
     **block validation pass 2** for this workflow. Never describe it as stripped.
   Exports never carry credentials either way (`pipeline.py export` removes them).
6. Save the workflow details to `.pipeline-cache/n8n-week-NN-raw/<key>.json` (for export later) and set
   `workflows.<key> = {"status":"built","n8n_id":"…","name":"…"}` in the checkpoint.

## Exercise starter (from a validated solution)
1. Start from the solution's saved raw JSON.
2. Remove or blank exactly what the *Student Practice* asks students to build (a condition, a field
   value, a branch). Keep everything else working, so students start from something that runs.
3. Add a `notes` entry on the node(s) to change: `TODO: …` in one plain sentence.
4. Rename to `WNN Day · Exercise · …`, then export with `pipeline.py export` (see below). Exercise
   starters are not uploaded to n8n.

## Export
```bash
python .claude/skills/n8n-content-generator/scripts/pipeline.py export \
  .pipeline-cache/n8n-week-NN-raw/<key>.json <week path>/<day>/<folder>/<file>.json --name "<name>"
```
The command refuses to write a file that still carries a credential or a secret-shaped string.

## Never
- Activate or publish a teaching workflow.
- Use another user's credential, or any credential for a live call outside `/n8n-workflow-validate` pass 2.
- Leave a `Code` node where a native node does the job (students read these workflows).
