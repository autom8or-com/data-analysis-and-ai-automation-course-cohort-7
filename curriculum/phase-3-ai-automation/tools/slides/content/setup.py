"""Setup deck: everything a student does before Lesson 1. The setup videos take their instructions from it.

Steps and values follow resources/credentials-setup-guide.md and google-oauth-setup-guide.md. Diagrams shared with
Lesson 1 are imported from w01_wed, so the two decks cannot disagree. Order check is the practice workflow built in
the n8n tour; it needs no credentials.
"""
from deck import AMBER_600, GOLD_100, INDIGO, INK_600, MONO, TEXT, WHITE, aside, md
from draw import Canvas
from w01_wed import anatomy, chat_id_json, folder_tree, own_oauth_app, proof_trace, triage_tree

META = {
    "title": "Setup — Get ready for Lesson 1",
    "brand": "PORA Academy · <b>Phase 3</b> · AI Automation",
    "session": "Setup",
    "source": "Ready Delight Foods teaching case · PORA Academy Cohort 7",
    "sections": [("start", "Start"), ("creds", "Credentials"), ("home", "Folders + GitHub"),
                 ("run", "First test run"), ("tour", "n8n tour"), ("ready", "Ready")],
}


def four_logins():
    c = Canvas("setup-logins", "Four credentials and what each one lets n8n do",
               "Four rows: each credential, named with the student's full name, connects n8n to one service: Google Sheets, Gmail, OpenRouter and Telegram.",
               780, 440)
    c.zone(10, 30, 330, 366, "Saved in n8n · your credentials", tone="accent")
    rows = [("Google Sheets - Ada Obi", "sign in with Google", "Google Sheets", "read and write your workbook"),
            ("Gmail - Ada Obi", "sign in with Google", "Gmail", "send email from your address"),
            ("OpenRouter - Ada Obi", "API key", "OpenRouter", "ask an AI model to write"),
            ("Telegram - Ada Obi", "bot token", "Telegram", "send messages from your own bot")]
    for i, (cred, how, svc, what) in enumerate(rows):
        y = 56 + i * 86
        c.path([(320, y + 32), (450, y + 32)], "link")
        c.node(30, y, 290, 64, cred, how, kind="store")
        c.node(450, y, 310, 64, svc, what, kind="external")
    c.legend([("store", "credential, made once"), ("arrow-link", "lets n8n act for you"), ("external", "service")], y=424)
    c.h = 440
    return c.render()


def exact_values():
    rows = [("1", "Project name", "`ready-delight-n8n`", "Top bar shows this name in every step"),
            ("2", "APIs to enable", "Google Sheets · Gmail · Google Drive · Google Docs", "Each one says enabled"),
            ("3", "App, audience", "`Ready Delight n8n`, then External", "The app stays in Testing"),
            ("3", "Domain", "`aiautom8or.com`", "Under Branding. No `pora.` in front, no `https`"),
            ("3", "Test user", "Your own Gmail", "Skip this and Google blocks you"),
            ("4", "OAuth client", "Web application, named `n8n`", "Google shows an ID and a secret"),
            ("4", "Redirect URI", "`https://pora.aiautom8or.com/rest/oauth2-credential/callback`", "Same as the address in n8n, no spaces"),
            ("5", "In n8n", "Paste ID and secret, then Sign in with Google", "**Account connected**")]
    body = "".join(f'<tr><td class="rowh">{n} · {w}</td><td>{md(v)}</td><td>{md(e)}</td></tr>' for n, w, v, e in rows)
    return ('<table class="mx"><thead><tr><th>Step</th><th>Type or choose this</th><th>What you should see</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')


def two_keys():
    c = Canvas("setup-keys", "Getting an OpenRouter key and a Telegram bot token into n8n",
               "Two lanes. OpenRouter: add credit, create a key with a limit, paste it into n8n. Telegram: message BotFather, copy the token, paste it into n8n, then press Start on the new bot.",
               780, 440)
    c.zone(10, 34, 760, 160, "OpenRouter · the AI models", tone="link")
    c.zone(10, 230, 760, 160, "Telegram · your own bot", tone="accent")
    w, h, xs = 164, 74, [26, 215, 404, 593]
    top = [("Add $10 credit", "openrouter.ai", "1", "external"), ("Create a key", "name: pora-n8n", "2", "external"),
           ("Set a credit limit", "on the key itself", "3", "warn"), ("Paste into n8n", "OpenRouter - your name", "4", "focal")]
    low = [("Message @BotFather", "send /newbot", "1", "external"), ("Name your bot", "username ends in bot", "2", "external"),
           ("Paste the token", "Telegram - your name", "3", "focal"), ("Press Start", "in your new bot", "4", "warn")]
    for y, row in ((78, top), (274, low)):
        for i, (name, sub, n, kind) in enumerate(row):
            if i:
                c.path([(xs[i - 1] + w, y + h / 2), (xs[i], y + h / 2)], "brand")
            c.node(xs[i], y, w, h, name, sub, "STEP " + n, kind, name_size=12.5)
    c.legend([("external", "on their site"), ("focal", "in n8n"), ("warn", "students forget this one")], y=422)
    c.h = 438
    return c.render()


def github_flow():
    c = Canvas("setup-github", "From the course site to your own GitHub repository",
               "The proof-of-life file goes from the course site to the Downloads folder and then into the public repository. A file exported from n8n must first have the name, email address and chat ID replaced with placeholders.",
               780, 440)
    c.zone(540, 34, 230, 356, "GitHub · public", tone="link")
    c.path([(210, 108), (290, 108)], "brand")
    c.path([(480, 108), (560, 108)], "brand")
    c.label(510, 92, "UPLOAD")
    c.path([(210, 302), (290, 302)], "warn")
    c.path([(480, 302), (560, 302)], "warn")
    c.label(510, 286, "THEN")
    c.node(20, 72, 190, 72, "Course site", "learn.aiautom8or.com", "DOWNLOAD", "step")
    c.node(290, 72, 190, 72, "Downloads folder", "l01-demo-proof-of-life.json", "SAFE AS IT IS", "focal", name_size=12.5)
    c.node(20, 266, 190, 72, "Your own n8n", "a workflow you exported", "LATER", "step")
    c.rect(290, 226, 190, 152, GOLD_100, AMBER_600, rx=8, layer="nodes")
    c.text(385, 250, "REPLACE FIRST", 9.5, "#7a4f12", MONO, 700, "middle", "over", ls="0.12em")
    for i, t in enumerate(["your name", "your email address", "your chat ID", "any key you typed in"]):
        c.text(308, 278 + i * 24, "✕  " + t, 12, "#7a4f12", MONO)
    c.node(560, 72, 190, 72, "Proof of life", "your first workflow", "FIRST FILE", "brand", name_size=12.5)
    c.node(560, 168, 190, 72, "README.md", "explains the project", "FRONT PAGE", "brand", name_size=12.5)
    c.node(560, 266, 190, 72, "Your workflows", "added after each lesson", kind="ghost", name_size=12.5)
    c.text(655, 366, "ready-delight-automation", 11.5, INDIGO, MONO, 700, "middle")
    c.legend([("focal", "no personal details"), ("warn", "clean before upload"), ("ghost", "comes later")], y=424)
    c.h = 440
    return c.render()


def order_check():
    c = Canvas("setup-order-check", "Order check: the workflow built in the n8n tour",
               "Five nodes: a manual trigger, Edit Fields holding a sample order of 60 packs, an If node asking whether quantity is greater than 50, then Alert the CEO on true and Thank the customer on false.",
               780, 440)
    c.path([(150, 166), (190, 166)], "brand")
    c.path([(350, 166), (390, 166)], "brand")
    c.path([(530, 150), (556, 150), (556, 96), (596, 96)], "accent")
    c.path([(530, 182), (556, 182), (556, 236), (596, 236)], "muted")
    c.label(548, 112, "TRUE", color="#00673e", anchor="end")
    c.label(548, 220, "FALSE", anchor="end")
    c.node(10, 130, 140, 72, "Trigger manually", "you click", "START", "person", name_size=12)
    c.node(190, 130, 160, 72, "Edit Fields", "the sample order", "DATA", "step")
    c.node(390, 130, 140, 72, "If", "quantity > 50", "QUESTION", "warn")
    c.node(596, 60, 174, 72, "Alert the CEO", "more than 50 packs", "LARGE ORDER", "focal")
    c.node(596, 200, 174, 72, "Thank the customer", "50 packs or fewer", "NORMAL ORDER", "step", name_size=12.5)
    c.path([(270, 202), (270, 300)], "muted", dashed=True, marker=False, width=1)
    c.rect(110, 300, 420, 92, WHITE, "#c1c7dd", rx=8, layer="nodes")
    c.text(126, 320, "WHAT YOU TYPE IN EDIT FIELDS", 9.5, INK_600, MONO, 700, layer="nodes", ls="0.12em")
    for i, (k, t, v) in enumerate([("customer", "String", "Adewale Stores"), ("product", "String", "Roasted Groundnut 250g"),
                                   ("quantity", "Number", "60")]):
        hot = k == "quantity"
        c.text(126, 341 + i * 18, k, 11.5, INDIGO, MONO, 700, layer="nodes")
        c.text(216, 341 + i * 18, t, 11.5, "#00673e" if hot else INK_600, MONO, 700 if hot else 400, layer="nodes")
        c.text(296, 341 + i * 18, v, 11.5, INDIGO, MONO, layer="nodes")
    c.legend([("person", "trigger"), ("warn", "decides"), ("arrow-accent", "path for 60 packs"), ("arrow-muted", "path not taken")], y=424)
    c.h = 440
    return c.render()


def trigger_types():
    rows = [("Trigger manually", "You click a button", "Testing and practice", "Setup"),
            ("On a schedule", "The clock reaches the time you set", "A stock report every morning", "Lesson 2"),
            ("On form submission", "Someone sends a form", "A customer places an order", "Module 3"),
            ("On app event", "Something happens in another app", "A message reaches your Telegram bot", "Your chat ID"),
            ("On webhook call", "Another system calls your workflow's address", "A website sends new data to n8n", "—"),
            ("When executed by another workflow", "One of your workflows calls it", "A helper that many workflows share", "Module 7"),
            ("On chat message", "Someone writes in a chat", "Asking an AI a question", "—")]
    body = "".join(f'<tr><td class="rowh">{a}</td><td>{b}</td><td>{x}</td><td>{w}</td></tr>' for a, b, x, w in rows)
    return ('<table class="mx"><thead><tr><th>Trigger</th><th>It starts when</th><th>Example</th><th>You first use it in</th></tr></thead>'
            f'<tbody>{body}</tbody></table>')


def text_or_number():
    c = Canvas("setup-type-error", "Text or number: the most common beginner error",
               "With quantity set to String the If node stops with a wrong type error; with quantity set to Number it answers the question and the run continues.",
               780, 440)
    for y, tone, typ, val, sub, res, rsub, kind in (
            (56, "danger", "Type: String", '"60"', "text that looks like a number", "Wrong type", "expected a number", "danger"),
            (236, "accent", "Type: Number", "60", "a number n8n can compare", "True", "goes to Alert the CEO", "focal")):
        c.zone(10, y - 22, 760, 150, "What breaks" if tone == "danger" else "What works", tone=tone)
        c.path([(220, y + 52), (290, y + 52)], tone)
        c.path([(490, y + 52), (560, y + 52)], tone)
        c.node(30, y + 12, 190, 80, "quantity = " + val, sub if len(sub) < 26 else "text, not a number", typ.upper(), "step")
        c.node(290, y + 12, 200, 80, "If", "is quantity > 50 ?", "SAME QUESTION", "brand")
        c.node(560, y + 12, 190, 80, res, rsub, "RESULT", kind)
    c.legend([("arrow-danger", "stops here"), ("arrow-accent", "run continues"), ("focal", "right answer")], y=424)
    c.h = 440
    return c.render()


def ready_board():
    tiles = [("Setup 2 · credentials", "Google Sheets and Gmail", "Both credentials are open and signed in", "Account connected"),
             ("Setup 2 · credentials", "OpenRouter and Telegram", "Both keys were tested by n8n", "Connection tested successfully"),
             ("Setup 3 · folders + GitHub", "Your folders in n8n", "`Module 01` and `Shared` sit inside the course folder", "Pora-Cohort7-Phase3-Automation"),
             ("Setup 3 · folders + GitHub", "Your repository", "It is public and shows a README and one file", "ready-delight-automation"),
             ("Setup 4 · first test run", "Two messages arrived", "One on Telegram, one in Gmail. Post the Telegram one in the group", "✅ Proof of life"),
             ("Setup 5 · n8n tour", "Order check works", "60 packs goes to Alert the CEO. 20 packs goes to Thank the customer", "2 runs, 2 different paths")]
    return ('<div class="tiles fill" style="grid-template-columns:repeat(3,1fr)">' + "".join(
        f'<div class="tile go"><div class="tk">{a}</div><div class="tt">{b}</div><div class="tp">{md(x)}</div><div class="sig">{d}</div></div>'
        for a, b, x, d in tiles) + "</div>")


SLIDES = [
    {"sec": "start", "kind": "cover", "kicker": "Setup · before Lesson 1", "title": "Set up once, then build",
     "lede": "Connect your accounts, give your work a home, prove it all runs, and find your way around n8n.",
     "facts": [("4", "credentials"), ("1", "GitHub repository"), ("1", "real test run"), ("1", "practice workflow")]},

    {"sec": "creds", "kind": "figure", "kicker": "Credentials · what they are", "title": "Four saved logins let n8n act for you",
     "lede": "You make each one once, then choose it from a list in every workflow.",
     "figure": four_logins(),
     "aside": aside(callout="Keys go into n8n credentials, and nowhere else.",
                    steps=["Log in to `pora.aiautom8or.com`.", "Open Google Cloud console, OpenRouter and Telegram.",
                           "Name each credential like this: `Gmail - Your Full Name`.",
                           "Put one space on each side of the hyphen."],
                    note=("Never", "Put a key in a Sheet, a chat, a screenshot or GitHub."))},

    {"sec": "creds", "kind": "figure", "kicker": "Credentials · Google", "title": "Your own Google app is the door n8n uses",
     "lede": "One address goes from n8n to Google. One ID and one secret come back.",
     "figure": own_oauth_app(),
     "aside": aside(steps=["**Project:** create it and stay inside it.", "**APIs:** turn on all four.",
                           "**Consent screen:** describe your app and add yourself as a test user.",
                           "**OAuth client:** paste the address from n8n.", "**Connect:** paste the ID and secret into n8n, then sign in."],
                    note=("Next slide", "The exact words to type at each step."))},

    {"sec": "creds", "kind": "figure", "kicker": "Credentials · Google", "title": "Type these exactly",
     "lede": "The step numbers match the diagram on the slide before. Most problems come from one wrong character here.",
     "figure": exact_values(), "cols": "1fr", "source": "Full written steps: learn.aiautom8or.com/google-setup"},

    {"sec": "creds", "kind": "figure", "kicker": "Credentials · OpenRouter and Telegram", "title": "Two keys, about five minutes each",
     "lede": "OpenRouter gives your workflows an AI model. Telegram gives them a bot that can message you.",
     "figure": two_keys(),
     "aside": aside(steps=["Copy the OpenRouter key straight away. It is shown only once.",
                           "Set a credit limit, so a mistake cannot spend everything.",
                           "Your bot is yours alone. `pora_quiz_bot` is the class bot.",
                           "Press **Start** in your new bot, or it cannot message you."],
                    note=("Done when", "n8n says the connection was tested successfully, for both.")),
     "source": "Full written steps: learn.aiautom8or.com/credentials-setup"},

    {"sec": "home", "kind": "figure", "kicker": "Folders in n8n", "title": "Give every module its own folder",
     "lede": "One course folder, one folder for each module, and one shared folder. The name tells you what each workflow is.",
     "figure": folder_tree(),
     "aside": aside(steps=["Open **Personal**, then **Create folder**: `Pora-Cohort7-Phase3-Automation`.",
                           "Inside it, create `Module 01`.", "Create `Shared` beside it.",
                           "Add the next module's folder when that module starts."],
                    note=("Name pattern", "`L01` is the lesson, then the role, then what it does.")),
     "source": "Course folder layout · names from the Module 1 workflow files"},

    {"sec": "home", "kind": "figure", "kicker": "GitHub", "title": "One public repository shows what you built",
     "lede": "It keeps a safe copy of your work, and anyone can see it. So check each file before you upload it.",
     "figure": github_flow(),
     "aside": aside(steps=["Create a repository: `ready-delight-automation`.", "Choose **Public**, and add a README.",
                           "Download `l01-demo-proof-of-life.json` from the course site.",
                           "In GitHub: **Add file**, **Upload files**, **Commit changes**."],
                    note=("If a key gets out", "Cancel it where you made it, then create a new one."))},

    {"sec": "run", "kind": "figure", "kicker": "First test run · chat ID", "title": "Your chat ID tells the bot who to message",
     "lede": "Telegram sends n8n one block of data for each message. Follow `message`, then `chat`, then `id`.",
     "figure": chat_id_json(),
     "aside": aside(steps=["Import `l01-exercise-find-chat-id.json` into `Module 01`.",
                           "Open the trigger and choose your Telegram credential.", "Click **Execute step**, then message your bot.",
                           "Drag `message.chat.id` into `chat_id`.", "Run the second node, and save the number."],
                    note=("Yours is different", "The number here belongs to a made-up student.")),
     "source": "Telegram update from an n8n test run · names are fictional"},

    {"sec": "run", "kind": "figure", "kicker": "First test run · the workflow", "title": "Five nodes, one job each",
     "lede": "This is proof of life. Follow the numbers, and open one node at a time.",
     "figure": anatomy(),
     "aside": aside(steps=["**Trigger:** starts the run when you click.", "**AI step:** holds the instruction for the greeting.",
                           "**Model:** the AI itself. It plugs in from below.", "**Credential slot:** choose the one with your name.",
                           "**Items:** the data passed to the next node."],
                    note=("You change", "Three credentials, your chat ID and your email address. Nothing else."))},

    {"sec": "run", "kind": "figure", "kicker": "First test run · expected outcome", "title": "One run tests three of your credentials",
     "lede": "OpenRouter, then Telegram, then Gmail. If one is wrong, the run stops there. You test Google Sheets in Lesson 2.",
     "figure": proof_trace(),
     "aside": aside(steps=["Import `l01-demo-proof-of-life.json` into `Module 01`.",
                           "Set each node: your credential, your chat ID, your email address.", "Click **Execute workflow**.",
                           "Red node? Match it to the red label at that stop.", "Two messages arrive, so you are done."],
                    note=("Your proof", "Post a screenshot of the Telegram message in the class group.")),
     "source": "Workflow: L01 · Demo · Send proof-of-life greeting"},

    {"sec": "run", "kind": "figure", "kicker": "First test run · when it breaks", "title": "Read the red node first",
     "lede": "Find the node that failed, read its message, then follow its branch to the fix.",
     "figure": triage_tree(), "cols": "1fr"},

    {"sec": "tour", "kind": "figure", "kicker": "n8n tour · what you build", "title": "Order check: more than 50 packs, alert the CEO",
     "lede": "A practice workflow for Ready Delight. It needs no credentials, so you can build it straight away.",
     "figure": order_check(),
     "aside": aside(steps=["**Trigger manually:** starts when you click.", "**Edit Fields:** type the sample order.",
                           "**If:** is quantity greater than 50?", "**True:** `Alert the CEO` writes a message.",
                           "**False:** `Thank the customer` writes another."],
                    note=("Expect this", "60 is more than 50, so only the true path runs."))},

    {"sec": "tour", "kind": "figure", "kicker": "n8n tour · an error to know", "title": "Text or number? The type decides if the question works",
     "lede": "The value looks the same on screen. n8n treats it differently.",
     "figure": text_or_number(),
     "aside": aside(steps=["Open **Edit Fields** and set quantity to **String**.", "Run it. The **If** node turns red.",
                           "Read the message: wrong type.", "Set quantity back to **Number**, and run again."],
                    note=("In plain words", "n8n got text where it needed a number."))},

    {"sec": "tour", "kind": "figure", "kicker": "n8n tour · types of workflow", "title": "The trigger decides when a workflow runs",
     "lede": "Every workflow starts with one. Choose it by asking: what should set this off?",
     "figure": trigger_types(), "cols": "1fr"},

    {"sec": "ready", "kind": "figure", "kicker": "Ready for Lesson 1", "title": "Six signs that your setup is complete",
     "lede": "Tick each one before your first class. If one is missing, ask in the class group.",
     "figure": ready_board(), "cols": "1fr",
     "source": "Google sign-ins last 7 days: reconnect both before your first class of every week"},
]
