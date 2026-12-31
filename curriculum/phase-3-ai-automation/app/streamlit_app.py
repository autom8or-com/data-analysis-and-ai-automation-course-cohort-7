"""PORA Academy — Phase 3 AI Automation: the class presentation app.

Top navigation has one menu per released module, with its two lessons
under it. Each session page is the presentation: the deck with its own
Prev / Next / Full screen / Print bar, a download of the deck for offline use,
and the session's workflow files. Full screen enlarges the deck's frame from
inside the app (Streamlit serves static .html as plain text, so the deck is not
served as a separate file).

Weeks are discovered from disk. Unreleased weeks are gitignored, so they never
reach the deployed app; releasing a week is the usual .gitignore edit.

Run from the repository root:
    streamlit run curriculum/phase-3-ai-automation/app/streamlit_app.py
(.streamlit/config.toml at the repo root sets the theme.)
"""
import re
import sys
from html import escape, unescape
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

import brand

APP_DIR = Path(__file__).resolve().parent
PHASE_DIR = APP_DIR.parent
WEEKS_DIR = PHASE_DIR / "weeks-01-08-teaching"
DAYS = ("01-wednesday", "02-thursday")  # folder keys only: students see lesson numbers, never days
# The 8-module map (teaching-curriculum.md v2.0): title, what gets built, strand.
PLAN = [
    ("Credentials, the workbook & first workflows", "OAuth, API keys and bot tokens · Sheets as the database · a scheduled report", "found"),
    ("Workflow essentials + AI content", "IF, Switch, Merge · an error workflow · AI posts approved on Telegram", "found"),
    ("Marketing: leads & follow-up", "Lead form · AI lead scoring · follow-up sequences that stop on conversion", "market"),
    ("Revenue: orders & invoices", "Customer order form · pricing rules · PDF invoices · daily revenue", "revenue"),
    ("Operations: inventory & delivery", "Stock deduction · supplier POs · delivery updates · complaint triage", "ops"),
    ("AI agents", "An n8n Agent on Telegram over the workbook · workflow tools, approvals, guardrails", "agents"),
    ("Integration + capstone kickoff", "Sub-workflows · production checklist · capstone proposals", "capstone"),
    ("Capstone", "Build clinic · final presentations", "capstone"),
]
# strand → (stripe colour, number colour, legend label); text colours clear 3:1 at display size
STRANDS = {"found": ("#2e3a67", "#2e3a67", "Foundations"), "market": ("#4597bc", "#2c6e90", "Marketing"),
           "revenue": ("#66ab57", "#3c7a32", "Revenue"), "ops": ("#d8953b", "#bf8128", "Operations"),
           "agents": ("#008751", "#008751", "AI agents"), "capstone": ("#f7d94b", "#7a4f12", "Capstone")}

sys.path.insert(0, str(PHASE_DIR / "tools" / "slides"))
import data as workbook  # noqa: E402  (reference workbook figures, computed from the CSVs)

st.set_page_config(page_title="PORA · Phase 3 AI Automation", page_icon=str(Path(__file__).with_name("favicon.png")), layout="wide")
brand.apply()


def week_number(folder: str) -> int:
    return int(re.match(r"week-(\d+)", folder).group(1))


def week_label(folder: str) -> str:
    m = re.match(r"week-(\d+)-(.*)", folder)
    words = m.group(2).replace("-", " ")
    return f"Module {int(m.group(1))} · {words[0].upper()}{words[1:]}"


def lesson_number(week: str, day: str) -> int:
    """Two lessons per module: week-01/01-wednesday is Lesson 1, week-01/02-thursday is Lesson 2."""
    return 2 * (week_number(week) - 1) + DAYS.index(day) + 1


def lesson_label(week: str, day: str) -> str:
    return f"Lesson {lesson_number(week, day)}"


def discover() -> list:
    """[(week folder, day folder, deck path)] for every session with a built deck, in teaching order."""
    found = []
    for week in sorted(WEEKS_DIR.glob("week-*")):
        for day in DAYS:
            deck = week / day / "slides" / "deck.html"
            if deck.exists():
                found.append((week.name, day, deck))
    return found


def deck_title(html: str) -> str:
    m = re.search(r"<title>(.*?)</title>", html, re.S)
    return unescape(m.group(1)) if m else ""


SESSIONS = discover()
SETUP_DECK = PHASE_DIR / "resources" / "setup" / "slides" / "deck.html"


def lesson_files(session_dir: Path) -> list:
    return [(f, "Demo") for f in sorted((session_dir / "lecture-materials" / "workflows").glob("*.json"))] + \
           [(f, "Exercise") for f in sorted((session_dir / "exercises").glob("*.json"))]


def file_buttons(files: list, heading: str):
    if not files:
        return
    st.markdown(f"##### {heading}")
    st.caption("In n8n: **Create workflow → ⋯ → Import JSON**, then attach your own credentials to every node that needs one.")
    cols = st.columns(len(files))
    for col, (f, kind) in zip(cols, files):
        col.download_button(f"{kind} · {f.stem}", f.read_bytes(), file_name=f.name, mime="application/json",
                            icon=":material/account_tree:", key=str(f), use_container_width=True)


def deck_head(html: str, fallback: str, download_name: str):
    """Title, how to move, the download button and the deck itself."""
    title = deck_title(html) or fallback
    head, _, topic = title.partition(" — ")
    st.markdown(f'<div class="pa-shead"><div class="pa-kicker">{escape(head)}</div><h2>{escape(topic or head)}</h2>'
                f'<div class="pa-rule"></div></div>', unsafe_allow_html=True)
    left, right = st.columns([3, 1.2])
    with left:
        st.caption("Move with **Prev** and **Next**, the arrow keys, or a swipe on a phone. "
                   "To present, use **Full screen ⛶** under the slide, or click the slide and press **F**.")
    with right:
        st.download_button("Download deck", html, file_name=download_name, mime="text/html",
                           icon=":material/download:", use_container_width=True)
    components.html(html, height=680, scrolling=False)  # starting height; the deck then sizes its own frame


def setup_page():
    deck_head(SETUP_DECK.read_text(encoding="utf-8"), "Setup", "pora-phase3-setup.html")
    first = [w for w, d, _ in SESSIONS if week_number(w) == 1 and d == DAYS[0]]
    file_buttons(lesson_files(WEEKS_DIR / first[0] / DAYS[0]) if first else [], "Workflow files for setup")


def session_page(idx: int):
    week, day, deck = SESSIONS[idx]

    def page():
        html = deck.read_text(encoding="utf-8")
        deck_head(html, f"{week_label(week)} — {lesson_label(week, day)}", f"pora-phase3-lesson-{lesson_number(week, day):02d}.html")
        file_buttons(lesson_files(WEEKS_DIR / week / day), "Workflow files for this lesson")

        prev_col, _, next_col = st.columns([1, 2, 1])
        if idx > 0:
            pw, pd, _ = SESSIONS[idx - 1]
            prev_col.page_link(PAGES[idx], label=f"← {lesson_label(pw, pd)}")
        if idx < len(SESSIONS) - 1:
            nw, nd, _ = SESSIONS[idx + 1]
            next_col.page_link(PAGES[idx + 2], label=f"{lesson_label(nw, nd)} →")

    return page


# (title, icon, url path, file) — students reach these from the "Set up" menu; the URLs are linked from the guides
GUIDES = [("Credentials", ":material/key:", "credentials-setup", "credentials-setup-guide.md"),
          ("Google sign-in", ":material/login:", "google-setup", "google-oauth-setup-guide.md")]


def guide_page(file_name: str):
    def page():
        text = (PHASE_DIR / "resources" / file_name).read_text(encoding="utf-8")
        _, mid, _ = st.columns([1, 5, 1])
        with mid, st.container(key="guide"):
            # the brand heading sizes suit hero text; a step-by-step guide needs reading sizes
            st.markdown("<style>.st-key-guide h1{font-size:34px!important;line-height:1.15!important}"
                        ".st-key-guide h2{font-size:23px!important;line-height:1.25!important}"
                        ".st-key-guide h3{font-size:18px!important;line-height:1.3!important}"
                        ".st-key-guide td code{white-space:normal;overflow-wrap:anywhere}"
                        "@media(max-width:640px){.st-key-guide h1{font-size:27px!important}"
                        ".st-key-guide h2{font-size:20px!important}"
                        ".st-key-guide td,.st-key-guide th{padding:6px 8px!important;font-size:14px}"
                        ".st-key-guide td a{overflow-wrap:anywhere}}</style>", unsafe_allow_html=True)
            st.markdown(text.replace("$", "\\$"))  # an unescaped $ starts LaTeX in Streamlit
            st.download_button("Download this guide", text, file_name=file_name, mime="text/markdown",
                               icon=":material/download:")

    return page


def url_for(idx: int) -> str:
    week, day, _ = SESSIONS[idx]
    return f"w{week_number(week):02d}-{day[3:6]}"


def topic(idx: int) -> str:
    title = deck_title(SESSIONS[idx][2].read_text(encoding="utf-8"))
    return title.partition(" — ")[2] or lesson_label(*SESSIONS[idx][:2])


def home():
    first, latest = 0, len(SESSIONS) - 1
    released = {week_number(w) for w, _, _ in SESSIONS}
    lw, ld, _ = SESSIONS[latest]
    cta = f'<a class="primary" href="{url_for(first)}" target="_self">Start with {lesson_label(*SESSIONS[first][:2])} →</a>'
    if latest != first:
        cta += f'<a href="{url_for(latest)}" target="_self">Latest: {lesson_label(lw, ld)}</a>'
    cta += '<a href="credentials-setup" target="_self">Set up your credentials</a>'
    hero = f"""<div class="pa-hero">
  <div class="pa-brandline">PORA Academy · Cohort 7 · <b>Phase 3</b> · AI Automation</div>
  <h1>Automate a real Nigerian business, one module at a time</h1>
  <p class="lede">You take Ready Delight Foods — a Lagos peanut brand run by one overworked CEO — and move its
  marketing, orders, invoices, stock and reporting into n8n workflows and AI agents.</p>
  <div class="pa-sweep"></div>
  <div class="pa-cta">{cta}</div>
  <div class="pa-facts"><div><b>8</b>modules</div><div><b>16</b>lessons · 90 min</div>
    <div><b>{len(released)} / 8</b>modules released</div><div><b>1</b>business, end to end</div></div>
</div>"""

    rows = workbook.ROWS
    case = f"""<div class="pa-section"><div class="pa-kicker">The case</div>
<div class="pa-h2">One business, one workbook, every module</div><div class="pa-rule"></div>
<div class="pa-case">
  <div class="pa-card"><div class="k">Ready Delight Foods and Confectioneries</div>
    <div class="t">Roasted groundnut, peanut butter, kuli-kuli — sold across Lagos</div>
    <p>Today the CEO buys, roasts, packages, markets and sells by hand. Orders arrive by DM and phone, stock-outs are
    found when a customer asks, and nobody can say what sold yesterday. Each module of the course takes one of those jobs
    off the CEO and hands it to a workflow you build and own.</p>
    <p>Your <b>Google Sheets workbook</b> is the database: six tabs, linked by IDs, read and written by n8n.</p></div>
  <div class="pa-card"><div class="k">The reference workbook</div>
    <div class="pa-stats" style="margin-top:14px">
      <div class="pa-stat"><div class="n">{len(rows["Products"])}</div><div class="l">products</div></div>
      <div class="pa-stat"><div class="n">{len(rows["Customers"])}</div><div class="l">customers</div></div>
      <div class="pa-stat"><div class="n">{len(rows["Orders"])}</div><div class="l">orders</div></div>
      <div class="pa-stat"><div class="n">{len(rows["Order_Items"])}</div><div class="l">order lines</div></div>
      <div class="pa-stat"><div class="n">{len(rows["Suppliers"])}</div><div class="l">suppliers</div></div>
      <div class="pa-stat hot"><div class="n">{len(workbook.LOW)}</div><div class="l">below reorder level</div></div>
    </div>
    <div class="pa-src">Source: resources/ready-delight-workbook · stock value {workbook.naira(workbook.TOTAL_STOCK_VALUE)}</div></div>
</div></div>"""

    cards = []
    for n, (title, what, strand) in enumerate(PLAN, 1):
        stripe, num, _ = STRANDS[strand]
        links = [i for i, (w, _, _) in enumerate(SESSIONS) if week_number(w) == n]
        if links:
            go = "".join(f'<a href="{url_for(i)}" target="_self" title="{escape(topic(i))}">{lesson_label(*SESSIONS[i][:2])} →</a>'
                         for i in links)
        else:
            go = '<span class="soon">Opens when the module starts</span>'
        cards.append(f'<div class="pa-week{"" if links else " locked"}" style="--c:{stripe};--c2:{num}">'
                     f'<div class="wn"><span>Module</span><b>{n:02d}</b></div><div class="wt">{escape(title)}</div>'
                     f'<div class="wd">{escape(what)}</div><div class="go">{go}</div></div>')
    seen, legend = set(), []
    for _, _, strand in PLAN:
        if strand not in seen:
            seen.add(strand)
            legend.append(f'<span style="--c:{STRANDS[strand][0]}"><i></i>{STRANDS[strand][2]}</span>')
    weeks = (f'<div class="pa-section"><div class="pa-kicker">The eight-module map</div>'
             f'<div class="pa-h2">Each module takes one job off the CEO</div><div class="pa-rule"></div>'
             f'<div class="pa-sub">Released lessons open from here or from the module menus above. '
             f'Modules unlock as the cohort reaches them.</div>'
             f'<div class="pa-weeks">{"".join(cards)}</div><div class="pa-legend">{"".join(legend)}</div></div>')

    how = """<div class="pa-section"><div class="pa-kicker">How each lesson works</div>
<div class="pa-h2">Present, import, build, commit</div><div class="pa-rule"></div>
<div class="pa-how">
  <div class="pa-card" style="--c:#2e3a67"><div class="pa-step">1</div><div class="t" style="font-size:20px;margin-top:12px">Present from here</div>
    <p>Open a lesson from the module menu. Use <b>Full screen</b> under the slide or press <b>F</b>; arrow keys move between slides.
    <b>Print / PDF</b> gives one slide per page.</p></div>
  <div class="pa-card" style="--c:#008751"><div class="pa-step">2</div><div class="t" style="font-size:20px;margin-top:12px">Import the workflows</div>
    <p>Each lesson page lists its demo and exercise files. In n8n: <b>Create workflow → ⋯ → Import JSON</b>, then attach
    <b>your own</b> credentials to every node — files never carry secrets.</p></div>
  <div class="pa-card" style="--c:#4597bc"><div class="pa-step">3</div><div class="t" style="font-size:20px;margin-top:12px">Build and commit</div>
    <p>Homework is set in the second lesson of a module and due on the date given to your class. Export each working workflow and commit it to your
    <b>ready-delight-automation</b> repo with a README.</p></div>
</div></div>"""
    foot = ('<div class="pa-foot"><span>PORA Academy · Cohort 7 · Phase 3 · AI Automation</span>'
            '<span>Figures on this page are computed from the reference workbook</span></div>')
    page = hero + case + weeks + how + foot
    # flatten indentation so Markdown never reads an indented HTML line as a code block
    st.markdown(" ".join(line.strip() for line in page.splitlines()), unsafe_allow_html=True)


if not SESSIONS:
    st.info("No lessons have been released yet.")
    st.stop()

PAGES = [st.Page(home, title="Course", icon=":material/home:", url_path="course", default=True)]
nav_sections = {"": [PAGES[0]],
                "Set up": [st.Page(guide_page(f), title=t, icon=i, url_path=u) for t, i, u, f in GUIDES]}
if SETUP_DECK.exists():
    nav_sections["Set up"].insert(0, st.Page(setup_page, title="Setup slides", icon=":material/slideshow:", url_path="setup-slides"))
for i, (week, day, _) in enumerate(SESSIONS):
    pg = st.Page(session_page(i), title=lesson_label(week, day), icon=":material/slideshow:", url_path=f"w{week_number(week):02d}-{day[3:6]}")
    PAGES.append(pg)
    nav_sections.setdefault(week_label(week), []).append(pg)

nav = st.navigation(nav_sections, position="top")
nav.run()
