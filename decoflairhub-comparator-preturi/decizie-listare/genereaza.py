"""Datele foii „Decizie decoflairhub.ro” din aplicația comună de listare: un rând pe produs, cu tot ce știm despre el.

Utilizare:
    python3 decizie-listare/genereaza.py <dump.json> <aplicatie-comuna-construita> [<iesire>]
    (ieșirea implicită: chiar folderul aplicației comune: decizie.json + decizie-poze.json, lângă index.html și decizie.js)

- dump.json: produsele aplicației comune (previzualizare/genereaza.py → dump), fără XPS;
- vânzări 2025 / 2026 la zi: date-interne/vanzari.json (inclusiv codurile lanțurilor H*, BD*, AD*);
- costuri de producție ADRo: același fișier (cheia „cost”);
- prezența și prețul la Dedeman, prețul-țintă al comparatorului: decoflairhub-selectie-exterior/date/comparator.json.

Ieșirea are vânzări și costuri, deci rămâne în afara git-ului: se publică doar în aplicația privată (owner).
Codul foii e în aplicatie-comuna/decizie.js.
"""
import base64
import io
import json
import re
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DUMP, COMUNA = map(Path, sys.argv[1:3])
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else COMUNA

items = [x for x in json.loads(DUMP.read_text()) if not x["cat"].startswith("XPS")]
sales = json.loads((ROOT / "date-interne" / "vanzari.json").read_text())
comp = json.loads((ROOT.parent / "decoflairhub-selectie-exterior" / "date" / "comparator.json").read_text())

# familiile de pe site, cu numărul de coduri propus (editabil în aplicație)
FAMILY = {
    "Ancadramente ferestre": ("Ancadramente", 16), "Solbancuri": ("Solbancuri", 8),
    "Cornișe de fațadă": ("Cornișe de fațadă", 10), "Brâuri de fațadă": ("Cornișe de fațadă", 10),
    "Colțare / bosaje": ("Colțare și bosaje", 6), "Chei de boltă": ("Chei de boltă", 4),
    "Capace gard": ("Capace gard", 5), "Panouri / plăci": ("Panouri și plăci", 5), "Termosistem decorativ": ("Panouri și plăci", 5),
    "Coloane": ("Coloane și pilaștri", 6), "Coloane / ornamente": ("Coloane și pilaștri", 6), "Pilaștri": ("Coloane și pilaștri", 6),
    "Baze pilastru": ("Coloane și pilaștri", 6), "Capiteluri": ("Coloane și pilaștri", 6), "Capiteluri pilastru": ("Coloane și pilaștri", 6),
    "Ornamente 3D": ("Ornamente fațadă", 5), "Ornamente": ("Ornamente fațadă", 5), "Console / decor": ("Ornamente fațadă", 5),
    "Rozete exterior": ("Ornamente fațadă", 5),
    "Cornișe decorative": ("Cornișe interior", 20), "Plinte": ("Plinte", 14), "Brâuri decorative": ("Brâuri interior", 10),
    "Chenare de perete": ("Chenare", 6), "Kituri pentru o cameră": ("Chenare", 6), "Scafe de tavan": ("Scafe", 8),
    "Rozete": ("Rozete interior", 8), "Panouri decorative 3D": ("Panouri 3D", 8), "Profile flexibile": ("Profile flexibile", 6),
    "Baghete decorative (la bax)": ("Baghete", 6), "Profile pentru bandă LED": ("Profile LED", 6), "Riflaje acustice": ("Riflaje", 3),
}
ZONE = {"exterior": "Exterior", "interior": "Interior", "adezivi": "Exterior", "riflaje": "Interior"}
NMC = {"Arstyl", "Wallstyl", "Nomastyl", "Domostyl"}  # Noël & Marquet: prețurile de interior nu se modifică


def accessory(code):
    """adezivi și scule: (zonă, familie, cotă, rol în montaj)"""
    c = code.upper()
    if re.match(r"ADRO-?(FIX|QUARTZ|KIT)", c):  # kitul de montaj exterior, exclusiv pentru exterior
        return "Exterior", "Kit montaj exterior", 6, {"FIX": "lipire", "QUA": "finisare", "KIT": "îmbinare"}[re.sub(r"ADRO-?", "", c)[:3]]
    if re.match(r"ADRO-?(PRIME|OPTIM)", c):
        return "Exterior", "Finisaje fațadă", 2, "opțional"
    if "EPS" in c:  # ADRo-EPS: doar interior, doar baghetele LX (Dynamic)
        return "Interior", "Adezivi interior", 6, "lipire LX"
    if c.startswith("ADEFIX"):  # Noël & Marquet: Adefix lipire, Adefix+ îmbinare
        return "Interior", "Adezivi interior", 6, "îmbinare" if "+" in c else "lipire"
    return "Exterior", "Scule", 2, "sculă"


def montage(zone, brand, fam):
    if fam in ("Kit montaj exterior", "Finisaje fațadă", "Adezivi interior", "Scule"):
        return ""
    if zone == "Exterior":
        return "ADRo-Fix + ADRo-Kit A+B + ADRo-Quartz" if brand in ("ADRo", "") else "adezivul hibrid recomandat de producător"
    if brand == "Dynamic":
        return "ADRo-EPS"
    return "Adefix + Adefix Plus"


norm = lambda c: re.sub(r"[\s\-_.]", "", str(c or "").upper())
# coduri care intră obligatoriu pe site (cerute explicit), cu prețul clasei de dimensiune a geamănului
FORCE = {"NCL113": "NCL106", "NCL114": "NCL107", "FUGA PANEL1": None}
# produse noi: preț calculat din FUGA PANEL 1 de 4 cm (stratul de rășină rămâne, polistirenul scade la 3/4)
NEW = [("FUGA PANEL1 3CM", "DFFUGA-PANEL1-30", "Termosistem decorativ FUGA PANEL 1 pentru fațadă, 500 × 30 × 2000 mm (3 cm)"),
       ("SIDING PANEL1 3CM", "DFSIDING-PANEL1-30", "Termosistem decorativ SIDING PANEL 1 pentru fațadă, grosime 3 cm")]
REPER_FP = "Fabrica de Profile: termosisteme FPTD de 40–50 mm, ~123–148 lei (de verificat pe fabricadeprofile.ro)"

# vânzări: cod → [buc 2025, buc 2026, lei 2025, lei 2026]; lanțuri: H/BD/AD + cod
own, chain = {}, {}
for code, _line, q25, q26, v25, v26 in sales["r"]:
    code = code.strip().rstrip(".")
    m = re.match(r"^(H|BD|AD)(.+)$", code)
    row = [q25 or 0, q26 or 0, v25 or 0, v26 or 0]
    own[norm(code)] = [a + b for a, b in zip(own.get(norm(code), [0] * 4), row)]
    if m:
        chain.setdefault(norm(m.group(2)), {})[m.group(1)] = row
cost = {norm(k): v for k, v in sales.get("cost", {}).items()}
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
        s = [a + b for a, b in zip(s, own.get(norm(c), [0] * 4))]
    ch = chain.get(norm(x["c"]), {})
    fam, quota = FAMILY.get(x["cat"], (x["cat"], 6))
    zone, use = ZONE.get(x["root"], "Exterior"), ""
    if x["root"] == "adezivi":
        zone, fam, quota, use = accessory(x["c"])
    w, h = dims(x)
    ded = dedeman.get(x["c"])
    cst = cost.get(norm(x["c"]))
    tg = target.get(x["c"])
    img = x["img"][0][0] if x["img"] else ""
    if img and img not in thumbs:
        thumbs[img] = thumb(img, packs)
    rows.append({
        "k": x["k"], "c": x["c"], "n": x["n"], "nm": x["nm"], "h1": x.get("h1") or x["nm"], "cat": x["cat"],
        "fam": fam, "q": quota, "z": zone, "root": x["root"], "st": x["st"], "b": x.get("b") or "",
        "nmc": int(zone == "Interior" and x.get("b") in NMC), "use": use, "mt": montage(zone, x.get("b") or "", fam),
        "p": x["p"], "lp": x["lp"], "spec": (x.get("tier") or {}).get("spec"), "w": w, "d": h,
        "dim": x["dim"] or "", "s": [round(v) for v in s],
        "ch": {k: [round(v) for v in r] for k, r in ch.items()},
        "ded": [ded["pret"], ded["url"]] if ded else None,
        "cost": cst[0] if cst else None,
        "tg": [tg.get("tinta"), tg.get("verdict"), tg.get("rec")] if tg else None,
        "img": img, "url": (x["V"][0].get("url") if x["V"] else "") or "",
    })

by_code = {r["c"]: r for r in rows}
for r in rows:  # kitul de montaj și adezivii de interior se listează mereu: fără ei produsele nu se pot monta
    if r["fam"] in ("Kit montaj exterior", "Adezivi interior"):
        r["fx"] = 1
for code, twin in FORCE.items():
    r = by_code.get(code)
    if not r:
        continue
    r["fx"] = 1
    if twin and twin in by_code:
        tw = by_code[twin]
        r["nm"] = r["nm"] or tw["nm"].replace(twin, code)
        r["h1"] = r["h1"] or r["nm"]
        r["p"] = r["p"] or tw["p"]
        r["dim"] = r["dim"] or tw["dim"]
        r["w"], r["d"] = r["w"] or tw["w"], r["d"] or tw["d"]
        r["img"] = r["img"] or tw["img"]
base = by_code.get("FUGA PANEL1")
for key, new_code, name in NEW:
    p4, c4 = (base["p"], base["cost"]) if base else (164.9, None)
    calc = round(p4 * (0.4 + 0.6 * 30 / 40), 2)
    rows.append({**{k: v for k, v in (base or {}).items() if k in ("cat", "fam", "q", "z", "root", "b", "mt", "img", "nmc", "use")},
                 "k": key, "c": key, "n": new_code, "nm": name, "h1": name, "st": "nou", "fx": 1, "nou": 1,
                 "p": float(int(calc + 0.1)) - 0.1, "lp": None, "spec": None, "w": 500, "d": 30, "dim": "500 x 30 mm (de confirmat)",
                 "s": [0, 0, 0, 0], "ch": {}, "ded": None, "cost": round(c4 * (0.4 + 0.6 * 30 / 40), 2) if c4 else None,
                 "tg": None, "calc": f"calculat din FUGA PANEL 1 de 4 cm ({p4:.2f} lei): rășina rămâne, polistirenul 3/4 → {calc:.2f} lei",
                 "ref": REPER_FP, "url": ""})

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
(OUT / "decizie.json").write_text(json.dumps({"rows": rows, "lant": sales["lant"]}, ensure_ascii=False, separators=(",", ":")))
(OUT / "decizie-poze.json").write_text(json.dumps(thumbs, separators=(",", ":")))
print(len(rows), "produse,", len(thumbs), "miniaturi →", OUT)
