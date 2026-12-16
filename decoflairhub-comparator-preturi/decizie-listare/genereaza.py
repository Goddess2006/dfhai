"""Datele aplicației „Decizie listare decoflairhub.ro”: un rând pe produs, cu tot ce știm despre el.

Utilizare:
    python3 decizie-listare/genereaza.py <dump.json> <aplicatie-comuna-construita> <iesire>

- dump.json: produsele aplicației comune (previzualizare/genereaza.py → dump), fără XPS;
- vânzări 2025 / 2026 la zi: date-interne/vanzari.json (inclusiv codurile lanțurilor H*, BD*, AD*);
- costuri de producție ADRo: același fișier (cheia „cost”);
- prezența și prețul la Dedeman, prețul-țintă al comparatorului: decoflairhub-selectie-exterior/date/comparator.json.

Ieșirea are vânzări și costuri, deci rămâne în afara git-ului: se publică doar în aplicația privată.
Pagina (index.html) e în acest folder și se copiază lângă date.
"""
import base64
import io
import json
import math
import re
import shutil
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DUMP, COMUNA, OUT = map(Path, sys.argv[1:4])

items = [x for x in json.loads(DUMP.read_text()) if not x["cat"].startswith("XPS")]
sales = json.loads((ROOT / "date-interne" / "vanzari.json").read_text())
comp = json.loads((ROOT.parent / "decoflairhub-selectie-exterior" / "date" / "comparator.json").read_text())

# familiile de pe site, cu numărul de coduri propus (editabil în aplicație)
FAMILY = {
    "Ancadramente ferestre": ("Ancadramente", 16), "Solbancuri": ("Solbancuri", 8),
    "Cornișe de fațadă": ("Cornișe de fațadă", 10), "Brâuri de fațadă": ("Cornișe de fațadă", 10),
    "Colțare / bosaje": ("Colțare și bosaje", 5), "Chei de boltă": ("Chei de boltă", 4),
    "Capace gard": ("Capace gard", 5), "Panouri / plăci": ("Panouri și plăci", 4), "Termosistem decorativ": ("Panouri și plăci", 4),
    "Coloane": ("Coloane și pilaștri", 6), "Coloane / ornamente": ("Coloane și pilaștri", 6), "Pilaștri": ("Coloane și pilaștri", 6),
    "Baze pilastru": ("Coloane și pilaștri", 6), "Capiteluri": ("Coloane și pilaștri", 6), "Capiteluri pilastru": ("Coloane și pilaștri", 6),
    "Ornamente 3D": ("Ornamente fațadă", 5), "Ornamente": ("Ornamente fațadă", 5), "Console / decor": ("Ornamente fațadă", 5),
    "Rozete exterior": ("Ornamente fațadă", 5),
    "Adezivi și accesorii": ("Adezivi și scule", 8), "Accesorii montaj (ADRo)": ("Adezivi și scule", 8),
    "Cornișe decorative": ("Cornișe interior", 20), "Plinte": ("Plinte", 14), "Brâuri decorative": ("Brâuri interior", 10),
    "Chenare de perete": ("Chenare", 6), "Kituri pentru o cameră": ("Chenare", 6), "Scafe de tavan": ("Scafe", 8),
    "Rozete": ("Rozete interior", 8), "Panouri decorative 3D": ("Panouri 3D", 8), "Profile flexibile": ("Profile flexibile", 6),
    "Baghete decorative (la bax)": ("Baghete", 6), "Profile pentru bandă LED": ("Profile LED", 6), "Riflaje acustice": ("Riflaje", 3),
}
ZONE = {"exterior": "Exterior", "interior": "Interior", "adezivi": "Exterior", "riflaje": "Interior"}

# vânzări: cod → [buc 2025, buc 2026, lei 2025, lei 2026]; lanțuri: H/BD/AD + cod
own, chain = {}, {}
for code, _line, q25, q26, v25, v26 in sales["r"]:
    code = code.strip().rstrip(".")
    m = re.match(r"^(H|BD|AD)(.+)$", code)
    row = [q25 or 0, q26 or 0, v25 or 0, v26 or 0]
    own[code] = [a + b for a, b in zip(own.get(code, [0] * 4), row)]
    if m:
        chain.setdefault(m.group(2), {})[m.group(1)] = row
cost = sales.get("cost", {})
dedeman = {x["cod"]: x for x in comp["dedeman"]}
target = {x["cod"]: x for x in comp["produse"]}


def dims(x):
    m = re.search(r"(\d+)\s*[x×X]\s*(\d+)", x["dim"] or x["nm"] or "")
    return (int(m[1]), int(m[2])) if m else (None, None)


def thumb(key, packs):
    uri = packs.get(key)
    if not uri:
        return ""
    im = Image.open(io.BytesIO(base64.b64decode(uri.split(",", 1)[1])))
    im = im.convert("RGB")
    im.thumbnail((112, 112))
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=62)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


packs = {}
for f in sorted((COMUNA / "img").glob("p*.json")):
    packs.update(json.loads(f.read_text()))

rows, thumbs = [], {}
for x in items:
    codes = [v["c"] for v in x["V"]] or [x["c"]]
    s = [0, 0, 0, 0]
    for c in dict.fromkeys(codes + [x["c"]]):
        s = [a + b for a, b in zip(s, own.get(c, [0] * 4))]
    ch = chain.get(x["c"], {})
    fam, quota = FAMILY.get(x["cat"], (x["cat"], 6))
    w, h = dims(x)
    ded = dedeman.get(x["c"])
    cst = cost.get(x["c"])
    tg = target.get(x["c"])
    img = x["img"][0][0] if x["img"] else ""
    if img and img not in thumbs:
        thumbs[img] = thumb(img, packs)
    rows.append({
        "k": x["k"], "c": x["c"], "n": x["n"], "nm": x["nm"], "h1": x.get("h1") or x["nm"], "cat": x["cat"],
        "fam": fam, "q": quota, "z": ZONE.get(x["root"], "Exterior"), "root": x["root"], "st": x["st"],
        "p": x["p"], "lp": x["lp"], "spec": (x.get("tier") or {}).get("spec"), "w": w, "d": h,
        "dim": x["dim"] or "", "s": [round(v) for v in s],
        "ch": {k: [round(v) for v in r] for k, r in ch.items()},
        "ded": [ded["pret"], ded["url"]] if ded else None,
        "cost": cst[0] if cst else None,
        "tg": [tg.get("tinta"), tg.get("verdict"), tg.get("rec")] if tg else None,
        "img": img, "url": (x["V"][0].get("url") if x["V"] else "") or "",
    })

# locul în familie, după vânzări (lei 2025 + 2026 la zi); rolul recomandat se calculează în aplicație
by_fam = {}
for r in rows:
    by_fam.setdefault((r["z"], r["fam"]), []).append(r)
for (zone, fam), group in by_fam.items():
    group.sort(key=lambda r: -(r["s"][2] + r["s"][3]))
    total = sum(r["s"][2] + r["s"][3] for r in group) or 1
    for rank, r in enumerate(group, 1):
        value = r["s"][2] + r["s"][3]
        r["rk"], r["sh"] = rank, round(100 * value / total, 1)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "date.json").write_text(json.dumps({"rows": rows, "lant": sales["lant"]}, ensure_ascii=False, separators=(",", ":")))
(OUT / "poze.json").write_text(json.dumps(thumbs, separators=(",", ":")))
shutil.copy(HERE / "index.html", OUT / "index.html")
print(len(rows), "produse,", len(thumbs), "miniaturi →", OUT)
