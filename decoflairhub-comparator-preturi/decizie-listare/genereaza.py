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
    "Cornișe decorative": ("Cornișe interior", 20), "Plinte": ("Plinte", 14), "Brâuri decorative": ("Brâuri interior", 12),
    "Chenare de perete": ("Chenare", 9), "Kituri pentru o cameră": ("Chenare", 9), "Scafe de tavan": ("Scafe", 8),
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
FORCE = {"NCL113": "NCL106", "NCL114": "NCL107", "FUGA PANEL1": None,
         # chenare: bagheta Z10 se montează cu seturile de colțare Z101–Z104, deci se listează împreună
         "Z10": None, "Z101": None, "Z102": None, "Z103": None, "Z104": None,
         "Z13": None, "WD5": None, "WL11": None, "WL12": None}
MOVE = {"Z10": "Chenare"}  # Z10 apare la chenare, lângă colțarele cu care se vinde
# coduri din catalogul decoflair.ro care lipsesc din baza de listare: se adaugă cu prețul de listă N&M
CATALOG = ROOT.parent / "nmc-calculator-oferta" / "data" / "catalog.json"
EXTRA = {"WL11": "WL10", "WL12": "WL10"}  # cod → produs geamăn din aceeași gamă (familie, zonă, montaj)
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
# costurile din centralizatorul de matrițe (matrite/importa.py → date-interne/costuri-matrite.json) completează codurile fără cost
CM = ROOT / "date-interne" / "costuri-matrite.json"
if CM.exists():
    for k, v in json.loads(CM.read_text()).items():
        cost.setdefault(norm(k), [v])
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
cat_items = json.loads(CATALOG.read_text())
cat_items = cat_items if isinstance(cat_items, list) else next(v for v in cat_items.values() if isinstance(v, list))
cat_by = {x["c"]: x for x in cat_items}
for code, twin in EXTRA.items():
    if code in by_code or twin not in by_code or code not in cat_by:
        continue
    tw, cx = by_code[twin], cat_by[code]
    m = re.search(r"([\d.]+)x([\d.]+)x(\d+)", cx["n"])
    s = [round(v) for v in own.get(norm(code), [0] * 4)]
    pics = sorted((ROOT.parent / "altex-marketplace-nmc" / "imagini" / code).glob("*.jpg"))
    img = ""
    if pics:
        im = Image.open(pics[0]).convert("RGB")
        im.thumbnail((112, 112))
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=62)
        img = "x-" + code
        thumbs[img] = "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()
    nm = cx["n"]
    rows.append({**{k: v for k, v in tw.items() if k in ("cat", "fam", "q", "z", "root", "b", "mt", "nmc", "use")},
                 "k": code, "c": code, "n": "DF" + code, "nm": nm, "h1": nm, "st": "bs", "p": cx["p"], "lp": None,
                 "spec": None, "w": float(m[1]) if m else None, "d": float(m[2]) if m else None,
                 "dim": f"{m[1]} x {m[2]} x {m[3]} mm" if m else "", "s": s, "ch": {}, "ded": None,
                 "cost": cost.get(norm(code)), "tg": None, "img": img, "url": "https://decoflair.ro/" + cx.get("l", "")})
    by_code[code] = rows[-1]
for code in FORCE:  # codurile adăugate acum primesc și ele marcajul de listare obligatorie
    if code in by_code:
        by_code[code]["fx"] = 1
for code, fam in MOVE.items():
    if code in by_code:
        by_code[code]["fam"] = fam
        by_code[code]["q"] = next(q for f, q in FAMILY.values() if f == fam)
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

# Propunerea 2: codurile pe care le au lanțurile (Hornbach HN…, Brico Dépôt BD…, Dedeman sub codul de catalog)
# primesc un geamăn din aceeași familie, cu dimensiuni și clasă de preț apropiate, pe care lanțurile nu îl au.
# Prefix lanț + număr = profilul NMC cu același număr (BDA102 = NA102, HCL101 = NCL101). AD = eMAG, nu e lanț.
LANT_MAP = [("HNSE", "NSE", "Hornbach"), ("HNA", "NA", "Hornbach"), ("HNC", "NC", "Hornbach"), ("HNS", "NS", "Hornbach"),
            ("HCL", "NCL", "Hornbach"), ("BDCB", "NCB", "Brico Dépôt"), ("BDCL", "NCL", "Brico Dépôt"), ("BDA", "NA", "Brico Dépôt"),
            ("BDC", "NC", "Brico Dépôt"), ("BDS", "NS", "Brico Dépôt")]
TWIN = {"NCL106": "NCL113", "NCL107": "NCL114"}  # gemenii ceruți explicit pentru colțarele din lanțuri
in_lant = {}
for code, *_ in sales["r"]:
    c = norm(code)
    for a, b, name in LANT_MAP:
        if c.startswith(a) and c[len(a):len(a) + 1].isdigit():
            in_lant.setdefault(b + c[len(a):], set()).add(name)
            break
for r in rows:
    lc = sorted(in_lant.get(norm(r["c"]), set())) + (["Dedeman"] if r.get("ded") else [])
    if lc and r["z"] == "Exterior" and not r.get("use"):
        r["lc"] = lc


def asem(a, b):
    if not (a["w"] and b["w"] and a["d"] and b["d"] and a["p"] and b["p"]):
        return 9
    return abs(a["w"] - b["w"]) / a["w"] + 0.7 * abs(a["d"] - b["d"]) / a["d"] + 0.8 * abs(a["p"] - b["p"]) / a["p"]


luate = set()
fam_rows = {}
for r in rows:
    if r["z"] == "Exterior" and not r.get("use") and r["p"]:
        fam_rows.setdefault(r["fam"], []).append(r)
for r in sorted((r for r in rows if r.get("lc")), key=lambda r: -(r["s"][2] + r["s"][3])):
    by = {x["c"]: x for x in fam_rows.get(r["fam"], [])}
    if r["c"] in TWIN and TWIN[r["c"]] in by:
        best, sc = by[TWIN[r["c"]]], 0.0
    else:
        cand = [y for y in fam_rows.get(r["fam"], []) if not y.get("lc") and y["c"] not in luate and y["c"] != r["c"] and not y.get("fx")
                and not (y["s"][2] + y["s"][3] > 0 and y["rk"] <= y["q"])]  # nu luăm coduri care sunt deja în listă
        cand.sort(key=lambda y: (asem(r, y) - 0.15 * (y["s"][2] + y["s"][3] > 0), -(y["s"][2] + y["s"][3])))
        best = cand[0] if cand and asem(r, cand[0]) < 0.6 else None
        sc = asem(r, best) if best else None
    if best:
        luate.add(best["c"])
        r["alt"], r["alt_sc"] = best["k"], round(sc, 2)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "decizie.json").write_text(json.dumps({"rows": rows, "lant": sales["lant"]}, ensure_ascii=False, separators=(",", ":")))
(OUT / "decizie-poze.json").write_text(json.dumps(thumbs, separators=(",", ":")))
print(len(rows), "produse,", len(thumbs), "miniaturi →", OUT)
