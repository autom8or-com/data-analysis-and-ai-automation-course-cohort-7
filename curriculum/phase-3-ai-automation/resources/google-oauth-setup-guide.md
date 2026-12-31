# Set up your own Google OAuth app for n8n
## Phase 3 · AI Automation · do this before Lesson 1

**Time:** about 25 minutes, once. **Cost:** free — no billing account needed.

Every student creates their **own** Google Cloud project and OAuth client. n8n uses it to sign in to
*your* Google account and read *your* Ready Delight workbook and send from *your* Gmail.

**Why your own, not a shared course app?** Google lets an unverified app that asks for Gmail and
Sheets access have at most **100 users over the app's whole life**, and a cohort is bigger than that.
An app with one user — you — never hits the limit. You also learn what an OAuth client really is,
which is the point of Module 1.

**Before you start**
- You have accepted your **PORA n8n** invite and can log in.
- You can log in at **<https://pora.aiautom8or.com>**, our PORA n8n address.
- For the other credentials (OpenRouter, Telegram), see the
  [credentials guide](https://learn.aiautom8or.com/credentials-setup).
- Use the same Gmail address for every step.

---

### Step 1 — Create a project
1. Go to [console.cloud.google.com](https://console.cloud.google.com/) and sign in with your course Gmail.
2. Project dropdown (top bar) → **New project** → name it `ready-delight-n8n` → **Create**.
3. Make sure the top bar now shows **ready-delight-n8n**. Every step below happens inside this project.

### Step 2 — Turn on four APIs
**APIs & Services → Library.** Search for each one, open it, click **Enable**:

| API | Used for |
|---|---|
| Google Sheets API | your Ready Delight workbook |
| Gmail API | sending reports and replies |
| Google Drive API | invoices and files (Module 4) |
| Google Docs API | the invoice template (Module 4) |

Sheets and Docs each need their **own** API — enabling Drive alone is not enough.

### Step 3 — Set up the consent screen (your app's identity)
1. **APIs & Services → OAuth consent screen** → **Get started**.
2. **App name:** `Ready Delight n8n`. **User support email:** your Gmail. → **Next**.
3. **Audience:** **External** → **Next**. (Your app is now in **Testing** mode — that is what we want.)
4. **Contact email:** your Gmail → **Next** → accept the policy → **Create**.
5. Left menu **Branding** → **Authorized domains** → **Add domain** → type
   `aiautom8or.com` (without `pora.` or `https://`) → **Save**.
6. Left menu **Audience** → **Test users** → **Add users** → **your own Gmail** → **Save**.
   **Skip this and Google will block you with "Access blocked".**

### Step 4 — Create the OAuth client
1. Open PORA n8n in another tab → **Credentials → Add credential → Google Sheets OAuth2 API**.
   Copy the **OAuth Redirect URL** shown at the top. Leave this tab open.
2. Back in Google, in the left menu: **Clients → Create client**.
3. **Application type:** **Web application**. **Name:** `n8n`.
4. **Authorized redirect URIs → Add URI** → paste the n8n **OAuth Redirect URL**.
   It must be exactly `https://pora.aiautom8or.com/rest/oauth2-credential/callback`.
   Leave the box about an AI-powered agent empty.
5. **Create.** Google shows your **Client ID** and **Client secret**.
   Copy both into a private note now — Google may not show the secret again — and **never** into a Sheet, a chat or GitHub.

### Step 5 — Connect n8n
1. In the n8n Google Sheets credential: paste **Client ID** and **Client Secret**.
2. Click **Sign in with Google** → choose your Gmail.
3. Google warns **"Google hasn't verified this app"**. That is expected — it is *your* app.
   Click **Continue**, tick the permissions, **Continue**.
4. Name it `Google Sheets - Your Full Name` (for example `Google Sheets - Ada Obi`) → **Save**. You should see **Account connected**.
5. Repeat **Add credential** for **Gmail OAuth2 API**, using the **same Client ID and secret**
   (one OAuth client serves all your Google credentials). Name it `Gmail - Your Full Name`. Drive and Docs can wait until Module 4.

---

### If it goes wrong

| What you see | Cause | Fix |
|---|---|---|
| `Error 400: redirect_uri_mismatch` | The redirect URI in Google doesn't match n8n's exactly | Copy the OAuth Redirect URL from n8n again and paste it with no spaces, same `https://` |
| "Access blocked: … has not completed the Google verification process" | You are not a test user on your own app | Step 3.6 — add your Gmail under **Audience → Test users** |
| `invalid_client` | Client ID or secret pasted wrong | Copy the Client ID again from **Credentials → your OAuth client**; if you no longer have the secret, add a new secret there and delete the old one |
| "Google Sheets API has not been used in project … or it is disabled" | The API isn't enabled in this project | Step 2 — enable it, wait a minute, try again |
| Worked last week, now `401` / `invalid_grant` | Testing-mode sign-ins expire after 7 days | Open the credential in n8n → **Switch account** → choose the same Gmail. We do this before the first lesson of every week |
| You are in the wrong project | The top-bar project isn't `ready-delight-n8n` | Switch project, then redo the step |

**Bring to Lesson 1:** the Google Sheets credential saying **Account connected**. If you are stuck, bring
a screenshot of the exact error — the first 20 minutes of the lab are for fixing these.

**Keep it safe:** your client secret lets someone impersonate your app. If it leaks, open the OAuth
client in Google, add a new secret, delete the old one, then paste the new one into your n8n credentials.
