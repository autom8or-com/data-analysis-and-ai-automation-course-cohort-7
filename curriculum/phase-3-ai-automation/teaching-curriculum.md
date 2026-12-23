# AI Automation for Business Operations
## From Data Analyst to Automation Builder: Automate Ready Delight Foods in 8 Weeks

### Course Overview

**Duration:** 8 weeks (16 sessions, Wed + Thu)
- **Learning:** Weeks 1–6 (12 sessions)
- **Integration + Capstone:** Weeks 7–8 (4 sessions)

**Format:**
- **Live Sessions:** 90 minutes, twice weekly (Wednesday & Thursday)
- **Wednesday:** Live build → Practice → Q&A
- **Thursday:** Continuation + Homework assignment (1-week deadline)
- **Mid-Course Demo:** recorded 5-minute walkthrough, due end of Week 4
- **Final Capstone Presentations:** Week 8 Thursday

**Teaching Case:** Ready Delight Foods and Confectioneries (Nigerian peanut startup)

**Student Profile:**
- Completed Excel (Phase 1) + Python & SQL (Phase 2a/2b) + Streamlit Capstone (Phase 2c) at PORA Academy
- Familiar with: spreadsheets and lookups, pandas, SQL JOINs, relational data models, JSON-like dicts/lists, GitHub
- Ground zero in: n8n, credentials/OAuth, LLM APIs, business automation

**Infrastructure:**
- **n8n** (self-hosted on the instructor's Coolify instance; one account per student)
- **Google Sheets** — each student's own Ready Delight workbook is their database. Students already know Excel; there is no separate database to learn.
- **Google sign-in** through each student's **own** Google Cloud OAuth app (set up before Week 1 — see `resources/google-oauth-setup-guide.md`). An unverified app with Gmail/Sheets scopes is capped at 100 users for its whole life, so one shared course app cannot serve a cohort; one app per student never hits the cap
- **OpenRouter** — one API key per student, giving access to DeepSeek, GPT, Claude, Gemini and free models through a single n8n credential
- **Telegram** (one bot per student) and **Gmail** for notifications and messaging

**What changed from the 24-week draft (v1.0):**
- NocoDB and the data-infrastructure module removed — Google Sheets replaces it
- Credentials setup is now the opening lesson instead of an aside
- Streamlit dashboards removed (covered in Phase 2c); Sheets charts + emailed summaries instead
- AI coding tools (v0.dev, Cursor, Bolt.new) removed; the customer order form is built with n8n's own Form Trigger
- Instagram/Facebook/WhatsApp Business APIs removed (Meta app review stalls cohorts); Telegram + Gmail carry messaging
- Social analytics, A/B testing, loyalty, production planning, QC, predictive analytics, RAG, scaling and handoff planning removed
- AI agents taught with n8n's native **Agents** (built-in Telegram channel, memory, guardrails) rather than a hand-wired AI Agent node workflow
- Four whole-session demo days replaced by one recorded mid-course demo + final capstone presentations

---

## Pre-Course Checklist (send one week before Week 1)

Students must complete these **before** Session 1. Payment problems and missing access are the most common reasons a lab stalls.

1. **Accept the PORA n8n invite** email and set your n8n password.
2. **Create your own Google OAuth app** (about 25 minutes, free) by following `resources/google-oauth-setup-guide.md`, and connect your Google Sheets and Gmail credentials in PORA n8n. Arrive with **Account connected**, or a screenshot of the exact error.
3. **Create an OpenRouter account** and add **$10 of credit** (not $5).
   - $10 is the threshold that matters: an account that has bought at least $10 can make 1,000 free-model requests a day instead of 50, and failed attempts count against that cap. Below $10, a few retries while debugging use up the day. The credit itself also pays for cheap paid models, which are more reliable than free ones.
   - Naira cards often fail on USD charges because of bank FX limits. Use a dollar card (virtual or domiciliary) or OpenRouter's crypto option, and top up **before** the course, not during the lab.
   - Anyone who cannot pay in time tells the instructor; they use the instructor's capped fallback key until sorted.
4. **Install Telegram** on your phone and create an account.
5. Have a Google account with Drive space for a few small files (all files are created in **your** Drive, not the instructor's).

---

## Ready Delight Workbook (the course database)

Every student builds this Google Sheet in Week 1 and extends it throughout. One tab = one table; row 1 is the header row; every table has an ID column.

| Tab | Columns |
|---|---|
| **Products** | product_id, name, category, unit_price, unit_cost, stock_on_hand, reorder_level, supplier_id, description |
| **Customers** | customer_id, name, phone, email, telegram_chat_id, customer_type (individual / shop / wholesaler), lagos_zone, source, created_at |
| **Orders** | order_id, customer_id, order_date, status (new / confirmed / packed / out_for_delivery / delivered / cancelled), payment_status (unpaid / paid), subtotal, discount, delivery_fee, total, invoice_url |
| **Order_Items** | item_id, order_id, product_id, quantity, unit_price, line_total |
| **Suppliers** | supplier_id, name, contact_name, phone, email, products_supplied, lead_time_days |
| **Inventory_Log** | log_id, product_id, change, reason (sale / restock / adjustment), reference_id, logged_at |

Added later in the course: **Run_Log** and **Content_Library** tabs (Week 2), **Leads** (Week 3), **Delivery_Zones** and **Dashboard** (Week 4), **Feedback** and a `reorder_pending` column on Products (Week 5), **Agent_Log** (Week 6: logged_at, source, tool, inputs, result).

**Rules students follow from day one:**
- IDs are generated by workflows, never typed by hand after seeding (e.g. `ORD-{{ $now.toFormat('yyyyMMddHHmmss') }}`)
- A "link" between tabs is just a matching ID — the same idea as a SQL foreign key, but nothing enforces it, so workflows must check it
- Never rename a header column once a workflow uses it — the Google Sheets node matches on header names

---

# Week 1: Credentials, the Workbook & First Workflows

### Session 1 (Wed): Business Brief + Credentials Lab

**Learning Objectives:**
- Identify Ready Delight's highest-value automation opportunities
- Understand what a credential is, how OAuth differs from an API key, and who can see what
- Connect Google, OpenRouter and Telegram credentials in n8n and prove each one works

**Content:**
1. **Ready Delight Business Brief** (15 min)
   - Current state: the CEO does everything by hand — buying, prepping, packaging, marketing, selling
   - Pain points: no customer list, no order visibility, no follow-up, stock-outs discovered too late
   - Automation opportunities ranked by impact: orders → follow-up → inventory → content → reporting
   - The 8-week map: each week automates one more part of the business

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
     - *Instructor note:* each app stays in **Testing** publishing status, so Google sign-ins **expire after 7 days**. Students reconnect Google credentials at the start of each Wednesday session (1 minute).
     - *Instructor note:* PORA n8n is `https://pora.aiautom8or.com`; students add its root domain `aiautom8or.com` under **Branding → Authorized domains**.
   - **OpenRouter (API key)**: create a key in the OpenRouter dashboard → set a credit limit on the key → add as an OpenRouter credential in n8n
   - **Telegram (bot token)**: open @BotFather → `/newbot` → copy the token → add as a Telegram credential. One bot per student — a bot can only deliver messages to one webhook.
   - **Naming rule (every credential, all course)**: `Credential name - Student's full name`, e.g. `Google Sheets - Ada Obi`. The instance is shared and the owner sees every credential, so the name is how you find a student's when helping them
   - **Proof-of-life workflow**: Manual Trigger → OpenRouter (via Basic LLM Chain: "Say hello to Ready Delight in Pidgin") → Telegram (send result to yourself) → Gmail (send same text to yourself)

**Live Demo:**
- Create all four credential types from scratch
- Show what an exported workflow JSON contains (credential name + id, no secret)
- Show a revoked OpenRouter key failing, then fixed by updating the credential once — every node using it recovers

**Student Practice:**
- Complete the credentials lab and the proof-of-life workflow
- Find your Telegram chat ID from the Telegram Trigger's test output and save it in a note

**Wednesday Practice Questions:**
1. A classmate posts a screenshot of their node with an API key visible. What do they do now, in order?
2. Why does the Google consent screen ask about Sheets and Gmail separately?
3. Where would a workflow's secrets end up if you typed the key into an HTTP Request header field instead of using a credential?

---

### Session 2 (Thu): Building the Workbook + First Real Workflows

**Learning Objectives:**
- Build the Ready Delight workbook as a relational dataset in Google Sheets
- Read, filter, transform and write Sheet data with n8n
- Schedule a workflow and send a formatted email

**Content:**
1. **Weekly ritual: reconnect Google credentials** (2 min, every Wednesday from Week 2 — demonstrated today)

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

**Homework (1 week):**
- Complete the workbook: Products (≥10), Customers (≥20, Lagos zones, Nigerian phone numbers), Orders (≥15) with Order_Items, Suppliers (≥5), Inventory_Log (≥10)
- Build 3 workflows:
  1. Daily 8 AM email: yesterday's orders and total revenue
  2. Low-stock Telegram alert (products below `reorder_level`)
  3. Weekly Monday summary: top 3 products by quantity sold last week (join Order_Items to Products by `product_id`)
- Create a GitHub repo `ready-delight-automation`; commit each workflow's exported JSON + a README with one screenshot per workflow
- Submit: repo link + workbook link (shared view-only with the instructor)

---

# Week 2: Workflow Essentials + AI Content

### Session 3 (Wed): Logic, Loops & Error Handling

**Learning Objectives:**
- Route data with IF and Switch; combine streams with Merge
- Process items in batches and understand how n8n loops by default
- Build an error workflow so failures are reported, not silent

**Content:**
1. **Branching** (20 min)
   - IF node: paid vs unpaid orders
   - Switch node: route by `customer_type` (individual / shop / wholesaler)
   - Merge node: combine Orders and Customers by `customer_id` (like a SQL JOIN — which join type does each Merge mode match?)

2. **Items and Loops** (20 min)
   - n8n runs every node once per item automatically — most "loops" need no Loop node
   - Loop Over Items (batches) for rate-limited APIs; Wait node between batches
   - Deduplicating: Remove Duplicates node

3. **Error Handling** (40 min)
   - Node settings: Retry On Fail (tries + wait), Continue On Fail / error output branch
   - **Error workflow**: Error Trigger → Telegram ("❌ {{ $json.workflow.name }} failed at {{ $json.execution.lastNodeExecuted }}: {{ $json.execution.error.message }}") → Sheets append to **Run_Log**
   - Set it as the error workflow in each workflow's settings
   - Run_Log tab: run_id, workflow, status, message, logged_at

4. **Breaking things on purpose** (10 min)
   - Rename a header column, run the stock report, watch the alert arrive; fix it

**Live Demo:**
- Orders + Customers merge → Switch by customer type → different Telegram message per segment
- Error workflow wired to all Week 1 workflows

**Student Practice:**
- Attach the error workflow to all three homework workflows and trigger one failure deliberately

**Wednesday Practice Questions:**
1. Which Merge mode behaves like a LEFT JOIN?
2. When should a node "Continue On Fail" rather than stop the workflow?
3. Why is a silent failure worse than a loud one for a small business?

---

### Session 4 (Thu): AI Content Generation with OpenRouter

**Learning Objectives:**
- Call an LLM from n8n through OpenRouter and choose a model sensibly
- Write prompts that use real Sheet data and produce on-brand output
- Put a human approval step in front of anything customer-facing

**Content:**
1. **LLMs for Business Content** (15 min)
   - What LLMs do well (drafting, rewriting, classifying) and badly (facts they weren't given, arithmetic)
   - **Choosing a model on OpenRouter**: free models for practice (daily request caps); a low-cost DeepSeek chat model as the course default; larger models only when quality demands it
   - Reading the cost per million tokens; checking spend in the OpenRouter activity page
   - Students used DeepSeek in Phase 2 — same model family, now called from a workflow

2. **Basic LLM Chain + OpenRouter Chat Model** (25 min)
   - Basic LLM Chain node with an OpenRouter Chat Model sub-node
   - Prompt built from Sheet columns:
     ```
     You write social media posts for Ready Delight Foods, a Lagos peanut brand.

     Product: {{ $json.name }}
     Category: {{ $json.category }}
     Price: ₦{{ $json.unit_price }}

     Write one Instagram caption:
     - Warm, Lagos audience, light Pidgin is fine
     - Max 60 words, 2 emojis, 3 hashtags
     - End with: "Order: send us a message"
     - Do not invent health claims or prices
     ```
   - Temperature: lower for consistency, higher for variety

3. **Human-in-the-Loop Approval** (35 min)
   - Workflow: Schedule → Sheets (pick today's product) → LLM Chain (caption) → **Telegram: Send and Wait for Response** (Approve / Reject buttons) → IF approved → append to **Content_Library** (content_id, product_id, caption, model, status, approved_at)
   - Rejected drafts are logged too — useful for improving the prompt
   - Why approval matters: an LLM can produce something off-brand or wrong; a person signs off before anything public

4. **Cost and safety check** (15 min)
   - Count runs × tokens × price → monthly cost for the CEO in ₦
   - What to do if a key leaks: revoke on OpenRouter, update the n8n credential, check activity

**Live Demo:**
- Full caption pipeline with Telegram approval, approved and rejected paths

**Student Practice:**
- Generate captions for 5 products with two different models; record cost and your quality judgement in Content_Library

**Homework (1 week):**
- Daily content workflow: rotates through the product catalogue, generates a caption, waits for your Telegram approval, logs to Content_Library
- Add a weekly "content pack" email to the CEO: all captions approved this week
- Attach the error workflow to both
- Commit JSON + README update; note your OpenRouter spend for the week

---

# Week 3: Marketing — Leads & Follow-Up

### Session 5 (Wed): Lead Capture & AI Lead Scoring

**Learning Objectives:**
- Collect leads with an n8n Form Trigger and store them in the workbook
- Use an LLM to classify and score leads with structured output
- Respond to new leads instantly

**Content:**
1. **Lead Capture with n8n Forms** (25 min)
   - Form Trigger node: name, phone, email, Lagos zone, "What are you interested in?", "Buying for: home / shop / events"
   - Form validation (required fields, email format)
   - Sharing the production form URL vs the test URL
   - **Leads** tab: lead_id, name, phone, email, lagos_zone, interest, buyer_type, score, segment, status, created_at

2. **AI Lead Scoring** (35 min)
   - LLM Chain with **Structured Output Parser**: return
     ```json
     {"segment": "retail | wholesale | event", "score": 1-10, "reason": "..."}
     ```
   - Why structured output: a downstream IF node can't read a paragraph
   - Guard rails: if parsing fails, default to segment "retail", score 5, and flag for review

3. **Instant Response** (30 min)
   - Gmail: personalised welcome email by segment (wholesale gets the bulk price list)
   - Telegram alert to the CEO for score ≥ 8: "🔥 Hot lead: …"
   - Append or Update Leads row (match on email to avoid duplicates)

**Live Demo:**
- Form → LLM scoring → Leads tab → segment email → hot-lead alert

**Student Practice:**
- Submit the form 5 times as different personas; check the scoring is sensible and duplicates update instead of append

**Wednesday Practice Questions:**
1. What would you do if the LLM scores every lead as 9?
2. Why match on email rather than name when updating a lead?
3. Which fields would you never send to an LLM, and why? (NDPR — Nigeria's data protection rules)

---

### Session 6 (Thu): Follow-Up Sequences & Conversion

**Learning Objectives:**
- Build time-based follow-up sequences that stop when the lead converts
- Personalise follow-ups with AI while keeping control of facts
- Convert a lead into a customer record

**Content:**
1. **Sequence Design** (15 min)
   - Day 0 welcome (done) → Day 2 product highlight → Day 5 offer → Day 10 last check-in
   - Stop conditions: lead converted, unsubscribed, or replied
   - Track with Leads columns: `last_contacted_at`, `touch_count`, `status`

2. **Daily Sequence Runner** (45 min)
   - Schedule (daily 10 AM) → Sheets (Leads where status = "nurturing") → Code node computes days since `created_at` → Switch by day → LLM Chain writes the message using **only** the supplied product + offer facts → Gmail → update `touch_count` and `last_contacted_at`
   - Why one daily runner beats a Wait node per lead (waits that last days are fragile and hard to change)

3. **Lead → Customer Conversion** (30 min)
   - Small form "Mark as converted" (or Sheet status change picked up by the daily run)
   - Create Customers row with new `customer_id`, set lead status = "converted", Telegram the CEO
   - Unsubscribe link: a second Form Trigger that sets status = "unsubscribed"

**Live Demo:**
- Seed leads with back-dated `created_at`; run the sequence runner and watch the right messages go out

**Student Practice:**
- Add the unsubscribe flow and confirm an unsubscribed lead gets nothing the next day

**Homework (1 week):**
- Complete lead system: form, scoring, welcome, daily sequence runner, conversion, unsubscribe
- Weekly lead report email: new leads by segment, conversion count, hot leads not yet contacted
- Commit all JSON; README section "Marketing automation" with a simple flow diagram

**Career Enablement:**
*Lead capture + follow-up is the easiest automation to sell to a Lagos SME. Practice pitch: "Every enquiry gets a reply in under a minute and four follow-ups, automatically."*

---

# Week 4: Revenue — Orders & Invoices

### Session 7 (Wed): Customer Order Form & Order Processing

**Learning Objectives:**
- Build a customer-facing order form with the n8n Form Trigger
- Apply Ready Delight's pricing rules in a workflow
- Write an order across multiple tabs consistently

**Content:**
1. **Ready Delight Pricing Rules** (10 min)
   - Quantity discount per line: 1–10 units 0%, 11–50 units 10%, 51+ units 15%
   - Wholesaler: extra 5%
   - Delivery fee by Lagos zone (lookup table on a **Delivery_Zones** tab)

2. **The Order Form** (20 min)
   - Form Trigger: name, phone, email, Lagos zone, product (dropdown), quantity, delivery notes
   - Multiple products: a second form page, or "add another product" kept simple with up to 3 product/quantity pairs
   - Form completion page: "Thank you — check your email for confirmation"

3. **Order Processing Workflow** (50 min)
   - Find or create customer (match on phone); new customers default to `customer_type = individual`, and the customer's type is merged onto each line item before pricing
   - Read Products once; compute each line with a Code node:
     ```javascript
     const products = $('Get Products').all().map(i => i.json);
     return $input.all().map(item => {
       const p = products.find(x => x.product_id === item.json.product_id);
       const qty = Number(item.json.quantity);
       let discount = qty >= 51 ? 0.15 : qty >= 11 ? 0.10 : 0;
       if (item.json.customer_type === 'wholesaler') discount += 0.05;
       const line_total = p.unit_price * qty * (1 - discount);
       return { json: { ...item.json, unit_price: p.unit_price, discount, line_total } };
     });
     ```
   - Append Order_Items rows; append the Orders row with subtotal, discount, delivery fee, total
   - Stock check: if any line exceeds `stock_on_hand`, set status "needs_review" and alert the CEO instead of confirming
   - Confirmation email to customer; Telegram summary to CEO

4. **Consistency** (10 min)
   - If the workflow fails half-way, the Orders tab and Order_Items tab disagree. Write Order_Items first, Orders last, and have the error workflow report the `order_id`.

**Live Demo:**
- Submit a real order through the form; watch three tabs update and two messages go out

**Student Practice:**
- Place orders as an individual and as a wholesaler; check the totals by hand in the Sheet

**Wednesday Practice Questions:**
1. Why calculate prices in the workflow instead of trusting the price in the form?
2. What happens if two orders for the last 5 units arrive within a second of each other?
3. Where would you add a minimum order value rule?

---

### Session 8 (Thu): Invoices & Daily Revenue

**Learning Objectives:**
- Generate a branded PDF invoice from a Google Docs template
- Store invoices in Drive and link them to the order
- Produce a daily revenue summary

**Content:**
1. **Invoice from a Docs Template** (40 min)
   - A Google Doc invoice template with placeholders: `{{order_id}}`, `{{customer_name}}`, `{{date}}`, `{{items}}`, `{{total}}`
   - Workflow: Google Drive (copy template into an Invoices folder) → Google Docs (replace text) → Google Drive (download as PDF) → Gmail (attach PDF) → Sheets (write `invoice_url` on the order)
   - Trigger: order status changes to "confirmed"
   - VAT note: Ready Delight is below the VAT threshold — a clear line on the invoice; how the template would change if it registered

2. **Payment Status** (15 min)
   - Manual for this course: CEO marks `payment_status = paid` in the Sheet (or via a small Form)
   - **Optional extension:** Paystack test mode payment link in the confirmation email, with a webhook updating `payment_status`. Uses Paystack test keys only.

3. **Daily Revenue Summary** (25 min)
   - Schedule (9 PM) → orders today → totals by status, payment status and product → LLM writes a 3-sentence plain-English summary from the numbers (numbers computed in n8n, not by the LLM) → Telegram + Gmail
   - A Sheets chart on a **Dashboard** tab for the same numbers (Excel skills — no code)

4. **Mid-Course Demo Brief** (10 min)
   - Record a 5-minute screen walkthrough: order form → order processed → invoice → revenue summary, plus one marketing workflow
   - Due before Week 5 Wednesday

**Live Demo:**
- Confirm an order → invoice PDF arrives by email → link appears in the Orders tab

**Student Practice:**
- Add your own logo and bank details to the template; regenerate an invoice

**Homework (1 week):**
- Complete order-to-invoice: order form, pricing, stock check, confirmation, invoice PDF, payment status, daily revenue summary, Dashboard tab
- **Mid-Course Demo (20% of grade):** 5-minute recorded walkthrough + GitHub repo up to date
- Commit all JSON + README "Revenue automation" section

**Career Enablement:**
*Order-to-invoice is the automation SME owners feel immediately. Position it: "Orders come in through one link, invoices go out by themselves, and you get tonight's revenue on your phone at 9 PM."*

---

# Week 5: Operations — Inventory & Delivery

### Session 9 (Wed): Inventory Tracking & Supplier Reorders

**Learning Objectives:**
- Keep stock levels correct automatically as orders are confirmed
- Keep an audit trail of every stock movement
- Draft and send supplier purchase orders with approval

**Content:**
1. **Stock Deduction** (35 min)
   - Trigger: order confirmed → for each Order_Item: update Products `stock_on_hand` and append Inventory_Log (change = −quantity, reason = sale, reference_id = order_id)
   - Read Products once, compute new stock values, write back in one batch
   - Why the log matters: if the stock number looks wrong, the log explains it (same reason accountants keep a ledger)

2. **Restock Entry** (15 min)
   - A Form Trigger for the CEO: product, quantity received, supplier → adds stock + Inventory_Log (reason = restock)

3. **Supplier Purchase Orders** (40 min)
   - Daily: products where `stock_on_hand` ≤ `reorder_level` → group by `supplier_id` → reorder quantity = 2 × reorder_level − stock_on_hand
   - LLM drafts a polite purchase-order email per supplier from the numbers
   - Telegram Send and Wait: CEO approves → Gmail to supplier; rejected → logged
   - Don't reorder twice: mark `reorder_pending` until the restock form is submitted

**Live Demo:**
- Confirm an order → stock drops → falls below reorder level → PO draft arrives on Telegram → approve → supplier email sent

**Student Practice:**
- Run a restock through the form and confirm `reorder_pending` clears

**Wednesday Practice Questions:**
1. Stock in the Sheet says 12 but the shelf has 9. How do you find out what happened?
2. Why does the PO need human approval but the stock deduction doesn't?
3. How would you adjust the reorder formula for a supplier with a 7-day lead time?

---

### Session 10 (Thu): Delivery & Customer Communication

**Learning Objectives:**
- Move orders through delivery statuses and notify customers at each step
- Collect customer feedback after delivery
- Use an LLM to classify and route complaints

**Content:**
1. **Delivery Status Flow** (30 min)
   - Statuses: confirmed → packed → out_for_delivery → delivered
   - A Form Trigger for the dispatch rider / CEO: order_id + new status
   - Each change → update Orders → email (and Telegram if the customer has a `telegram_chat_id`)
   - Daily 7 AM: list of today's deliveries grouped by Lagos zone for the rider

2. **Feedback Request** (25 min)
   - 1 day after `delivered`: email a feedback form (Form Trigger: rating 1–5, comment)
   - Store in a **Feedback** tab; rating ≥ 4 → thank-you + referral message

3. **Complaint Triage** (35 min)
   - Rating ≤ 3 or a complaint comment → LLM classifies: `{"type": "late | damaged | wrong_item | quality | other", "urgency": "high | normal", "summary": "..."}`
   - High urgency → Telegram the CEO immediately; normal → daily digest
   - LLM drafts the apology reply; CEO approves via Telegram before it sends

**Live Demo:**
- Walk one order from confirmed to delivered, then submit a bad review and watch triage

**Student Practice:**
- Submit 4 complaints of different types; check classification accuracy and tune the prompt

**Homework (1 week):**
- Complete inventory + delivery: stock deduction, Inventory_Log, restock form, supplier POs with approval, delivery status updates, rider list, feedback, complaint triage
- Commit all JSON + README "Operations automation" section
- Short reflection (half a page): which of your workflows would break first under 10× the orders, and why?

---

# Week 6: AI Agents

This week uses **n8n Agents**, the standalone agents built in n8n's Agents area, not the AI Agent node inside a workflow. An Agent has its own instructions, model, tools, memory, guardrails, versions (draft → published) and a built-in **Telegram channel**, so the CEO talks to it directly in Telegram. Weeks 1–5 built every moving part by hand; this week students hand the "which step next?" decision to a model and keep everything else in workflows they already know how to build.

**Before class (instructor):** confirm each student's n8n account can create and publish Agents (the feature carries a Preview tag in the UI and changes often; re-check the steps the week before teaching).
**Before class (students):** place 3 test orders through the Week 4 order form so the Orders tab has rows dated in the last few days.

### Session 11 (Wed): Building an n8n Agent on Telegram

**Learning Objectives:**
- Explain the difference between a fixed workflow and an agent
- Build an n8n Agent that answers business questions from the workbook, reachable only by the CEO on Telegram
- Decide which tools an agent should and shouldn't have
- Read an agent's session trace to find why it answered wrongly

**Content:**
1. **Workflow vs Agent** (15 min)
   - Workflow: fixed steps you designed. Agent: a goal + tools; the model decides which tools to call and in what order.
   - The "say it out loud" test: if you can say every step before the request arrives, build a workflow. If you can't say the steps until you see the question, use an agent. Most business automation is workflows.
   - Tool-calling needs a capable model — use the course's paid DeepSeek model through the student's OpenRouter credential (cents per day), not a free model, this week

2. **"Ask Ready Delight" Telegram Agent** (50 min)
   - Create an Agent: name "Ready Delight Assistant", model from the student's **OpenRouter** credential, memory on (the conversation is remembered within a Telegram chat; `/new` starts a fresh one)
   - Instructions:
     ```
     You are the operations assistant for Ready Delight Foods, Lagos.
     Answer only from the data your tools return. If the data doesn't
     contain the answer, say so. Show money in ₦. Keep answers short.
     For dates like "yesterday", check today's date first.
     ```
   - Tools: Google Sheets **read-only** node tools for Products, Orders, Customers, each with a verb-first name and a description that says what it returns and when to use it (e.g. `read_orders` — "All orders with order_date, status, payment_status and total. Use for any question about orders or revenue.")
   - The Agent's built-in date tool answers "what is today?"; no extra tool needed
   - **Telegram channel:** connect a Telegram bot credential, access **private**, allowed users = your own Telegram chat ID from Week 1. Anyone else who finds the bot is ignored — this replaces the "IF chat ID = CEO" check you'd otherwise build by hand.
   - **Bot pre-flight:** one bot delivers incoming messages to one place. Either deactivate every workflow with a Telegram Trigger on your bot, or create a second free bot in @BotFather just for the Agent (recommended: alerts keep coming from bot 1, conversation lives on bot 2)
   - Test in the Agent's preview chat first, then **publish** — the Telegram channel only runs the published version
   - Questions to test on Telegram: "How many orders did we get yesterday?", "Which products are below reorder level?", "Who is our biggest customer this month?"

3. **Reading the Agent's Reasoning** (25 min)
   - The Agent's **Sessions** tab: one session per Telegram conversation; the trace lists each tool call with its inputs and output, plus tokens and cost
   - Common failures: wrong tool picked, wrong column name, a confident answer when a tool returned nothing, arithmetic slips on revenue totals (fixed properly on Thursday)
   - Improving tool descriptions — the agent chooses tools by their name and description
   - "Works in preview, not on Telegram" → you changed the draft and didn't publish

**Live Demo:**
- Build and publish the Agent; ask 5 questions on Telegram; find one wrong answer in the Sessions trace and fix it by improving a tool description; republish

**Student Practice:**
- Add a Suppliers read tool and ask "Who supplies our raw peanuts and what's their lead time?"
- Ask a friend to message your bot; confirm the Agent ignores them

**Wednesday Practice Questions:**
1. Why give the agent read-only tools first?
2. The agent answers confidently but wrongly. Where do you look first?
3. What stops a stranger who finds your bot from asking for your customer list?

---

### Session 12 (Thu): Workflow Tools, Approvals & Guardrails

**Learning Objectives:**
- Give an agent a safe write action whose limits are enforced by a workflow, not by the prompt
- Put a human approval with the real values in front of any change
- Call an agent from a scheduled workflow and use its structured output
- Set cost and iteration limits

**Content:**
1. **Prompt Patterns for Production** (15 min)
   - Role + task + context + format
   - Few-shot: 2–3 examples of a good Ready Delight answer in the instructions
   - Never ask the LLM to do arithmetic you can do in n8n — compute numbers in a workflow and hand them over

2. **Workflow Tools: the Guarded Write** (40 min)
   - A **workflow tool** is an ordinary workflow the Agent can call. It starts with the **When Executed by Another Workflow** trigger (its inputs are the tool's parameters), lives in the same n8n project, and must be published. (Week 7 reuses this trigger for sub-workflows.)
   - Build `Update order status` — inputs `order_id`, `new_status`:
     - IF `new_status` is not `packed` or `out_for_delivery` → return `{"result": "refused", "reason": "..."}`. The limit is in the workflow, so no prompt trick can get past it.
     - Look up the order; not found → return `refused`
     - **Telegram Send and Wait** to the CEO with the real values: "Mark ORD-… (₦…) as packed? Approve / Reject" (the Week 2 pattern)
     - Approved → update Orders; either way append to **Agent_Log** and return `approved` or `denied` with what happened
   - Why not the Agent's built-in "require approval" switch? On Telegram its card shows only the tool's name, not which order or status — the CEO would approve blind. The send-and-wait inside the tool shows the values. (Don't switch on both, or the CEO approves twice.)
   - Never give an agent delete; anything sent to a customer goes through a human approval
   - **Agent_Log** tab: logged_at, source (telegram / briefing), tool, inputs, result. The Sessions trace is the full record; Agent_Log is the business-readable one that lives with the data.

3. **Morning Briefing: the Agent Decides, the Workflow Acts** (25 min)
   - Schedule 7 AM (timezone Africa/Lagos) → Sheets read Orders + Products → compute orders yesterday, revenue yesterday, low-stock list, pending deliveries in n8n → **Message an Agent** (the Ready Delight Assistant) with those numbers and **structured output**:
     ```json
     {"headline": "...", "low_stock_note": "...", "actions": ["..."]}
     ```
   - Workflow formats the numbers + the Agent's text into a Telegram briefing → appends to **Agent_Log**
   - A workflow call has no one to approve: if the Agent tries an approval or waiting tool here, the run fails. The message says "read and advise only"; the error branch Telegrams the CEO.
   - Production runs use the **published** Agent — publish before activating the schedule

4. **Guardrails & Cost** (10 min)
   - Agent guardrails: a monthly budget and a per-session cost cap; a maximum number of steps per run
   - Plus the OpenRouter key's own credit limit from Week 1 — two independent stops
   - When a cap is hit, the session shows as an error in the Sessions tab

**Live Demo:**
- Ask the Agent on Telegram to mark an order as packed → approve on Telegram → check Orders and Agent_Log; run the morning briefing once by hand

**Student Practice:**
- Try to make the agent cancel an order or email a customer directly; confirm the workflow tool refuses and the Agent has no tool to email with

**Homework (1 week):**
- Complete the published Telegram Agent (read tools + the guarded `Update order status` workflow tool) and the morning briefing workflow with Agent_Log
- Write a one-page "Agent safety card": tools given, tools withheld, where approvals happen, budget and step limits, who can reach the bot
- Commit the workflow-tool and briefing workflow JSON + a README "AI agents" section that records the Agent's instructions, tool list and guardrail settings (the Agent itself lives in n8n, not as a workflow export)
- Start thinking about your capstone business (proposal due Week 7 Thursday)

---

# Week 7: Integration, Production Readiness & Capstone Kickoff

### Session 13 (Wed): Connecting the System & Making It Reliable

**Learning Objectives:**
- See the whole Ready Delight system as one connected set of workflows
- Apply a production checklist: errors, logging, credentials, documentation
- Use sub-workflows to remove duplication

**Content:**
1. **System Map** (20 min)
   - Draw the full map: forms → orders → stock → invoices → delivery → feedback → agent briefing
   - Find duplicated logic (e.g. "find or create customer" in three workflows)

2. **Sub-Workflows** (25 min)
   - Execute Workflow node + the "When Executed by Another Workflow" trigger (met in Week 6 as an Agent's workflow tool)
   - Extract "find or create customer" and "send CEO alert" into sub-workflows; call them everywhere

3. **Production Checklist** (35 min)
   - Every active workflow has the error workflow attached
   - Every workflow writes a Run_Log row on success
   - Credentials: no secrets in fields; OpenRouter key has a limit; least-privilege Google scopes
   - Data protection (NDPR): only the fields an LLM needs are sent to it; customer data is never posted to public channels
   - Backups: workflow JSON in GitHub; File → Make a copy of the workbook weekly (or an n8n workflow that does it)
   - Documentation: README per workflow — trigger, inputs, outputs, failure behaviour, owner

4. **Handover thinking** (10 min)
   - If this were a client: whose Google account, whose n8n, whose OpenRouter key? (The client's — always.)

**Live Demo:**
- Refactor two workflows to use a shared sub-workflow; run the checklist against the instructor's own build

**Student Practice:**
- Run the checklist on your own system and fix the top 3 gaps

**Wednesday Practice Questions:**
1. What's the single point of failure in your system?
2. Why should the client, not you, own the credentials?
3. How would the CEO know the system stopped running on a Sunday?

---

### Session 14 (Thu): Capstone Kickoff

**Learning Objectives:**
- Scope a realistic automation project for a real or realistic business
- Plan a build that fits in 1.5 weeks

**Content:**
1. **Capstone Requirements** (20 min)
   - Choose a business: ideally a real one in your network (a shop, caterer, salon, school, logistics rider) — your first reference client
   - Must include:
     - Its own Google Sheet data model (≥4 related tabs)
     - At least **3 workflows** covering at least two of: marketing, revenue, operations
     - At least **one AI step** (LLM content, classification or an agent) with a human approval or guardrail
     - Error workflow + Run_Log on every workflow
     - GitHub repo: workflow JSON, README, system map, credential list (names only)
   - Presentation: 10 minutes including live demo, Week 8 Thursday

2. **Scoping Workshop** (40 min)
   - Pick the 3 most painful manual tasks; estimate hours saved per week; cut everything else
   - Sketch the data model and the workflow list
   - Identify credentials needed early — anything needing a new API or account approval is out of scope

3. **Proposal Template** (30 min)
   - Business and current manual process
   - Workflows to build (trigger → steps → output)
   - Data model
   - AI step and its guardrail
   - Hours saved per week and ₦ value
   - Risks and what you'll cut if short of time

**Homework:**
- Submit the proposal by Friday; instructor approves or trims scope by Saturday
- Start building: data model + first workflow working by Week 8 Wednesday

**Career Enablement:**
*Choose a business that might pay you after the course. A working demo on their own data is the strongest sales pitch you will ever have.*

---

# Week 8: Capstone Build & Presentations

### Session 15 (Wed): Build Clinic

**Format:**
- 10 min: common issues seen in proposals and early builds
- 70 min: build time with instructor rotating; students raise blockers in priority order
- 10 min: presentation rehearsal guidance

**Checkpoint (by end of session):**
- Data model complete; at least 2 workflows running end-to-end; error workflow attached
- If behind: cut scope now, not on Thursday

**Homework:**
- Finish the build; complete the README and system map
- Rehearse the 10-minute presentation once out loud; record a backup video of the demo in case the live demo fails

---

### Session 16 (Thu): Final Capstone Presentations & Course Close

**Presentations** (10 min each including Q&A; for cohorts larger than 7, students submit the demo video in advance and present live in a 5-minute summary + Q&A format):
1. Business and the manual problem (1 min)
2. System map and data model (2 min)
3. Live demo of the main workflow end-to-end (4 min)
4. AI step and its guardrail (1 min)
5. Hours saved and ₦ value (1 min)
6. Q&A (1 min)

**Course Close** (last 15–20 min):
- Recognition: Best Business Impact, Best Technical Build, Best Presentation
- From Excel to AI automation: what the programme covered
- Next steps:
  - **Freelancers:** approach the capstone business; price a monthly maintenance retainer
  - **Role enhancers:** pick one manual process at work and pilot it in 30 days
  - **Agency builders:** package lead-capture + order-to-invoice as a fixed-price offer
- Reminder: move any client work onto the **client's** Google account, n8n instance and OpenRouter key; revoke your own keys from anything you hand over

**Final Homework:**
- Publish the capstone case study (LinkedIn post or GitHub README)
- Revoke or rotate any API keys used in shared demos

---

# ASSESSMENT & GRADING

## Overall Assessment Structure

**Weekly Homework (40%)**
- Weeks 1–6 workflows working as specified
- Workbook data quality
- Error handling and logging present
- GitHub repo and README kept up to date

**Mid-Course Demo (20%)** — recorded 5-minute walkthrough, due end of Week 4
- Order-to-invoice flow working end-to-end: 10%
- One marketing workflow working end-to-end: 5%
- Clarity of explanation: 5%

**Capstone Project (40%)**
- Technical implementation: 16%
- Business impact (hours saved, ₦ value): 12%
- Presentation and live demo: 6%
- Documentation (README, system map, safety notes): 6%

## Grading Criteria

**A (90-100%):** All workflows reliable with error handling, clear documentation, convincing business impact
**B (80-89%):** Workflows functional, adequate documentation, measurable impact
**C (70-79%):** Basic functionality, minimal documentation
**Below 70%:** Needs improvement

## Requirements for Completion

- Attend 80% of sessions (13 of 16)
- Submit the mid-course demo
- Submit at least 5 of 6 weekly homework assignments
- Present the capstone
- Maintain a GitHub repository with all workflow JSON (no secrets)

---

# RESOURCES & TOOLS

## Required Tools

**Infrastructure (provided):**
- n8n — shared instance on the instructor's Coolify: <https://pora.aiautom8or.com>
- Slides, workflow files and setup guides: <https://learn.aiautom8or.com> (updates itself from `main`)

**Student accounts:**
- Google account (Sheets, Gmail, Drive, Docs) — free
- Own Google Cloud project + OAuth client — free, set up with `resources/google-oauth-setup-guide.md`
- OpenRouter account with $10 credit (the 1,000-requests-a-day threshold for free models) — key with a spend limit
- Telegram account + one bot from @BotFather — free (a second bot for the Week 6 Agent is recommended, also free)
- GitHub account — free

**Optional:**
- Paystack test-mode account (Week 4 extension)

## Instructor Setup Checklist

- [ ] Send students <https://pora.aiautom8or.com> and the setup guide <https://learn.aiautom8or.com/credentials-setup> one week before Week 1 (sources: `resources/credentials-setup-guide.md`, `resources/google-oauth-setup-guide.md`)
- [ ] Check the guide's screens against the live Google Cloud console the week before (Google renames menus)
- [ ] Your own Google OAuth app on the PORA instance, for the live demo (same guide)
- [ ] n8n user accounts created for each student
- [ ] Instructor fallback OpenRouter key with a low credit limit
- [ ] n8n Agents enabled, and student accounts allowed to create and publish Agents (check before Week 6)
- [ ] Reminder in each Wednesday session: reconnect Google credentials (7-day token expiry in Testing status)
- [ ] Ready Delight Google Docs invoice template shared view-only for students to copy

## Learning Resources

- n8n documentation: docs.n8n.io (Agents section for Week 6)
- OpenRouter documentation and model list: openrouter.ai/docs
- Google Sheets API usage limits: developers.google.com/sheets/api/limits

---

# SUPPORT STRUCTURE

**Live Sessions:** Wednesday & Thursday, 90 minutes, with live Q&A

**Between Sessions:**
- Cohort chat for peer support
- Instructor office hours before homework deadlines
- Credential or payment problems go to the instructor the same day — they block everything else

**Post-Course:**
- PORA Academy alumni community
- Job and client sharing

---

# SUCCESS METRICS

## Student Success Indicators

**Technical Skills:**
- ✓ Set up and manage credentials safely (OAuth, API keys, bot tokens, spend limits)
- ✓ Use Google Sheets as a relational data store for automation
- ✓ Build scheduled, form-triggered and chat-triggered n8n workflows
- ✓ Handle errors and log runs
- ✓ Use LLMs via OpenRouter with structured output and human approval
- ✓ Build and publish a guarded n8n Agent with tools, approvals and cost limits, reachable on Telegram

**Business Skills:**
- ✓ Identify and rank automation opportunities
- ✓ Estimate hours saved and ₦ value
- ✓ Document a system for handover
- ✓ Present a working system to a business owner

**Career Outcomes:**
- 🎯 Freelancing: first paying automation client within 3 months
- 🎯 Role enhancement: one automation piloted at work within 30 days

## Course Success Metrics

- 80%+ completion rate
- 90%+ student satisfaction
- Every completing student has a public GitHub repo with a working automation system

---

*This curriculum takes data analysts to working AI automation in 8 weeks, using a real Nigerian business case and tools students can afford and own.*

**Course Version:** 2.0 (8-week)
**Revised:** November 2026
**Supersedes:** Version 1.0 (24-week, December 2024) — see git history for the original
