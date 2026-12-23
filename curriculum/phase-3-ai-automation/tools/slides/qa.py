"""Visual and behavioural QA for Phase 3 slide decks and the presentation app (Playwright).

The same script runs in the content step (to fix problems before pushing) and in CI
(as the independent gate). Every rule below comes from a defect we fixed by hand:

  slide     content taller than the slide · headline wraps past 2 lines · figure clipped by
            its panel · text spilling out of the takeaway column, a tile or a table
  diagram   text overflowing its node, chip or label box · labels overlapping each other ·
            a connector label sitting on a box · free text crossing a box edge · text
            outside the diagram
  brand     Aperture, Manrope and Space Mono actually loaded
  numbers   every ₦ figure on a slide must come from the reference workbook (data.py)
  behaviour Next/Prev and the slide count work · print gives one page per slide
  app       no raw CSS printed on the page · icon font not overridden · every built deck
            reachable from the menu, its frame shows the deck, and Next works inside the frame

Usage (from tools/slides):
  python qa.py                               every built deck
  python qa.py w01_wed                       one session
  python qa.py --app http://localhost:8601   also smoke-test the running Streamlit app
  python qa.py --shots OUT_DIR               write one PNG per slide (attach to the PR)
  python qa.py --json report.json            machine-readable report
Exit code 1 when any error is found; warnings never fail the run.
"""
import argparse
import glob
import json
import os
import re
import sys

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import SESSIONS, WEEKS  # noqa: E402
import data  # noqa: E402

TOL = 1.5  # px slack for anti-aliasing and font metrics

SLIDE_JS = r"""
(slideId) => {
  const out = [];
  const add = (level, msg) => out.push([level, msg]);
  const s = document.getElementById(slideId);
  const T = 1.5;
  const R = (e) => e.getBoundingClientRect();
  const within = (a, b) => a.left >= b.left - T && a.top >= b.top - T && a.right <= b.right + T && a.bottom <= b.bottom + T;
  const area = (a, b) => Math.max(0, Math.min(a.right, b.right) - Math.max(a.left, b.left)) *
                         Math.max(0, Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top));
  const short = (t) => (t || '').trim().replace(/\s+/g, ' ').slice(0, 48);

  // ── slide-level layout ─────────────────────────────────────────────
  if (s.scrollHeight > s.clientHeight + 2) add('error', `slide content is ${s.scrollHeight - s.clientHeight}px taller than the slide`);
  const h = s.querySelector('h2');
  const main = s.querySelector('.main');
  const foot = s.querySelector('.foot');
  if (h) {
    const lines = Math.round(R(h).height / parseFloat(getComputedStyle(h).lineHeight));
    if (lines > 2) add('error', `headline wraps to ${lines} lines`);
    else if (lines === 2) add('warn', 'headline wraps to 2 lines');
  }
  if (main && foot && R(main).bottom > R(foot).top + T) add('error', 'figure area runs into the source line');
  const fig = s.querySelector('.fig');
  if (fig && (fig.scrollHeight > fig.clientHeight + 2 || fig.scrollWidth > fig.clientWidth + 2))
    add('error', 'figure is clipped by its panel');
  for (const box of s.querySelectorAll('.aside, .tile, .mx, .fig')) {
    const br = R(box);
    for (const el of box.querySelectorAll('li, p, div, span, td, th, code, b')) {
      if (el.closest('svg')) continue;
      if (!el.textContent.trim() || el.children.length > 3) continue;
      const r = R(el);
      if (r.width && !within(r, br)) { add('error', `text spills out of .${box.className.split(' ')[0]}: “${short(el.textContent)}”`); break; }
    }
  }

  // ── diagrams ───────────────────────────────────────────────────────
  for (const svg of s.querySelectorAll('svg')) {
    const sr = R(svg);
    const boxOf = (g) => { const b = g.querySelector('[data-qa-box]'); return b ? R(b) : null; };
    const groups = [...svg.querySelectorAll('g[data-qa]')];
    const nodeBoxes = groups.filter(g => g.dataset.qa === 'node').map(boxOf).filter(Boolean)
      .concat([...svg.querySelectorAll('rect[data-qa="box"]')].map(R));
    const chipBoxes = groups.filter(g => g.dataset.qa === 'chip').map(boxOf).filter(Boolean);

    // text must stay inside its own box
    for (const g of groups) {
      const b = boxOf(g); if (!b) continue;
      for (const t of g.querySelectorAll('text'))
        if (!within(R(t), b)) add('error', `${svg.id || 'diagram'}: “${short(t.textContent)}” overflows its ${g.dataset.qa}`);
    }
    // connector labels must not straddle a box edge (fully inside a frame or panel is fine)
    for (const g of groups.filter(g => g.dataset.qa === 'label')) {
      const m = boxOf(g);
      for (const nb of nodeBoxes.concat(chipBoxes))
        if (area(m, nb) > 2 && !within(m, nb)) { add('error', `connector label “${short(g.textContent)}” sits across a box edge`); break; }
    }
    // chips must not overlap each other
    for (let i = 0; i < chipBoxes.length; i++) for (let j = i + 1; j < chipBoxes.length; j++)
      if (area(chipBoxes[i], chipBoxes[j]) > 2) add('error', 'two chips overlap');
    // free text must not cross a box edge
    for (const t of svg.querySelectorAll('text')) {
      if (t.closest('g[data-qa]')) continue;
      const r = R(t);
      for (const nb of nodeBoxes) if (area(r, nb) > 2 && !within(r, nb)) { add('error', `“${short(t.textContent)}” crosses the edge of a box`); break; }
    }
    // no two texts overlap; nothing outside the diagram
    const texts = [...svg.querySelectorAll('text')].map(t => [t, R(t)]);
    for (const [t, r] of texts) if (!within(r, sr)) add('error', `“${short(t.textContent)}” is outside the diagram`);
    for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
      const [a, ra] = texts[i], [b, rb] = texts[j];
      const shrink = (r) => ({left: r.left + 1, top: r.top + 2, right: r.right - 1, bottom: r.bottom - 2});
      if (area(shrink(ra), shrink(rb)) > 3) add('error', `labels overlap: “${short(a.textContent)}” / “${short(b.textContent)}”`);
    }
  }
  return out;
}
"""


def allowed_naira():
    """Every ₦ figure a slide may show: any numeric cell or derived value in the reference workbook."""
    vals = {data.TOTAL_STOCK_VALUE}
    for rows in data.ROWS.values():
        for r in rows:
            vals.update(v for v in r.values() if isinstance(v, int))
    vals.update(p["stock_value"] for p in data.PRODUCTS)
    return {data.naira(v) for v in vals}


def check_deck(page, name, deck_path, shots):
    issues = []
    add = lambda level, slide, msg: issues.append({"level": level, "slide": slide, "msg": msg})
    page.set_viewport_size({"width": 1280, "height": 766})
    page.goto("file://" + deck_path)
    page.evaluate("document.fonts.ready")
    for font, sample in (("Aperture", "20px Aperture"), ("Manrope", "16px Manrope"), ("Space Mono", "12px 'Space Mono'")):
        if not page.evaluate(f"document.fonts.check({json.dumps(sample)})"):
            add("error", "-", f"font not loaded: {font}")

    ids = page.evaluate("[...document.querySelectorAll('.slide')].map(s => s.id)")
    # behaviour: count, Next, Prev
    count = page.inner_text("#count")
    if count != f"1 / {len(ids)}":
        add("error", "-", f"slide counter shows “{count}”, expected “1 / {len(ids)}”")
    if not page.is_disabled("#prev"):
        add("error", "-", "Prev is enabled on the first slide")
    page.click("#next")
    if page.inner_text("#count") != f"2 / {len(ids)}":
        add("error", "-", "Next does not advance the deck")

    # phone (328px is the frame the app gives a 360px screen): slides reflow to reading size; nothing may be cut off at the right edge
    page.set_viewport_size({"width": 328, "height": 640})
    page.wait_for_function("document.body.classList.contains('reading')")
    page.click("#prev")
    for n, sid in enumerate(ids, 1):
        if n > 1:
            page.click("#next")
        over = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        if over > 1:
            add("error", f"{n:02d} {sid}", f"phone layout is {over}px wider than the screen")
        small = page.evaluate("""(id) => [...document.getElementById(id).querySelectorAll('p, li, td, .tp, .tt')]
          .filter(e => e.offsetParent && !e.closest('svg') && parseFloat(getComputedStyle(e).fontSize) < 13).length""", sid)
        if small:
            add("error", f"{n:02d} {sid}", f"phone layout has {small} text blocks under 13px")

    # measure each slide at 1:1 with the control bar hidden
    # resize first: the deck refits itself on resize, which would undo the 1:1 override
    page.set_viewport_size({"width": 1280, "height": 720})
    page.wait_for_function("innerWidth === 1280 && !document.body.classList.contains('reading')")
    page.wait_for_timeout(150)
    page.evaluate("""() => { document.body.classList.add('presenting');
      document.querySelector('.stage').style.transform = 'translate(-50%,-50%) scale(1)'; }""")
    allowed = allowed_naira()
    deck_text = []
    for n, sid in enumerate(ids, 1):
        page.evaluate("(id) => document.querySelectorAll('.slide').forEach(s => s.classList.toggle('active', s.id === id))", sid)
        for level, msg in page.evaluate(SLIDE_JS, sid):
            add(level, f"{n:02d} {sid}", msg)
        text = page.evaluate("(id) => document.getElementById(id).textContent", sid)
        deck_text.append(text)
        for fig in sorted(set(re.findall(r"₦[\d,]+", text))):
            if fig not in allowed:
                add("error", f"{n:02d} {sid}", f"{fig} is not a figure from the reference workbook (CLAUDE.md: never state an unverified figure)")
        if shots:
            os.makedirs(shots, exist_ok=True)
            page.locator(f"#{sid}").screenshot(path=os.path.join(shots, f"{name}-{n:02d}-{sid}.png"))

    # every file the app offers for this session must be named on a slide, so students know
    # which file to import at which point (Week 1 feedback: Thursday named none of its files)
    session = os.path.dirname(os.path.dirname(deck_path))
    all_text = " ".join(deck_text)
    for folder in ("lecture-materials/workflows", "exercises"):
        for f in sorted(glob.glob(os.path.join(session, folder, "*.json"))):
            if os.path.basename(f) not in all_text:
                add("error", "-", f"no slide names {os.path.basename(f)} — add an “Import `…`” step where students use it")
    for f in sorted(glob.glob(os.path.join(session, "solutions", "**", "*.json"), recursive=True)):
        if os.path.basename(f) in all_text:
            add("error", "-", f"a slide names the solution file {os.path.basename(f)} — solutions are never shown to students")

    # print: one page per slide
    page.emulate_media(media="print")
    pdf = page.pdf(width="1280px", height="720px", print_background=True)
    pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf))
    if pages != len(ids):
        add("error", "-", f"print gives {pages} pages for {len(ids)} slides")
    page.emulate_media(media="screen")
    return len(ids), issues


def check_app(page, base):
    issues = []
    add = lambda level, where, msg: issues.append({"level": level, "slide": where, "msg": msg})
    page.set_viewport_size({"width": 1440, "height": 1000})
    page.goto(base.rstrip("/") + "/")
    built = [n for n, (w, d) in SESSIONS.items() if os.path.exists(os.path.join(WEEKS, w, d, "slides", "deck.html"))]
    if not built:  # nothing released yet: the app shows a notice instead of the home page
        page.wait_for_selector("text=No sessions have been released yet.", timeout=30000)
        return issues
    page.wait_for_selector(".pa-hero", timeout=30000)
    body = page.inner_text("body")
    for marker in (":root{", "@font-face", "font-family:", "</style>", "<div class="):
        if marker in body:
            add("error", "home", f"raw markup printed on the page ({marker!r})")

    def check_icons(where):
        icons = page.evaluate("""[...document.querySelectorAll('[data-testid="stIconMaterial"]')]
            .map(e => getComputedStyle(e).fontFamily)""")
        if icons and not all("Material" in f for f in icons):
            add("error", where, "Streamlit's icon font is overridden — icons render as words")

    check_icons("home")
    links = page.evaluate("[...document.querySelectorAll('.pa-week .go a')].map(a => a.getAttribute('href'))")
    for name, (week, day) in SESSIONS.items():
        deck = os.path.join(WEEKS, week, day, "slides", "deck.html")
        if not os.path.exists(deck):
            continue
        path = f"w{int(week[5:7]):02d}-{day[3:6]}"
        if path not in links:
            add("error", "home", f"home page has no link to {path}")
        page.goto(base.rstrip("/") + "/" + path)
        frame_el = page.wait_for_selector("iframe", timeout=30000)
        frame = frame_el.content_frame()
        frame.wait_for_selector(".slide.active", timeout=30000)
        n = frame.evaluate("document.querySelectorAll('.slide').length")
        want = len(re.findall(r'<section class="slide', open(deck, encoding="utf-8").read()))
        if n != want:
            add("error", path, f"frame shows {n} slides, the built deck has {want}")
        check_icons(path)
        frame.click("#next")
        if not frame.inner_text("#count").startswith("2 /"):
            add("error", path, "Next does not advance the deck inside the app frame")
        for width in (360, 700, 900, 1100):  # button text must stay inside its button
            page.set_viewport_size({"width": width, "height": 1000})
            page.wait_for_timeout(200)
            spill = page.evaluate("""[...document.querySelectorAll('.stDownloadButton button')].filter(b => {
                const t = b.querySelector('p').getBoundingClientRect(), o = b.getBoundingClientRect();
                return t.left < o.left + 4 || t.right > o.right - 4; }).map(b => b.innerText)""")
            if spill:
                add("error", path, f"button text runs past its edge at {width}px: {spill}")
        page.set_viewport_size({"width": 1440, "height": 1000})
        if "<div class=" in page.inner_text("body"):
            add("error", path, "raw markup printed on the session page")
    return issues


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("sessions", nargs="*", help="session names, e.g. w01_wed (default: all built)")
    ap.add_argument("--app", help="base URL of the running Streamlit app to smoke-test")
    ap.add_argument("--shots", help="directory for one PNG per slide")
    ap.add_argument("--json", help="write the report here")
    a = ap.parse_args()

    names = a.sessions or [n for n, (w, d) in SESSIONS.items() if os.path.exists(os.path.join(WEEKS, w, d, "slides", "deck.html"))]
    report, errors = {}, 0
    if not names and not a.app:
        print("No built decks to check (unreleased weeks are gitignored).")
        sys.exit(0)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for name in names:
            week, day = SESSIONS[name]
            total, issues = check_deck(page, name, os.path.join(WEEKS, week, day, "slides", "deck.html"), a.shots)
            report[name] = {"slides": total, "issues": issues}
        if a.app:
            report["app"] = {"issues": check_app(page, a.app)}
        browser.close()

    for name, r in report.items():
        errs = [i for i in r["issues"] if i["level"] == "error"]
        warns = [i for i in r["issues"] if i["level"] == "warn"]
        errors += len(errs)
        head = f"{name}: {r['slides']} slides" if "slides" in r else name
        print(f"{'FAIL' if errs else 'PASS'}  {head} · {len(errs)} errors · {len(warns)} warnings")
        for i in errs + warns:
            print(f"   {i['level']:5}  {i['slide']:<18} {i['msg']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
