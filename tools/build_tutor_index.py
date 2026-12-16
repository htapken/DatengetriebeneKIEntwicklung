#!/usr/bin/env python3
"""Baut den Wissensindex des KI-Tutors aus den ÖFFENTLICHEN Quellen (nie Musterlösungen).
Aufruf (aus dem Projektordner): python tools/build_tutor_index.py [--site _site]
Mit --site werden die Ankerziele gegen die gerenderten Seiten geprüft und die JSON-Dateien auch nach _site/assets/tutor kopiert (nach quarto render ausführen).
Ausgabe: assets/tutor/index-de.json, index-en.json, nav-de.json, nav-en.json"""
import csv, json, re, shutil, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "tutor"; OUT.mkdir(parents=True, exist_ok=True)
PRAKTIKUM_TERMIN = {"blatt1": 2, "blatt2": 3, "blatt3": 4, "blatt4": 7, "blatt5": 10}
TUT_TERMIN = {"numpy_pandas": 1, "scipy_signal": 6, "sklearn": 7, "sql_python": 2, "onnx": 10, "pytest": 11}
MAXC = 1500  # Zeichen je Chunk (Richtwert)

def slug(h, seen):
    s = re.sub(r"\{[^}]*\}", "", h).strip().lower()
    s = re.sub(r"[^\w\s.\-]", "", s, flags=re.U).replace(" ", "-")
    s = re.sub(r"^[^a-zäöüß]+", "", s) or "section"
    n = seen.get(s, 0); seen[s] = n + 1
    return s if n == 0 else f"{s}-{n}"

def clean(txt):
    txt = re.sub(r"^---\n.*?\n---\n", "", txt, count=1, flags=re.S)
    txt = re.sub(r"<!--.*?-->", "", txt, flags=re.S)
    txt = re.sub(r"\{\{<.*?>\}\}", "", txt)
    txt = re.sub(r"```\{?=?html\}?.*?```", "", txt, flags=re.S)
    def code(m):
        lines = m.group(2).strip("\n").split("\n")
        if len(lines) > 40: lines = lines[:40] + ["# …"]
        return "Code:\n" + "\n".join(lines) + "\n"
    txt = re.sub(r"```(\w*)[^\n]*\n(.*?)```", code, txt, flags=re.S)
    txt = re.sub(r"!\[([^\]]*)\]\([^)]*\)(\{[^}]*\})?", lambda m: f"[Abbildung: {m.group(1)}]" if m.group(1) else "", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]*\)(\{[^}]*\})?", r"\1", txt)
    txt = re.sub(r"^:{3,}\s*(\{[^}]*\})?\s*$", "", txt, flags=re.M)
    txt = re.sub(r"^:{3,}\s*\{[^}]*\}\s*", "", txt, flags=re.M)
    txt = re.sub(r"\{[#.=][^}]*\}", "", txt)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"^[▶📄🧩🛠📚◀][^\n]*$", "", txt, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", txt).strip()

def chunks_of(txt, base_url, termin, kind, title, slides=False):
    out, seen, cur_h, cur_id, buf = [], {}, title, "", []
    def flush():
        body = "\n".join(buf).strip()
        if len(re.sub(r"\W", "", body)) < 40: return
        parts, cur = [], ""
        for para in re.split(r"\n\n+", body):
            if cur and len(cur) + len(para) > MAXC: parts.append(cur); cur = ""
            cur += ("\n\n" if cur else "") + para
        if cur: parts.append(cur)
        for i, p in enumerate(parts):
            url = base_url + (f"#/{cur_id}" if slides and cur_id else (f"#{cur_id}" if cur_id else ""))
            out.append(dict(t=termin, k=kind, h=cur_h, u=url, x=p.strip()))
    for line in txt.split("\n"):
        m = re.match(r"^(#{1,3})\s+(.*)$", line)
        if m and (slides or len(m.group(1)) >= 2 or True):
            flush(); buf = []
            raw = re.sub(r"\{[^}]*\}", "", m.group(2)).strip()
            ex = re.search(r"\{#([^}\s]+)", m.group(2))
            cur_h = raw or title; cur_id = ex.group(1) if ex else slug(m.group(2), seen); continue
        buf.append(line)
    flush(); return out

SITE = None
_ids = {}
def page_ids(page):
    if page not in _ids:
        f = SITE / page
        _ids[page] = set(re.findall(r'\sid="([^"]+)"', f.read_text(encoding="utf-8"))) if f.exists() else None
    return _ids[page]

def validate(docs):
    """Ankerziele gegen die gerenderten Seiten prüfen; ungültige durch die letzte gültige Überschrift ersetzen."""
    last = {}
    bad = 0
    for d in docs:
        page, _, frag = d["u"].partition("#"); frag = frag.lstrip("/")
        ids = page_ids(page)
        if ids is None: continue
        slides = "vorlesung/" in page
        cand = [frag, frag.rstrip(".-")]
        ok = next((c for c in cand if c and c in ids), None)
        if ok is None and frag:
            bad += 1; ok = last.get(page)
        if ok: last[page] = ok
        d["u"] = page + ((("#/" if slides else "#") + ok) if ok else "")
    return bad

def read(p): return p.read_text(encoding="utf-8") if p.exists() else None

def build(lang):
    pre = "" if lang == "de" else "en/"
    K = dict(de=dict(skript="Lernskript", folien="Folien", lernpfad="Lernpfad", praktikum="Praktikum", tutorial="Tutorial"),
             en=dict(skript="Study script", folien="Slides", lernpfad="Exercise", praktikum="Lab", tutorial="Tutorial"))[lang]
    docs = []
    plan = list(csv.DictReader(open(ROOT / pre / "plan.csv", encoding="utf-8")))
    titles = {}
    for r in plan:
        n = int(re.sub(r"\D", "", r.get("Termin") or r.get("Session") or "0") or 0)
        titles[n] = (r.get("Thema") or r.get("Topic") or "").strip()
    for n in range(1, 12):
        nn = f"{n:02d}"; ti = titles.get(n, f"Termin {n}")
        if lang == "de":
            t = read(ROOT / "skript" / f"vl{nn}.qmd")
            if t: docs += chunks_of(clean(t), f"skript/vl{nn}.html", n, K["skript"], ti)
        t = read(ROOT / pre / "vorlesung" / f"_vl{nn}-inhalt.qmd")
        if t: docs += chunks_of(clean(t), f"{pre}vorlesung/vl{nn}.html", n, K["folien"], ti, slides=True)
        t = read(ROOT / pre / "uebung" / f"ub{nn}.qmd")
        if t: docs += chunks_of(clean(t), f"{pre}uebung/ub{nn}.html", n, K["lernpfad"], ti)
    if lang == "de":
        t = read(ROOT / "praktikum" / "index.qmd")
        if t: docs += chunks_of(clean(t), "praktikum/index.html", 0, K["praktikum"], "Praktikum")
        for b, n in PRAKTIKUM_TERMIN.items():
            t = read(ROOT / "praktikum" / f"{b}.qmd")
            if t: docs += chunks_of(clean(t), f"praktikum/{b}.html", n, K["praktikum"], b.replace("blatt", "Blatt "))
        for k, n in TUT_TERMIN.items():
            t = read(ROOT / "tutorials" / f"{k}.qmd")
            if t: docs += chunks_of(clean(t), f"tutorials/{k}.html", n, K["tutorial"], k)
    if SITE is not None: print("  ersetzte Ankerziele:", validate(docs))
    for i, d in enumerate(docs): d["i"] = i
    (OUT / f"index-{lang}.json").write_text(json.dumps(dict(termine=titles, docs=docs), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (OUT / f"nav-{lang}.json").write_text(json.dumps(titles, ensure_ascii=False), encoding="utf-8")
    print(lang, len(docs), "Chunks,", sum(len(d["x"]) for d in docs) // 1000, "k Zeichen")

if __name__ == "__main__":
    if "--site" in sys.argv:
        SITE = ROOT / sys.argv[sys.argv.index("--site") + 1]
    build("de"); build("en")
    if SITE is not None:
        (SITE / "assets" / "tutor").mkdir(parents=True, exist_ok=True)
        for f in OUT.glob("*.json"): shutil.copy(f, SITE / "assets" / "tutor" / f.name)
