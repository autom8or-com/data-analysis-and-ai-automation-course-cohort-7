# Module 01 — Lesson 1: Business Brief + Credentials Lab
## Phase 3 AI Automation | PORA Academy Cohort 7

**Duration:** 90 minutes
**Module:** 01 of 8
**Lesson:** 1 of 16
**Full detail:** `curriculum/phase-3-ai-automation/teaching-curriculum.md` → Week 1 (Module 1), Session 1

---

## Pre-Session Checklist

- [ ] Students received during setup, a week before Lesson 1: the PORA n8n address (<https://pora.aiautom8or.com>) and the setup guide (<https://learn.aiautom8or.com/credentials-setup>)
- [ ] Every student has accepted the n8n invite, set up their own Google OAuth app (Sheets + Gmail credentials say **Account connected**) and topped up OpenRouter with $10 (below $10 the free models stop at 50 requests a day)
- [ ] Ask in the cohort chat the day before: who is stuck on Google setup? Pair each with a finished classmate for the lab's first 10 minutes
- [ ] Your own OAuth app connected on the PORA instance, for the live demo
- [ ] Instructor fallback OpenRouter key ready, with a low credit limit
- [ ] Everyone's credentials follow the naming rule: **Credential name - Student's full name** (e.g. `Gmail - Ada Obi`)
- [ ] Slides: <https://learn.aiautom8or.com> → Module 1 → Lesson 1 (or `slides/deck.html` offline)
- [ ] Your own n8n shows the folder layout students copy: `Pora-Cohort7-Phase3-Automation` → `Module 01` (today's workflows inside), later modules' folders and a shared folder
- [ ] Demo workflow imported: `lecture-materials/workflows/l01-demo-proof-of-life.json`
- [ ] Exercise file ready to share: `exercises/l01-exercise-find-chat-id.json`

---

## Learning Objectives

By the end of this session, students will be able to:

1. Name Ready Delight's highest-value automation opportunities
2. Explain the difference between an API key, an OAuth grant and a bot token, and who can see each
3. Explain what their own Google OAuth app is, and which two values cross between Google Cloud and n8n
4. Connect Google, OpenRouter and Telegram credentials in n8n and prove they work
5. Organise their n8n workflows: one course folder, a folder per module, a shared folder, and names that give lesson, role and job

---

## Session Plan

| Time | Activity | Slides | Notes |
|---|---|---|---|
| 0:00 – 0:15 | Ready Delight business brief | 1–2 | The CEO hub: which module takes each job off the CEO |
| 0:15 – 0:30 | n8n tour | 3 | Five pins: trigger, node, sub-node, credential slot, items |
| 0:30 – 0:45 | Credentials concepts | 4–7 | Blast-radius matrix → your own OAuth app (two lanes) → OAuth sequence → where secrets live |
| 0:45 – 0:55 | Google check (not build) | 5, 12 | Everyone confirms **Account connected**; stuck students pair up, using the guide's error table and the triage tree |
| 0:55 – 1:00 | Folders first | 8 | Everyone creates the course folder, `Module 01` and a shared folder, then imports today's files into `Module 01` |
| 1:00 – 1:25 | OpenRouter + Telegram + proof of life | 9–11 | Trace slide shows which hop fails for which credential |
| 1:25 – 1:30 | Practice + exit check | 13 | Triage tree (slide 12) stays on screen during the lab if people are stuck |

---

## Workflows

| File | Purpose | On n8n (instructor) |
|---|---|---|
| `lecture-materials/workflows/l01-demo-proof-of-life.json` | Live demo: LLM greeting → Telegram → Gmail | `L01 · Demo · Send proof-of-life greeting` (in `Module 01`) |
| `exercises/l01-exercise-find-chat-id.json` | Student starter: Telegram trigger + empty fields | — |
| `solutions/w01-wed-solution-find-chat-id.json` | Instructor-only (gitignored) | `L01 · Solution · Find my Telegram chat ID` |

Students import each file inside their `Module 01` folder (Create workflow → ⋯ Import from File); the names already follow the pattern **Lesson · Role · What it does**. All exported JSON has credentials stripped. After import, attach credentials to every node that needs one, and replace `YOUR_TELEGRAM_CHAT_ID` / `YOUR_GMAIL_ADDRESS`.

---

## Expected Results (verified)

- Proof of life: a Telegram message beginning "✅ Proof of life" and an email titled "Ready Delight – proof of life"
- Chat ID exercise: `chat_id` and `first_name` fields; logic confirmed in an n8n test run with a pinned Telegram update
- Exported JSON contains no credential block

**Not yet verified live:** the proof-of-life run against real OpenRouter, Telegram and Gmail. Needs the instructor's own OpenRouter and Google credentials on n8n.

---

## Homework

None today. Lesson 2 sets the homework for this module.
