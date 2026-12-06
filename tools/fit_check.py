"""Prüft die RevealJS-Folien auf Überlauf (Text unter der Fußzeile, zu breiter Code) und schlägt kleinere Schriftgrößen vor.
Aufruf: python tools/fit_check.py _site [fit.json] [--screens ordner]
Ausgabe: Liste überlaufender Folien; schreibt neue Schriftgrößen (fsNN) in fit.json."""
import sys, glob, os, re, json, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright

site = sys.argv[1] if len(sys.argv) > 1 else "_site"
SUB = os.environ.get("FIT_SUB", "vorlesung")
fitfile = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else "fit.json"
screens = sys.argv[sys.argv.index("--screens") + 1] if "--screens" in sys.argv else None
STEPS = [26, 24, 22, 20, 18, 17, 16, 15, 14, 13, 12]
GROW = "--grow" in sys.argv
CAP = {"tbl": 26, "codeslide": 24}
fit = json.load(open(fitfile)) if os.path.exists(fitfile) else {}

JS = """async () => {
  const out = [];
  for (const s of Reveal.getSlides()) {
    if (s.querySelector(':scope > section')) continue;               // Container
    const ix = Reveal.getIndices(s); Reveal.slide(ix.h, ix.v); await new Promise(r => requestAnimationFrame(r));
    const h = s.querySelector('h1, h2'); const title = h ? h.textContent.trim() : '';
    const r = s.getBoundingClientRect(); let bottom = 0, right = 0;
    s.querySelectorAll('*').forEach(e => {
      if (e.closest('.notes, aside')) return;
      const b = e.getBoundingClientRect(); if (b.width === 0 || b.height === 0) return;
      if (e.tagName === 'H2' && e.closest('section') === s) return;
      bottom = Math.max(bottom, b.bottom - r.top); right = Math.max(right, b.right - r.left);
    });
    let wide = false;
    s.querySelectorAll('pre code').forEach(c => { if (c.scrollWidth > c.clientWidth + 2) wide = true; });
    out.push({title, cls: s.className, bottom: Math.round(bottom), right: Math.round(right), height: Math.round(r.height), wide});
  }
  return out;
}"""

JS_GROW = r"""async (arg) => {
  const [steps, capTbl, capCode] = arg; const res = [];
  for (const s of Reveal.getSlides()) {
    if (s.querySelector(':scope > section')) continue;
    const ix = Reveal.getIndices(s); Reveal.slide(ix.h, ix.v); await new Promise(r => requestAnimationFrame(r));
    const h = s.querySelector('h1, h2'); if (!h || s.id === 'title-slide' || s.classList.contains('level1')) continue;
    if (s.classList.contains('fig') || s.classList.contains('hasfig')) continue;
    const title = h.textContent.trim();
    const cap = s.classList.contains('tbl') ? capTbl : s.classList.contains('codeslide') ? capCode : 28;
    const r0 = s.getBoundingClientRect();
    const measure = () => { let b = 0, wide = false;
      s.querySelectorAll('*').forEach(e => { if (e.closest('.notes, aside') || (e.tagName === 'H2' && e.closest('section') === s)) return;
        const bb = e.getBoundingClientRect(); if (bb.width === 0 || bb.height === 0) return; b = Math.max(b, bb.bottom - r0.top); });
      s.querySelectorAll('pre code').forEach(c => { if (c.scrollWidth > c.clientWidth + 2) wide = true; });
      return [b, wide]; };
    let chosen = steps[steps.length - 1];
    for (const fs of steps) { if (fs > cap) continue;
      s.className = s.className.replace(/\bfs\d+\b/g, '').trim() + ' fs' + fs;
      const [b, w] = measure(); if (b <= 664 && !w) { chosen = fs; break; } }
    s.className = s.className.replace(/\bfs\d+\b/g, '').trim() + ' fs' + chosen;
    res.push([title, chosen]);
  }
  return res; }"""

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=site))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
bad = 0
with sync_playwright() as p:
    b = p.chromium.launch()
    for f in sorted(glob.glob(os.path.join(site, SUB, "vl[0-9][0-9].html"))):
        name = os.path.basename(f)[:-5]; lec = name[2:]
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.goto(f"http://127.0.0.1:{port}/{SUB}/{name}.html", wait_until="networkidle")
        pg.wait_for_timeout(1200)
        if GROW:
            for title, fs in pg.evaluate(JS_GROW, [[30, 28, 26, 24, 22, 20, 18, 17, 16, 15, 14, 13, 12], CAP["tbl"], CAP["codeslide"]]):
                fit[f"{lec}:{title}"] = fs
            pg.close(); continue
        for s in pg.evaluate(JS):
            if not s["title"] or "title-slide" in s["cls"] or s["height"] < 100:
                continue
            if s["bottom"] > 700 or s["wide"]:
                m = re.search(r"\bfs(\d+)\b", s["cls"]); cur = int(m.group(1)) if m else 26
                nxt = next((x for x in STEPS if x < cur), None)
                key = f"{lec}:{s['title']}"
                print(f"{name}: '{s['title'][:60]}' unten={s['bottom']} rechts={s['right']} breit={s['wide']} fs{cur}->{nxt}")
                if nxt: fit[key] = nxt
                bad += 1
        if screens:
            os.makedirs(screens, exist_ok=True)
        pg.close()
    b.close()
json.dump(fit, open(fitfile, "w"), ensure_ascii=False, indent=0)
print("Überlaufende Folien:", bad)
sys.exit(1 if bad else 0)
