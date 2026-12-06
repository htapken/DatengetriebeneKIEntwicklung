"""Erzeugt PDFs aus den RevealJS-Folien (Druckansicht). Aufruf: python tools/make_pdf.py [site-dir]"""
import sys, glob, os, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
site = sys.argv[1] if len(sys.argv) > 1 else "_site"
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = socketserver.TCPServer(("127.0.0.1", 0), functools.partial(Q, directory=site))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch()
    for sub in ("vorlesung", "en/vorlesung"):
      for f in sorted(glob.glob(os.path.join(site, sub, "vl[0-9][0-9].html"))):
        name = os.path.basename(f)[:-5]
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.goto(f"http://127.0.0.1:{port}/{sub}/{name}.html?print-pdf", wait_until="networkidle")
        pg.wait_for_timeout(1500)
        out = os.path.join(site, sub, "downloads"); os.makedirs(out, exist_ok=True)
        pg.pdf(path=os.path.join(out, name + ".pdf"), width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
        print("PDF", sub, name)
    b.close()
