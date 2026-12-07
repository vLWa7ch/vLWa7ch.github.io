#!/usr/bin/env python3
# Build lwa7ch.github.io: 3 home pages (en/fr/ar) + 2 writeups x 3 languages.
import html as H
import pathlib
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import content_en, content_fr, content_ar  # noqa: E402
import cap_content  # noqa: E402
import mgmt_content  # noqa: E402

SITE = pathlib.Path(__file__).resolve().parent.parent
C = {"en": content_en, "fr": content_fr, "ar": content_ar}
CAPC = {"en": cap_content.CAP_EN, "fr": cap_content.CAP_FR, "ar": cap_content.CAP_AR}
MGMTC = {"en": mgmt_content.MGMT_EN, "fr": mgmt_content.MGMT_FR, "ar": mgmt_content.MGMT_AR}
LANGMETA = {"en": ("en", "ltr"), "fr": ("fr", "ltr"), "ar": ("ar", "rtl")}
TABS = [("en", "EN"), ("fr", "FR"), ("ar", "AR")]
W1, W2 = content_en.SEC, content_en.HAN
W3 = CAPC["en"]
W4 = MGMTC["en"]
ORDER = [("SEC", W1), ("HAN", W2), ("CAP", W3), ("MGMT", W4)]
DESCKEY = {"SEC": "w1_desc", "HAN": "w2_desc", "CAP": "w3_desc", "MGMT": "w4_desc"}


def content_for(key, lang):
    if key == "CAP":
        return CAPC[lang]
    if key == "MGMT":
        return MGMTC[lang]
    return getattr(C[lang], key)


def home_add(key, lang):
    return cap_content.HOME_ADD[lang] if key == "CAP" else mgmt_content.MGMT_HOME_ADD[lang]

CSS = """
:root{--bg:#0a0a0c;--surface:#101014;--surface2:#15151b;--border:#23232a;--border2:#2f2f38;
--text:#e9e7e3;--soft:#cfccc7;--muted:#8f8c97;--faint:#5d5b65;
--red:#ff3b47;--red-dim:#c22733;--red-bg:#170b0e;
--green:#3ddc84;--amber:#ffb454;
--mono:'JetBrains Mono',ui-monospace,'Cascadia Code','Fira Code',Consolas,monospace;
--sans:'Space Grotesk','Segoe UI',system-ui,-apple-system,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:var(--sans);font-size:16px;line-height:1.65;-webkit-font-smoothing:antialiased}
a{color:var(--text);text-decoration:none}
a:hover{color:var(--red)}
::selection{background:var(--red);color:#fff}
.wrap{max-width:1100px;margin:0 auto;padding:0 clamp(22px,5vw,48px)}
.top{display:flex;justify-content:space-between;align-items:center;gap:16px;padding-top:20px;padding-bottom:20px;border-bottom:1px solid var(--border);flex-wrap:wrap}
.brand{font-family:var(--mono);font-weight:700;font-size:15px;letter-spacing:.02em}
.brand .caret{color:var(--red);animation:blink 1.15s steps(1) infinite}
@keyframes blink{50%{opacity:0}}
@media (prefers-reduced-motion:reduce){.brand .caret{animation:none}}
.navr{display:flex;gap:16px;align-items:center}
.navlink{font-family:var(--mono);font-size:12.5px;color:var(--muted)}
.navlink:hover{color:var(--red)}
.langs{display:flex;font-family:var(--mono);font-size:12px;border:1px solid var(--border);border-radius:6px;overflow:hidden}
.langs a{padding:6px 11px;color:var(--muted)}
.langs a:hover{color:var(--text);background:var(--surface2)}
.langs a.on{color:var(--red);background:var(--red-bg)}
.hero{padding-top:44px;padding-bottom:12px;position:relative;overflow:hidden}
.hero>*{position:relative;z-index:1}
.hero::before{content:"";position:absolute;inset:-70px;z-index:0;pointer-events:none;background:radial-gradient(560px 300px at 16% 8%,rgba(255,59,71,.085),transparent 62%),radial-gradient(480px 260px at 88% 36%,rgba(255,59,71,.06),transparent 62%);animation:drift 16s ease-in-out infinite alternate}
.hero::after{content:"";position:absolute;inset:0;z-index:0;pointer-events:none;background-image:linear-gradient(rgba(233,231,227,.028) 1px,transparent 1px),linear-gradient(90deg,rgba(233,231,227,.028) 1px,transparent 1px);background-size:46px 46px;-webkit-mask-image:radial-gradient(ellipse 90% 85% at 28% 0%,#000 30%,transparent 74%);mask-image:radial-gradient(ellipse 90% 85% at 28% 0%,#000 30%,transparent 74%);animation:gridpan 38s linear infinite}
@keyframes drift{from{transform:translate(0,0) scale(1)}to{transform:translate(44px,26px) scale(1.08)}}
@keyframes gridpan{to{background-position:46px 46px}}
.heroin{animation:heroin .7s cubic-bezier(.2,.7,.3,1) both}
.heroin.d1{animation-delay:.09s}.heroin.d2{animation-delay:.18s}.heroin.d3{animation-delay:.27s}.heroin.d4{animation-delay:.36s}
@keyframes heroin{from{opacity:0;transform:translateY(18px)}to{opacity:1;transform:none}}
h1.big{font-size:clamp(21px,3.1vw,33px);line-height:1.14;letter-spacing:-.01em;margin:0 0 18px;min-height:1.3em}
h1.big .red{color:var(--red)}
.tcaret{display:inline-block;width:9px;height:1.05em;background:var(--red);margin-left:7px;vertical-align:-0.18em;animation:blink 1.05s steps(1) infinite}
.marq{overflow:hidden;border-top:1px solid var(--border);border-bottom:1px solid var(--border);margin-top:44px;padding:11px 0;position:relative}
.marq::before,.marq::after{content:"";position:absolute;top:0;bottom:0;width:90px;pointer-events:none}
.marq::before{left:0;background:linear-gradient(90deg,var(--bg),transparent)}
.marq::after{right:0;background:linear-gradient(270deg,var(--bg),transparent)}
.marqin{display:inline-flex;white-space:nowrap;animation:marq 32s linear infinite;will-change:transform}
.marq:hover .marqin{animation-play-state:paused}
.marqin span{font-family:var(--mono);font-size:12px;color:var(--muted);padding:0 16px}
.marqin b{color:var(--red);font-weight:400}
@keyframes marq{to{transform:translateX(-50%)}}
.pulse{height:30px;margin:26px 0 0;opacity:.6;overflow:hidden}
.pulse svg{display:block;width:100%;height:100%}
.pulse polyline{fill:none;stroke:var(--red);stroke-width:1.6;stroke-dasharray:7 5;animation:dashflow 1.1s linear infinite}
@keyframes dashflow{to{stroke-dashoffset:-12}}
.term{font-family:var(--mono);font-size:13px;line-height:1.85;background:var(--surface);border:1px solid var(--border);border-radius:10px;padding:22px 24px;color:var(--muted);max-width:680px;direction:ltr;text-align:left;margin:26px 0 0}
.term .ln{display:grid;grid-template-columns:1.4em 1fr;column-gap:.7em}
.term .p{color:var(--green);user-select:none}
.term .c{color:var(--text)}
.spoiler{margin:24px 0 0;font-family:var(--mono);font-size:12px;color:var(--amber);max-width:680px}
.listhead{font-family:var(--mono);font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.16em;margin:56px 0 0}
.wrow{display:grid;grid-template-columns:56px minmax(0,1fr) 150px;gap:22px;padding:28px 0 26px;border-top:1px solid var(--border);margin-top:14px;transition:border-color .3s}
.wrow:last-of-type{border-bottom:1px solid var(--border)}
.wrow:hover{border-top-color:#3a3a44}
.wnum{font-family:var(--mono);color:var(--red);font-size:14px;font-weight:700;padding-top:5px;transition:transform .35s cubic-bezier(.2,.7,.3,1)}
.wrow:hover .wnum{transform:translateX(5px)}
[dir="rtl"] .wrow:hover .wnum{transform:translateX(-5px)}
.wtitle{font-size:22px;font-weight:700;letter-spacing:-.01em;line-height:1.25;background-image:linear-gradient(var(--red),var(--red));background-size:0% 2px;background-repeat:no-repeat;background-position:0 97%;transition:background-size .45s cubic-bezier(.2,.7,.3,1)}
[dir="rtl"] .wtitle{background-position:100% 97%}
.wrow:hover .wtitle{background-size:100% 2px}
.wdesc{color:var(--muted);font-size:15px;margin:9px 0 13px;max-width:660px}
.b{display:inline-block;font-family:var(--mono);font-size:11px;padding:3px 9px;border:1px solid var(--border2);border-radius:4px;color:var(--muted);margin:0 6px 6px 0}
.b.med{color:var(--amber);border-color:rgba(255,180,84,.35)}
.b.insane{color:var(--red);border-color:rgba(255,59,71,.38)}
.b.ok{color:var(--green);border-color:rgba(61,220,132,.35)}
.b.wip{color:var(--amber);border-color:rgba(255,180,84,.35)}
.wmeta{font-family:var(--mono);font-size:12px;color:var(--muted);text-align:end;padding-top:6px}
.foot{margin-top:70px;padding-top:24px;padding-bottom:44px;border-top:1px solid var(--border);font-family:var(--mono);font-size:12px;color:var(--faint);display:flex;justify-content:space-between;gap:14px;flex-wrap:wrap}
.arthead{padding-top:50px;padding-bottom:4px;max-width:780px}
.crumb{font-family:var(--mono);font-size:12px;color:var(--faint);margin-bottom:20px}
.crumb a{color:var(--muted)}
.crumb a:hover{color:var(--red)}
h1.title{font-size:clamp(26px,4vw,37px);line-height:1.14;letter-spacing:-.015em;margin:0 0 13px}
.subtitle{color:var(--muted);font-size:17px;line-height:1.55;margin:0 0 20px}
.meta{display:flex;flex-wrap:wrap;gap:6px;align-items:center;font-family:var(--mono);font-size:12px;color:var(--faint);margin:14px 0 4px}
.path{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:24px 0 8px;font-family:var(--mono);font-size:11.5px}
.chip{border:1px solid var(--border2);border-radius:999px;padding:4px 11px;color:var(--muted);background:var(--surface)}
.sep{color:var(--red);font-size:10px;user-select:none}
.layout{display:grid;grid-template-columns:212px minmax(0,780px);gap:58px;padding-bottom:72px;align-items:start}
.layout>*{min-width:0}
.art{min-width:0}
figure{margin:22px 0 28px;min-width:0}
img{max-width:100%}
.toc{position:sticky;top:22px;font-family:var(--mono);font-size:12px;line-height:2.05;padding-top:54px}
.toch{font-size:10.5px;color:var(--faint);text-transform:uppercase;letter-spacing:.16em;margin-bottom:8px}
.toc a{color:var(--muted);display:block}
.toc a:hover{color:var(--red)}
.toc .n{color:var(--faint);margin-inline-end:7px}
h2{display:flex;align-items:baseline;gap:14px;font-size:23px;letter-spacing:-.012em;line-height:1.25;margin:56px 0 15px}
h2::after{content:"";display:block;height:1px;width:64px;margin-top:11px;background:linear-gradient(90deg,var(--red),transparent)}
html.jfx .reveal.pre h2::after{width:0}
html.jfx .reveal.pre.in h2::after{width:64px;transition:width .7s cubic-bezier(.2,.7,.3,1) .2s}
h2 .idx{font-family:var(--mono);font-size:13px;color:var(--red);font-weight:700;flex:none}
.art p{margin:0 0 17px;color:var(--soft);max-width:70ch}
figure{margin:22px 0 28px;min-width:0}
figure img{width:100%;height:auto;display:block;border-radius:10px}
figcaption{font-family:var(--mono);font-size:11.5px;color:var(--faint);margin-top:10px}
pre.cmd{position:relative;direction:ltr;text-align:left;background:#0d0d11;border:1px solid var(--border);border-radius:9px;padding:17px 56px 17px 18px;font-family:var(--mono);font-size:12.5px;line-height:1.7;overflow-x:auto;color:#d6d2cc;white-space:pre;margin:20px 0 24px;scrollbar-width:thin;scrollbar-color:#33333c transparent}
pre.cmd::-webkit-scrollbar{height:8px}
pre.cmd::-webkit-scrollbar-thumb{background:#33333c;border-radius:4px}
pre.cmd::-webkit-scrollbar-track{background:transparent}
.copy{position:absolute;top:9px;right:9px;font-family:var(--mono);font-size:10.5px;color:var(--muted);background:var(--surface2);border:1px solid var(--border);border-radius:5px;padding:4px 9px;cursor:pointer}
.copy:hover{color:var(--red)}
.pulse{height:30px;margin:26px 0 0;opacity:.6;overflow:hidden}
.pulse svg{display:block;width:100%;height:100%}
.pulse polyline{fill:none;stroke:var(--red);stroke-width:1.6;stroke-dasharray:7 5;animation:dashflow 1.1s linear infinite}
@keyframes dashflow{to{stroke-dashoffset:-12}}
.flagbox{position:relative;margin:28px 0;border:1px solid rgba(255,59,71,.42);background:var(--red-bg);border-radius:9px;padding:26px 20px 18px;overflow:hidden}
.flagbox::before{content:"";position:absolute;top:0;left:0;right:0;height:7px;background:repeating-linear-gradient(-45deg,var(--red) 0 9px,#2a0d11 9px 18px);animation:hazslide 2.6s linear infinite}
@keyframes hazslide{to{background-position:25.45px 0}}
.flagbox .lab{font-family:var(--mono);font-size:10.5px;color:var(--red);letter-spacing:.2em;margin-bottom:9px}
.flagbox .val{font-family:var(--mono);font-size:14px;color:var(--text);word-break:break-all;direction:ltr;text-align:left}
.box{border:1px solid var(--border);background:var(--surface);border-radius:9px;padding:18px 20px;margin:24px 0}
.box .bt{font-family:var(--mono);font-size:11px;letter-spacing:.12em;color:var(--text);margin-bottom:9px}
.box p{margin:0;color:var(--muted);font-size:14.5px;max-width:none}
.box.warn{border-color:rgba(255,180,84,.36)}
.box.warn .bt{color:var(--amber)}
.status{margin:26px 0;border:1px dashed rgba(255,180,84,.5);border-radius:9px;padding:15px 18px;font-family:var(--mono);font-size:12.5px;color:var(--amber)}
table{width:100%;border-collapse:collapse;font-family:var(--mono);font-size:12px;margin:20px 0 26px}
th{color:var(--faint);text-align:start;font-weight:400;font-size:10.5px;text-transform:uppercase;letter-spacing:.13em;padding:9px 10px;border-bottom:1px solid var(--border2)}
td{padding:10px;border-bottom:1px solid var(--border);color:var(--muted);vertical-align:top}
td:first-child{color:var(--soft)}
ul.def{padding-inline-start:22px;color:var(--muted);font-size:15px;margin:0 0 18px}
ul.def li{margin:7px 0}
.next{display:flex;justify-content:space-between;gap:18px;border-top:1px solid var(--border);margin-top:56px;padding-top:24px;font-family:var(--mono);font-size:13px;flex-wrap:wrap}
.next a{color:var(--muted)}
.next a:hover{color:var(--red)}
.progress{position:fixed;top:0;left:0;height:2px;width:0;background:linear-gradient(90deg,#6d1218,var(--red));z-index:50;transition:width .12s linear}
[dir="rtl"] .progress{left:auto;right:0}
.kicker{font-family:var(--mono);font-size:12px;color:var(--muted);letter-spacing:.14em;text-transform:uppercase;margin:0 0 20px}
.kicker .k{color:var(--red)}
.now{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:20px 0 0;font-size:14.5px;color:var(--soft)}
.now .dot{width:7px;height:7px;border-radius:50%;background:var(--green);flex:none;animation:pulse 2.4s infinite}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(61,220,132,.45)}70%{box-shadow:0 0 0 7px rgba(61,220,132,0)}100%{box-shadow:0 0 0 0 rgba(61,220,132,0)}}
.now .nl{font-family:var(--mono);font-size:11px;color:var(--faint);text-transform:uppercase;letter-spacing:.12em}
.statsline{margin:12px 0 0;font-family:var(--mono);font-size:11.5px;color:var(--faint)}
.cta{display:inline-flex;align-items:center;gap:10px;font-family:var(--mono);font-size:13px;font-weight:700;color:#0a0a0c;background:var(--red);border-radius:999px;padding:11px 22px;margin-top:20px;transition:transform .25s cubic-bezier(.2,.7,.3,1),box-shadow .25s}
.cta:hover{transform:translateY(-2px);box-shadow:0 8px 26px -8px rgba(255,59,71,.5);color:#0a0a0c}
.cta .ar{transition:transform .25s cubic-bezier(.2,.7,.3,1)}
.cta:hover .ar{transform:translateX(4px)}
[dir="rtl"] .cta .ar{transform:scaleX(-1)}
[dir="rtl"] .cta:hover .ar{transform:scaleX(-1) translateX(4px)}
.figflow{margin:22px 0 28px}
.figflow figure{margin:0}
.figflow figure+figure{margin-top:12px}
html.jfx .reveal.pre{opacity:0;transform:translateY(26px) scale(.985);filter:blur(7px)}
html.jfx .reveal.pre.in{opacity:1;transform:none;filter:blur(0);transition:opacity .6s ease,transform .6s cubic-bezier(.2,.7,.3,1),filter .6s ease}
html.jfx .term .ln{opacity:0}
html.jfx .term .ln.typed{opacity:1;animation:lnfade .3s ease-out}
@keyframes lnfade{from{opacity:0;transform:translateX(-4px)}to{opacity:1;transform:none}}
html.jfx figure img{opacity:0;transition:opacity .5s ease}
html.jfx figure img.ld{opacity:1}
.toc a.cur{color:var(--red)}
.toc a.cur .n{color:var(--red)}
@media (prefers-reduced-motion:reduce){.brand .caret,.tcaret,.now .dot,.hero::before,.hero::after,.marqin,.heroin,.flagbox::before{animation:none!important}.pulse polyline{animation:none!important}.progress{transition:none}html.jfx .reveal.pre{opacity:1;transform:none;filter:none;transition:none}html.jfx .term .ln{opacity:1;animation:none}html.jfx figure img{opacity:1;transition:none}}
@media (max-width:1020px){.layout{grid-template-columns:1fr}.toc{display:flex;position:static;flex-wrap:nowrap;overflow-x:auto;gap:4px 22px;padding:14px 0 10px;border-bottom:1px solid var(--border);margin-bottom:26px;line-height:1.6;scrollbar-width:thin}.toc .toch{display:none}.toc a{white-space:nowrap}.wrow{grid-template-columns:44px minmax(0,1fr)}.wmeta{grid-column:2;text-align:start;padding-top:0}}
@media (max-width:600px){body{font-size:15px}.term{font-size:12px}h2{font-size:20px}.wtitle{font-size:19px}.wmeta{display:none}pre.cmd{font-size:11.5px;padding:14px 48px 14px 14px}}
"""

JS = """
document.querySelectorAll('pre.cmd').forEach(function(pre){
  var b=document.createElement('button');b.className='copy';b.type='button';b.textContent='copy';
  b.addEventListener('click',function(){
    var t=pre.getAttribute('data-cmd')||pre.textContent;
    navigator.clipboard.writeText(t).then(function(){b.textContent='ok';setTimeout(function(){b.textContent='copy';},1300);});
  });
  pre.appendChild(b);
});
document.documentElement.classList.add('jfx');
(function(){ // reading progress
  var p = document.getElementById('prog');
  if (!p) return;
  var upd = function(){
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    var v = max > 0 ? (h.scrollTop || document.body.scrollTop) / max : 0;
    p.style.width = (v * 100).toFixed(2) + '%';
  };
  addEventListener('scroll', upd, {passive: true});
  addEventListener('resize', upd);
  upd();
})();
(function(){ // scroll reveals
  var els = document.querySelectorAll('.reveal');
  if (!els.length) return;
  var rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (rm || !('IntersectionObserver' in window)) return;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
    });
  }, {rootMargin: '0px 0px -6% 0px', threshold: 0.04});
  els.forEach(function(el){ el.classList.add('pre'); io.observe(el); });
  setTimeout(function(){ els.forEach(function(el){ el.classList.remove('pre'); }); }, 5000); // safety net
})();
(function(){ // terminal typing, line by line
  var t = document.getElementById('term');
  if (!t) return;
  var rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var lines = t.querySelectorAll('.ln');
  if (rm || !lines.length) return;
  var i = 0;
  var tick = function(){
    if (i >= lines.length) return;
    lines[i].classList.add('typed');
    var isCmd = !!lines[i].querySelector('.p') && lines[i].querySelector('.p').textContent.trim() !== '';
    i++;
    setTimeout(tick, isCmd ? 420 : 130);
  };
  setTimeout(tick, 300);
})();
(function(){ // toc scrollspy
  var toc = document.querySelector('.toc');
  if (!toc || !('IntersectionObserver' in window)) return;
  var links = {};
  toc.querySelectorAll('a').forEach(function(a){ links[a.getAttribute('href').slice(1)] = a; });
  var secs = document.querySelectorAll('article.art section[id]');
  if (!secs.length) return;
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (en.isIntersecting && links[en.target.id]) {
        toc.querySelectorAll('a.cur').forEach(function(x){ x.classList.remove('cur'); });
        links[en.target.id].classList.add('cur');
      }
    });
  }, {rootMargin: '-12% 0px -72% 0px'});
  secs.forEach(function(s){ io.observe(s); });
})();
(function(){ // decode/scramble the hero title
  var h = document.getElementById('hero-h1');
  if (!h) return;
  var rm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var caret = h.querySelector('.red');
  var target = h.textContent.replace(/_$/, '');
  if (rm || !target) return;
  var glyphs = '#@$%&*+=<>/[]{}—';
  var q = [], frame = 0;
  for (var i = 0; i < target.length; i++) {
    var start = Math.floor(Math.random() * 18);
    var end = start + Math.floor(Math.random() * 18) + 12;
    q.push({ start: frame + start, end: frame + end, ch: target[i] });
  }
  h.textContent = '';
  var out = document.createElement('span');
  h.appendChild(out);
  var iv = setInterval(function() {
    var txt = '', complete = 0;
    for (var i = 0; i < q.length; i++) {
      var it = q[i];
      if (frame >= it.end) { txt += it.ch; complete++; }
      else if (frame >= it.start) { txt += (it.ch === ' ') ? ' ' : glyphs.charAt(Math.floor(Math.random() * glyphs.length)); }
      else { txt += ' '; }
    }
    out.textContent = txt;
    frame += 1.4;
    if (complete === q.length) {
      clearInterval(iv);
      out.textContent = target;
      if (caret) h.appendChild(caret);
    }
  }, 32);
})();
(function(){ // figure fade-in on load
  document.querySelectorAll('figure img').forEach(function(im){
    if (im.complete && im.naturalWidth > 0) { im.classList.add('ld'); return; }
    im.addEventListener('load', function(){ im.classList.add('ld'); });
    im.addEventListener('error', function(){ im.classList.add('ld'); });
  });
})();
"""

FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='6' fill='%230a0a0c'/%3E"
           "%3Cpath d='M7 11l6 5-6 5' stroke='%23ff3b47' stroke-width='3' fill='none' stroke-linecap='round' stroke-linejoin='round'/%3E"
           "%3Cpath d='M16 22h9' stroke='%23ff3b47' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E")


def e(s):
    return H.escape(str(s), quote=True)


def lang_tabs(cur, base):
    out = ['<nav class="langs" aria-label="language">']
    for code, lab in TABS:
        cls = ' class="on"' if code == cur else ""
        out.append(f'<a{cls} href="{base[code]}" hreflang="{code}">{lab}</a>')
    out.append("</nav>")
    return "".join(out)


def home_urls():
    return {"en": "/", "fr": "/fr/", "ar": "/ar/"}


def art_urls(slug):
    return {"en": f"/writeups/{slug}/", "fr": f"/writeups/{slug}/fr/", "ar": f"/writeups/{slug}/ar/"}


def lang_of(lang):
    return "" if lang == "en" else f"{lang}/"


def head(title, desc, lang, dirn, depth=0):
    return f"""<!doctype html>
<html lang="{lang}" dir="{dirn}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#0a0a0c">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<link rel="icon" href="{FAVICON}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
"""


def topbar(cur, base, home_link="/"):
    return f"""<header class="top wrap">
  <a class="brand" href="/">lwa7ch<span class="caret">_</span></a>
  <nav class="navr">
    <a class="navlink" href="/">writeups</a>
    <a class="navlink" href="https://github.com/vLWa7ch" target="_blank" rel="noopener">github</a>
    <a class="navlink" href="https://www.linkedin.com/in/hamza-el-mourabit-47986934b/" target="_blank" rel="noopener">linkedin</a>
    {lang_tabs(cur, base)}
  </nav>
</header>
"""


def badge_platform(p):
    return f'<span class="b">{e(p)}</span>'


def badge_diff(d):
    cls = "insane" if d.lower() == "insane" else "med"
    return f'<span class="b {cls}">{e(d)}</span>'


def badge_status(s):
    if not s:
        return ""
    kind, label = s
    return f'<span class="b {kind}">{e(label)}</span>'


def build_home(lang):
    m = C[lang].HOME
    langc, dirn = LANGMETA[lang]
    base = home_urls()
    home = "/"
    cards = []
    for i, (key, w) in enumerate(ORDER, 1):
        wm = content_for(key, lang)
        link = f"/writeups/{wm['slug']}/" + lang_of(lang)
        cards.append(f"""
<article class="wrow wrap reveal">
  <div class="wnum">0{i}</div>
  <div>
    <a class="wtitle" href="{link}">{e(wm["title"])}</a>
    <p class="wdesc">{e(m[DESCKEY[key]] if DESCKEY[key] in m else home_add(key, lang))}</p>
    <div>{badge_platform(wm["platform"])}{badge_diff(wm["difficulty"])}{badge_status(wm["status"])}<span class="b">{e(wm["duration"])}</span><span class="b">{e(wm["readtime"])}</span></div>
  </div>
  <div class="wmeta">{e(wm["date"])}</div>
</article>""")
    term_lines = "".join(
        f'<div class="ln"><span class="p">{"❯" if i in (0, len(m["term"]) - 1) else " "}</span>'
        f'<span class="c">{e(l)}{"<span class=\"tcaret\"></span>" if i == len(m["term"]) - 1 else ""}</span></div>'
        for i, l in enumerate(m["term"]))
    TECH = ["SMB null sessions", "SCF baits", "NetNTLMv2", "Responder", "IIS 8.3 oracles",
            "LFI", "DPAPI", "credential roaming", "AD CS", "Kerberoast", "BloodHound",
            "secretsdump", "WinRM", "smartcard logon"]
    marq = ("".join(f"<span>{t}</span><b>✦</b>" for t in TECH)) * 2
    # zigzag "pulse" divider: ECG-style polyline, dashes flow along it
    zp, x = [], 0
    while x < 1260:
        zp += [f"{x},22", f"{x+70},22", f"{x+82},7", f"{x+96},35", f"{x+108},22", f"{x+160},22"]
        x += 180
    zpts = " ".join(zp)
    pulse = (f'<div class="pulse" aria-hidden="true"><svg viewBox="0 0 1260 42" '
             f'preserveAspectRatio="none"><polyline points="{zpts}"/></svg></div>')
    body = f"""
<div class="hero wrap">
  <p class="kicker heroin"><span class="k">❯</span> {e(m["kicker"])}</p>
  <h1 class="big heroin d1" id="hero-h1">{e(m["tagline"])}<span class="red">_</span></h1>
  <div class="term heroin d2" id="term">{term_lines}</div>
  <a class="cta heroin d3" href="/writeups/htb-cap/{lang_of(lang)}">{e(m["cta_label"])} <span class="ar">→</span></a>
  <p class="now heroin d4"><span class="dot"></span><span class="nl">{e(m["now_label"])}:</span> {e(m["now_text"])}</p>
  <p class="statsline heroin d4">{e(m["stats"])}</p>
</div>
<div class="marq" aria-hidden="true"><div class="marqin">{marq}</div></div>
{pulse}
<div class="wrap">
  <p class="listhead">writeups</p>
  {''.join(cards)}
</div>
<footer class="foot wrap">
  <span>© 2026 Hamza El Mourabit — lwa7ch</span>
  <a href="https://github.com/vLWa7ch" target="_blank" rel="noopener">github.com/vLWa7ch</a>
</footer>
<script>{JS}</script>
</body>
</html>
"""
    out = head(f"lwa7ch — {m['tagline']}", f"{m['tagline']} — {m['kicker']}", langc, dirn)
    out += topbar(lang, base, home)
    out += body
    dest = SITE / "index.html" if lang == "en" else SITE / lang / "index.html"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(out, encoding="utf-8")
    return str(dest.relative_to(SITE))


def build_article(key, w, lang):
    m = content_for(key, lang)
    langc, dirn = LANGMETA[lang]
    base = art_urls(w["slug"])
    home = "/"
    okey, ow = next((k, x) for k, x in ORDER if k != key)
    om = content_for(okey, lang)
    other_link = f"/writeups/{om['slug']}/" + lang_of(lang)

    toc, secs = [], []
    for i, s in enumerate(m["sections"], 1):
        n = f"{i:02d}"
        toc.append(f'<a href="#{s["id"]}"><span class="n">{n}</span>{e(s["title"])}</a>')
        parts = [f'<section id="{s["id"]}" class="reveal">', f'<h2><span class="idx">{n}</span>{e(s["title"])}</h2>']
        for p in s.get("p", []):
            parts.append(f"<p>{e(p)}</p>")
        if s.get("cmd"):
            parts.append(f'<pre class="cmd" data-cmd="{e(s["cmd"])}">{e(s["cmd"])}</pre>')
        if s.get("img"):
            caps = s.get("cap")
            if isinstance(caps, str):
                caps = [caps] * len(s["img"])
            figs = "".join(
                f'<figure><img src="/assets/shots/{w["shots"]}/{img}" alt="{e(cap)}" loading="lazy">'
                f"<figcaption>{e(cap)}</figcaption></figure>"
                for img, cap in zip(s["img"], caps))
            if len(s["img"]) > 1:
                parts.append(f'<div class="figflow">{figs}</div>')
            else:
                parts.append(figs)
        if s.get("flag"):
            parts.append(f'<div class="flagbox"><div class="lab">FLAG</div><div class="val">REDACTED</div></div>')
        if s.get("box"):
            bx = s["box"]
            parts.append(f'<div class="box {bx["type"]}"><div class="bt">{e(bx["title"])}</div><p>{e(bx["text"])}</p></div>')
        if s.get("table"):
            rows = "".join(f"<tr><td>{e(r[0])}</td><td>{e(r[1])}</td><td>{e(r[2])}</td></tr>" for r in s["table"])
            parts.append('<table><thead><tr><th>x</th><th>result</th><th>why</th></tr></thead>'
                         f"<tbody>{rows}</tbody></table>")
        if s.get("list"):
            parts.append('<ul class="def">' + "".join(f"<li>{e(i)}</li>" for i in s["list"]) + "</ul>")
        if s.get("status_note"):
            parts.append(f'<div class="status">{e(s["status_note"])}</div>')
        parts.append("</section>")
        secs.append("\n".join(parts))

    chips = '<span class="sep">→</span>'.join(f'<span class="chip">{e(c)}</span>' for c in m["path"])
    tags = "".join(f'<span class="b">{e(t)}</span>' for t in w["tags"])
    body = f"""
<div class="arthead wrap">
  <p class="crumb"><a href="{home}">lwa7ch_</a> / writeups / {e(w["slug"])}</p>
  <h1 class="title">{e(m["title"])}</h1>
  <p class="subtitle">{e(m["subtitle"])}</p>
  <div class="meta">{badge_platform(w["platform"])}{badge_diff(w["difficulty"])}{badge_status(w["status"])}<span>{e(w["date"])}</span><span>·</span><span>{e(w["duration"])}</span><span>·</span><span>{e(w["readtime"])}</span></div>
  <div class="path">{chips}</div>
  <div class="meta" style="margin-top:10px">{tags}</div>
</div>
<div class="wrap">
  <div class="layout">
    <aside class="toc">
      <div class="toch">toc</div>
      {''.join(toc)}
    </aside>
    <article class="art">
      {''.join(f'<p class="reveal">{e(p)}</p>' for p in m["intro"])}
      {''.join(secs)}
      <nav class="next">
        <a href="{other_link}">← {e(om["title"])}</a>
        <a href="/">↑ writeups</a>
      </nav>
    </article>
  </div>
</div>
<footer class="foot wrap">
  <span>© 2026 Hamza El Mourabit — lwa7ch</span>
  <a href="https://github.com/vLWa7ch" target="_blank" rel="noopener">github.com/vLWa7ch</a>
</footer>
<script>{JS}</script>
</body>
</html>
"""
    out = head(f"{m['title']} — lwa7ch", m["subtitle"], langc, dirn)
    out += topbar(lang, base, home)
    out += '<div class="progress" id="prog" aria-hidden="true"></div>'
    out += body
    d = SITE / "writeups" / w["slug"]
    sub = d if lang == "en" else d / lang
    sub.mkdir(parents=True, exist_ok=True)
    (sub / "index.html").write_text(out, encoding="utf-8")
    return str((sub / "index.html").relative_to(SITE))


# each page inlines its own footer


manifest = []
(SITE / "assets").mkdir(parents=True, exist_ok=True)
(SITE / "assets/style.css").write_text(CSS, encoding="utf-8")
manifest.append("assets/style.css")
for lang in ("en", "fr", "ar"):
    manifest.append(build_home(lang))
for key, w in ORDER:
    for lang in ("en", "fr", "ar"):
        manifest.append(build_article(key, w, lang))

# redirect stubs for the old extension-style URLs (pre-restructure)
REDIR = ('<!doctype html>\n<html lang="en">\n<head><meta charset="utf-8"><title>lwa7ch</title>\n'
         '<link rel="canonical" href="{dst}">\n<meta http-equiv="refresh" content="0; url={dst}">\n'
         '</head><body></body></html>\n')
STUBS = [
    ("index.fr.html", "/fr/"), ("index.ar.html", "/ar/"),
    ("writeups/secdojo-windows-lab/fr.html", "/writeups/secdojo-windows-lab/fr/"),
    ("writeups/secdojo-windows-lab/ar.html", "/writeups/secdojo-windows-lab/ar/"),
    ("writeups/htb-handler/fr.html", "/writeups/htb-handler/fr/"),
    ("writeups/htb-handler/ar.html", "/writeups/htb-handler/ar/"),
]
for old, dst in STUBS:
    (SITE / old).write_text(REDIR.format(dst=dst), encoding="utf-8")
    manifest.append(old)

README = """# lwa7ch.github.io

Personal writeups of legal CTF lab hunts — Active Directory, Windows, web.
Live at **https://vlwa7ch.github.io**.

By **Hamza El Mourabit** — offensive security engineering student, hunting as *lwa7ch*.
GitHub: https://github.com/vLWa7ch
LinkedIn: https://www.linkedin.com/in/hamza-el-mourabit-47986934b/

## Writeups

- **SecDojo Windows lab** (Medium) — a workgroup of two 2012 R2 boxes where every
  classic Windows attack is dead by design: SCF bait → NetNTLMv2 → WinRM, then
  an IIS 8.3 oracle into a blind file read.
- **HTB Handler** (Insane) — a hardened domain with zero graph edges, where
  the intended chain runs through credential roaming: w.zhang's DPAPI-sealed
  client certificate, the certificate-gated webmail, and the
  HTBA-SmartcardLogon template. Flags shown REDACTED on purpose.
- **HTB Management** (Easy) — an AES-GCM-encrypted SPA hides the SSO vhost;
  pre-auth Java deserialization on OpenAM's unfiltered `jato.clientSession`
  (CVE-2026-33439), a GLPI XChaCha20-Poly1305 secret with the key beside the
  database, and a sudo wildcard on rdiff-backup that backs /root up to /tmp.

## Adding a writeup

1. Edit `tools/content_{en,fr,ar}.py`, then run `python3 tools/build.py`
   (outputs the static pages into this repo).
2. Drop terminal captures in `assets/shots/<slug>/`:
   `tools/render_shot.py` renders them as clean code blocks from
   (command, output) pairs.
3. Commit to `main` — GitHub Pages redeploys automatically.

## Notes

All targets were legal, ephemeral CTF lab platforms. Flags and lab
credentials are published intentionally, as is standard for writeups,
except where deliberately redacted. Site built by hand: HTML, CSS and a
few lines of vanilla JS — typed terminal intro, decode title, scroll
reveals, reading progress, TOC scrollspy. No framework, no build step.
"""
(SITE / "README.md").write_text(README, encoding="utf-8")
manifest.append("README.md")

print("BUILT:")
for m in manifest:
    print(" -", m)
print(f"\n{len(manifest)} files. Site root: {SITE}")
