---
name: n8n-slides-build
description: >
  Write one Phase 3 session deck as a content file (tools/slides/content/wNN_day.py),
  build it, and gate it with qa.py (Playwright layout, diagram geometry, fonts,
  navigation, print, sourced figures) plus a screenshot review against the design
  rubric distilled from the instructor's feedback. Used by /n8n-content-generator;
  can be called alone to rebuild a deck with rework notes.
---

# n8n Slides Build

Paths below are relative to `curriculum/phase-3-ai-automation/tools/slides/`.

## Read first
- `content/w01_wed.py` and `content/w01_thu.py` — the reference decks (structure, tone, diagram types).
- `deck.py` (`aside()`, slide kinds `cover` / `figure`) and `draw.py` (`Canvas`: `node`, `zone`, `path`,
  `label`, `chip`, `pin`, `rect`, `legend`). Keep using these helpers: they emit the `data-qa` roles
  `qa.py` checks. A raw `<rect>` / `<text>` you add yourself is invisible to those checks.
- `.claude/skills/n8n-content-generator/references/slide-design-rubric.md`.
- The context bundle, the validated workflows and their specs (expected results come from the specs).

## Write `content/wNN_<day>.py`
- `META` (title, brand, session, source, sections) and `SLIDES` (10–12 slides), following the rubric's
  session order. Figures: import from `data` and compute — never type a number.
- One meaningful diagram per figure slide (rubric §2). Draw at 1:1 in a `Canvas(…, 780, 440)` beside a
  takeaway column, or `1160 × 440` full width.
- The demo's flow slide and the exercise slide must match the **validated** workflows (node names,
  item counts, branches). Expected-result slides quote the spec values.
- **Name each downloadable file where students use it** (rubric §7): the demo slide's first step is
  "Import `wNN-day-demo-….json`", and the exercise slide's first step, or its lede on a full-width
  slide, is "Import `wNN-day-exercise-….json`". Never name a solution file. `qa.py` enforces both.
- `build.py` finds the file automatically from its name and the week folder.

## Build and gate (loop, max 3 attempts)
```bash
python build.py wNN_<day>
python qa.py wNN_<day> --shots ../../../../.pipeline-cache/n8n-week-NN-shots
```
1. **qa.py must exit 0.** Fix every error it prints (overflow, overlaps, labels across boxes, clipped
   figures, unsourced ₦ figures). Warnings (2-line headlines) are allowed but should be rare.
2. **Screenshot review:** open each PNG and check it against the rubric. Record one line per slide:
   pass, or what is wrong. Fix and rebuild anything that fails §2 (meaningless diagram) or §3
   (half-empty frame).
3. Update the checkpoint: `slides.<day> = {"status":"qa_pass","attempts":K,"slides":N}`; after 3
   attempts without passing, `needs_human_review` with the remaining issues.

## Never
- Edit `deck.html` by hand — CI rebuilds from the content file and fails on any difference.
- Copy the actuarial-naija logo or wordmark; use the tokens only.
