"""Visual and behavioural QA for Phase 3 slide decks and the presentation app (Playwright).

The same script runs in the content step (to fix problems before pushing) and in CI
(as the independent gate). Every rule below comes from a defect we fixed by hand:

  slide     content taller than the slide · headline wraps past 2 lines · figure clipped by
            its panel · text spilling out of the takeaway column, a tile or a table
  diagram   text overflowing its node, chip or label box · labels overlapping each other ·
            a connector label sitting on a box · free text crossing a box edge · text
            outside the diagram
            · a line running through a label · a legend swatch nothing in the figure matches
  reading   text too faint for its background · half-empty panels and tiles · boxed code in a
            headline · wording that points by position ("right-hand column") · tile capitals
  phone     reading layout at 328px: nothing wider than the screen, no text under 13px, room
            beside the control buttons
  brand     Aperture, Manrope and Space Mono actually loaded
  numbers   every ₦ figure on a slide must come from the reference workbook (data.py)
  behaviour Next/Prev, arrow keys and full screen work · Ctrl/Cmd shortcuts are left alone ·
            favicon present · print gives one page per slide
  app       no raw CSS printed on the page · icon font not overridden · every built deck
            reachable from the menu, its frame shows the deck, and Next works inside the frame ·
            the running Streamlit is the pinned version · favicon · previous/next links ·
            frame fits the slide on five screens · headline not under the top bar after Next ·
            button text inside its button

Usage (from tools/slides):
  python qa.py                               every built deck
  python qa.py w01_wed                       one session
  python qa.py --app http://localhost:8601   also smoke-test the running Streamlit app
  python qa.py --shots OUT_DIR               write one PNG per slide, plus phone-size ones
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
from build import SESSIONS, WEEKS, deck_path as path_of  # noqa: E402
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
  // ── readability (every rule here is a mistake Week 1 actually shipped) ──
  const rgba = (c) => { const m = (c || '').match(/[\d.]+/g); if (!m || c === 'none') return [0, 0, 0, 0];
    return [+m[0], +m[1], +m[2], m[3] === undefined ? 1 : +m[3]]; };
  const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
  const lum = (c) => { const f = c.map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
    return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
  const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const htmlBg = (el) => { const chain = []; for (let e = el; e && e !== s.parentElement; e = e.parentElement) chain.unshift(e);
    return chain.reduce((bg, e) => over(rgba(getComputedStyle(e).backgroundColor), bg), [255, 255, 255]); };
  const fillOf = (e) => { const cs = getComputedStyle(e), c = rgba(cs.fill); c[3] *= parseFloat(cs.fillOpacity) * parseFloat(cs.opacity); return c; };
  const holds = (r, x, y) => x >= r.left && x <= r.right && y >= r.top && y <= r.bottom;
  const before = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
  const faint = {};
  const judge = (text, fg, bg, size, weight) => {
    const need = size >= 24 || (size >= 18.6 && weight >= 700) ? 3 : 4.5, got = ratio(over(fg, bg), bg);
    if (got < need - 0.05) (faint[`${got.toFixed(1)}:1, needs ${need}:1`] ??= []).push(short(text)); };
  for (const el of s.querySelectorAll('*')) {
    if (el.closest('svg') || !R(el).width) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' ');
    if (!/[\p{L}\p{N}]/u.test(own)) continue;
    const cs = getComputedStyle(el); judge(own, rgba(cs.color), htmlBg(el), parseFloat(cs.fontSize), +cs.fontWeight);
  }
  for (const svg of s.querySelectorAll('svg')) {
    const shapes = [...svg.querySelectorAll('rect, circle, polygon, path')].filter(e => !e.closest('defs')).map(e => [e, R(e), fillOf(e)]);
    const base = htmlBg(svg);
    const lines = [...svg.querySelectorAll('path, line')].filter(e => !e.closest('defs') && !e.closest('[data-legend]') && fillOf(e)[3] === 0 || e.tagName === 'line' && !e.closest('[data-legend]'));
    const points = lines.map(e => { const m = e.getScreenCTM(), n = e.getTotalLength(), pts = [];
      for (let d = 0; d <= n; d += 2) { const p = e.getPointAtLength(d).matrixTransform(m); pts.push([p.x, p.y]); } return [e, pts]; });
    for (const t of svg.querySelectorAll('text')) {
      const r = R(t), cx = (r.left + r.right) / 2, cy = (r.top + r.bottom) / 2, cs = getComputedStyle(t);
      if (!/[\p{L}\p{N}]/u.test(t.textContent)) continue;
      const bg = shapes.filter(([e, b]) => before(e, t) && holds(b, cx, cy)).reduce((c, [, , f]) => over(f, c), base);
      judge(t.textContent, fillOf(t), bg, parseFloat(cs.fontSize), +cs.fontWeight);
      // a line may pass behind a label only where an opaque mask covers it
      const box = {left: r.left + 2, right: r.right - 2, top: r.top + 3, bottom: r.bottom - 3};
      for (const [e, pts] of points) {
        const hit = pts.find(([x, y]) => holds(box, x, y) && (before(t, e) ||
          !shapes.some(([m, b, f]) => f[3] > 0.95 && before(e, m) && before(m, t) && holds(b, x, y))));
        if (hit) { add('error', `a line runs through “${short(t.textContent)}” — move the text or put an opaque mask under it`); break; }
      }
    }
    // every legend swatch must look like something in the figure
    const g = svg.querySelector('[data-legend]');
    if (g) {
      const key = (e, parts) => { const c = getComputedStyle(e); return parts.map(p => p === 'dash' ? c.strokeDasharray !== 'none' : c[p]).join('|'); };
      const marks = [...svg.querySelectorAll('rect, circle, path, line, polygon')].filter(e => !e.closest('defs') && !e.closest('[data-legend]'));
      const kids = [...g.children];
      kids.forEach((e, i) => {
        const label = kids[i + 1]; if (!label || label.tagName !== 'text' || e.tagName === 'text') return;
        const isLine = e.tagName === 'line', c = getComputedStyle(e);
        const parts = isLine ? ['stroke', 'dash'] : c.stroke === 'none' ? ['fill'] : ['fill', 'stroke', 'dash'];
        const same = marks.filter(m => isLine ? /path|line/i.test(m.tagName) : !/^line$/i.test(m.tagName));
        if (!same.some(m => key(m, parts) === key(e, parts)))
          add('error', `legend “${short(label.textContent)}” uses a colour or line style that nothing in the figure has — use the mark's own kind (fill-/tick-/dot-<colour> for solid marks)`);
      });
    }
  }
  for (const [why, texts] of Object.entries(faint))
    add('error', `text too faint (${why}): ${[...new Set(texts)].slice(0, 4).map(t => `“${t}”`).join(', ')}`);

  // no half-empty panels: HTML figures must use the height they are given
  if (fig && !fig.querySelector('svg')) {
    const inner = [...fig.children].filter(e => R(e).height), used = inner.reduce((h, e) => h + R(e).height, 0);
    if (used / R(fig).height < 0.7) add('error', `figure panel is ${Math.round(100 - 100 * used / R(fig).height)}% empty — use class "tiles fill", more rows, or larger text`);
    for (const t of fig.querySelectorAll('.tile')) {
      const kids = [...t.children].map(R), tall = Math.max(...kids.map(k => k.bottom)) - Math.min(...kids.map(k => k.top));
      if (tall / R(t).height < 0.3) add('error', `tile “${short(t.textContent)}” is mostly empty — enlarge its text`);
    }
  }
  const boxed = s.querySelector('h2 code');
  if (boxed && rgba(getComputedStyle(boxed).backgroundColor)[3] > 0) add('error', 'code in the headline is boxed and collides with the line above');
  // wording that breaks when the layout changes, or that points at the wrong place
  const prose = [...s.querySelectorAll('.lede, .aside, .tile')].map(e => e.textContent).join(' ');
  const where = prose.match(/\b(left|right)(-hand)? (column|side|panel|tile)\b|\b(column|panel) (on the )?(left|right)\b/i);
  if (where) add('error', `“${where[0]}” points by position — name the column or box instead (phones rearrange the slide)`);
  for (const t of s.querySelectorAll('.tile .tt'))
    if (/^[a-z]/.test(t.textContent.trim()) && !/^n8n\b/.test(t.textContent.trim())) add('error', `tile title “${short(t.textContent)}” should start with a capital`);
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

    if not page.query_selector('link[rel="icon"]'):
        add("error", "-", "the deck has no favicon")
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
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowLeft")
    if page.inner_text("#count") != f"2 / {len(ids)}":
        add("error", "-", "arrow keys do not move the deck")
    if page.evaluate("""() => !document.dispatchEvent(new KeyboardEvent('keydown', {key: 'ArrowRight', ctrlKey: true, bubbles: true, cancelable: true}))"""):
        add("error", "-", "the deck captures Ctrl/Cmd shortcuts, so find-in-page stops working")
    page.click("#fs")
    page.wait_for_timeout(500)
    if not page.evaluate("document.body.classList.contains('presenting')"):
        add("error", "-", "Full screen does not start")
    page.keyboard.press("f")
    page.wait_for_timeout(500)
    if page.evaluate("document.body.classList.contains('presenting')"):
        add("error", "-", "F does not leave full screen")

    # phone (328px is the frame the app gives a 360px screen): slides reflow to reading size; nothing may be cut off at the right edge
    page.set_viewport_size({"width": 328, "height": 640})
    page.wait_for_timeout(400)
    phone = page.evaluate("document.body.classList.contains('reading')")
    if not phone:
        add("error", "-", "no phone layout: the deck only shrinks on a 328px screen, so its text is unreadable (rebuild with the current deck.py)")
    else:
        page.click("#prev")
    for n, sid in enumerate(ids if phone else [], 1):
        if n > 1:
            page.click("#next")
        over = page.evaluate("document.documentElement.scrollWidth - innerWidth")
        if over > 1:
            add("error", f"{n:02d} {sid}", f"phone layout is {over}px wider than the screen")
        if n == 1:  # wider fonts on Linux and Android need spare room beside the buttons
            spare = page.evaluate("""Math.min(...[...document.querySelectorAll('.bar button')].filter(b => b.offsetWidth)
              .map(b => b.getBoundingClientRect()).map(r => Math.min(r.left, innerWidth - r.right)))""")
            if spare < 4:
                add("error", "-", f"phone control bar has only {spare:.0f}px to spare")
        small = page.evaluate("""(id) => [...document.getElementById(id).querySelectorAll('p, li, td, .tp, .tt')]
          .filter(e => e.offsetParent && !e.closest('svg') && parseFloat(getComputedStyle(e).fontSize) < 13).length""", sid)
        if small:
            add("error", f"{n:02d} {sid}", f"phone layout has {small} text blocks under 13px")
        if shots:
            os.makedirs(shots, exist_ok=True)
            page.screenshot(path=os.path.join(shots, f"phone-{name}-{n:02d}-{sid}.png"), full_page=True)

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
    if name == "setup" and "w01_wed" in SESSIONS:  # the Setup page offers Lesson 1's two files
        session = os.path.join(WEEKS, *SESSIONS["w01_wed"])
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
    # the server installs exactly this version; testing another one hides real defects (Week 1: 1.50 locally, 1.69 live)
    req = open(os.path.join(HERE, "..", "..", "app", "requirements.txt"), encoding="utf-8").read()
    pinned = re.search(r"^streamlit==([\d.]+)", req, re.M)
    if not pinned:
        add("error", "app", "app/requirements.txt must pin Streamlit exactly (streamlit==X.Y.Z)")
    page.set_viewport_size({"width": 1440, "height": 1000})
    page.goto(base.rstrip("/") + "/")
    built = [n for n, (w, d) in SESSIONS.items() if os.path.exists(os.path.join(WEEKS, w, d, "slides", "deck.html"))]
    if not built:  # nothing released yet: the app shows a notice instead of the home page
        page.wait_for_selector("text=No sessions have been released yet.", timeout=30000)
        return issues
    page.wait_for_selector(".pa-hero", timeout=30000)
    running = page.evaluate("(document.querySelector('[class*=pa-streamlit-]') || {className: ''}).className.replace(/^.*pa-streamlit-/, '').replaceAll('_', '.')")
    if pinned and running != pinned.group(1):
        add("error", "app", f"the app under test runs Streamlit {running or 'unknown'}, the live site runs {pinned.group(1)} — pip install -r app/requirements.txt and restart it")
    if "favicon" not in open(os.path.join(HERE, "..", "..", "app", "streamlit_app.py"), encoding="utf-8").read() or not page.query_selector('link[rel*="icon"]'):
        add("error", "home", "the app has no favicon")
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
    for name in ["setup", *SESSIONS]:
        deck = path_of(name)
        if not os.path.exists(deck):
            continue
        path = "setup-slides" if name == "setup" else name.replace("_", "-")
        if name != "setup" and path not in links:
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
        i = links.index(path) if path in links else -1
        want_links = [links[k] for k in (i - 1, i + 1) if i >= 0 and 0 <= k < len(links)]
        got_links = page.evaluate("[...document.querySelectorAll('[data-testid=\"stPageLink\"] a')].map(a => a.getAttribute('href').split('/').pop())")
        if name != "setup" and got_links != want_links:
            add("error", path, f"previous/next links go to {got_links}, expected {want_links}")
        # the frame fits the slide on every screen, and a new slide starts below the app's top bar
        for w, h in ((360, 740), (844, 390), (820, 1180), (1366, 650), (1920, 1080)):
            page.set_viewport_size({"width": w, "height": h})
            page.wait_for_timeout(350)
            f = frame.evaluate("""() => { const b = document.body.classList.contains('reading'), s = document.querySelector('.stage').getBoundingClientRect();
              return {reading: b, frame: innerHeight, slide: s.height, need: document.documentElement.scrollHeight, over: document.documentElement.scrollWidth - innerWidth}; }""")
            if f["over"] > 1:
                add("error", path, f"deck is {f['over']}px wider than its frame at {w}x{h}")
            if f["need"] > f["frame"] + 2:
                add("error", path, f"deck is cut off at the bottom at {w}x{h}")
            if not f["reading"] and f["frame"] - f["slide"] > 90:
                add("error", path, f"{f['frame'] - f['slide']:.0f}px of empty frame around the slide at {w}x{h}")
            if not f["reading"] and f["frame"] > h - 60:
                add("error", path, f"slide and buttons do not fit the window at {w}x{h}")
            if f["reading"]:
                frame.click("#next")
                page.wait_for_timeout(300)
                if frame_el.bounding_box()["y"] < 55:
                    add("error", path, f"Next leaves the headline under the app's top bar at {w}x{h}")
                frame.click("#prev")
        page.set_viewport_size({"width": 1440, "height": 1000})
        page.wait_for_timeout(300)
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

    names = a.sessions or [n for n in ["setup", *SESSIONS] if os.path.exists(path_of(n))]
    report, errors = {}, 0
    if not names and not a.app:
        print("No built decks to check (unreleased weeks are gitignored).")
        sys.exit(0)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for name in names:
            total, issues = check_deck(page, name, path_of(name), a.shots)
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
