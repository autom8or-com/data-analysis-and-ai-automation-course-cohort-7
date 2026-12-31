# Module 01 — Lesson 2: The Workbook + First Real Workflows
## Phase 3 AI Automation | PORA Academy Cohort 7

**Duration:** 90 minutes
**Module:** 01 of 8
**Lesson:** 2 of 16
**Full detail:** `curriculum/phase-3-ai-automation/teaching-curriculum.md` → Week 1 (Module 1), Session 2

---

## Pre-Session Checklist

- [ ] Instructor's own Ready Delight workbook built from `curriculum/phase-3-ai-automation/resources/ready-delight-workbook/` (one CSV per tab)
- [ ] Slides: `slides/deck.html` (or the Phase 3 Streamlit app → Module 1 → Lesson 2)
- [ ] Demo workflow imported: `lecture-materials/workflows/l02-demo-morning-stock-report.json`, pointed at the workbook
- [ ] Starter ready to share: `exercises/l02-exercise-low-stock-report-starter.json`
- [ ] Homework text ready (slide 10)

---

## Learning Objectives

By the end of this session, students will be able to:

1. Build the Ready Delight workbook as a relational dataset in Google Sheets
2. Read, filter, transform and aggregate Sheet data in n8n
3. Schedule a workflow in Lagos time and send one formatted email

---

## Session Plan

| Time | Activity | Slides | Notes |
|---|---|---|---|
| 0:00 – 0:02 | Reconnect Google credentials | — | Weekly ritual: before the first lesson of every week |
| 0:02 – 0:22 | Build the workbook | 1–3 | Data model (ER) → the stock data the exercise must find |
| 0:22 – 0:52 | Read and transform + demo | 4–6 | Expressions on one row → item counts through the demo → expected email |
| 0:52 – 1:22 | Exercise: low-stock report | 7–8 | Two-run flowchart, then the text-comparison trap |
| 1:22 – 1:30 | Timezone + quota habits, homework | 9–10 | |

---

## Workflows

| File | Purpose | On n8n (instructor) |
|---|---|---|
| `lecture-materials/workflows/l02-demo-morning-stock-report.json` | Live demo: Sheets → Edit Fields → Aggregate → Gmail | `L02 · Demo · Email morning stock report` |
| `exercises/l02-exercise-low-stock-report-starter.json` | Starter = demo copy with a TODO note | — |
| `solutions/w01-thu-solution-low-stock-report.json` | Instructor-only (gitignored) | `L02 · Solution · Email low-stock report` |

After import: pick your workbook in **Read Products tab**, attach Google Sheets and Gmail credentials, and replace `YOUR_GMAIL_ADDRESS`.

---

## Expected Results (verified against the reference workbook)

Checked in Python against `Products.csv`, and in n8n test runs with the same rows pinned (16 Nov 2026):

**Demo — morning stock report**
- 10 product rows → 1 email item with 10 lines
- Largest line: Smooth Peanut Butter 350g, 40 × ₦3,500 = ₦140,000
- Sum of the 10 line values: ₦611,400

**Exercise — low-stock report**
- 3 products below reorder level: PRD-002 (12 / 15), PRD-004 (9 / 15), PRD-007 (18 / 20)
- PRD-010 has the lowest stock (7) but is above its reorder level (5). It must **not** appear
- With every stock above reorder level, only the "✅ All stock healthy" branch runs (confirmed in a test run)
- If the Filter compares the cells as text instead of numbers, it flags only PRD-002 and PRD-007 and silently misses PRD-004 ("9" sorts after "15"). Slide 8 shows this; computed from `Products.csv`

**Not yet verified live:** reading a real Google Sheet and sending through Gmail. Needs the instructor's Google credentials on n8n.

---

## Homework 1 (due on the date given to your class)

1. Complete the workbook: Products ≥10, Customers ≥20, Orders ≥15 with Order_Items, Suppliers ≥5, Inventory_Log ≥10
2. Daily 8 AM email: yesterday's orders and total revenue
3. Low-stock Telegram alert
4. Weekly Monday summary: top 3 products by quantity sold last week (join Order_Items to Products)
5. GitHub repo `ready-delight-automation` with each workflow's JSON and a README with one screenshot per workflow

Homework solutions are not built yet.
