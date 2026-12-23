# Phase 3 presentation app — container image for Coolify (or any Docker host).
# Build context is the REPO ROOT, so the app can reach .streamlit/, the slide
# tools, the reference workbook and the week folders:
#   docker build -f curriculum/phase-3-ai-automation/app/Dockerfile -t pora-phase3-app .
#   docker run -p 8501:8501 pora-phase3-app
# Deploy notes: curriculum/phase-3-ai-automation/app/DEPLOY.md
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /srv

COPY curriculum/phase-3-ai-automation/app/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt

# Only what the app reads at runtime. Solutions are gitignored, so a build
# from GitHub never contains them; .dockerignore drops them from local builds too.
COPY .streamlit/ .streamlit/
COPY curriculum/phase-3-ai-automation/app/ curriculum/phase-3-ai-automation/app/
COPY curriculum/phase-3-ai-automation/tools/slides/ curriculum/phase-3-ai-automation/tools/slides/
COPY curriculum/phase-3-ai-automation/resources/ curriculum/phase-3-ai-automation/resources/
COPY curriculum/phase-3-ai-automation/weeks-01-08-teaching/ curriculum/phase-3-ai-automation/weeks-01-08-teaching/

RUN useradd --create-home --uid 10001 app && chown -R app /srv
USER app

EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health').status == 200 else 1)"

# Run from /srv (the repo root inside the image) so .streamlit/config.toml applies.
CMD ["streamlit", "run", "curriculum/phase-3-ai-automation/app/streamlit_app.py", \
     "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
