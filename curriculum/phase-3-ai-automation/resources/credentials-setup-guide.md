# Set up your credentials on PORA n8n
## Phase 3 · AI Automation · do this before Lesson 1

A **credential** is a saved login that lets n8n act for you: read your Sheet, send your email, message
your bot. You make each one once, then pick it from a list in every workflow.

## The addresses you need

| What | Address |
|---|---|
| PORA n8n (log in here) | <https://pora.aiautom8or.com> |
| Slides, workflow files and these guides | <https://learn.aiautom8or.com> |
| Google **Authorized redirect URI** | `https://pora.aiautom8or.com/rest/oauth2-credential/callback` |
| Google **Authorized domain** | `aiautom8or.com` |

## The naming rule

Name every credential like this, with a space on each side of the hyphen:

> **Credential name - Your full name**

If your name is Ada Obi, your credentials are:

| Credential | Name it exactly |
|---|---|
| Google Sheets | `Google Sheets - Ada Obi` |
| Gmail | `Gmail - Ada Obi` |
| OpenRouter | `OpenRouter - Ada Obi` |
| Telegram | `Telegram - Ada Obi` |
| Google Drive (Module 4) | `Google Drive - Ada Obi` |
| Google Docs (Module 4) | `Google Docs - Ada Obi` |
| Second Telegram bot (Module 6) | `Telegram Agent - Ada Obi` |

Use the same name you registered with, spelled the same way every time. The whole class shares one n8n
server, so the instructor needs your name to find your credential when you ask for help.

**To rename one:** open **Credentials**, open the credential, click its name at the top, type the new name, save.

---

## 1. Join PORA n8n
1. Open the invite sent to you by email (check Spam) or by the instructor.
2. Enter your full name and choose a password you use nowhere else.
3. From then on, log in at <https://pora.aiautom8or.com>.

## 2. Google: Sheets and Gmail (about 25 minutes)
This is the longest one, so do it before class. Follow the
[Google sign-in guide](https://learn.aiautom8or.com/google-setup), then come back here.

**Done when:** `Google Sheets - Your Name` and `Gmail - Your Name` both say **Account connected**.

## 3. OpenRouter: the AI models (about 5 minutes)
1. Sign up at [openrouter.ai](https://openrouter.ai) and add **$10** of credit. Below $10, the free models
   stop at 50 requests a day.
2. Open **Keys → New key**. Name it `pora-n8n`. For **Expiration**, choose 90 days. For the
   **credit limit**, choose **Custom amount** and type `5`, so a mistake can't spend everything.
3. Copy the key now. OpenRouter shows it only once.
4. In n8n: **Credentials → Add credential → OpenRouter**, paste it into **API Key**.
5. Name it `OpenRouter - Your Name` and save.

**Done when:** n8n says the connection was tested successfully.

## 4. Telegram: your own bot (about 5 minutes)
1. In Telegram, open **@BotFather** (blue tick) and send `/newbot`.
2. Give it a name, then a username ending in `bot`.
3. Copy the token BotFather sends you.
4. In n8n: **Credentials → Add credential → Telegram API**, paste it into **Access Token**.
5. Name it `Telegram - Your Name` and save.
6. Open your new bot in Telegram and press **Start**. A bot can't message you until you do.

**Done when:** n8n says the connection was tested successfully. One bot per student: never share yours.

---

## What you can and can't do on PORA n8n

| | |
|---|---|
| **Your work is private to you** | Classmates can't see your workflows or credentials. The instructor, as owner of the server, can open them. |
| **You can't share inside n8n** | Our edition has no sharing button. To give someone a workflow, download it and send the file. They attach their own credentials. |
| **You can't install extra nodes** | Community nodes are turned off for security. Everything in the course uses built-in nodes. |
| **The server is shared** | At most 10 automatic runs happen at once across the class; the rest wait their turn. Don't schedule anything every minute, and switch off workflows you no longer need. |
| **Run history is temporary** | Old runs are deleted after about 14 days, or sooner when the server is busy. Keep your own copy of anything you need to show. |

## Keep it safe
- Put keys **only** in n8n credentials: never in a node field, a Sheet, a screenshot, a chat or GitHub.
- Files you download from n8n contain the credential's **name**, not the key. Your name will be visible in
  them, so remember that before you publish a workflow file.
- **If a key leaks:** cancel it where you made it (OpenRouter **Keys**, or BotFather `/revoke`), create a new
  one, and paste it into the same n8n credential. Every workflow using it recovers.
- Google sign-ins expire every 7 days. Open the credential, click **Switch account** and choose the same Gmail
  before your first lesson of every week.

## Ready for Lesson 1?
- [ ] I can log in at pora.aiautom8or.com
- [ ] Google Sheets and Gmail say **Account connected**
- [ ] OpenRouter has $10 and my key has a credit limit
- [ ] I pressed **Start** on my own bot
- [ ] All four credentials are named **Credential name - My full name**
