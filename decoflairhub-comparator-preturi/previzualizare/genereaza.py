"""Previzualizare: toate codurile pe structura decoflairhub.ro (demo Codex).

Nu modifică nimic în demo sau în aplicația comună: scrie un site separat într-un
director de ieșire, din aplicația comună construită (data.json, seo.json, img/).

    python3 previzualizare/genereaza.py <comuna-construita> <iesire>

Pașii:
1. copiază aplicația comună în <iesire>/_app și îi adaugă funcția __dump();
2. o deschide în Chromium (dump.js) și scoate pentru fiecare produs codul nou,
   prețul unic (price), statusul, categoria de site, descrierea SEO cu codurile noi;
3. scrie site-ul: index.html, catalog.json, det-*.json, img/ și store.css din demo.
Nu conține vânzări: statusurile vin din grila publică (data.json.grila).
"""
import json
import re
import shutil
import subprocess
import sys
import threading
import unicodedata
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent.parent / "decoflairhub-demo"

DUMP = r'''function __ready(){return !!(typeof SEO!=='undefined'&&SEO&&SEO.length&&VC)}
function __dump(){sv.base='#/p/';const SI={};(SEO||[]).forEach((r,i)=>{if(r&&VC[r.c]&&!(r.c in SI))SI[r.c]=i});
const R=x=>sres(x,true);const out=[];
for(const it of D.items){const sc=siteCat(it);const ext=isExt(it);
 const root=ext?'exterior':(it.niv==='ACC'||sc==='Adezivi și accesorii')?'adezivi':sc==='Riflaje acustice'?'riflaje':'interior';
 const p=it.zona==='ext'&&it.niv==='ACC'?(S(it.k).p??it.var[0]?.pret??price(it)):price(it);
 const d=ext?0:(disc(it)||0);
 const V=(ext?nVars(it):(it.var||[])).map(v=>{const pp=ext?nVarPrice(it,{pf:p},v):v.pret;return{c:v.cod,n:nouVar(it,v.cod),nm:v.nume,p:pp,pr:!ext&&d&&pp?nRound(pp*(1-d/100)):null,ean:v.ean||'',slug:v.slug||'',stoc:/stoc/i.test(v.stoc||'')&&!/f[aă]r[aă]|epuizat/i.test(v.stoc||'')}});
 const i=SI[it.cod];const r=i!=null?SEO[i]:null;
 out.push({k:it.k,c:it.cod,n:nou(it),nm:it.nume,cat:sc,root,zona:it.zona,st:stat(it),l:listed(it),p,lp:it.pret,d,pr:ext?null:promo(it),img:(it.img||[]).map(x=>[x.f,x.t]),dim:it.dim||'',V,
  h1:r?R(r.h1):'',t:r?R(r.t):'',m:r?R(r.m):'',s:r?R(r.s):'',b:r?r.b:'',dd:r?R(r.d):(it.var[0]&&it.var[0].desc)||'',faq:r&&r.faq?r.faq.map(q=>[R(q[0]),R(q[1])]):[],
  atr:r&&r.atr?r.atr.map(a=>[a[0],a[1],R(a[2])]):(it.var[0]&&it.var[0].atr||[]).map(a=>['',a[0],a[1]])})}
return out}
'''

# ordinea și denumirile din structura Codex (migration_data.CATEGORY_LABELS + rădăcini)
ROOTS = {
    "interior": ("Profile decorative de interior", "Chenare de perete, plinte și cornișe pentru lumină indirectă.", "interior-chenare"),
    "exterior": ("Profile decorative de exterior", "Ancadramente și cornișe care definesc conturul fațadei.", "fatada-ancadrament"),
    "riflaje": ("Riflaje acustice", "Panouri cu lamele din lemn pentru un perete cu ritm și căldură.", "riflaj-stejar-ambient"),
    "adezivi": ("Adezivi și accesorii", "Adezivii, chiturile și sculele pentru montajul profilelor.", "fatada-ghid"),
}
ORDER = ["Ancadramente ferestre", "Solbancuri", "Cornișe de fațadă", "Brâuri de fațadă", "Colțare / bosaje", "Chei de boltă",
         "Termosistem decorativ", "Panouri / plăci", "Ornamente 3D", "Ornamente", "Coloane", "Coloane / ornamente", "Pilaștri",
         "Capiteluri", "Capiteluri pilastru", "Baze pilastru", "Console / decor", "Rozete exterior", "Capace gard",
         "XPS 1,2 m (linie DIY)", "Cornișe decorative", "Profile pentru bandă LED", "Scafe de tavan", "Plinte",
         "Brâuri decorative", "Chenare de perete", "Baghete decorative (la bax)", "Rozete", "Panouri decorative 3D",
         "Profile flexibile", "Kituri pentru o cameră", "Riflaje acustice", "Adezivi și accesorii", "Accesorii montaj (ADRo)"]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def dump(app, out):
    html = (app / "index.html").read_text(encoding="utf-8")
    assert html.count("function setView") == 1
    (app / "index.html").write_text(html.replace("function setView", DUMP + "function setView", 1), encoding="utf-8")
    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=str(app)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        subprocess.run(["node", str(HERE / "dump.js"), f"http://127.0.0.1:{srv.server_port}/index.html", str(out)],
                       check=True, timeout=300)
    finally:
        srv.shutdown()
    return json.loads(out.read_text(encoding="utf-8"))


def main(comuna, dest):
    comuna, dest = Path(comuna), Path(dest)
    if dest.exists():
        shutil.rmtree(dest)
    app = dest / "_app"
    shutil.copytree(comuna, app)
    items = dump(app, dest / "_dump.json")

    # imagini: pachetele img/p*.json ale aplicației comune, cu index cheie → pachet
    shutil.copytree(app / "img", dest / "img")
    pack = {}
    for f in sorted((dest / "img").glob("p*.json")):
        n = int(f.stem[1:])
        for key in json.loads(f.read_text()):
            pack[key] = n

    seen = set()
    cat, det = [], {r: {} for r in ROOTS}
    for x in items:
        s = x["s"] or slug(f'{x["nm"]}-{x["n"]}')
        while s in seen:
            s += "-2"
        seen.add(s)
        name = re.sub(r"\s*\|\s*Deco&Flair.*$", "", x["t"]) if x["t"] else x["nm"]
        img = [[f, t, pack[f]] for f, t in x["img"] if f in pack]
        cat.append({"s": s, "k": x["k"], "c": x["c"], "n": x["n"], "nm": name, "cat": x["cat"], "r": x["root"],
                    "st": x["st"], "l": x["l"], "p": x["p"], "lp": x["lp"], "pr": x["pr"], "d": x["d"],
                    "i": img[:1], "dim": x["dim"], "b": x["b"], "nv": len(x["V"])})
        dd = re.sub(r'href="#/p/([^"]+)"', r'href="#p-\1"', x["dd"])
        det[x["root"]][s] = {"h1": x["h1"] or x["nm"], "m": x["m"], "img": img, "V": x["V"], "dd": dd,
                             "faq": x["faq"], "atr": x["atr"]}
    rank = {c: i for i, c in enumerate(ORDER)}
    cat.sort(key=lambda x: (list(ROOTS).index(x["r"]), rank.get(x["cat"], 99), x["n"]))
    meta = {"roots": {k: list(v) for k, v in ROOTS.items()}, "order": ORDER}
    (dest / "catalog.json").write_text(json.dumps({"meta": meta, "items": cat}, ensure_ascii=False, separators=(",", ":")))
    for r, d in det.items():
        (dest / f"det-{r}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))

    (dest / "assets").mkdir()
    shutil.copyfile(DEMO / "store.css", dest / "store.css")
    shutil.copyfile(DEMO.parent / "decoflair-film-brand/assets/logo-wide.png", dest / "assets/logo-decoflair.png")
    for f in ["living-chenare-1440.webp", "interior-chenare-800.webp", "fatada-ancadrament-800.webp",
              "riflaj-stejar-ambient-800.webp", "fatada-ghid-800.webp"]:
        shutil.copyfile(DEMO / "assets" / f, dest / "assets" / f)
    shutil.copyfile(HERE / "index.html", dest / "index.html")
    shutil.rmtree(app)
    (dest / "_dump.json").unlink()
    print(f"{len(cat)} produse · {sum(1 for x in cat if x['i'])} cu fotografie → {dest}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
