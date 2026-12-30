"""Lesson 1 (Module 1; internal key w01_wed) — Business brief + credentials lab.

Diagram facts come from the Module 1 workflows on n8n and their pinned test run
(Telegram update used in the chat-ID exercise, 16 Nov 2026).
"""
from deck import (AMBER_600, DANGER, EMERALD_800, INDIGO, INK_600, INK_700, MONO, SKY_700, TEXT, WHITE,
                  aside, md)
from draw import Canvas

import glob
import json
import os

# the Module 1 files students import (solutions are gitignored and never listed)
_WEEK = sorted(glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                                      "weeks-01-08-teaching", "week-01-*")))[0]
WEEK1_FILES = sorted(glob.glob(os.path.join(_WEEK, "*", "lecture-materials", "workflows", "*.json"))
                     + glob.glob(os.path.join(_WEEK, "*", "exercises", "*.json")),
                     key=lambda f: (os.path.basename(f)))
WEEK1_NAMES = [json.load(open(f, encoding="utf-8"))["name"] for f in WEEK1_FILES]

META = {
    "title": "Module 1 · Lesson 1 — Credentials lab",
    "brand": "PORA Academy · <b>Phase 3</b> · AI Automation",
    "session": "Module 01 · Lesson 1",
    "source": "Ready Delight Foods teaching case · PORA Academy Cohort 7",
    "sections": [("brief", "The brief"), ("n8n", "n8n"), ("keys", "Credentials"), ("lab", "The lab"),
                 ("check", "Done looks like"), ("fix", "When it breaks")],
}


# ── 1 · one person, five jobs ──────────────────────────────────────────────
def ceo_hub():
    c = Canvas("w01-wed-ceo-hub", "Ready Delight today: every job runs through the CEO",
               "Hub diagram with the CEO at the centre connected to five jobs; four of them are tagged with the course module that automates them, and production stays manual.",
               1160, 440)
    W, H = 300, 84
    left = [("MARKET", "Posts and DM replies", "today: when there is time", "M2–3 · AI content + leads"),
            ("SELL", "Orders by phone and DM", "today: no order record", "M4 · order form + invoices"),
            ("DELIVER", "Dispatch and follow-up", "today: no status updates", "M5 · delivery + feedback")]
    right = [("BUY", "Raw groundnut and jars", "today: stock-outs found late", "M5 · stock + supplier POs"),
             ("MAKE", "Roast, prep, package", "hands-on work", "stays manual"),
             ("OVERSEE", "Know how the day went", "today: memory and WhatsApp", "M6 · morning briefing agent")]
    ys = [16, 156, 296]
    hub_x, hub_y, hub_w, hub_h = 470, 160, 220, 76
    # connectors first
    for i, y in enumerate(ys):
        cy = y + H / 2
        a = hub_y + 18 + i * 20  # fan attach points on the hub's side edges
        if i == 1:
            c.path([(hub_x, a), (40 + W, a)], "warn")
            c.path([(hub_x + hub_w, a), (820, a)], "muted", dashed=True)
        else:
            xl = 400 if i == 0 else 380
            c.path([(hub_x, a), (xl, a), (xl, cy), (40 + W, cy)], "warn")
            xr = 760 if i == 0 else 780
            c.path([(hub_x + hub_w, a), (xr, a), (xr, cy), (820, cy)], "warn")
    for (tag, name, sub, wk), y in zip(left, ys):
        c.node(40, y, W, H, name, sub, tag, "step")
        c.chip(40 + W - 12, y + H - 2, wk, "go", anchor="end")
    for (tag, name, sub, wk), y in zip(right, ys):
        c.node(820, y, W, H, name, sub, tag, "ghost" if wk == "stays manual" else "step")
        c.chip(820 + W - 12, y + H - 2, wk, "brand" if wk == "stays manual" else "go", anchor="end")
    c.node(hub_x, hub_y, hub_w, hub_h, "The CEO", "single point of failure", "BOTTLENECK", "warn", name_size=15)
    c.legend([("warn", "bottleneck"), ("arrow-warn", "done by hand today"), ("step", "job"), ("ghost", "stays manual")])
    return c.render()


# ── 2 · anatomy of a workflow ──────────────────────────────────────────────
def anatomy():
    c = Canvas("w01-wed-anatomy", "Anatomy of the proof-of-life workflow",
               "The proof-of-life workflow with numbered pins on the trigger, the AI step, its model sub-node, the credential slots and the items passed between nodes.",
               780, 440)
    y, h, w = 96, 72, 160
    xs = [10, 210, 410, 610]
    cy = y + h / 2
    c.path([(170, cy), (210, cy)], "brand")
    c.path([(370, cy), (410, cy)], "link")
    c.path([(570, cy), (610, cy)], "link")
    c.path([(290, 236), (290, 168)], "muted")
    c.label(312, 204, "MODEL", anchor="start")
    # items preview, tied to the connector it describes
    c.path([(390, cy + 4), (390, 270)], "muted", dashed=True, marker=False, width=1)
    c.rect(390, 270, 360, 74, WHITE, "#c1c7dd", rx=8, layer="nodes")
    c.text(404, 290, "ITEMS ON THIS WIRE · 1 ITEM", 9.5, INK_600, MONO, 700, layer="nodes", ls="0.12em")
    c.text(404, 312, '[ { "text": "How far, Ready Delight team!', 11, INDIGO, MONO, layer="nodes")
    c.text(404, 330, '     Una groundnut sweet well well…" } ]', 11, INDIGO, MONO, layer="nodes")
    c.node(xs[0], y, w, h, "Run proof of life", "manual trigger", "TRIGGER", "person")
    c.node(xs[1], y, w, h, "Write greeting", "Basic LLM Chain", "AI STEP", "focal")
    c.node(xs[2], y, w, h, "Send to my Telegram", "chat ID = yours", "TELEGRAM", "external")
    c.node(xs[3], y, w, h, "Send to my Gmail", "to = your Gmail", "GMAIL", "external")
    c.node(210, 236, 160, 58, "OpenRouter model", "deepseek-chat", kind="store")
    c.chip(290, 314, "KEY · OpenRouter", "warn", anchor="middle")
    c.chip(490, 190, "TOKEN · your bot", "warn", anchor="middle")
    c.chip(690, 190, "OAUTH · your Gmail", "warn", anchor="middle")
    for n, (px, py) in enumerate([(14, 92), (214, 92), (214, 232), (414, 186), (390, 266)], 1):
        c.pin(px, py, n)
    c.legend([("person", "trigger"), ("focal", "AI step"), ("external", "service"), ("store", "sub-node"),
              ("warn", "credential slot")])
    return c.render()


# ── 3 · three credentials compared (HTML matrix) ───────────────────────────
def credential_matrix():
    rows = [
        ("OpenRouter", "API key", "You, in the OpenRouter dashboard", "Any model, billed to your credit",
         ("hot", "Someone spends your credit until the limit"), "Delete the key; create a new one", ("warm", "Until you delete it")),
        ("Google", "OAuth client + tokens", "Your own Google Cloud project; tokens when you click Allow", "Only the scopes you allowed: Sheets, Gmail…",
         ("warm", "Secret: someone can pose as your app. Tokens: read or send as you"), "New client secret, delete the old one; remove access in Google Account → Security", ("ok", "Sign-in: 7 days in Testing")),
        ("Telegram", "Bot token", "@BotFather, when you create the bot", "Full control of that one bot",
         ("warm", "Someone posts as your bot or reads its messages"), "`/revoke` in @BotFather", ("warm", "Until revoked")),
    ]
    head = "".join(f"<th>{h}</th>" for h in ["Provider", "Issued by", "Unlocks", "If it leaks", "How to kill it", "Lifetime"])
    body = "".join(
        f'<tr><td class="rowh">{p}<small>{k}</small></td><td>{md(i)}</td><td>{md(u)}</td>'
        f'<td class="{lk[0]}">{md(lk[1])}</td><td>{md(kill)}</td><td class="{life[0]}">{md(life[1])}</td></tr>'
        for p, k, i, u, lk, kill, life in rows)
    return f'<table class="mx"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


# ── 4 · your own OAuth app: what crosses between Google and n8n ────────────
def own_oauth_app():
    c = Canvas("w01-wed-own-app", "Setting up your own Google OAuth app for n8n",
               "Two lanes: in your Google Cloud project you create the project, enable APIs, set up the consent screen with yourself as test user and create an OAuth client; n8n's redirect URL is copied into the client and the client ID and secret are copied back into the n8n Google credential.",
               780, 460)
    c.zone(10, 40, 760, 150, "Google Cloud console · your own project", tone="link")
    c.zone(10, 270, 760, 140, "PORA n8n · your account", tone="accent")
    y, h, cy = 80, 64, 112
    c.path([(170, cy), (190, cy)], "brand")
    c.path([(340, cy), (360, cy)], "brand")
    c.path([(530, cy), (550, cy)], "brand")
    c.path([(400, 316), (400, 230), (600, 230), (600, 146)], "link")
    c.label(500, 217, "OAUTH REDIRECT URL", color=SKY_700)
    c.path([(700, 146), (700, 314)], "warn")
    c.label(692, 214, "ID + SECRET", color="#7a4f12", anchor="end")
    c.node(20, y, 150, h, "Project", "ready-delight-n8n", "1 · CREATE", "step", name_size=12)
    c.node(190, y, 150, h, "Enable 4 APIs", "one per service", "2 · LIBRARY", "step", name_size=12)
    c.node(360, y, 170, h, "Consent screen", "External · Testing", "3 · YOUR APP", "step", name_size=12)
    c.node(550, y, 210, h, "OAuth client", "Web application", "4 · CREDENTIALS", "store", name_size=12)
    c.chip(445, 160, "add yourself as test user", "warn", anchor="middle", size=9.5)
    c.node(300, 316, 200, 64, "Google Sheets credential", "copy its Redirect URL", "OPEN FIRST", "step", name_size=12)
    c.node(550, 316, 210, 64, "Paste ID + secret", "Sign in with Google", "5 · CONNECT", "focal", name_size=12)
    c.chip(655, 396, "Account connected ✓", "go", anchor="middle", size=9.5)
    c.legend([("store", "lives in Google"), ("focal", "done when connected"), ("arrow-link", "value copied to Google"),
              ("arrow-warn", "secret copied to n8n")], y=444)
    c.h = 460
    return c.render()


# ── 5 · OAuth sequence ─────────────────────────────────────────────────────
def oauth_sequence():
    c = Canvas("w01-wed-oauth", "Signing in to Google from n8n",
               "Sequence showing a student signing in with Google from n8n through their own OAuth app, Google checking that they are a test user on it, the token being stored in n8n, and n8n later reading the student's sheet with that token.",
               780, 440)
    X = {"you": 70, "n8n": 250, "google": 460, "sheets": 680}
    for x in X.values():
        c.path([(x, 58), (x, 400)], "muted", dashed=True, marker=False, width=1)
    c.node(15, 12, 110, 46, "You", "student", kind="person")
    c.node(185, 12, 130, 46, "n8n", "credential store", kind="brand")
    c.node(385, 12, 150, 46, "Google sign-in", "your own OAuth app", kind="external")
    c.node(610, 12, 140, 46, "Sheets API", "your workbook", kind="external")

    def msg(a, b, y, text, tone="brand", dashed=False):
        x1, x2 = X[a], X[b]
        c.path([(x1, y), (x2 - 6 if x2 > x1 else x2 + 6, y)], tone, dashed=dashed)
        c.label((x1 + x2) / 2, y - 13, text, color={"accent": EMERALD_800, "danger": "#9e2626"}.get(tone, INK_700))

    msg("you", "n8n", 90, "1 · SIGN IN WITH GOOGLE")
    msg("n8n", "google", 120, "2 · REDIRECT + SCOPES", "link")
    c.rect(36, 136, 470, 196, "rgba(46,58,103,0.03)", "rgba(46,58,103,0.30)", rx=6)
    c.rect(36, 136, 44, 17, WHITE, "rgba(46,58,103,0.30)", rx=3)
    c.text(58, 148, "ALT", 9, INK_600, MONO, 700, "middle", "under", ls="0.12em")
    c.rect(84, 140, 240, 12, "#eeeff3", rx=2, layer="labels")  # keeps the lifelines off the condition
    c.text(88, 149, "[you are a test user on your own app]", 10, INK_600, MONO)
    msg("google", "you", 182, "3 · CONSENT SCREEN", "link")
    msg("you", "google", 212, "4 · ALLOW SHEETS", "brand")
    msg("google", "n8n", 242, "5 · TOKENS", "accent")
    c.chip(258, 262, "stored encrypted · refresh ≤ 7 days", "go")
    c.path([(46, 284), (496, 284)], "muted", dashed=True, marker=False, width=1)
    c.rect(48, 289, 44, 12, "#eeeff3", rx=2, layer="labels")
    c.text(52, 298, "[else]", 10, INK_600, MONO)
    msg("google", "you", 320, "ACCESS BLOCKED", "danger")
    msg("n8n", "sheets", 360, "6 · READ ROWS + TOKEN", "link")
    msg("sheets", "n8n", 390, "7 · ROWS", "muted", dashed=True)
    c.legend([("arrow-brand", "you act"), ("arrow-link", "redirect / API call"), ("dash-muted", "reply"),
              ("arrow-accent", "token issued"), ("arrow-danger", "refused")], y=428)
    c.h = 448
    return c.render()


# ── 5 · where secrets live ─────────────────────────────────────────────────
def secret_zones():
    c = Canvas("w01-wed-secrets", "Where a secret may live",
               "Trust zones: providers issue secrets into n8n's encrypted credential store, nodes reference credentials by ID, exported workflow JSON carries only names and IDs to GitHub, and screenshots, chats, sheet cells and node text fields must never hold a secret.",
               780, 440)
    c.zone(10, 24, 170, 300, "Providers")
    c.zone(214, 24, 336, 300, "n8n on Coolify", tone="accent")
    c.zone(584, 24, 186, 150, "GitHub repo", tone="link")
    c.zone(584, 204, 186, 120, "Never here", tone="danger", dashed=True)
    provs = [("OpenRouter", "API key", 48), ("Google", "client + tokens", 142), ("@BotFather", "bot token", 236)]
    store_x, store_y = 244, 114
    for (n, s, y), (ax, ay) in zip(provs, [(196, 138), (0, 170), (206, 202)]):
        py = y + 28
        if ax:
            c.path([(160, py), (ax, py), (ax, ay), (store_x, ay)], "warn")
        else:
            c.path([(160, 170), (store_x, 170)], "warn")
    c.path([(404, 170), (430, 170)], "brand")
    c.path([(480, 132), (480, 100), (600, 100)], "link")
    c.label(540, 84, "EXPORT")
    for n, s, y in provs:
        c.node(30, y, 130, 56, n, s, kind="store")
    c.node(store_x, store_y, 160, 112, "Credential store", "encrypted at rest", "SECRETS", "focal", name_size=14)
    c.node(430, 132, 100, 76, "Gmail node", "credential: #12", kind="brand", name_size=12)
    c.node(600, 64, 154, 76, "workflow.json", "name + id, no secret", kind="external", name_size=12)
    for i, t in enumerate(["screenshots", "chat messages", "Sheet cells", "node text fields"]):
        c.text(604, 234 + i * 20, "✕  " + t, 11.5, "#9e2626", MONO)
    c.chip(382, 300, "instructor has admin access here", "warn", anchor="middle")
    c.legend([("store", "issuer"), ("focal", "secret lives here"), ("arrow-warn", "secret moves once"),
              ("arrow-brand", "reference only"), ("arrow-link", "safe to share")])
    return c.render()


# ── 6 · proof-of-life trace ────────────────────────────────────────────────
def proof_trace():
    c = Canvas("w01-wed-proof-trace", "One run, three credentials tested in order",
               "Sequence of the proof-of-life run: n8n calls OpenRouter with the API key, then Telegram with the bot token and chat ID, then Gmail with the OAuth token; each hop lists the error a wrong credential produces.",
               780, 440)
    X = {"n8n": 70, "or": 280, "tg": 480, "gm": 680}
    for x in X.values():
        c.path([(x, 58), (x, 316)], "muted", dashed=True, marker=False, width=1)
    c.node(15, 12, 110, 46, "n8n", "your workflow", kind="brand")
    c.node(205, 12, 150, 46, "OpenRouter", "LLM gateway", kind="external")
    c.node(410, 12, 140, 46, "Telegram", "Bot API", kind="external")
    c.node(610, 12, 140, 46, "Gmail", "Google API", kind="external")

    def hop(b, y, call, ret, fail, ret_tone="muted"):
        c.path([(70, y), (X[b] - 6, y)], "link")
        c.label((70 + X[b]) / 2, y - 13, call)
        c.path([(X[b], y + 28), (76, y + 28)], ret_tone, dashed=True)
        c.label((70 + X[b]) / 2, y + 15, ret, color=EMERALD_800 if ret_tone == "accent" else INK_700)
        c.chip(X[b] - 8, y + 50, fail, "danger", anchor="end", size=9.5)

    hop("or", 88, "PROMPT + API KEY", "GREETING TEXT", "401 bad key · 402 no credit")
    hop("tg", 170, "SEND + BOT TOKEN + CHAT ID", "MESSAGE OK", "400 chat not found")
    hop("gm", 252, "SEND + OAUTH TOKEN", "SENT", "401 reconnect Google", "accent")
    # what arrives
    c.rect(90, 336, 300, 70, WHITE, "#2c6e90", rx=10, layer="nodes")
    c.text(104, 356, "TELEGRAM · YOUR PHONE", 9.5, SKY_700, MONO, 700, layer="nodes", ls="0.12em")
    c.text(104, 376, "✅ Proof of life", 13, "#222222", TEXT, 700, layer="nodes")
    c.text(104, 394, "How far, Ready Delight team! …", 11.5, INK_600, TEXT, layer="nodes")
    c.rect(420, 336, 330, 70, WHITE, "#2c6e90", rx=10, layer="nodes")
    c.text(434, 356, "GMAIL · YOUR INBOX", 9.5, SKY_700, MONO, 700, layer="nodes", ls="0.12em")
    c.text(434, 376, "Ready Delight – proof of life", 13, "#222222", TEXT, 700, layer="nodes")
    c.text(434, 394, "same greeting, sent by n8n", 11.5, INK_600, TEXT, layer="nodes")
    c.legend([("arrow-link", "call with a credential"), ("dash-muted", "reply"), ("dash-accent", "last hop passes"),
              ("box-#fdeeee-#cf3b3b", "what a wrong credential returns")], y=440)
    c.h = 456
    return c.render()


# ── 7 · the chat-ID path in a real Telegram update ─────────────────────────
def chat_id_json():
    c = Canvas("w01-wed-chat-id", "Finding the chat ID inside a Telegram update",
               "The JSON a Telegram trigger receives, with the path message, chat, id highlighted and mapped to the chat_id field of the Edit Fields node.",
               780, 440)
    lines = [(0, "{", None), (1, '"update_id": 900001,', None), (1, '"message": {', "path"), (2, '"message_id": 12,', None),
             (2, '"from": { "id": 5550001234, "first_name": "Adaeze" },', None), (2, '"chat": {', "path"),
             (3, '"id": 5550001234,', "hit"), (3, '"first_name": "Adaeze",', None), (3, '"type": "private"', None),
             (2, "},", None), (2, '"text": "hello"', None), (1, "}", None), (0, "}", None)]
    c.rect(10, 14, 470, 386, WHITE, "#d7dae1", rx=12)
    c.text(28, 38, "WHAT THE TELEGRAM TRIGGER RECEIVES", 9.5, INK_600, MONO, 700, ls="0.12em")
    for i, (ind, s, mark) in enumerate(lines):
        y = 66 + i * 25
        if mark == "hit":
            c.rect(22 + ind * 22, y - 15, 210, 22, "#def0e7", "#008751", rx=5)
        elif mark == "path":
            c.rect(22 + ind * 22, y - 15, 120, 22, "#f3f4f9", "#c1c7dd", rx=5)
        c.text(30 + ind * 22, y, s, 11.5, "#00673e" if mark == "hit" else INDIGO if mark else INK_600, MONO,
               700 if mark else 400)
    # mapping to the Edit Fields node
    c.path([(232 + 66, 216), (560, 216)], "accent")
    c.label(520, 200, "DRAG IT", color=EMERALD_800)
    c.node(560, 160, 200, 112, "Extract my chat ID", "chat_id = message.chat.id", "EDIT FIELDS", "focal", name_size=13)
    c.rect(560, 296, 200, 60, WHITE, "#c1c7dd", rx=8)
    c.text(574, 318, "OUTPUT", 9.5, INK_600, MONO, 700, ls="0.12em")
    c.text(574, 342, 'chat_id: "5550001234"', 11.5, INDIGO, MONO, 700)
    c.path([(660, 272), (660, 296)], "muted")
    c.legend([("box-#f3f4f9-#c1c7dd", "path you follow"), ("focal", "the value you need")], y=424)
    c.h = 440
    return c.render()


# ── 8 · done-looks-like board (HTML) ───────────────────────────────────────
def done_board():
    tiles = [
        ("Google · Sheets", "Your own OAuth app", "Credential says Account connected", "dropdown shows “Ready Delight Workbook”"),
        ("Google · Gmail", "OAuth credential", "Proof-of-life email arrives", "subject: Ready Delight – proof of life"),
        ("OpenRouter", "API key + credit limit", "Write greeting returns text", "output field: text"),
        ("Telegram", "Your own bot", "Message lands on your phone", "starts with ✅ Proof of life"),
        ("Chat ID", "From the exercise", "Edit Fields shows a number", "a number like 5550001234"),
        ("Exported JSON", "Download from n8n", "Search it for your key", "0 matches — names and IDs only"),
    ]
    cells = "".join(f'<div class="tile go"><div class="tk">{a}</div><div class="tt">{b}</div><div class="tp">{c}</div>'
                    f'<div class="sig">{md(d)}</div></div>' for a, b, c, d in tiles)
    return f'<div class="tiles fill" style="grid-template-columns:repeat(3,1fr)">{cells}</div>'


# ── 8 · folders: one per module, one shared ──────────────────────────────────
def folder_tree():
    c = Canvas("w01-wed-folders", "One course folder, one folder per module, one shared folder",
               "Folder tree in n8n: a Pora-Cohort7-Phase3-Automation folder holds Module 01, Module 02 and Module 03 folders, more module folders added as each module starts, and a Shared folder; Module 01 opens to this module's demo and exercise workflows, and a workflow name is split into lesson, role and what it does.",
               780, 440)
    c.zone(10, 30, 330, 366, "Pora-Cohort7-Phase3-Automation")
    c.path([(320, 79), (378, 79)], "accent")
    rows = [("Module 01", "today's workflows", "focal"), ("Module 02", "AI content", "step"),
            ("Module 03", "marketing and leads", "step")]
    for i, (name, sub, kind) in enumerate(rows):
        c.node(30, 56 + i * 60, 290, 46, name, sub, kind=kind, name_size=13)
    c.node(30, 236, 290, 46, "Module 04, 05 …", "add each one as the module starts", kind="ghost", name_size=12)
    c.node(30, 314, 290, 58, "Shared", "reused workflows, like your bot", "EVERY MODULE", "store", name_size=13)
    # what Module 01 holds
    c.rect(380, 30, 390, 30 + 34 * len(WEEK1_NAMES) + 10, WHITE, "#c1c7dd", rx=10, layer="nodes")
    c.text(396, 52, f"INSIDE MODULE 01 · {len(WEEK1_NAMES)} WORKFLOWS", 9.5, INK_600, MONO, 700, layer="nodes", ls="0.12em")
    for i, n in enumerate(WEEK1_NAMES):
        y = 64 + i * 34
        c.rect(394, y, 362, 26, WHITE, "#d7dae1", rx=6, layer="nodes")
        c.text(406, y + 17, n, 10.5, INDIGO, MONO, layer="nodes")
    # the naming pattern
    c.zone(380, 238, 390, 158, "Name pattern", tone="link")
    c.text(396, 268, "L01 · Exercise · Find my Telegram chat ID", 11.5, INDIGO, MONO, 700)
    parts = [("L01", "LESSON", 72), ("Exercise", "ROLE", 84), ("Find my Telegram chat ID", "WHAT IT DOES", 178)]
    x = 396
    for name, tag, w in parts:
        c.node(x, 284, w, 54, name, "", tag, "brand", name_size=11.5)
        x += w + 4
    c.text(396, 364, "Role: Demo, Exercise or Homework.", 11, INK_600, TEXT)
    c.text(396, 382, "Same pattern in every module's folder.", 11, INK_600, TEXT)
    c.legend([("focal", "this module"), ("step", "module folder"), ("store", "shared folder"),
              ("box-#ffffff-#d7dae1", "workflow"), ("brand", "name part")], y=424)
    c.h = 440
    return c.render()


# ── 9 · error triage tree ──────────────────────────────────────────────────
def triage_tree():
    c = Canvas("w01-wed-triage", "Which node turned red, and what to do",
               "Decision tree: start from the failed node; Google, OpenRouter and Telegram branches each list the message you see and the fix.",
               1160, 440)
    root = (430, 12, 300, 56)
    cats = [("Google node", "Sheets or Gmail", 40), ("OpenRouter model", "the AI step", 430), ("Telegram node", "send or trigger", 820)]
    rcx = root[0] + root[2] / 2
    for i, (_, _, x) in enumerate(cats):
        cx = x + 150
        ax = rcx - 40 + i * 40
        if abs(ax - cx) < 1:
            c.path([(ax, 68), (ax, 104)], "brand")
        else:
            c.path([(ax, 68), (ax, 84), (cx, 84), (cx, 104)], "brand")
    leaves = {
        40: [("redirect_uri_mismatch", "Paste n8n's OAuth Redirect URL into your OAuth client exactly"),
             ("“Access blocked” / not verified", "Add your own Gmail under Audience → Test users"),
             ("“API … is disabled”", "Enable the Sheets or Gmail API in your project, wait a minute"),
             ("Now 401 / invalid_grant", "Sign-in expired after 7 days — open the credential, sign in again")],
        430: [("401 Unauthorized", "Key pasted with a space or revoked — create a new key, update once"),
              ("402 Payment required", "No credit left — top up, or use the instructor's capped key"),
              ("Model not found", "Copy the exact model ID from openrouter.ai/models")],
        820: [("400 Bad Request: chat not found", "You never pressed Start in your bot — open it, press Start"),
              ("Trigger never fires", "Another workflow is listening on the same bot — one bot, one listener")],
    }
    for name, sub, x in cats:
        c.node(x, 104, 300, 52, name, sub, kind="brand")
        for j, (sym, fix) in enumerate(leaves[x]):
            y = 164 + j * 60
            c.path([(x + 20, 156 if j == 0 else y - 33), (x + 20, y + 27), (x + 34, y + 27)], "muted", marker=False, width=1.2)
            c.rect(x + 34, y, 266, 54, WHITE, "#d7dae1", rx=8, layer="nodes")
            c.text(x + 46, y + 19, sym, 12, "#9e2626", TEXT, 700, layer="nodes")
            words, line, out = fix.split(), "", []
            for wd in words:
                if len(line) + len(wd) > 40:
                    out.append(line); line = wd
                else:
                    line = (line + " " + wd).strip()
            out.append(line)
            for k, ln in enumerate(out[:2]):
                c.text(x + 46, y + 35 + k * 14, ln, 11, INK_600, TEXT, layer="nodes")
    c.node(*root, "Which node turned red?", "open the execution, read the error", "START", "warn")
    c.legend([("warn", "start here"), ("brand", "where it failed"), ("box-#ffffff-#d7dae1", "symptom → fix")])
    return c.render()


def practice_board():
    qs = ["A classmate posts a screenshot that shows their API key. What do they do now, **in order**?",
          "Your OAuth **client secret** leaks. What can someone do with it — and what still needs **your** Google sign-in?",
          "You typed a key into an HTTP Request header field instead of a credential. Where has it ended up?"]
    q = "".join(f'<div class="tile"><div class="tk">Question {i}</div><div class="tt q">{md(t)}</div></div>'
                for i, t in enumerate(qs, 1))
    exitc = ("<div class=\"tile go\"><div class=\"tk\">Exit check · before you leave</div>"
             "<div class=\"tp todo\">✓ four credentials connected and named <b>Credential name - Your full name</b><br>"
             "✓ proof of life received on Telegram and Gmail<br>✓ chat ID saved somewhere you can find it<br>"
             "✓ OpenRouter key has a credit limit<br>✓ nothing activated on a shared bot</div></div>")
    return f'<div class="tiles fill" style="grid-template-columns:1fr 1fr">{q}{exitc}</div>'


SLIDES = [
    {"sec": "brief", "kind": "cover", "kicker": "Module 01 · Lesson 1",
     "title": "Credentials first, then everything else",
     "lede": "Today every student connects Google, OpenRouter and Telegram to n8n, then proves OpenRouter, Telegram and Gmail work with one small workflow.",
     "facts": [("90 min", "session"), ("4", "credentials"), ("3", "providers"), ("1", "proof-of-life run")]},

    {"sec": "brief", "kind": "figure", "kicker": "The brief · Ready Delight Foods", "title": "One person runs five jobs — the course takes them off, one module at a time",
     "lede": "A Lagos peanut brand: roasted groundnut, peanut butter, kuli-kuli. Every job below goes through the CEO, by hand. The green tags show which module automates it.",
     "figure": ceo_hub(), "cols": "1fr"},

    {"sec": "n8n", "kind": "figure", "kicker": "n8n · anatomy", "title": "Five things to point at on any n8n canvas",
     "lede": "This is the workflow you build today. Learn where each part lives and you can read any workflow in the course.",
     "figure": anatomy(),
     "aside": aside(steps=["**Trigger** — what starts the run: a button today, a schedule tomorrow.",
                           "**Node** — one step, named for what it does. The AI step writes the greeting.",
                           "**Sub-node** — the model plugs into the AI step from below; swap models here.",
                           "**Credential slot** — every service node points at a stored credential.",
                           "**Items** — the data on a wire: a list of JSON objects, like a list of Python dicts."],
                    note=("Habit", "Name nodes for the job: `Send to my Gmail` beats `Gmail1`."))},

    {"sec": "keys", "kind": "figure", "kicker": "Credentials · three kinds", "title": "Three credentials, three different blast radii",
     "lede": "Each provider hands n8n a different kind of secret. Know what a leak would cost before you paste anything.",
     "figure": credential_matrix(),
     "aside": aside(callout="Put a limit on anything that can spend money.",
                    steps=["Set a **credit limit on the OpenRouter key itself**, not only the account.",
                           "Allow Google **only the scopes** a workflow needs.",
                           "Make **one bot per student** — never share a token."],
                    note=("If it leaks", "Kill it first (the “How to kill it” column), then update the credential in n8n once.")),
     "cols": "1fr 300px"},

    {"sec": "keys", "kind": "figure", "kicker": "Credentials · your own Google app", "title": "Your own OAuth app: two values cross between Google and n8n",
     "lede": "You set this up before class with the pre-course guide. Everything happens in **your** Google Cloud project — the only traffic is one URL going to Google and one ID + secret coming back.",
     "figure": own_oauth_app(),
     "aside": aside(callout="One app, one user — you. That is why the 100-user cap never applies.",
                    steps=["Project `ready-delight-n8n` — check the top bar every step.",
                           "Enable Sheets, Gmail, Drive and Docs — each is its own API.",
                           "Consent screen: External, Testing, **you** as the only test user.",
                           "Web OAuth client with n8n's **exact** Redirect URL.",
                           "Paste ID + secret into n8n → Sign in with Google."],
                    note=("Lab", "First 10 minutes: confirm Account connected. Stuck? Pair with a neighbour and use the guide's error table.")),
     "source": "resources/google-oauth-setup-guide.md · n8n Google OAuth2 single-service credential docs"},

    {"sec": "keys", "kind": "figure", "kicker": "Credentials · OAuth", "title": "What happens when you click “Sign in with Google”",
     "lede": "n8n never sees your Google password. It gets a **token** limited to the scopes you allow — and Google lets you in because you listed yourself as a test user on your own app.",
     "figure": oauth_sequence(),
     "aside": aside(callout="A token is a permission slip, not a password.",
                    steps=["You start from the credential screen in n8n.",
                           "n8n sends you to Google with the scopes it wants.",
                           "Google shows **your own app** — “unverified” is expected.",
                           "You allow exactly what the workflow needs.",
                           "Google hands n8n the tokens; n8n encrypts them.",
                           "Every Sheets node sends that token, never a password…",
                           "…and gets your rows back."],
                    note=("Weekly", "Test-mode tokens expire after 7 days: reconnect Google before your first lesson of every week.")),
     "source": "Google OAuth 2.0 authorisation-code flow · n8n Google OAuth2 credential"},

    {"sec": "keys", "kind": "figure", "kicker": "Credentials · where they live", "title": "A secret moves once, into n8n — then only its name travels",
     "lede": "Providers issue the secret, n8n stores it encrypted, and nodes point at it by ID. That is why exported JSON is safe to commit.",
     "figure": secret_zones(),
     "aside": aside(callout="If you can see the key, so can everyone you show your screen to.",
                    table=(["Place", "Holds the secret?"],
                           [["Credential store", "Yes — encrypted"], ["Exported JSON", "No — name + ID"],
                            ["Node text field", "Yes — in plain text ✕"], ["Screenshot / chat", "Yes, if visible ✕"]]),
                    note=("Shared instance", "The instructor is admin on our n8n. On a client's system, the client owns the instance and the keys.")),
     "source": "n8n credential storage · exported workflow JSON (Module 1 files)"},

    {"sec": "lab", "kind": "figure", "kicker": "The lab · folders first", "title": "Give every module its own folder before you import anything",
     "lede": "Every module adds new workflows to your n8n. One course folder, a folder per module and a shared folder keep them easy to find, and the name tells you what each one is.",
     "figure": folder_tree(),
     "aside": aside(callout="When something breaks in Module 5, you know where to look.",
                    steps=["In n8n, open **Personal** → **⋯ Create folder inside**: `Pora-Cohort7-Phase3-Automation`.",
                           "Inside it, create `Module 01`; add the next module's folder when that module starts.",
                           "Add a `Shared` folder for workflows every module reuses, like your bot.",
                           "Open `Module 01` → **Create workflow** → **⋯ Import JSON**, so each file lands there.",
                           "Name your own builds the same way: `L02 · Homework · …`."],
                    note=("Already imported?", "Open the workflow's **⋯** menu → **Move** and pick its module's folder.")),
     "source": "Course folder layout · names from the Module 1 workflow files"},

    {"sec": "lab", "kind": "figure", "kicker": "The lab · proof of life", "title": "One run tests three credentials, in order",
     "lede": "The demo calls three services in a row. If a credential is wrong, the run stops at that hop with a recognisable error. Lesson 2 tests Google Sheets.",
     "figure": proof_trace(),
     "aside": aside(steps=["Import `l01-demo-proof-of-life.json`.",
                           "Attach your OpenRouter, Telegram and Gmail credentials; set your chat ID and Gmail address.",
                           "Click **Execute workflow**.",
                           "Red node? Match it to the red chip under that hop.",
                           "Both messages arrive → you are done."],
                    note=("Cost", "One greeting is a few hundred tokens — check the OpenRouter activity page after the run.")),
     "source": "Workflow: L01 · Demo · Send proof-of-life greeting · lecture-materials/workflows/"},

    {"sec": "lab", "kind": "figure", "kicker": "The lab · exercise", "title": "Your chat ID is three levels deep in every message",
     "lede": "Telegram sends n8n one JSON object per message. Follow `message → chat → id` and drag it into the empty field.",
     "figure": chat_id_json(),
     "aside": aside(steps=["Import `l01-exercise-find-chat-id.json`.",
                           "Open the trigger → **Listen for test event**.",
                           "Message your bot anything.",
                           "Drag `message.chat.id` into `chat_id`.",
                           "Save the number — every Telegram send needs it."],
                    note=("Know this", "In a private chat `chat.id` equals `from.id`. Group chats have negative IDs.")),
     "source": "Pinned Telegram update from the n8n test run of the solution workflow · names are fictional"},

    {"sec": "check", "kind": "figure", "kicker": "Done looks like", "title": "Six signals that the lab worked",
     "lede": "Tick each one before the session ends. Each tile names the test and the exact thing you should see.",
     "figure": done_board(), "cols": "1fr"},

    {"sec": "fix", "kind": "figure", "kicker": "When it breaks", "title": "Read the red node first — the fix depends on which one it is",
     "lede": "Almost every lab failure is one of these nine. Open the failed execution, find the red node, then follow its branch.",
     "figure": triage_tree(), "cols": "1fr"},

    {"sec": "fix", "kind": "figure", "kicker": "Practice · 5 minutes in pairs", "title": "Three questions, then the exit check",
     "lede": "No homework today. Lesson 2 sets the homework for this module.",
     "figure": practice_board(), "cols": "1fr"},
]
