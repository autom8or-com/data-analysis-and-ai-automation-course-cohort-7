# Deploying the Phase 3 presentation app on Coolify

**Live at <https://learn.aiautom8or.com>.** Coolify → Automation project → `pora-phase3-slides`. Pushes to `main` that touch Phase 3 redeploy it. The steps below are for setting it up again elsewhere.

The app is public: anyone with the link can browse the released decks and download the demo and exercise workflows. Solutions are gitignored, so they are never in the repo or the image.

## What the server needs

- The Coolify server that already runs n8n (any Docker host works the same way)
- A subdomain for the app, e.g. `learn.<your-domain>`
- About 256–512 MB of RAM; no database, no secrets, no environment variables

## One-time setup

1. **DNS:** add an A record for the subdomain pointing at the server's IP.
2. **Coolify → Project → New resource → Public/Private Repository** (private repos need the Coolify GitHub App or a deploy key).
   - Repository: this repo, branch `main`
   - **Build pack:** Dockerfile
   - **Base directory:** `/` (the build context must be the repo root)
   - **Dockerfile location:** `/curriculum/phase-3-ai-automation/app/Dockerfile`
   - **Ports exposes:** `8501`
   - **Domains:** `https://learn.<your-domain>` — Coolify's proxy issues the HTTPS certificate
3. **Health check:** the image has one built in (`/_stcore/health`); Coolify picks it up. If you set one in the UI instead, use path `/_stcore/health`, port `8501`.
4. **Auto deploy:** turn on "Auto Deploy" so every push to `main` redeploys.
5. Deploy, then open the domain and check the home page, one deck, Full screen and a workflow download.

If the domain goes through Cloudflare, keep **WebSockets** on (Network tab). Streamlit cannot run without them; the symptom is a page stuck on "Connecting…".

## Releasing a week

1. Build the decks locally: `python curriculum/phase-3-ai-automation/tools/slides/build.py` (the server never builds them), and run `qa.py` until it passes.
2. Make sure the week's two `solutions/` folders are listed in `.gitignore`.
3. Commit the week folder (`deck.html`, lesson plans, demo and exercise JSON) and merge to `main`.
4. Coolify redeploys; the new week appears in the top menu on its own, because the app lists whatever week folders exist.

## Test the image locally (optional)

From the repo root, with Docker running:

```bash
docker build -f curriculum/phase-3-ai-automation/app/Dockerfile -t pora-phase3-app .
docker run --rm -p 8501:8501 pora-phase3-app
```

Then open http://localhost:8501.

## Notes

- Built from GitHub, the image only holds committed files, which is how progressive disclosure carries over to the site. `.dockerignore` (repo root) also drops `solutions/`, `.env`, datasets and git history from local builds.
- `.streamlit/config.toml` sets the brand theme and hides Streamlit's developer menu and Deploy button (`toolbarMode = "viewer"`). The container runs from the repo root so this file applies.
- The deck's Full screen button needs HTTPS in a normal browser; it works on the deployed site.
