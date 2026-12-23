"""Brand layer for the Phase 3 app — actuarial-naija tokens, matching the slide decks.

`apply()` injects fonts and app-wide styles once per page; the `.pa-*` classes
are used by the home page and the session header. Colours and type come from
the same token set as tools/slides/deck.py: indigo anchors, emerald signals,
sky carries data, gold is rationed, the spectrum sweep is the flourish.
"""
from pathlib import Path

import streamlit as st

_B64 = Path(__file__).resolve().parents[1] / "tools" / "slides" / "aperture.woff2.b64"
APERTURE = _B64.read_text(encoding="ascii").strip() if _B64.exists() else ""

INDIGO, INDIGO_700, INDIGO_900 = "#2e3a67", "#232c52", "#11162b"
SPECTRUM = "linear-gradient(110deg,#2e3a67 0%,#4597bc 38%,#66ab57 70%,#f7d94b 100%)"

CSS = """
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
<style>
@font-face{font-family:'Aperture';src:url(data:font/woff2;base64,%(ap)s) format('woff2');font-weight:400;font-display:block}
:root{--ind:#2e3a67;--ind7:#232c52;--ind5:#3d4b80;--ind3:#8a95bd;--ind2:#c1c7dd;--ind1:#e6e9f2;--ind05:#f3f4f9;
  --sky:#4597bc;--sky7:#2c6e90;--green:#66ab57;--em:#008751;--em8:#00673e;--em1:#def0e7;--gold:#f7d94b;--gold1:#fdf6d8;
  --amber:#d8953b;--ink:#222222;--ink7:#41434b;--ink6:#585b66;--ink5:#71747f;--ink4:#9398a3;--ink2:#d7dae1;--ink1:#eaecf0;--ink05:#f5f6f8;
  --display:'Aperture','Space Grotesk',system-ui,sans-serif;--text:'Manrope',system-ui,sans-serif;--mono:'Space Mono',ui-monospace,monospace;
  --spectrum:%(spectrum)s}
html,body,.stMarkdown p,.stMarkdown li,.stCaption,[data-testid="stCaptionContainer"],.stDownloadButton button p{font-family:var(--text)}
h1,h2,h3,h4,h5{font-family:var(--display)!important;font-weight:400!important;color:var(--ind)!important;letter-spacing:0!important}
.block-container{padding-top:3.2rem;padding-bottom:3rem;max-width:1240px}
.stDownloadButton button,.stLinkButton a{border-radius:10px!important;border-color:var(--ind2)!important;color:var(--ind)!important;font-weight:700}
.stDownloadButton button:hover{border-color:var(--ind)!important;background:var(--ind05)!important}
[data-testid="stPageLink"] a span:not([data-testid="stIconMaterial"]){font-family:var(--mono);font-size:13px;color:var(--ind)}

/* ── home: hero ─────────────────────────────────────────────── */
.pa-hero{position:relative;overflow:hidden;background:var(--ind7);border-radius:20px;padding:44px 52px 34px;color:#fff;margin-bottom:22px}
.pa-hero::before{content:"";position:absolute;inset:0;pointer-events:none;background:
  radial-gradient(560px 360px at 94%% 0%%,rgba(69,151,188,.42),transparent 70%%),
  radial-gradient(520px 340px at 0%% 110%%,rgba(102,171,87,.32),transparent 70%%)}
.pa-hero::after{content:"";position:absolute;left:0;right:0;bottom:0;height:6px;background:var(--spectrum)}
.pa-hero>*{position:relative}
.pa-brandline{font-family:var(--mono);font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--ind2)}
.pa-brandline b{color:var(--gold);font-weight:700}
.pa-hero h1{font-family:var(--display)!important;font-weight:400!important;font-size:54px!important;line-height:1.06!important;
  color:#fff!important;margin:22px 0 0!important;padding:0!important;max-width:17ch}
.pa-hero p.lede{font-size:18px;line-height:1.6;color:var(--ind1);margin:16px 0 0;max-width:62ch}
.pa-sweep{width:160px;height:6px;border-radius:99px;background:var(--spectrum);margin:22px 0 0}
.pa-cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.pa-cta a{font-family:var(--mono);font-size:13px;font-weight:700;letter-spacing:.04em;text-decoration:none!important;
  padding:11px 18px;border-radius:99px;border:1.5px solid rgba(255,255,255,.35);color:#fff!important}
.pa-cta a.primary{background:var(--gold);border-color:var(--gold);color:var(--ink)!important}
.pa-cta a:hover{filter:brightness(1.06)}
.pa-facts{display:flex;flex-wrap:wrap;gap:44px;margin-top:34px;padding-top:20px;border-top:1px solid rgba(255,255,255,.14)}
.pa-facts div{font-family:var(--mono);font-size:11.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--ind2)}
.pa-facts b{display:block;font-family:var(--display);font-weight:400;font-size:32px;letter-spacing:0;text-transform:none;color:#fff;margin-bottom:2px}

/* ── home: section heads ───────────────────────────────────── */
.pa-kicker{font-family:var(--mono);font-weight:700;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:var(--em)}
.pa-h2{font-family:var(--display);font-size:30px;line-height:1.15;color:var(--ind);margin:6px 0 0}
.pa-rule{width:56px;height:4px;border-radius:99px;background:var(--spectrum);margin:10px 0 0}
.pa-sub{font-size:15.5px;line-height:1.55;color:var(--ink6);margin:10px 0 0;max-width:80ch}
.pa-section{margin:36px 0 0}

/* ── home: case file ───────────────────────────────────────── */
.pa-case{display:grid;grid-template-columns:1.25fr 1fr;gap:20px;margin-top:18px}
.pa-card{position:relative;background:#fff;border:1px solid var(--ink1);border-radius:16px;padding:22px 24px;overflow:hidden}
.pa-card::before{content:"";position:absolute;left:0;right:0;top:0;height:4px;background:var(--spectrum)}
.pa-card .k{font-family:var(--mono);font-weight:700;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--em)}
.pa-card .t{font-family:var(--display);font-size:24px;color:var(--ind);margin-top:6px;line-height:1.15}
.pa-card p{font-size:15px;line-height:1.6;color:var(--ink7);margin:10px 0 0}
.pa-stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.pa-stat{background:var(--ind05);border:1px solid var(--ind1);border-radius:14px;padding:14px 16px}
.pa-stat .n{font-family:var(--mono);font-weight:700;font-size:30px;color:var(--ind);letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.pa-stat.hot{background:var(--gold1);border-color:var(--amber)}
.pa-stat.hot .n{color:#7a4f12}
.pa-stat .l{font-size:13px;color:var(--ink6);margin-top:2px}
.pa-src{font-family:var(--mono);font-size:11px;color:var(--ink5);margin-top:10px}

/* ── home: the 8-week map ──────────────────────────────────── */
.pa-weeks{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-top:18px}
.pa-week{position:relative;display:flex;flex-direction:column;background:#fff;border:1px solid var(--ink1);border-radius:16px;
  padding:20px 18px 16px;min-height:236px;overflow:hidden}
.pa-week::before{content:"";position:absolute;left:0;right:0;top:0;height:5px;background:var(--c)}
.pa-week.locked{background:var(--ink05)}
.pa-week.locked::before{opacity:.35}
.pa-week .wn{display:flex;justify-content:space-between;align-items:baseline}
.pa-week .wn span{font-family:var(--mono);font-weight:700;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink5)}
.pa-week .wn b{font-family:var(--display);font-weight:400;font-size:38px;line-height:1;color:var(--c2)}
.pa-week.locked .wn b{color:var(--ink4)}
.pa-week .wt{font-family:var(--display);font-size:19px;line-height:1.2;color:var(--ind);margin-top:12px}
.pa-week.locked .wt{color:var(--ink6)}
.pa-week .wd{font-size:13px;line-height:1.5;color:var(--ink6);margin-top:8px;flex:1}
.pa-week .go{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.pa-week .go a{font-family:var(--mono);font-size:12px;font-weight:700;text-decoration:none!important;padding:7px 12px;border-radius:99px;
  background:var(--em1);border:1px solid var(--em);color:var(--em8)!important}
.pa-week .go a:hover{background:var(--em);color:#fff!important}
.pa-week .go .soon{font-family:var(--mono);font-size:11.5px;color:var(--ink5);padding:7px 0}
.pa-legend{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:14px}
.pa-legend span{display:flex;align-items:center;gap:8px;font-family:var(--mono);font-size:12px;color:var(--ink6)}
.pa-legend i{width:22px;height:5px;border-radius:3px;background:var(--c)}

/* ── home: how a session works ─────────────────────────────── */
.pa-how{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-top:18px}
.pa-how .pa-card::before{background:var(--c)}
.pa-step{width:30px;height:30px;border-radius:50%%;border:1.5px solid var(--ind);display:flex;align-items:center;justify-content:center;
  font-family:var(--mono);font-weight:700;font-size:13px;color:var(--ind)}
.pa-foot{display:flex;justify-content:space-between;gap:24px;flex-wrap:wrap;margin-top:40px;padding-top:16px;border-top:1px solid var(--ink1);
  font-family:var(--mono);font-size:11.5px;color:var(--ink5)}

/* ── session header ────────────────────────────────────────── */
.pa-shead{padding-bottom:10px}
/* the deck sets its own iframe height; let Streamlit's fixed-height wrapper follow it */
.stElementContainer:has(>iframe.stIFrame),.stElementContainer:has(>[data-testid="stIFrame"]){flex:0 0 auto!important;height:auto!important}
[data-testid="stIFrame"]{display:block;scroll-margin-top:62px}
/* Streamlit cuts button text with an ellipsis; file names must be readable in full */
.stDownloadButton button [data-testid="stMarkdownContainer"],.stDownloadButton button p{white-space:normal!important;overflow:visible!important;overflow-wrap:anywhere}
.stDownloadButton button{height:auto!important}
.pa-shead .pa-kicker{margin-bottom:2px}
.pa-shead h2{font-family:var(--display)!important;font-size:30px!important;color:var(--ind)!important;margin:0!important;padding:0!important}
@media (max-width:900px){.pa-weeks{grid-template-columns:1fr 1fr}.pa-case,.pa-how{grid-template-columns:1fr}.pa-hero h1{font-size:38px!important}}
@media (max-width:560px){.pa-hero{padding:30px 22px 28px;border-radius:16px}.pa-hero h1{font-size:34px!important}
  .pa-hero p.lede{font-size:16.5px}.pa-cta a{width:100%%;text-align:center}
  .pa-facts{display:grid;grid-template-columns:1fr 1fr;gap:18px 20px}
  .pa-weeks{grid-template-columns:1fr;gap:12px}.pa-week{min-height:0}.pa-h2{font-size:26px}.pa-card{padding:20px 18px}
  }
</style>
""" % {"ap": APERTURE, "spectrum": SPECTRUM}


def apply():
    # qa.py reads the version from this class, so it can refuse to test a version the live site does not run
    st.markdown(f'<i class="pa-streamlit-{st.__version__.replace(".", "_")}" style="display:none"></i>', unsafe_allow_html=True)
    # no blank lines: Markdown would end the HTML block and print the rest of the CSS as text
    st.markdown("\n".join(line for line in CSS.splitlines() if line.strip()), unsafe_allow_html=True)
