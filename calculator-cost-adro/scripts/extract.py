"""Extrage datele calculatorului din macheta Excel ADRO.

Utilizare:
    python3 -I scripts/extract.py CALE/MACHETA_CALCUL_PRETURI_ADRO_2026.xlsx [CALE/Retete_si_grupe_ADRO_2025_2026.xlsx]

Al doilea fișier (opțional) adaugă dimensiunile, metoda, rețeta (R1–R11), buc/cutie, grupa
și cantitățile 2026 până la 14.12 pentru fiecare produs.

Scrie în date-interne/ (folder ignorat de git):
    produse.json    rețete, clasificare, vânzări 2025 și ian–mai 2026, prețuri pe lanțuri
    parametri.json  prețuri materii prime, manoperă pe kg rășină, baze de alocare, structura costurilor
"""
import json
import os
import re
import sys

import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "date-interne")


def num(x):
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, str):
        s = x.strip().replace(",", ".").rstrip(".")
        try:
            return float(s)
        except ValueError:
            return None
    return None


def s(x):
    return "" if x is None else str(x).strip()


def norm_poly(x):
    x = s(x).upper().replace(" ", "")
    return x if x in ("POLIA120", "POLIA100", "POLIA150", "POLIA200", "POLIEXTR") else ""


def norm_res(x):
    x = s(x).upper()
    return {"RASINAP": "P", "RASINANMC": "NMC"}.get(x, "")


def extract_products(wv):
    P = {}

    def get(code):
        k = s(code).upper()
        if k not in P:
            P[k] = {"c": s(code)}
        return P[k]

    # 1. RETETE PRODUCTIE: consumuri pe bucată (norma de producție)
    for r in wv["RETETE PRODUCTIE"].iter_rows(min_row=2, values_only=True):
        if not r[0]:
            continue
        k = s(r[0]).upper()
        if k in P and "mc" in P[k]:
            continue
        o = get(r[0])
        o["d"] = s(r[1])
        o["pt"] = norm_poly(r[4])
        o["mc"] = num(r[7]) or 0
        o["rt"] = norm_res(r[13])
        o["kr"] = num(r[14]) or 0
        cb = num(r[11])
        if cb:
            o["cb"] = cb
            o["ct"] = s(r[10]) or "CUTIIANCADRAMENTE"
        if s(r[8]):
            o["ad"] = s(r[8])
        g = num(r[9])
        if g:
            o["gr"] = g
        if isinstance(r[15], (int, float)):
            o["_kb"] = r[15]  # kg/buc din rețetă (poli + rășină), folosit doar pentru baza de alocare

    # 2. clasificare produse: tip rețetă, categorie, dimensiuni, canal
    for r in wv["clasificare produse"].iter_rows(min_row=2, values_only=True):
        if not r[3]:
            continue
        o = get(r[3])
        if r[0]:
            o["tr"] = int(s(r[0]).replace("RETETA", ""))
        if s(r[2]):
            o["sc"] = s(r[2])
        if s(r[9]):
            o["sd"] = s(r[9])
        if all(isinstance(r[i], (int, float)) for i in (5, 6, 7)):
            o["dim"] = [r[5], r[6], r[7]]
        if s(r[8]):
            o["ch"] = s(r[8])
        if s(r[10]):
            o["st"] = s(r[10])
        if not o.get("pt") and norm_poly(r[14]):
            o["pt"] = norm_poly(r[14])
        if not o.get("rt") and norm_res(r[17]):
            o["rt"] = norm_res(r[17])

    # 3. REEVALUARE PRET: vânzări 2025, cost materiale înregistrat, prețuri pe lanțuri
    for r in wv["REEVALUARE PRET 2025vs2026april"].iter_rows(min_row=2, values_only=True):
        g = r[6]
        if not g or not isinstance(r[16], (int, float)):
            continue
        o = get(g)
        o["q25"] = r[16]
        o["v25"] = num(r[17]) or 0
        if num(r[22]):
            o["w25"] = round(num(r[22]), 4)
        for key, idx in (("pDD", 34), ("pHB", 44), ("pAX", 50), ("rDD", 37)):
            v = num(r[idx])
            if v:
                o[key] = v
        if s(r[3]) and "sd" not in o:
            o["sd"] = s(r[3])
        if s(r[4]):
            o["tp"] = s(r[4])
        if s(r[5]) and "sc" not in o:
            o["sc"] = s(r[5])
        if "dim" not in o and all(isinstance(r[i], (int, float)) for i in (8, 9, 10)):
            o["dim"] = [r[8], r[9], r[10]]
        if s(r[13]) and "st" not in o:
            o["st"] = s(r[13])
        if s(r[11]) and "ch" not in o:
            o["ch"] = s(r[11])

    # 4. vânzări ianuarie–mai 2026
    for r in wv["analiza vz adro ian mai 2026"].iter_rows(min_row=2, values_only=True):
        code = r[31]
        if not code or not isinstance(r[32], (int, float)):
            continue
        o = P.get(s(code).upper())
        if o is not None:
            o["q26"] = r[32]
            o["v26"] = num(r[33]) or 0

    for o in P.values():
        for k, v in list(o.items()):
            if isinstance(v, float):
                o[k] = round(v, 5)
            if v in ("", None):
                del o[k]
    return sorted(P.values(), key=lambda o: (-(o.get("q25") or 0) - (o.get("q26") or 0) * 2.4, o["c"]))


def sold_kg(products, qty_key, val_key, profile_sales):
    """Kilograme vândute estimate: rețeta (kg/buc) × cantitate, scalat la totalul vânzărilor de profile."""
    kg = val = 0.0
    for p in products:
        q = p.get(qty_key)
        if q and "_kb" in p:
            kg += q * p["_kb"]
            val += p.get(val_key, 0)
    return round(kg * profile_sales / val) if val else 0


RET_MAP = {"R1": "R1", "R1 (XPS)": "X", "R2": "R2", "R5": "R5", "R7": "R7", "R8": "R8", "R9": "R9", "R10": "R10", "R11": "R11"}


def merge_recipes(products, path):
    """Adaugă datele din „Retete si grupe” la produse. Întoarce lista de verificări."""
    wv = openpyxl.load_workbook(path, data_only=True)
    ws = wv["Produse și rețete"]
    head = [c.value for c in ws[5]]
    by = {p["c"].upper(): p for p in products}
    for r in ws.iter_rows(min_row=6, values_only=True):
        if not r[0]:
            continue
        d = dict(zip(head, r))
        k = s(d["Cod"]).upper()
        o = by.get(k)
        if o is None:
            o = {"c": s(d["Cod"]), "nou": 1}
            by[k] = o
            products.append(o)
        if s(d["Denumire"]) and not o.get("d"):
            o["d"] = s(d["Denumire"])
        if s(d["Sortiment"]) and not o.get("sd"):
            o["sd"] = s(d["Sortiment"])
        f = {}
        for key, col in (("H", "H mm"), ("G", "G mm"), ("L", "L mm"), ("D", "Ø mm"), ("W", "W mm"), ("R", "R mm")):
            v = num(d[col])
            if v:
                f[key] = v
        ret = RET_MAP.get(s(d["Rețeta"]))
        tip = s(d["Tip produs"])
        if ret:
            # setul de colț are rășina după R9 chiar dacă e notat R1 (vezi NS102CFC)
            if tip == "Set colț":
                ret = "R9"
            f["t"] = ret
        if f:
            o["f"] = f
        if tip:
            o["tpn"] = tip
        me = {"mașină": "NMC", "pistol": "P"}.get(s(d["Metodă"]))
        if me:
            o["me"] = me
        ptf = s(d["Tip polistiren"]).upper().replace(" ", "")
        if ptf in ("POLIA120", "POLIA100", "POLIA150", "POLIA200", "POLIEXTR"):
            o["ptf"] = ptf
        elif ptf:
            o["ptbad"] = s(d["Tip polistiren"])
        bpc = num(d["Buc/cutie"])
        if bpc:
            o["bpc"] = bpc
        if s(d["Tip cutie"]):
            o["ctf"] = s(d["Tip cutie"])
        q25 = num(d["Cant. 2025"])
        if q25 is not None and (o.get("q25") is None or o.get("q25", 0) < 0):
            o["q25"] = q25
        q26 = num(d["Cant. 2026 (până la 14.12)"])
        if q26:
            o["q26f"] = q26
        g = s(d["GRUPA"])
        if g and not g.startswith("fără"):
            o["grp"] = g
        if s(d["Observații"]):
            o["obs"] = s(d["Observații"])
    for o in products:
        for k2, v in list(o.items()):
            if isinstance(v, float):
                o[k2] = round(v, 5)


def extract_params(wv, wb, products):
    c = wv["concluzii mai 2026"]
    r = wv["cost rasini si adezivi"]
    # prețurile din formulele foii „clasificare produse” (P2: polistiren, S2: rășină)
    fp = wb["clasificare produse"]["P2"].value
    fr = wb["clasificare produse"]["S2"].value
    poly = {k.upper(): float(v) for k, v in re.findall(r'"(polia\d+|poliEXTR)",N2\*([\d.]+)', fp, re.I)}
    res = {k: float(v) for k, v in re.findall(r'"(RASINANMC|RASINAP)",Q2\*([\d.]+)', fr)}
    names = {"POLIA120": ("EPS A120", 20), "POLIA100": ("EPS A100", 17), "POLIA150": ("EPS A150", 23),
             "POLIA200": ("EPS A200", 30), "POLIEXTR": ("Polistiren extrudat", 32)}
    sales25, sales26 = c["J4"].value, c["D4"].value
    defaults = {
        "poly": {k: {"p": poly.get(k, 0), "dens": names[k][1], "n": names[k][0]} for k in names},
        "res": {
            "NMC": {"p": res.get("RASINANMC", 0), "lab": r["F18"].value, "n": "Rășină NMC (mașină de tras)"},
            "P": {"p": res.get("RASINAP", 0), "lab": r["F19"].value, "n": "Rășină P (pistol)"},
        },
        "liq": 0.65, "cutie": 0, "adeziv": 0, "blocMc": 2.4, "mpAdj": 0,
        "period": "2027", "driver": "kg",
        "pools": {
            "2025": {"n": "2025 (an complet)", "sal": c["K8"].value, "labRes": c["K9"].value, "labAd": c["K10"].value,
                     "indTot": c["K12"].value, "adShare": c["L5"].value, "mp": c["K4"].value, "sales": sales25,
                     "kg": sold_kg(products, "q25", "v25", sales25), "months": 12},
            "2026": {"n": "Ianuarie–mai 2026", "sal": c["E8"].value, "labRes": c["E9"].value, "labAd": c["E10"].value,
                     "indTot": c["E12"].value, "adShare": c["F5"].value, "mp": c["E4"].value, "sales": sales26,
                     "kg": sold_kg(products, "q26", "v26", sales26), "months": 5},
        },
        "sc26": {"on": True, "lab": 0.10, "ind": 0.0, "ts": 0.15, "ti": 0.30},
        "src": "norma",
        "cal": {k: {"p": 1, "r": 1} for k in ("R1", "R2", "R5", "R7", "R8", "R9", "R10", "R11")},
        "cutiiTip": {"CUTIE MICĂ": 0, "CUTIE MARE": 0, "CUTIE ADRO NMC": 0},
        "grpSrc": "mixt",
        "price": {"ac": 0.20, "infl": 0.10, "dd": 0.07, "hb": 0.15, "ax": 0.21},
        "assets": [], "assetsIncl": False,
    }
    # Buget 2027: pornește de la anul complet 2025; se înlocuiește cu cifrele 2026 complete când există
    defaults["pools"]["2027"] = dict(defaults["pools"]["2025"], n="Buget 2027 (bază: anul 2025)")
    analiza = {
        "2025": {"n": "2025 · an complet", "sales": sales25, "mp": c["K4"].value, "lab": c["K11"].value, "ind": c["K15"].value},
        "2026": {"n": "Ianuarie–mai 2026", "sales": sales26, "mp": c["E4"].value, "lab": c["E11"].value, "ind": c["E15"].value},
    }
    return {"defaults": defaults, "analiza": analiza}


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    path = sys.argv[1]
    wb = openpyxl.load_workbook(path)
    wv = openpyxl.load_workbook(path, data_only=True)
    products = extract_products(wv)
    if len(sys.argv) == 3:
        merge_recipes(products, sys.argv[2])
    params = extract_params(wv, wb, products)
    for p in products:
        p.pop("_kb", None)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "produse.json"), "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(OUT, "parametri.json"), "w", encoding="utf-8") as f:
        json.dump(params, f, ensure_ascii=False, indent=1)
    print(f"{len(products)} produse; kg 2025={params['defaults']['pools']['2025']['kg']}, "
          f"kg 2026={params['defaults']['pools']['2026']['kg']}")


if __name__ == "__main__":
    main()
