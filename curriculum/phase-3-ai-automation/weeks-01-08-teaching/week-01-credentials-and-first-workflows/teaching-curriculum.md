# Week 1: Credentials, the Workbook & First Workflows


### Lesson 1: Business Brief + Credentials Lab

**Learning Objectives:**
- Identify Ready Delight's highest-value automation opportunities
- Understand what a credential is, how OAuth differs from an API key, and who can see what
- Connect Google, OpenRouter and Telegram credentials in n8n and prove each one works

**Content:**
1. **Ready Delight Business Brief** (15 min)
   - Current state: the CEO does everything by hand — buying, prepping, packaging, marketing, selling
   - Pain points: no customer list, no order visibility, no follow-up, stock-outs discovered too late
   - Automation opportunities ranked by impact: orders → follow-up → inventory → content → reporting
   - The 8-module map: each module automates one more part of the business

2. **n8n Tour** (15 min)
   - Workflows, nodes, triggers; the canvas; executions history
   - Why n8n over a Python script: runs 24/7 on a server, visual, schedulable, built-in connectors and retries
   - Data between nodes is a list of JSON items — same idea as a list of Python dicts

3. **Credentials: Concepts** (15 min)
   - **API key**: a password for a program. Whoever holds it can spend your money. Never paste it into a node field, a Sheet, a screenshot or GitHub.
   - **OAuth**: you sign in and grant a specific permission ("read and write your Sheets"); the app gets a token, never your password
   - **The n8n credential manager**: secrets are stored encrypted and referenced by nodes. Exported workflow JSON contains the credential *name*, not the secret — safe to commit.
   - **Who can see what on our shared instance**: your credentials are private to your account, but the instance owner (the instructor) has administrative access. On a client's system, the client owns the instance.
   - **Scopes and least privilege**: grant only what the workflow needs
   - **Spend limits**: set a credit limit on every paid key

4. **Credentials Lab** (40 min) — every student, live, one at a time:
   - **Google (OAuth2) — check, don't build** (first 10 min): students set up their own Google OAuth app before class (pre-course guide). Walk the five steps on screen — project → enable APIs → consent screen in Testing with yourself as test user → web OAuth client with n8n's OAuth Redirect URL → paste Client ID and secret into n8n, Sign in with Google. Then everyone opens their Sheets and Gmail credentials and confirms **Account connected**. Anyone stuck pairs with a finished neighbour using the guide's error table; most fixes are `redirect_uri_mismatch` (redirect URL not pasted exactly) or "Access blocked" (forgot to add themselves as a test user).
     - *Instructor note:* each student's client lives in **their own** Google Cloud project, so there is no test-user list for the instructor to manage, no 100-user cap, and no Google quota shared across the cohort. One OAuth client serves all of a student's Google credentials (Sheets, Gmail, and later Drive and Docs).
     - *Instructor note:* each app stays in **Testing** publishing status, so Google sign-ins **expire after 7 days**. Students reconnect Google credentials before their first lesson of every week (1 minute).
     - *Instructor note:* publish the PORA n8n **root domain** to students before course setup — they add it under **Branding → Authorized domains**.
   - **OpenRouter (API key)**: create a key in the OpenRouter dashboard → set a credit limit on the key → add as an OpenRouter credential in n8n
   - **Telegram (bot token)**: open @BotFather → `/newbot` → copy the token → add as a Telegram credential. One bot per student — a bot can only deliver messages to one webhook.
   - **Folders first (5 min)**: before importing anything, each student creates a course folder `Pora-Cohort7-Phase3-Automation` in their Personal space, a `Module 01` folder inside it (one more folder as each module starts) and a `Shared` folder for workflows every module reuses, like their bot. They import today's files inside `Module 01`. Every workflow name follows **Lesson · Role · What it does** (e.g. `L01 · Exercise · Find my Telegram chat ID`; role is Demo, Exercise or Homework), so students name their homework the same way. Already imported? Workflow ⋯ menu → Move.
     - *Instructor note:* show the same layout on your own n8n: `Module 01` to `Module 07` folders plus a shared folder for the bot, homework and quiz workflows.
   - **Proof-of-life workflow**: Manual Trigger → OpenRouter (via Basic LLM Chain: "Say hello to Ready Delight in Pidgin") → Telegram (send result to yourself) → Gmail (send same text to yourself)

**Live Demo:**
- Create all four credential types from scratch
- Show what an exported workflow JSON contains (credential name + id, no secret)
- Show a revoked OpenRouter key failing, then fixed by updating the credential once — every node using it recovers

**Student Practice:**
- Complete the credentials lab and the proof-of-life workflow
- Find your Telegram chat ID from the Telegram Trigger's test output and save it in a note
- Put today's workflows in your `Module 01` folder, inside your course folder

**Lesson 1 Practice Questions:**
1. A classmate posts a screenshot of their node with an API key visible. What do they do now, in order?
2. Why does the Google consent screen ask about Sheets and Gmail separately?
3. Where would a workflow's secrets end up if you typed the key into an HTTP Request header field instead of using a credential?

---

### Lesson 2: Building the Workbook + First Real Workflows

**Learning Objectives:**
- Build the Ready Delight workbook as a relational dataset in Google Sheets
- Read, filter, transform and write Sheet data with n8n
- Schedule a workflow and send a formatted email

**Content:**
1. **Weekly ritual: reconnect Google credentials** (2 min, before the first lesson of every week — demonstrated today)

2. **The Workbook as a Database** (20 min)
   - Create the six tabs and headers from the table above
   - Students know VLOOKUP and SQL JOINs — in n8n the "join" is done by reading two tabs and matching IDs (Merge node, or a lookup in a Code node)
   - Seed data: 10 products (Ready Delight peanut varieties, ₦ pricing), 5 suppliers

3. **Reading and Transforming** (30 min)
   - Google Sheets node: Get Row(s) with a filter (e.g. `stock_on_hand` < `reorder_level`)
   - Inspecting items in the output panel; table vs JSON view
   - Edit Fields (Set) node and expressions: `{{ $json.unit_price * 1.075 }}`, `{{ $now.toFormat('dd LLL yyyy') }}`
   - Naira formatting: `{{ '₦' + Number($json.total).toLocaleString('en-NG') }}`
   - Aggregate node: many rows → one item (for a single email)

4. **Writing and Scheduling** (30 min)
   - Google Sheets: Append Row vs Append or Update Row (match on the ID column)
   - Schedule Trigger: daily at 8:00 (Africa/Lagos time zone — set in workflow settings)
   - Gmail node: HTML email body built from aggregated items
   - Activate the workflow; read the executions list

5. **Quota-friendly habits** (8 min)
   - Read a tab once, process in n8n, write back in bulk — never one Sheets call per row inside a loop when one call will do (Google limits reads per minute per project and per user; a per-row loop hits that limit fast)

**Live Demo:**
- Daily "Morning Stock Report": Schedule → Sheets (Products) → Set (format) → Aggregate → Gmail

**Student Practice:**
- Change the report to list only products below reorder level, with a "✅ All stock healthy" message when none are

**Homework 1 (due on the date given to your class):**
- Complete the workbook: Products (≥10), Customers (≥20, Lagos zones, Nigerian phone numbers), Orders (≥15) with Order_Items, Suppliers (≥5), Inventory_Log (≥10)
- Build 3 workflows:
  1. Daily 8 AM email: yesterday's orders and total revenue
  2. Low-stock Telegram alert (products below `reorder_level`)
  3. Weekly Monday summary: top 3 products by quantity sold last week (join Order_Items to Products by `product_id`)
- Create a GitHub repo `ready-delight-automation`; commit each workflow's exported JSON + a README with one screenshot per workflow
- Submit: repo link + workbook link (shared view-only with the instructor)

---
