"""SVG drawing kit for Phase 3 slides — actuarial-naija palette, diagram-design rules.

Rules kept from diagram-design: connectors are orthogonal with r=8 elbows;
every connector label sits on an opaque mask with a 6–10px gap; arrows are
drawn before nodes; focal (emerald) marks are rationed to 1–2 per diagram;
every <svg> carries role="img" with a prefixed <title>/<desc>.
Contrast: leaf green and gold are used as fills only, never as text or strokes.
"""
from html import escape

from deck import (AMBER, AMBER_600, DANGER, DISPLAY, EMERALD, EMERALD_100, EMERALD_800, GOLD, GOLD_100, GREEN, GREEN_100,
                  INDIGO, INDIGO_100, INDIGO_200, INDIGO_300, INDIGO_50, INDIGO_500, INK, INK_100, INK_200, INK_300,
                  INK_400, INK_50, INK_500, INK_600, INK_700, MONO, SKY, SKY_100, SKY_200, SKY_700, TEXT, WHITE)

BG = INK_50  # figure panel background; label masks use it

TONES = {  # stroke, marker id
    "muted": (INK_500, "a"), "brand": (INDIGO, "b"), "accent": (EMERALD, "g"),
    "link": (SKY_700, "l"), "warn": (AMBER_600, "w"), "danger": (DANGER, "d"),
}
# strokes are often too light to read as small text; every small label uses this darker partner instead
READABLE = {INK_300: INK_600, INK_500: INK_600, INDIGO_300: INDIGO, INDIGO_200: INDIGO, EMERALD: EMERALD_800,
            AMBER: "#7a4f12", AMBER_600: "#7a4f12", DANGER: "#9e2626"}
KINDS = {  # fill, stroke, dash
    "step": (WHITE, INK_300, ""), "brand": (WHITE, INDIGO, ""), "focal": (EMERALD_100, EMERALD, ""),
    "store": (INDIGO_50, INDIGO_300, ""), "external": (WHITE, SKY_700, ""), "warn": (GOLD_100, AMBER_600, ""),
    "danger": (WHITE, DANGER, ' stroke-dasharray="5,4"'), "person": (WHITE, INDIGO, ""), "ghost": (WHITE, INK_300, ' stroke-dasharray="5,4"'),
}


def tw(text, size, mono=True):
    """Estimated text width (diagram-design budget: 0.62em mono, 0.58em sans)."""
    return len(text) * size * (0.62 if mono else 0.58)


class Canvas:
    def __init__(self, slug, title, desc, w, h, bg=BG):
        self.slug, self.title, self.desc, self.w, self.h, self.bg = slug, title, desc, w, h, bg
        self.under, self.arrows, self.labels, self.nodes, self.over = [], [], [], [], []

    # ── text ────────────────────────────────────────────────────────────
    def text(self, x, y, s, size=12, color=INK_700, font=TEXT, weight=400, anchor="start", layer="over", ls=None, italic=False):
        extra = f' letter-spacing="{ls}"' if ls else ""
        extra += ' font-style="italic"' if italic else ""
        el = (f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-family="{font}" '
              f'font-weight="{weight}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')
        getattr(self, layer).append(el)

    def eyebrow(self, x, y, s, color=INK_600, anchor="start", layer="over"):
        self.text(x, y, s.upper(), 9.5, color, MONO, 700, anchor, layer, ls="0.12em")

    # ── connectors ──────────────────────────────────────────────────────
    def path(self, pts, tone="muted", dashed=False, marker=True, width=1.5, r=8):
        """Orthogonal polyline through pts with rounded r=8 elbows."""
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            assert x1 == x2 or y1 == y2, f"diagonal segment {pts}"
        d = [f"M{pts[0][0]},{pts[0][1]}"]
        for i in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            rr = min(r, abs(x1 - x0 + y1 - y0) / 2, abs(x2 - x1 + y2 - y1) / 2)
            sx0, sy0 = ((x1 > x0) - (x1 < x0)), ((y1 > y0) - (y1 < y0))
            sx2, sy2 = ((x2 > x1) - (x2 < x1)), ((y2 > y1) - (y2 < y1))
            d.append(f"L{x1 - sx0 * rr},{y1 - sy0 * rr} Q{x1},{y1} {x1 + sx2 * rr},{y1 + sy2 * rr}")
        d.append(f"L{pts[-1][0]},{pts[-1][1]}")
        col, mk = TONES[tone]
        dash = ' stroke-dasharray="5,4"' if dashed else ""
        end = f' marker-end="url(#{self.slug}-{mk})"' if marker else ""
        self.arrows.append(f'<path d="{" ".join(d)}" fill="none" stroke="{col}" stroke-width="{width}"{dash}{end}/>')

    def label(self, cx, cy, s, color=INK_600, anchor="middle", size=9.5):
        """Connector label centred at (cx, cy) on an opaque mask. Caller keeps ≥6px from the stroke."""
        # letter-spacing 0.04em widens the run; 16px keeps ~8px each side, which absorbs the
        # wider glyph rendering of Linux Chromium (CI) — 10px with no spacing overflowed there
        w = tw(s, size) + len(s) * size * 0.04 + 16
        x = cx - w / 2 if anchor == "middle" else (cx if anchor == "start" else cx - w)
        self.labels.append(f'<g data-qa="label"><rect data-qa-box="1" x="{x:.1f}" y="{cy - 8:.1f}" width="{w:.1f}" height="15" rx="3" fill="{self.bg}"/>'
                           f'<text x="{x + w / 2:.1f}" y="{cy + 3.5:.1f}" fill="{color}" font-size="{size}" font-family="{MONO}" '
                           f'font-weight="700" text-anchor="middle" letter-spacing="0.04em">{escape(s)}</text></g>')

    # ── shapes ──────────────────────────────────────────────────────────
    def node(self, x, y, w, h, name, sub="", tag="", kind="step", name_size=13, rx=8):
        fill, stroke, dash = KINDS[kind]
        rx = h / 2 if kind == "person" else rx
        p = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{WHITE}"/>',
             f'<rect data-qa-box="1" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.3"{dash}/>']
        cx = x + w / 2
        lines = 1 + bool(sub) + bool(tag)
        top = y + h / 2 - (lines * 15) / 2 + 11
        if tag:
            tgw = tw(tag, 8.5) + 10
            p.append(f'<rect x="{cx - tgw / 2:.1f}" y="{top - 10:.1f}" width="{tgw:.1f}" height="13" rx="3" fill="{WHITE}" stroke="{stroke}" stroke-opacity="0.6"/>'
                     f'<text x="{cx:.1f}" y="{top:.1f}" fill="{READABLE.get(stroke, stroke)}" font-size="8.5" font-family="{MONO}" font-weight="700" text-anchor="middle" letter-spacing="0.08em">{escape(tag)}</text>')
            top += 17
        p.append(f'<text x="{cx:.1f}" y="{top:.1f}" fill="{INK}" font-size="{name_size}" font-family="{TEXT}" font-weight="700" text-anchor="middle">{escape(name)}</text>')
        if sub:
            p.append(f'<text x="{cx:.1f}" y="{top + 15:.1f}" fill="{INK_600}" font-size="10" font-family="{MONO}" text-anchor="middle">{escape(sub)}</text>')
        self.nodes.append('<g data-qa="node">' + "".join(p) + "</g>")

    def zone(self, x, y, w, h, label, tone="brand", fill=None, dashed=False):
        col = {"brand": INDIGO_300, "accent": EMERALD, "danger": DANGER, "muted": INK_300, "link": SKY_700}[tone]
        fill = fill or {"brand": INDIGO_50, "accent": EMERALD_100, "danger": "#fdeeee", "muted": WHITE, "link": SKY_100}[tone]
        dash = ' stroke-dasharray="6,4"' if dashed else ""
        lw = tw(label.upper(), 9.5) + len(label) * 9.5 * 0.12 + 24  # letter-spacing 0.12em widens the run; 8px inset + room for Linux rendering
        self.under.append(f'<rect data-qa="zone" x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" fill-opacity="0.55" stroke="{col}" stroke-width="1.2"{dash}/>'
                          f'<g data-qa="zonelabel"><rect data-qa-box="1" x="{x + 14}" y="{y - 8}" width="{lw:.1f}" height="16" rx="4" fill="{self.bg}"/>'
                          f'<text x="{x + 22}" y="{y + 3.5}" fill="{READABLE.get(col, col)}" font-size="9.5" font-family="{MONO}" font-weight="700" letter-spacing="0.12em">{escape(label.upper())}</text></g>')

    def pin(self, x, y, n, color=INDIGO):
        self.over.append(f'<g data-qa="pin"><circle data-qa-box="1" cx="{x}" cy="{y}" r="10" fill="{WHITE}" stroke="{color}" stroke-width="1.5"/>'
                         f'<text x="{x}" y="{y + 4}" fill="{color}" font-size="11" font-family="{MONO}" font-weight="700" text-anchor="middle">{escape(str(n))}</text></g>')

    def chip(self, x, y, s, kind="brand", anchor="start", size=10):
        fill, stroke, col = {"brand": (INDIGO_50, INDIGO_200, INDIGO), "go": (EMERALD_100, EMERALD, EMERALD_800),
                             "warn": (GOLD_100, AMBER_600, "#7a4f12"), "danger": ("#fdeeee", DANGER, "#9e2626"),
                             "link": (SKY_100, SKY_700, SKY_700)}[kind]
        w = tw(s, size) + 14
        x0 = x if anchor == "start" else (x - w / 2 if anchor == "middle" else x - w)
        self.over.append(f'<g data-qa="chip"><rect data-qa-box="1" x="{x0:.1f}" y="{y - 10}" width="{w:.1f}" height="19" rx="9.5" fill="{fill}" stroke="{stroke}"/>'
                         f'<text x="{x0 + w / 2:.1f}" y="{y + 3.5}" fill="{col}" font-size="{size}" font-family="{MONO}" font-weight="700" text-anchor="middle">{escape(s)}</text></g>')
        return w

    def rect(self, x, y, w, h, fill, stroke="none", rx=4, layer="under", extra=""):
        qa = ' data-qa="box"' if stroke != "none" else ""
        getattr(self, layer).append(f'<rect{qa} x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}"{extra}/>')

    def raw(self, s, layer="over"):
        getattr(self, layer).append(s)

    def legend(self, items, y=None):
        """Bottom legend strip. items: (kind, text) with kind a node kind or 'arrow-<tone>' / 'dash-<tone>'."""
        y = y if y is not None else self.h - 18
        self.over.append(f'<line x1="8" y1="{y - 16}" x2="{self.w - 8}" y2="{y - 16}" stroke="{INK_200}" stroke-width="1"/>')
        self.eyebrow(8, y + 4, "Legend")
        self.over.append('<g data-legend="1">')  # qa.py checks every swatch against the marks in the figure
        x = 76
        for kind, s in items:
            if kind.startswith(("arrow-", "dash-")):
                col = TONES[kind.split("-", 1)[1]][0]
                dash = ' stroke-dasharray="5,4"' if kind.startswith("dash-") else ""
                self.over.append(f'<line x1="{x}" y1="{y}" x2="{x + 22}" y2="{y}" stroke="{col}" stroke-width="1.8"{dash}/>')
            elif kind.startswith(("fill-", "tick-", "dot-")):  # a mark drawn exactly as it is in the figure
                shape, col = kind.split("-", 1)
                self.over.append({"fill": f'<rect x="{x}" y="{y - 6}" width="22" height="12" rx="3" fill="{col}"/>',
                                  "tick": f'<rect x="{x + 9.5}" y="{y - 9}" width="3" height="18" rx="1.5" fill="{col}"/>',
                                  "dot": f'<circle cx="{x + 11}" cy="{y}" r="7" fill="{col}"/>'}[shape])
            else:
                if kind.startswith("box-"):  # box-<fill>-<stroke>[-dash]: a box drawn by hand with those colours
                    _, fill, stroke, *dash = kind.split("-")
                    dash = ' stroke-dasharray="5,4"' if dash else ""
                else:
                    fill, stroke, dash = KINDS[kind]
                self.over.append(f'<rect x="{x}" y="{y - 7}" width="22" height="14" rx="{7 if kind == "person" else 3}" fill="{fill}" stroke="{stroke}"{dash}/>')
            self.text(x + 30, y + 4, s, 10.5, INK_600, MONO)
            x += 30 + tw(s, 10.5) + 24
        self.over.append("</g>")

    def render(self):
        mk = "".join(f'<marker id="{self.slug}-{m}" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto">'
                     f'<polygon points="0 0, 9 3.5, 0 7" fill="{c}"/></marker>' for c, m in TONES.values())
        wide = ' class="wide"' if self.w > 900 else ""  # full-width figures pan further in the phone layout
        return (f'<svg{wide} viewBox="0 0 {self.w} {self.h}" xmlns="http://www.w3.org/2000/svg" role="img" '
                f'aria-labelledby="{self.slug}-title {self.slug}-desc"><title id="{self.slug}-title">{escape(self.title)}</title>'
                f'<desc id="{self.slug}-desc">{escape(self.desc)}</desc><defs>{mk}</defs>'
                f'<rect width="100%" height="100%" fill="{self.bg}"/>'
                + "".join(self.under + self.arrows + self.labels + self.nodes + self.over) + "</svg>")
