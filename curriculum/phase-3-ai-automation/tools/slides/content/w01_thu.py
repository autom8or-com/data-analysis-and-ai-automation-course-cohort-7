"""Lesson 2 (Module 1; internal key w01_thu) — The workbook + first real workflows.

Every Ready Delight figure on these slides is computed from the reference
workbook (data.py) when the deck is built; the n8n test runs of the demo and
solution workflows (16 Nov 2026) produced the same values.
"""
from data import (COLUMNS, LOW, LOWEST_STOCK, PRODUCTS, ROWS, STRING_FLAGGED, TOP_VALUE, TOTAL_STOCK_VALUE, naira)
from deck import (AMBER, AMBER_600, EMERALD, EMERALD_100, EMERALD_800, GOLD_100, INDIGO, INDIGO_100, INDIGO_200,
                  INDIGO_300, INDIGO_50, INK, INK_200, INK_300, INK_400, INK_600, INK_700, MONO, SKY_700,
                  TEXT, WHITE, aside, md)
from draw import Canvas, tw

META = {
    "title": "Module 1 · Lesson 2 — The workbook and first workflows",
    "brand": "PORA Academy · <b>Phase 3</b> · AI Automation",
    "session": "Module 01 · Lesson 2",
    "source": "Source: Ready Delight reference workbook (resources/ready-delight-workbook) · n8n test runs, 16 Nov 2026",
    "sections": [("book", "The workbook"), ("read", "Read & shape"), ("demo", "Demo"), ("ex", "Exercise"),
                 ("bugs", "Silent bugs"), ("hw", "Homework")],
}

TOTAL_ROWS = sum(len(r) for r in ROWS.values())
N = len(PRODUCTS)
PRD3 = next(p for p in PRODUCTS if p["product_id"] == "PRD-003")


# ── 1 · ER diagram of the workbook ─────────────────────────────────────────
def er_diagram():
    c = Canvas("w01-thu-er", "The Ready Delight workbook as a data model",
               "Entity diagram of the six workbook tabs with their key columns, row counts and one-to-many links: suppliers to products, products to inventory log and order items, customers to orders, orders to order items.",
               840, 440)
    show = {"Suppliers": ["#supplier_id", "name", "email", "lead_time_days"],
            "Products": ["#product_id", "name", "unit_price", "stock_on_hand", "reorder_level", "→supplier_id"],
            "Inventory_Log": ["#log_id", "→product_id", "change", "reason", "reference_id"],
            "Customers": ["#customer_id", "name", "phone", "customer_type", "lagos_zone"],
            "Orders": ["#order_id", "→customer_id", "order_date", "status", "total"],
            "Order_Items": ["#item_id", "→order_id", "→product_id", "quantity", "line_total"]}
    pos = {"Suppliers": (10, 14), "Products": (300, 14), "Inventory_Log": (590, 14),
           "Customers": (10, 226), "Orders": (300, 226), "Order_Items": (590, 226)}
    W = 240
    box = {}
    for t, fields in show.items():
        x, y = pos[t]
        h = 34 + len(fields) * 17 + (17 if len(COLUMNS[t]) > len(fields) else 0) + 8
        box[t] = (x, y, W, h)
    # relationships (drawn first): 1 at the parent, N at the child
    rels = [("Suppliers", "Products", "h"), ("Products", "Inventory_Log", "h"), ("Customers", "Orders", "h"),
            ("Orders", "Order_Items", "h")]
    for a, b, _ in rels:
        ax, ay, aw, ah = box[a]
        bx, by, bw, bh = box[b]
        y = ay + 22
        c.path([(ax + aw, y), (bx, y)], "brand", marker=False, width=1.4)
        c.text(ax + aw + 8, y - 6, "1", 11, INDIGO, MONO, 700)
        c.text(bx - 16, y - 6, "N", 11, INDIGO, MONO, 700)
    # Products 1 → N Order_Items (elbow down the right side of Products)
    px, py, pw, ph = box["Products"]
    ox, oy, ow, oh = box["Order_Items"]
    c.path([(px + pw - 40, py + ph), (px + pw - 40, 200), (ox + 60, 200), (ox + 60, oy)], "brand", marker=False, width=1.4)
    c.text(px + pw - 34, py + ph + 14, "1", 11, INDIGO, MONO, 700)
    c.text(ox + 66, oy - 6, "N", 11, INDIGO, MONO, 700)
    for t, fields in show.items():
        x, y, w, h = box[t]
        focal = t == "Products"
        stroke, fill = (EMERALD, EMERALD_100) if focal else (INDIGO_300, WHITE)
        c.rect(x, y, w, h, WHITE, layer="nodes", rx=10)
        c.rect(x, y, w, h, fill, stroke, rx=10, layer="nodes", extra=' stroke-width="1.3"')
        c.rect(x, y, w, 30, INDIGO_50 if not focal else "#cfe9dc", rx=10, layer="nodes")
        c.text(x + 12, y + 20, t, 13, INK, TEXT, 700, layer="nodes")
        c.text(x + w - 12, y + 20, f"{len(ROWS[t])} rows", 10, EMERALD_800 if focal else INDIGO, MONO, 700, "end", layer="nodes")
        for i, f in enumerate(fields):
            col = EMERALD_800 if f.startswith("#") else INDIGO if f.startswith("→") else INK_600
            c.text(x + 14, y + 50 + i * 17, f, 11, col, MONO, 700 if f[0] in "#→" else 400, layer="nodes")
        extra = len(COLUMNS[t]) - len(fields)
        if extra > 0:
            c.text(x + 14, y + 50 + len(fields) * 17, f"+ {extra} more column{'s' if extra > 1 else ''}", 10.5, INK_600, MONO, layer="nodes")
    c.legend([("focal", "read today"), (f"box-{WHITE}-{INDIGO_300}", "tab"), ("arrow-brand", "1 → N link by matching ID")])
    return c.render()


# ── 2 · bullet chart: stock vs reorder level ───────────────────────────────
def stock_bullets():
    c = Canvas("w01-thu-bullets", "Stock on hand against reorder level, all products",
               f"Bullet chart of the {N} products sorted by how close stock is to its reorder level; {len(LOW)} products sit below their reorder line.",
               780, 440)
    rows = sorted(PRODUCTS, key=lambda p: p["stock_on_hand"] / p["reorder_level"])
    x0, x1, top, rh = 236, 740, 30, 35
    vmax = 90
    sx = lambda v: x0 + (x1 - x0) * v / vmax
    for v in range(0, vmax + 1, 20):
        c.path([(sx(v), top - 6), (sx(v), top + rh * N)], "muted", marker=False, width=0.6)
        c.text(sx(v), top + rh * N + 16, str(v), 10, INK_600, MONO, anchor="middle")
    c.text(x0, 14, "UNITS IN STOCK", 9.5, INK_600, MONO, 700, ls="0.12em")
    for i, p in enumerate(rows):
        y = top + i * rh
        low = p["low"]
        c.text(8, y + 15, p["name"], 12, INK if low else INK_700, TEXT, 700 if low else 500)
        c.text(8, y + 28, p["product_id"], 9.5, INK_600, MONO)
        c.rect(x0, y + 6, x1 - x0, 20, "#eaecf0", rx=4)
        c.rect(x0, y + 10, sx(p["stock_on_hand"]) - x0, 12, AMBER if low else INDIGO, rx=3, layer="nodes")
        c.rect(sx(p["reorder_level"]) - 1.5, y + 2, 3, 28, INK, rx=1.5, layer="over")
        lab = f'{p["stock_on_hand"]} / {p["reorder_level"]}'
        lx = sx(max(p["stock_on_hand"], p["reorder_level"])) + 10
        c.rect(lx - 3, y + 8, len(lab) * 6.9 + 6, 16, "#eaecf0", rx=2, layer="over")  # keeps gridlines off the figure
        c.text(lx, y + 21, lab, 11, "#7a4f12" if low else INK_600, MONO,
               700 if low else 400, layer="over")
    c.raw(f'<rect x="230" y="{top - 2}" width="{x1 - 226}" height="{rh * len(LOW) - 2}" rx="6" fill="none" stroke="{AMBER_600}" stroke-dasharray="5,4"/>')
    c.legend([(f"fill-{AMBER}", "below reorder level"), (f"fill-{INDIGO}", "healthy"), (f"tick-{INK}", "reorder level")], y=424)
    c.h = 440
    return c.render()


# ── 3 · expressions: row in → expression → value out ───────────────────────
def expressions():
    c = Canvas("w01-thu-expr", "Three expressions applied to one product row",
               "One row of the Products tab passes through three expressions: a VAT price, a formatted stock value and a Lagos date.",
               780, 440)
    row = [f'"product_id": "{PRD3["product_id"]}"', f'"name": "{PRD3["name"]}"', f'"unit_price": {PRD3["unit_price"]}',
           f'"stock_on_hand": {PRD3["stock_on_hand"]}', f'"reorder_level": {PRD3["reorder_level"]}']
    c.rect(10, 40, 268, 200, WHITE, INDIGO_300, rx=10, layer="nodes")
    c.text(24, 62, "$json · ONE ROW OF PRODUCTS", 9.5, INDIGO, MONO, 700, layer="nodes", ls="0.1em")
    for i, r in enumerate(row):
        c.text(22, 90 + i * 22, r, 10.8, INK_700, MONO, layer="nodes")
    exprs = [("{{ $json.unit_price * 1.075 }}", f'{PRD3["unit_price"] * 1.075:g}', "price + 7.5% VAT"),
             ("{{ ($json.stock_on_hand\n   * $json.unit_price)\n   .toLocaleString('en-NG') }}",
              f'{PRD3["stock_on_hand"] * PRD3["unit_price"]:,}', "stock value, with commas"),
             ("{{ $now.setZone('Africa/Lagos')\n   .toFormat('ccc dd LLL yyyy') }}", "Thu 19 Nov 2026", "Lagos date (run on 19 Nov)")]
    for i, (e, out, why) in enumerate(exprs):
        y = 30 + i * 112
        c.path([(278, 140), (296, 140), (296, y + 40), (318, y + 40)] if i != 1 else [(278, 140), (318, 140)], "brand")
        lines = e.split("\n")
        c.rect(318, y, 280, 80, INDIGO_50, INDIGO_200, rx=10, layer="nodes")
        for k, ln in enumerate(lines):
            c.text(330, y + (30 if len(lines) < 3 else 24) + k * 18, ln, 11, INDIGO, MONO, 700, layer="nodes")
        c.path([(598, y + 40), (622, y + 40)], "accent")
        c.rect(622, y + 12, 150, 56, EMERALD_100, EMERALD, rx=10, layer="nodes")
        c.text(634, y + 38, out, 13, EMERALD_800, MONO, 700, layer="nodes")
        c.text(634, y + 56, why, 10, INK_600, TEXT, layer="nodes")
    c.legend([(f"box-{WHITE}-{INDIGO_300}", "input item"), (f"box-{INDIGO_50}-{INDIGO_200}", "expression"), ("focal", "value out")], y=410)
    c.h = 426
    return c.render()


# ── 4 · item flow through the demo ─────────────────────────────────────────
def item_flow():
    c = Canvas("w01-thu-items", "How many items exist at each step of the stock report",
               f"The morning stock report: the Sheets node returns {N} items, Edit Fields keeps {N}, Aggregate turns them into 1, so Gmail sends one email; without Aggregate Gmail would send {N} emails.",
               780, 440)
    y, h, w = 60, 76, 132
    xs = [6, 164, 322, 480, 638]
    names = [("Every day at 8 AM", "Africa/Lagos", "TRIGGER", "person"), ("Read Products tab", "Google Sheets", "READ", "store"),
             ("Format each line", "Edit Fields", "SHAPE", "step"), ("Combine lines", "Aggregate", "COMBINE", "focal"),
             ("Email the report", "Gmail", "SEND", "external")]
    counts = [1, N, N, 1]
    cy = y + h / 2
    for i in range(4):
        c.path([(xs[i] + w, cy), (xs[i + 1], cy)], "link" if i == 3 else "brand")
    # ghost branch: no Aggregate
    c.path([(xs[2] + w / 2, y + h), (xs[2] + w / 2, 300), (xs[3] + 20, 300)], "danger", dashed=True)
    for i, (nm, sub, tag, kind) in enumerate(names):
        c.node(xs[i], y, w, h, nm, sub, tag, kind, name_size=12)
    c.node(xs[3] + 20, 268, 272, 64, "Gmail without Aggregate", f"runs once per item → {N} emails", "WHAT GOES WRONG", "danger", name_size=12)
    # item stacks under each wire
    for i, n in enumerate(counts):
        mx = (xs[i] + w + xs[i + 1]) / 2
        for k in range(n):
            c.rect(mx - 9, 156 + k * 7, 18, 5, INDIGO if n > 1 else EMERALD, rx=1.5, layer="over")
        c.text(mx, 156 + n * 7 + 16, f"{n} item{'s' if n > 1 else ''}", 11, EMERALD_800 if n == 1 else INDIGO, MONO, 700, "middle")
    c.legend([("focal", "the step that fixes it"), ("danger", "missing Aggregate"), ("store", "data source")], y=410)
    c.h = 426
    return c.render()


# ── 5 · ranked stock values (expected output) ──────────────────────────────
def value_bars():
    c = Canvas("w01-thu-values", "Stock value per product in the morning report",
               f"Ranked bars of stock value for the {N} products; the largest is {TOP_VALUE['name']} at {naira(TOP_VALUE['stock_value'])} and the lines sum to {naira(TOTAL_STOCK_VALUE)}.",
               780, 440)
    rows = sorted(PRODUCTS, key=lambda p: -p["stock_value"])
    x0, x1, top, rh = 220, 660, 22, 35
    vmax = rows[0]["stock_value"]
    for i, p in enumerate(rows):
        y = top + i * rh
        top1 = i == 0
        c.text(8, y + 19, p["name"], 12, INK if top1 else INK_700, TEXT, 700 if top1 else 500)
        wv = (x1 - x0) * p["stock_value"] / vmax
        c.rect(x0, y + 6, wv, 20, EMERALD if top1 else INDIGO_200, rx=4, layer="nodes")
        c.text(x0 + wv + 8, y + 21, naira(p["stock_value"]), 11.5, EMERALD_800 if top1 else INK_700, MONO, 700 if top1 else 400)
    yb = top + N * rh + 8
    c.path([(x0, yb), (x1 + 110, yb)], "muted", marker=False, width=1)
    c.text(8, yb + 22, f"Sum of the {N} lines", 12.5, INK, TEXT, 700)
    c.text(x0, yb + 22, naira(TOTAL_STOCK_VALUE), 15, INDIGO, MONO, 700)
    c.text(x0 + tw(naira(TOTAL_STOCK_VALUE), 15) + 14, yb + 22, "— must match the Sheet", 11, INK_600, TEXT)
    return c.render()


# ── 6 · exercise flowchart with two runs ───────────────────────────────────
def exercise_flow():
    c = Canvas("w01-thu-exflow", "Low-stock report: two runs through the same workflow",
               f"Flowchart of the low-stock report with item counts for two runs: today's data sends {len(LOW)} products down the YES branch; an all-healthy run sends one empty item down the NO branch because Always Output Data is on.",
               1160, 440)
    cy, y, h = 100, 64, 72
    c.path([(170, cy), (220, cy)], "brand")
    c.path([(390, cy), (452, cy)], "brand")
    c.path([(642, cy), (700, cy)], "brand")
    c.path([(840, cy), (920, cy)], "accent")
    c.label(880, cy - 14, "YES", color=EMERALD_800)
    c.path([(770, 150), (770, 268)], "muted")
    c.label(796, 214, "NO")
    c.path([(1010, y + h), (1010, 268)], "link")
    c.node(20, y, 150, h, "Every day at 8 AM", "Africa/Lagos", "TRIGGER", "person", name_size=12)
    c.node(220, y, 170, h, "Read Products tab", f"{N} rows", "SHEETS", "store", name_size=12)
    c.node(452, y, 190, h, "Keep below reorder", "stock < reorder_level", "FILTER", "step", name_size=12)
    c.raw("")
    pts = f"770,{cy - 50} 840,{cy} 770,{cy + 50} 700,{cy}"
    c.raw(f'<polygon points="{pts}" fill="#ffffff"/><polygon points="{pts}" fill="{EMERALD_100}" stroke="{EMERALD}" stroke-width="1.3"/>'
          f'<text x="770" y="{cy - 2}" fill="{INK}" font-size="12" font-family="{TEXT}" font-weight="700" text-anchor="middle">Any low</text>'
          f'<text x="770" y="{cy + 13}" fill="{INK}" font-size="12" font-family="{TEXT}" font-weight="700" text-anchor="middle">stock?</text>', "nodes")
    c.node(920, y, 180, h, "Format + combine", "lines → 1 item", "SET · AGGREGATE", "step", name_size=12)
    c.node(920, 268, 180, 68, "Email low-stock report", f"⚠ {len(LOW)} products listed", "GMAIL", "external", name_size=12)
    c.node(680, 268, 180, 68, "Email all-healthy note", "✅ nothing is low", "GMAIL", "external", name_size=12)
    # two-run count chips under each wire
    def runs(x, today, healthy):
        c.chip(x, 158, f"today {today}", "go", anchor="middle", size=9.5)
        c.chip(x, 182, f"healthy {healthy}", "brand", anchor="middle", size=9.5)
    runs(421, N, N)
    runs(671, len(LOW), "0 → 1 empty")
    runs(1010, 1, 0)
    c.chip(770, 352, "today 0 · healthy 1", "brand", anchor="middle", size=9.5)
    c.raw(f'<rect x="452" y="214" width="190" height="56" rx="8" fill="{GOLD_100}" stroke="{AMBER_600}"/>'
          f'<text x="464" y="234" fill="#7a4f12" font-size="10" font-family="{MONO}" font-weight="700" letter-spacing="0.08em">ALWAYS OUTPUT DATA · ON</text>'
          f'<text x="464" y="252" fill="{INK_700}" font-size="11" font-family="{TEXT}">without it the healthy run</text>'
          f'<text x="464" y="266" fill="{INK_700}" font-size="11" font-family="{TEXT}">stops here — no email at all</text>')
    c.path([(547, 136), (547, 214)], "warn", dashed=True, marker=False, width=1)
    c.legend([("focal", "the decision"), ("external", "Gmail"), ("arrow-accent", "branch today's data takes"), ("arrow-muted", "branch an all-healthy day takes")])
    return c.render()


# ── 7 · the text-comparison trap ───────────────────────────────────────────
def string_trap():
    c = Canvas("w01-thu-trap", "Comparing stock as numbers versus as text",
               f"For each product, whether stock is below reorder level when compared as numbers and as text; text comparison flags {len(STRING_FLAGGED)} products and misses {', '.join(p['product_id'] for p in LOW if p not in STRING_FLAGGED)}.",
               780, 440)
    rows = sorted(PRODUCTS, key=lambda p: p["stock_on_hand"])
    xs = {"num": 475, "txt": 600}
    c.text(8, 22, "PRODUCT", 9.5, INK_600, MONO, 700, ls="0.12em")
    c.text(272, 22, "STOCK / REORDER", 9.5, INK_600, MONO, 700, ls="0.12em")
    c.text(xs["num"], 22, "AS NUMBERS", 9.5, INDIGO, MONO, 700, "middle", ls="0.12em")
    c.text(xs["txt"], 22, "AS TEXT", 9.5, "#7a4f12", MONO, 700, "middle", ls="0.12em")
    missed = [p for p in LOW if p not in STRING_FLAGGED]
    for i, p in enumerate(rows):
        y = 36 + i * 36
        miss = p in missed
        if miss:
            c.rect(2, y, 776, 32, "#fdeeee", "#cf3b3b", rx=6, extra=' stroke-dasharray="5,4"')
        c.text(10, y + 21, p["name"], 12, INK, TEXT, 700 if p["low"] else 500)
        c.text(272, y + 21, f'{p["stock_on_hand"]} < {p["reorder_level"]} ?', 12, INK_700, MONO)
        for key, flagged in (("num", p["low"]), ("txt", p in STRING_FLAGGED)):
            if flagged:
                c.raw(f'<circle cx="{xs[key]}" cy="{y + 16}" r="8" fill="{AMBER if key == "txt" else INDIGO}"/>')
            else:
                c.raw(f'<circle cx="{xs[key]}" cy="{y + 16}" r="7" fill="none" stroke="{INK_300}" stroke-width="1.4"/>')
        if miss:
            c.text(xs["txt"] + 18, y + 21, '"9" > "15" → missed', 10.5, "#9e2626", MONO, 700)
    c.legend([(f"dot-{INDIGO}", "flagged as numbers"), (f"dot-{AMBER}", "flagged as text"), ("box-#fdeeee-#cf3b3b-dash", "missed by text comparison")], y=424)
    c.h = 440
    return c.render()


# ── 8 · timezone + quota ───────────────────────────────────────────────────
def time_and_quota():
    c = Canvas("w01-thu-time-quota", "When the schedule fires, and how many Sheets calls a run makes",
               "Top: a 6 AM to noon strip in Lagos time showing the intended 8 AM run and the 9 AM run you get if the workflow timezone is left on UTC. Bottom: Sheets API calls per run for reading once versus looking up row by row.",
               780, 440)
    c.eyebrow(8, 20, "Same “8 AM” setting, two time zones", INDIGO)
    x0, x1 = 60, 760
    hours = list(range(6, 13))
    sx = lambda hr: x0 + (x1 - x0) * (hr - 6) / 6
    c.rect(x0, 56, x1 - x0, 26, "#eaecf0", rx=6)
    for hr in hours:
        c.path([(sx(hr), 50), (sx(hr), 88)], "muted", marker=False, width=0.7)
        c.text(sx(hr), 104, f"{hr:02d}:00", 10.5, INK_600, MONO, anchor="middle")
    c.text(8, 74, "Lagos", 11, INK, TEXT, 700)
    c.raw(f'<circle cx="{sx(8)}" cy="69" r="9" fill="{EMERALD}"/><circle cx="{sx(9)}" cy="69" r="9" fill="{AMBER}"/>')
    c.chip(sx(8), 134, "timezone = Africa/Lagos → 08:00", "go", anchor="middle")
    c.chip(sx(9) + 40, 162, "left on UTC → 09:00 in Lagos", "warn", anchor="start")
    c.text(8, 194, "Lagos is UTC+1 all year — no daylight saving.", 11, INK_600, TEXT, italic=True)
    # quota bars
    c.eyebrow(8, 236, "Google Sheets calls per run", INDIGO)
    items = len(ROWS["Order_Items"])
    bars = [("Stock report · read the tab once", 1, "go"), (f"Stock report · look up each of {N} products", N, "warn"),
            ("Homework 3 · read 2 tabs once, join in n8n", 2, "go"),
            (f"Homework 3 · look up a product per order item ({items})", items + 1, "warn")]
    vmax = items + 1
    for i, (lab, v, kind) in enumerate(bars):
        y = 252 + i * 38
        c.text(8, y + 16, lab, 11.5, INK_700, TEXT, 600)
        bw = 270 * v / vmax
        c.rect(400, y + 3, max(bw, 4), 20, EMERALD if kind == "go" else AMBER, rx=4)
        c.text(400 + max(bw, 4) + 8, y + 18, f"{v} call{'s' if v > 1 else ''}", 11.5, EMERALD_800 if kind == "go" else "#7a4f12", MONO, 700)
    return c.render()


# ── 9 · homework map ───────────────────────────────────────────────────────
def homework_map():
    tabs = ["Products", "Customers", "Orders", "Order_Items", "Suppliers", "Inventory_Log"]
    hw = [("1 · Yesterday's orders", "Daily 08:00 · Gmail", {"Orders"}),
          ("2 · Low-stock alert", "Daily · Telegram", {"Products"}),
          ("3 · Top 3 products", "Mondays · Gmail", {"Order_Items", "Products", "Orders"})]
    head = "<th>Workflow</th><th>Runs · sends to</th>" + "".join(f"<th>{t.replace('_', ' ')}</th>" for t in tabs)
    body = ""
    for name, when, reads in hw:
        cells = "".join(f'<td class="{"ok" if t in reads else ""}" style="text-align:center;font-family:Space Mono,monospace;font-weight:700">{"read" if t in reads else "·"}</td>' for t in tabs)
        body += f'<tr><td class="rowh">{name}</td><td>{when}</td>{cells}</tr>'
    body += ('<tr><td class="rowh">Workbook<small>complete all six tabs</small></td><td>by the due date</td>'
             + "".join(f'<td style="text-align:center;font-family:Space Mono,monospace">{n}</td>' for n in ("≥10", "≥20", "≥15", "each order", "≥5", "≥10")) + "</tr>")
    return f'<table class="mx"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


SLIDES = [
    {"sec": "book", "kind": "cover", "kicker": "Module 01 · Lesson 2",
     "title": "Your workbook is the database",
     "lede": "You build the Ready Delight Google Sheet, then make n8n read it, reshape it and email it every morning — without you.",
     "facts": [("6", "tabs"), (str(TOTAL_ROWS), "reference rows"), ("1", "scheduled report"), ("3", "homework workflows")]},

    {"sec": "book", "kind": "figure", "kicker": "The workbook · data model", "title": "Six tabs, linked by matching IDs — like the SQL tables you already know",
     "lede": "Each tab is a table; row 1 holds the headers. A “link” is just the same ID in two tabs, and nothing enforces it — your workflows must.",
     "figure": er_diagram(),
     "aside": aside(steps=["Create the six tabs with these exact headers.",
                           "Import `Products.csv` and `Suppliers.csv` to save time.",
                           "Workflows generate IDs — never type them after seeding.",
                           "Never rename a header a workflow uses: Sheets matches by name.",
                           "No merged cells, no blank rows in the middle."],
                    note=("You know this", "VLOOKUP joined tabs in Excel; JOIN did it in SQL. In n8n you read both tabs and match the IDs.")),
     "cols": "1fr 320px"},

    {"sec": "book", "kind": "figure", "kicker": "The data · what the workflow reads", "title": f"{len(LOW)} of {N} products are already below their reorder line",
     "lede": "Every bar is one row of the Products tab: stock on hand, with the reorder level as the black tick. Today's exercise has to find exactly these.",
     "figure": stock_bullets(),
     "aside": aside(callout=f"{LOWEST_STOCK['name']} has the least stock — and is fine.",
                    table=(["Below reorder", "Stock / reorder"], [[p["name"], f'{p["stock_on_hand"]} / {p["reorder_level"]}'] for p in LOW]),
                    note=("Trap", f"{LOWEST_STOCK['product_id']} has {LOWEST_STOCK['stock_on_hand']} units against a reorder level of {LOWEST_STOCK['reorder_level']}. A report that flags it is comparing the wrong thing."))},

    {"sec": "read", "kind": "figure", "kicker": "Read & shape · expressions", "title": "`{{ }}` runs JavaScript on every item that passes",
     "lede": f"One row of Products — {PRD3['name']} — goes in on the left. Each expression produces one new value from it.",
     "figure": expressions(),
     "aside": aside(steps=["`$json` is the current item: one row of the Sheet.",
                           "Maths works directly on number cells.",
                           "`.toLocaleString('en-NG')` adds the thousands commas.",
                           "`$now` is a Luxon date: set the zone, then format.",
                           "If a cell arrives as text, wrap it in `Number()`."],
                    note=("Try it", "Type an expression in any field, then look at the preview under it before you run anything."))},

    {"sec": "demo", "kind": "figure", "kicker": "Demo · morning stock report", "title": f"{N} rows in, one email out — Aggregate is the step that makes it one",
     "lede": "n8n runs every node once per item. Without Aggregate, Gmail would send one email per product.",
     "figure": item_flow(),
     "aside": aside(steps=["Import `l02-demo-morning-stock-report.json`; attach Sheets + Gmail, pick your workbook.",
                           "Schedule fires at 08:00 Lagos time.",
                           f"Sheets returns **{N} items** — one per product row.",
                           "Edit Fields builds one `line` per item.",
                           "Aggregate collects the lines into **1 item**.",
                           "Gmail runs once and sends one report."],
                    note=("Rule", "Aggregate before any notify step: one message, not ten.")),
     "source": "Workflow: L02 · Demo · Email morning stock report · n8n test run 16 Nov 2026"},

    {"sec": "demo", "kind": "figure", "kicker": "Demo · expected output", "title": f"The email lists {N} products — and the lines must add up to {naira(TOTAL_STOCK_VALUE)}",
     "lede": "Check the report against the Sheet before you trust it. These are the values the reference workbook produces.",
     "figure": value_bars(),
     "aside": aside(callout="Add up the email. If it doesn't match the Sheet, the workflow is wrong.",
                    table=(["Check", "Expect"], [["Subject", "`Morning Stock Report – 19 Nov 2026`"],
                                                  ["Lines in the email", f"{N}"],
                                                  ["Largest line", f"{TOP_VALUE['name']} · {naira(TOP_VALUE['stock_value'])}"],
                                                  ["Timezone setting", "`Africa/Lagos`"]]))},

    {"sec": "ex", "kind": "figure", "kicker": "Exercise · low-stock report", "title": "Same workflow, two runs: the counts tell you which branch fires",
     "lede": "Import `l02-exercise-low-stock-report-starter.json`, then build the filter and both branches. Green chips are today's data, indigo a day when nothing is low; the yellow note is the setting most people miss.",
     "figure": exercise_flow(), "cols": "1fr",
     "source": "Workflow: L02 low-stock report, finished version · both runs tested on n8n with pinned rows, 16 Nov 2026"},

    {"sec": "bugs", "kind": "figure", "kicker": "Silent bug 1 · text vs numbers", "title": f"Compare as text and the report misses the most urgent product",
     "lede": f"If a Filter compares the cells as text, “9” sorts after “15”. With today's data that drops {', '.join(p['name'] for p in LOW if p not in STRING_FLAGGED)} from the report — the product closest to running out.",
     "figure": string_trap(),
     "aside": aside(callout="A wrong report that looks right is worse than an error.",
                    steps=["Set the Filter condition type to **Number**.",
                           "Or wrap both sides: `{{ Number($json.stock_on_hand) }}`.",
                           f"Re-run: you must see exactly **{len(LOW)}** products."],
                    note=("Why", "Text compares character by character: “9” vs “1” decides it before the “5” is read.")),
     "source": "Computed from Products.csv: numeric comparison vs string comparison of stock_on_hand and reorder_level"},

    {"sec": "bugs", "kind": "figure", "kicker": "Silent bugs 2 and 3 · time and quota", "title": "The report arrives an hour late, or Google starts refusing calls",
     "lede": "Neither shows up as a red node on the first run. Set the timezone before you activate, and read each tab once per run.",
     "figure": time_and_quota(),
     "aside": aside(steps=["Workflow **Settings → Timezone → Africa/Lagos** before activating.",
                           "Check the Executions list the next morning: did it run at 08:00?",
                           "Read a tab once; filter and join inside n8n.",
                           "Never put a Sheets node inside a per-row loop."],
                    note=("Rate limits", "Google caps reads per minute for your project and your account. A per-row loop hits that cap long before your data runs out.")),
     "source": "Lagos = West Africa Time (UTC+1, no DST) · call counts from workflow design and Order_Items.csv row count"},

    {"sec": "hw", "kind": "figure", "kicker": "Homework 1 · due on the date given to your class", "title": "Finish the workbook, then automate three reports from it",
     "lede": "Each row is a workflow; the green cells are the tabs it must read. Workflow 3 is your first join between tabs.",
     "figure": homework_map(),
     "aside": aside(steps=["Complete all six tabs to the minimum row counts.",
                           "Build the three workflows in your `Module 01` folder, named `L02 · Homework · …`.",
                           "Export each workflow's JSON.",
                           "Commit to a GitHub repo `ready-delight-automation` with a README and one screenshot per workflow.",
                           "Share your workbook view-only with the instructor."],
                    note=("Hint", "Workflow 3: read Order_Items and Products once each, then Merge on `product_id`."))},
]
