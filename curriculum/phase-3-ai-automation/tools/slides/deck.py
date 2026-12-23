"""Slide-deck engine for Phase 3 (AI Automation) sessions.

Skin: actuarial-naija design tokens (indigo / emerald / sky / gold, Aperture +
Manrope + Space Mono), inlined so a deck renders inside Streamlit's iframe.
Structure: one large figure per slide with a takeaway column, a legend and a
source line (the reference deck's anatomy). Diagram geometry follows the
diagram-design rules (orthogonal connectors, masked labels, ≤2 focal marks).

Content lives in content/<session>.py; build.py renders one HTML file per session.
"""
import os
from pathlib import Path
from urllib.parse import quote
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "aperture.woff2.b64"), encoding="ascii") as fh:
    APERTURE_B64 = fh.read().strip()

# ── actuarial-naija tokens (subset used by decks and diagrams) ─────────────
INDIGO_900, INDIGO_800, INDIGO_700, INDIGO, INDIGO_500 = "#11162b", "#1a2240", "#232c52", "#2e3a67", "#3d4b80"
INDIGO_300, INDIGO_200, INDIGO_100, INDIGO_50 = "#8a95bd", "#c1c7dd", "#e6e9f2", "#f3f4f9"
SKY_700, SKY, SKY_200, SKY_100 = "#2c6e90", "#4597bc", "#bcdcea", "#e6f1f7"
GREEN, GREEN_200, GREEN_100 = "#66ab57", "#cce4c5", "#edf6ea"
EMERALD, EMERALD_800, EMERALD_100 = "#008751", "#00673e", "#def0e7"
GOLD, GOLD_100, AMBER, AMBER_600 = "#f7d94b", "#fdf6d8", "#d8953b", "#bf8128"
DANGER = "#cf3b3b"
INK, INK_800, INK_700, INK_600, INK_500, INK_400 = "#222222", "#2f3036", "#41434b", "#585b66", "#71747f", "#9398a3"
INK_300, INK_200, INK_100, INK_50, WHITE, CREAM = "#b9bcc6", "#d7dae1", "#eaecf0", "#f5f6f8", "#ffffff", "#f6f4ef"
DISPLAY = "'Aperture', 'Space Grotesk', system-ui, sans-serif"
TEXT = "'Manrope', system-ui, sans-serif"
MONO = "'Space Mono', ui-monospace, monospace"
SPECTRUM = f"linear-gradient(110deg,{INDIGO} 0%,{SKY} 38%,{GREEN} 70%,{GOLD} 100%)"

# same mark as app/favicon.png, inlined so a downloaded deck keeps it
FAVICON = '<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,' + quote(
    (Path(__file__).with_name("favicon.svg")).read_text(encoding="utf-8").strip()) + '">'
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800'
         '&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">')

CSS = """
@font-face{font-family:'Aperture';src:url(data:font/woff2;base64,%(ap)s) format('woff2');font-weight:400;font-style:normal;font-display:block}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%%;margin:0;overflow:hidden;background:#e4e7ee;font-family:%(text)s;color:%(ink700)s;-webkit-font-smoothing:antialiased}
.viewport{position:fixed;left:0;right:0;top:0;bottom:46px}
.stage{position:absolute;left:50%%;top:50%%;width:1280px;height:720px;transform-origin:center center;cursor:pointer;
  box-shadow:0 12px 32px rgba(22,31,61,.12),0 4px 8px rgba(22,31,61,.06)}
.slide{position:absolute;inset:0;width:1280px;height:720px;overflow:hidden;background:#fff;
  padding:26px 48px 22px;display:none;flex-direction:column;cursor:default}
.slide.active{display:flex}
.stage a{cursor:pointer}
.slide::after{content:"";position:absolute;left:0;right:0;bottom:0;height:5px;background:%(spectrum)s}
nav.sec{display:flex;gap:3px}
nav.sec a{flex:1;text-align:center;font-family:%(mono)s;font-size:10px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;
  text-decoration:none;padding:6px 10px 6px 16px;background:%(i100)s;color:%(i500)s;
  clip-path:polygon(0 0,calc(100%% - 9px) 0,100%% 50%%,calc(100%% - 9px) 100%%,0 100%%,9px 50%%)}
nav.sec a:first-child{clip-path:polygon(0 0,calc(100%% - 9px) 0,100%% 50%%,calc(100%% - 9px) 100%%,0 100%%);padding-left:10px}
nav.sec a.done{background:%(i200)s;color:%(i700)s}
nav.sec a.cur{background:%(i700)s;color:#fff}
.meta{display:flex;justify-content:space-between;align-items:baseline;margin-top:12px}
.kicker{font-family:%(mono)s;font-weight:700;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:%(emerald)s}
.pageno{font-family:%(mono)s;font-size:12px;color:%(ink500)s;letter-spacing:.08em}
h2{font-family:%(display)s;font-weight:400;font-size:34px;line-height:1.12;color:%(indigo)s;margin-top:6px}
.rule{width:64px;height:4px;border-radius:99px;background:%(spectrum)s;margin-top:8px}
.lede{font-size:15.5px;line-height:1.5;color:%(ink600)s;margin-top:8px;max-width:118ch}
.lede b,.aside b,.cap b{color:%(ink)s;font-weight:700}
code{font-family:%(mono)s;font-size:.86em;background:%(i50)s;border:1px solid %(i100)s;padding:0 5px;border-radius:4px;color:%(indigo)s;
  -webkit-box-decoration-break:clone;box-decoration-break:clone}
h2 code{background:none;border:0;padding:0;font-size:.9em}
.main{flex:1;min-height:0;display:grid;gap:22px;margin-top:14px}
.fig{background:%(ink50)s;border:1px solid %(ink100)s;border-radius:16px;padding:14px 16px 10px;display:flex;flex-direction:column;justify-content:center;min-height:0;overflow:hidden}
.fig svg{width:100%%;height:auto;max-height:100%%;display:block}
.aside{display:flex;flex-direction:column;gap:12px;min-height:0}
.callout{font-family:%(display)s;font-size:21px;line-height:1.25;color:%(indigo)s;border-left:4px solid %(green)s;padding:2px 0 2px 14px}
ol.steps{list-style:none;display:flex;flex-direction:column;gap:9px;counter-reset:s}
ol.steps li{counter-increment:s;position:relative;padding-left:34px;font-size:14px;line-height:1.42;color:%(ink700)s}
ol.steps li::before{content:counter(s);position:absolute;left:0;top:0;width:22px;height:22px;border-radius:50%%;border:1.5px solid %(indigo)s;
  font-family:%(mono)s;font-size:11px;font-weight:700;color:%(indigo)s;display:flex;align-items:center;justify-content:center}
.note{font-size:13px;line-height:1.45;color:%(ink600)s;border-top:1px solid %(ink100)s;padding-top:10px}
.note .tag{font-family:%(mono)s;font-weight:700;font-size:10.5px;letter-spacing:.12em;color:%(emerald)s;text-transform:uppercase;margin-right:6px}
.chiprow{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
.chip{font-family:%(mono)s;font-size:11.5px;padding:5px 10px;border-radius:99px;background:%(i50)s;border:1px solid %(i200)s;color:%(indigo)s}
.chip.go{background:%(em100)s;border-color:%(emerald)s;color:%(em800)s}
.chip.warn{background:%(gold100)s;border-color:%(amber)s;color:#7a4f12}
.chiplabel{font-family:%(mono)s;font-weight:700;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:%(emerald)s;margin-right:4px}
table.t{width:100%%;border-collapse:collapse;font-size:12.5px}
table.t th{font-family:%(mono)s;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:%(ink600)s;text-align:left;padding:6px 8px;border-bottom:1.5px solid %(ink200)s;font-weight:700}
table.t td{padding:6px 8px;border-bottom:1px solid %(ink100)s;vertical-align:top;line-height:1.35;color:%(ink700)s}
table.t td:first-child{font-weight:700;color:%(ink)s}
.foot{font-family:%(mono)s;font-size:11px;color:%(ink500)s;margin-top:10px;display:flex;justify-content:space-between;gap:24px}
/* figure-level HTML blocks: matrix, tiles */
.mx{width:100%%;border-collapse:separate;border-spacing:0;font-size:14px;background:#fff;border:1px solid %(ink100)s;border-radius:12px;overflow:hidden}
.mx th{font-family:%(mono)s;font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:%(ink600)s;text-align:left;padding:10px 12px;background:%(i50)s;font-weight:700;border-bottom:1px solid %(ink100)s}
.mx td{padding:16px 14px;border-bottom:1px solid %(ink100)s;vertical-align:top;line-height:1.38;color:%(ink700)s}
.mx tr:last-child td{border-bottom:0}
.mx td.rowh{font-weight:700;color:%(ink)s;width:150px}
.mx td.rowh small{display:block;font-family:%(mono)s;font-weight:400;font-size:10.5px;color:%(ink500)s;margin-top:3px}
.mx td.hot{background:#fdeeee;color:#7d1f1f}
.mx td.warm{background:%(gold100)s;color:#6b4610}
.mx td.ok{background:%(em100)s;color:%(em800)s}
.tiles{display:grid;gap:16px}
.tiles.fill{flex:1;grid-auto-rows:1fr}
.fill .tile{display:flex;flex-direction:column;justify-content:center;padding:16px 20px}
.fill .tile .tk{font-size:12px}
.fill .tile .tt{font-size:22px;margin-top:8px}
.fill .tile .tp{font-size:17px;margin-top:8px}
.fill .tile .sig{font-size:13px;margin-top:16px}
.fill .tile .q{font-size:21px;font-weight:600;line-height:1.4}
.fill .tile .todo{font-size:15px;line-height:1.7}
.tile{background:#fff;border:1px solid %(ink100)s;border-radius:12px;padding:20px 20px 18px;position:relative;overflow:hidden}
.tile::before{content:"";position:absolute;left:0;top:0;right:0;height:4px;background:%(i300)s}
.tile.go::before{background:%(emerald)s}
.tile .tk{font-family:%(mono)s;font-weight:700;font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:%(emerald)s}
.tile .tt{font-weight:700;font-size:18px;color:%(ink)s;margin-top:5px}
.tile .tp{font-size:14.5px;line-height:1.42;color:%(ink600)s;margin-top:5px}
.tile .sig{margin-top:12px;font-family:%(mono)s;font-size:13px;color:%(indigo)s;background:%(i50)s;border:1px solid %(i100)s;border-radius:8px;padding:7px 9px;line-height:1.4}
/* cover */
.slide.cover{background:%(i700)s;padding:48px 72px 44px;color:#fff}
.slide.cover::before{content:"";position:absolute;inset:0;background:
  radial-gradient(600px 380px at 92%% 8%%,rgba(69,151,188,.38),transparent 70%%),
  radial-gradient(520px 360px at 4%% 100%%,rgba(102,171,87,.30),transparent 70%%);pointer-events:none}
.cover .brandline{position:relative;font-family:%(mono)s;font-size:12px;letter-spacing:.16em;text-transform:uppercase;color:%(i200)s}
.cover .brandline b{color:%(gold)s;font-weight:700}
.cover .ck{position:relative;font-family:%(mono)s;font-weight:700;font-size:14px;letter-spacing:.16em;text-transform:uppercase;color:%(gold)s;margin-top:80px}
.cover h1{position:relative;font-family:%(display)s;font-weight:400;font-size:66px;line-height:1.06;color:#fff;margin-top:16px;max-width:18ch}
.cover .cl{position:relative;font-size:19px;line-height:1.55;color:%(i100)s;margin-top:22px;max-width:60ch}
.cover .sweep{position:relative;width:180px;height:6px;border-radius:99px;background:%(spectrum)s;margin-top:28px}
.cover .facts{position:relative;display:flex;gap:44px;margin-top:auto}
.cover .facts div{font-family:%(mono)s;font-size:12px;letter-spacing:.1em;text-transform:uppercase;color:%(i200)s}
.cover .facts b{display:block;font-family:%(display)s;font-weight:400;font-size:30px;letter-spacing:0;text-transform:none;color:#fff;margin-bottom:4px}
/* control bar (hidden in full screen) */
.bar{position:fixed;left:0;right:0;bottom:0;height:46px;display:flex;align-items:center;justify-content:center;gap:10px;
  background:%(i50)s;border-top:1px solid %(i100)s;font-family:%(mono)s;font-size:11.5px;color:%(i500)s}
.bar button{font-family:%(mono)s;font-size:11.5px;font-weight:700;color:%(indigo)s;background:#fff;border:1px solid %(i200)s;
  border-radius:8px;padding:6px 13px;cursor:pointer;white-space:nowrap}
.bar button:focus-visible{outline:2px solid %(indigo)s;outline-offset:2px}
.bar button:hover{border-color:%(indigo)s}
.bar button:disabled{opacity:.35;cursor:default}
.bar #count{min-width:64px;text-align:center;font-weight:700;color:%(indigo)s}
.bar .sep{width:1px;height:20px;background:%(i200)s;margin:0 4px}
.bar .keys{color:%(ink500)s;font-weight:400}
body.presenting{background:#000}
body.presenting .viewport{bottom:0}
body.presenting .bar{display:none}
body.presenting .stage{box-shadow:none}
@media screen and (max-width:760px){.bar .keys,.bar .sep{display:none}.bar{gap:8px}.bar #count{min-width:56px}}
/* reading layout: on a phone a scaled slide has 4px text, so the slide reflows to page
   width at reading size and a wide diagram keeps its size and pans sideways */
.panhint{display:none}
@media screen{
  body.reading{height:auto;overflow:visible;background:#fff}
  html.reading{height:auto;overflow:auto}
  .reading .viewport{position:static}
  .reading .stage{position:static;width:auto;height:auto;transform:none!important;box-shadow:none;cursor:auto}
  .reading .slide{position:relative;inset:auto;width:auto;height:auto;padding:18px 16px 22px}
  .reading nav.sec{display:none}
  .reading .meta{margin-top:0;gap:12px}
  .reading .pageno{white-space:nowrap}
  .reading h2{font-size:27px;line-height:1.15;overflow-wrap:break-word}
  .reading .lede{font-size:16px}
  .reading .main{display:block;margin-top:16px}
  .reading .fig{display:block;overflow-x:auto;padding:12px;-webkit-overflow-scrolling:touch}
  .reading .fig svg{width:auto;min-width:760px;max-height:none}
  .reading .fig svg.wide{min-width:1040px}
  .reading .fig .mx{min-width:680px}
  .reading .tiles{grid-template-columns:1fr!important;grid-auto-rows:auto;gap:12px}
  .reading .fill .tile{padding:18px}
  .reading .fill .tile .tt{font-size:18px}
  .reading .fill .tile .tp{font-size:16px}
  .reading .pan .panhint{display:block;position:sticky;left:0;width:max-content;font-family:%(mono)s;font-size:12px;color:%(ink600)s;margin-bottom:8px}
  .reading .aside{margin-top:20px;gap:14px}
  .reading ol.steps li{font-size:16px}
  .reading .note,.reading table.t{font-size:15px}
  .reading .foot{flex-direction:column;gap:4px;margin-top:18px;overflow-wrap:anywhere}
  .reading .slide.cover{padding:32px 22px 34px}
  .reading .cover .ck{margin-top:36px}
  .reading .cover h1{font-size:38px}
  .reading .cover .cl{font-size:17px}
  .reading .cover .facts{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:36px}
  .reading .bar{position:sticky;height:56px;font-size:13px;gap:4px}
  .reading #print,.reading .bar .glyph{display:none}
  .reading .bar button{font-size:12.5px;min-height:44px;padding:6px 10px}
}
@media print{
  @page{size:1280px 720px;margin:0}
  html,body{height:auto;overflow:visible;background:#fff}
  .viewport{position:static}
  .stage{position:static;transform:none!important;box-shadow:none;width:1280px;height:auto}
  .slide{display:flex!important;position:relative;break-after:page;page-break-after:always}
  .bar{display:none}
}
""" % {"ap": APERTURE_B64, "text": TEXT, "mono": MONO, "display": DISPLAY, "spectrum": SPECTRUM,
       "ink": INK, "ink700": INK_700, "ink600": INK_600, "ink500": INK_500, "ink400": INK_400, "ink200": INK_200,
       "ink100": INK_100, "ink50": INK_50, "indigo": INDIGO, "i900": INDIGO_900, "i700": INDIGO_700, "i500": INDIGO_500,
       "i300": INDIGO_300, "i200": INDIGO_200, "i100": INDIGO_100, "i50": INDIGO_50, "emerald": EMERALD,
       "em800": EMERALD_800, "em100": EMERALD_100, "green": GREEN, "gold": GOLD, "gold100": GOLD_100, "amber": AMBER}

JS = """
(function(){
  var slides=[].slice.call(document.querySelectorAll('.slide')), ids=slides.map(function(s){return s.id;});
  var stage=document.querySelector('.stage'), count=document.getElementById('count');
  var prev=document.getElementById('prev'), next=document.getElementById('next');
  var i=0;
  var host=null; try{ if(window.frameElement){host=window.parent.document;} }catch(e){host=null;}
  function fs(){return !!document.fullscreenElement || !!(host && host.fullscreenElement===window.frameElement);}
  var canFs=document.fullscreenEnabled || !!(host && host.fullscreenEnabled);
  if(!canFs)document.getElementById('fs').style.display='none';
  // the frame hugs the deck: as tall as the slide needs, never taller than the window below the app's 60px top bar
  function frame(h){var f=host && window.frameElement; if(!f)return;
    if(Math.abs(f.offsetHeight-h)>1)f.style.height=h+'px';}
  function pans(){slides[i].querySelectorAll('.fig').forEach(function(f){
      f.classList.remove('pan'); f.classList.toggle('pan',f.scrollWidth>f.clientWidth+2);});}
  function fit(){var p=fs();document.body.classList.toggle('presenting',p);
    var winH=host?host.documentElement.clientHeight:innerHeight;
    var read=!p && (innerWidth<700 || winH<500);
    document.documentElement.classList.toggle('reading',read);document.body.classList.toggle('reading',read);
    if(read){stage.style.transform='';pans();
      frame(Math.ceil(stage.offsetHeight+document.querySelector('.bar').offsetHeight));return;}
    if(!p)frame(Math.round(Math.min((innerWidth-24)*720/1280+66,Math.max(winH-68,420))));
    var vw=innerWidth-(p?0:24), vh=innerHeight-(p?0:46)-(p?0:20);
    var s=Math.min(vw/1280,vh/720);
    stage.style.transform='translate(-50%,-50%) scale('+s+')';}
  function show(n){i=Math.max(0,Math.min(slides.length-1,n));
    slides.forEach(function(s,k){s.classList.toggle('active',k===i);});
    count.textContent=(i+1)+' / '+slides.length; prev.disabled=i===0; next.disabled=i===slides.length-1;
    try{history.replaceState(null,'','#'+ids[i]);}catch(e){}
    fit();}
  function reading(){return document.body.classList.contains('reading');}
  // a reading page can be long: start the next one at its top
  function go(n){var was=i; show(n); if(reading() && i!==was){
    if(host && window.frameElement)window.frameElement.scrollIntoView({block:'start'}); else scrollTo(0,0);}}
  function toggleFs(){
    if(fs()){(host && host.fullscreenElement ? host : document).exitFullscreen();return;}
    // phones present sideways where the browser allows it
    var land=function(){try{if(Math.min(screen.width,screen.height)<600)screen.orientation.lock('landscape').catch(function(){});}catch(e){}};
    var fail=function(e){console.warn('deck: full screen refused', e && e.message);
      var k=document.querySelector('.bar .keys'); if(k){k.textContent='Full screen blocked here — use your browser’s full screen (F11 · ⌃⌘F)';}};
    if(document.fullscreenEnabled){document.documentElement.requestFullscreen().then(land).catch(fail);return;}
    if(host && window.frameElement.requestFullscreen){window.frameElement.requestFullscreen().then(land).catch(fail);return;}
    alert('Full screen is not available here. Download the deck, open it in a browser, then press F.');}
  prev.onclick=function(){go(i-1);}; next.onclick=function(){go(i+1);};
  document.getElementById('fs').onclick=toggleFs;
  document.getElementById('print').onclick=function(){window.print();};
  stage.addEventListener('click',function(e){
    var a=e.target.closest('a[href^="#"]');
    if(a){e.preventDefault();var k=ids.indexOf(a.getAttribute('href').slice(1));if(k>-1)show(k);return;}
    if(reading())return;
    var r=stage.getBoundingClientRect(); show(e.clientX>r.left+r.width/2?i+1:i-1);});
  var tx=null,ty=0;
  stage.addEventListener('touchstart',function(e){var t=e.touches[0];
    tx=(e.touches.length>1 || (e.target.closest && e.target.closest('.pan')) || (window.visualViewport && visualViewport.scale>1.05))?null:t.clientX;ty=t.clientY;},{passive:true});
  stage.addEventListener('touchend',function(e){if(tx===null)return;var t=e.changedTouches[0],dx=t.clientX-tx,dy=t.clientY-ty;tx=null;
    if(Math.abs(dx)>60 && Math.abs(dy)<45)go(dx<0?i+1:i-1);},{passive:true});
  addEventListener('keydown',function(e){
    if(e.ctrlKey||e.metaKey||e.altKey)return;  // leave browser shortcuts such as Ctrl+F alone
    if(['ArrowRight','PageDown',' '].indexOf(e.key)>-1){e.preventDefault();show(i+1);}
    else if(['ArrowLeft','PageUp'].indexOf(e.key)>-1){e.preventDefault();show(i-1);}
    else if(e.key==='Home')show(0); else if(e.key==='End')show(slides.length-1);
    else if(e.key==='f'||e.key==='F')toggleFs();});
  addEventListener('resize',fit); addEventListener('fullscreenchange',fit);
  if(host){var late=function(){setTimeout(fit,50);}, win=host.defaultView;
    host.addEventListener('fullscreenchange',late); win.addEventListener('resize',late);
    addEventListener('pagehide',function(){host.removeEventListener('fullscreenchange',late);win.removeEventListener('resize',late);});}
  if(document.fonts && document.fonts.ready)document.fonts.ready.then(fit);
  addEventListener('hashchange',function(){var k=ids.indexOf(location.hash.slice(1));if(k>-1&&k!==i)show(k);});
  fit(); var k=ids.indexOf(location.hash.slice(1)); show(k>-1?k:0);
})();
"""


def md(text):
    """Inline markup: `code` and **bold**; everything else escaped."""
    out = []
    for n, part in enumerate(escape(text).split("`")):
        if n % 2:
            out.append(f"<code>{part}</code>")
        else:
            out.append("".join(f"<b>{b}</b>" if j % 2 else b for j, b in enumerate(part.split("**"))))
    return "".join(out)


def aside(callout=None, steps=None, note=None, table=None, chips=None):
    """Takeaway column: callout, numbered steps, a small table, chips, a note."""
    h = []
    if callout:
        h.append(f'<div class="callout">{md(callout)}</div>')
    if steps:
        h.append('<ol class="steps">' + "".join(f"<li>{md(s)}</li>" for s in steps) + "</ol>")
    if table:
        head, rows = table
        h.append('<table class="t"><thead><tr>' + "".join(f"<th>{escape(c)}</th>" for c in head) + "</tr></thead><tbody>"
                 + "".join("<tr>" + "".join(f"<td>{md(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")
    if chips:
        label, items = chips
        h.append(f'<div class="chiprow"><span class="chiplabel">{escape(label)}</span>'
                 + "".join(f'<span class="chip {k}">{md(t)}</span>' for k, t in items) + "</div>")
    if note:
        tag, text = note
        h.append(f'<p class="note"><span class="tag">{escape(tag)}</span>{md(text)}</p>')
    return '<div class="aside">' + "".join(h) + "</div>"


def render(meta, slides):
    sec_ids = [s for s, _ in meta["sections"]]
    stages = []
    total = len(slides)
    for n, s in enumerate(slides, 1):
        sid = f'{s["sec"]}-{sum(1 for x in slides[:n] if x["sec"] == s["sec"])}'
        if s["kind"] == "cover":
            facts = "".join(f"<div><b>{escape(v)}</b>{escape(k)}</div>" for v, k in s["facts"])
            body = (f'<section class="slide cover" id="{sid}" aria-label="{escape(s["title"])}">'
                    f'<div class="brandline">{meta["brand"]}</div><div class="ck">{md(s["kicker"])}</div>'
                    f'<h1>{md(s["title"])}</h1><p class="cl">{md(s["lede"])}</p><div class="sweep"></div>'
                    f'<div class="facts">{facts}</div></section>')
        else:
            cur = sec_ids.index(s["sec"])
            nav = "".join(f'<a href="#{i}-1" class="{"cur" if k == cur else "done" if k < cur else ""}">{escape(l)}</a>'
                          for k, (i, l) in enumerate(meta["sections"]))
            cols = s.get("cols", "1fr 360px" if s.get("aside") else "1fr")
            right = s.get("aside", "")
            lede = f'<p class="lede">{md(s["lede"])}</p>' if s.get("lede") else ""
            body = (f'<section class="slide" id="{sid}" aria-label="{escape(s["title"])}"><nav class="sec">{nav}</nav>'
                    f'<div class="meta"><span class="kicker">{md(s["kicker"])}</span><span class="pageno">{n:02d} / {total:02d}</span></div>'
                    f'<h2>{md(s["title"])}</h2><div class="rule"></div>{lede}'
                    f'<div class="main" style="grid-template-columns:{cols}"><div class="fig"><div class="panhint">Swipe sideways →</div>{s["figure"]}</div>{right}</div>'
                    f'<div class="foot"><span>{md(s.get("source", meta["source"]))}</span><span>{escape(meta["session"])}</span></div></section>')
        stages.append(body)
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(meta["title"])}</title>'
            f'{FAVICON}{FONTS}<style>{CSS}</style></head><body><div class="viewport"><div class="stage">{"".join(stages)}</div></div>'
            f'<div class="bar"><button id="prev" aria-label="Previous slide">◀ Prev</button><span id="count"></span>'
            f'<button id="next" aria-label="Next slide">Next ▶</button><span class="sep"></span>'
            f'<button id="fs" title="F">Full screen<span class="glyph"> ⛶</span></button><button id="print">Print / PDF</button>'
            f'<span class="sep"></span><span class="keys">← → · click a half · F</span></div>'
            f'<script>{JS}</script></body></html>')
