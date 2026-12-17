#!/usr/bin/env python3
"""Aduce deciziile din foaia „Decizie decoflairhub.ro” (aplicația comună de listare) în repo, pentru Codex.

Claude citește baza aplicației comune (colecțiile decizii, decizie-kituri și documentul stare/decizie)
și o salvează ca JSON: {"decizii": [...], "kituri": {id: {...}}, "setari": {...}}.
Scriptul refă aceeași logică de recomandare ca pagina și scrie decizii.json
doar cu coduri, roluri și prețuri: fără vânzări, costuri sau date interne.

Utilizare: python3 decizie-listare/sincronizeaza.py <decizie.json> <baza.json> <decizii.json>
Aceeași logică de recomandare ca aplicatie-comuna/decizie.js: schimbările de reguli se fac în ambele.
"""
import json
import math
import sys
from datetime import date
from pathlib import Path

DATE, BAZA, OUT = (Path(a) for a in sys.argv[1:4])
P3 = "--p3" in sys.argv[4:]  # propunerea 3: lista din propunerea 2, cu prețurile de exterior aliniate la concurență (câmpul cc, din concurenta.py)
P2 = "--p2" in sys.argv[4:] or P3  # propunerea 2: codurile din lanțuri se înlocuiesc cu geamănul lor (câmpurile lc / alt din decizie.json)
rows = json.loads(DATE.read_text())["rows"]
baza = json.loads(BAZA.read_text()) if BAZA.exists() else {}
DEF = {"ved": 2, "diy": 0, "disc": 10, "kdisc": 12, "marj": 2, "cref": "min", "cprem": 0, "quota": {}}
SET = {**DEF, **baza.get("setari", {})}
SET["quota"] = {**baza.get("setari", {}).get("quota", {})}
DEC = {d["k"]: d for d in baza.get("decizii", []) if d.get("k")}
KITS = baza.get("kituri", {})
# produse adăugate din foaia „Propunere de verificat” (colecția decizie-noi): intră ca produse noi
MT = {"Exterior": "ADRo-Fix + ADRo-Kit A+B + ADRo-Quartz", "Interior": "Adefix + Adefix Plus"}
for nid, v in (baza.get("noi") or {}).items():
    if not v.get("c"):
        continue
    rows.append({"k": "nou-" + nid, "c": v["c"], "n": v.get("n") or "DF" + v["c"].replace(" ", ""), "nm": v.get("nm", ""), "z": v.get("z", "Exterior"),
                 "fam": v.get("fam", ""), "q": 0, "rk": 999, "sh": 0, "s": [0, 0, 0, 0], "nou": 1, "fx": 1, "ua": 1, "p": v.get("p"),
                 "mt": MT.get(v.get("z"), ""), "use": "", "nmc": 0, "ded": None, "cost": None, "tg": None,
                 "nota_adaugare": v.get("note", ""), "inlocuieste": v.get("inl", "")})
BY_K = {r["k"]: r for r in rows}
ROLES = {"vedeta": "Vedetă", "bs": "Best-seller", "gama": "În gamă", "nou": "Nou", "scoate": "Scoate"}


def p90(x):
    return round(math.floor(x + 0.1) - 0.1, 2) if x > 10 else round(x, 2)


def sales(r):
    return r["s"][2] + r["s"][3]


def quota(r):
    return SET["quota"].get(r["fam"], r["q"])


NFX, RK2 = {}, {}
for r in sorted(rows, key=lambda r: r["rk"]):
    f = r["z"] + r["fam"]
    if r.get("ua"):  # adăugate din foaie: nu ocupă locuri din cotă (la fel ca în pagină)
        continue
    if r.get("fx"):
        NFX[f] = NFX.get(f, 0) + 1
    else:
        RK2[r["k"]] = sum(1 for x in rows if x["z"] + x["fam"] == f and not x.get("fx") and x["rk"] <= r["rk"])


def rec(r):
    if r.get("nou"):
        return "nou"
    if r.get("use"):
        return "bs" if r.get("fx") or sales(r) > 0 else "scoate"
    if r.get("fx"):
        return "vedeta" if sales(r) > 0 and r["rk"] <= SET["ved"] else "bs"
    if sales(r) <= 0:
        return "scoate"
    if r["rk"] <= SET["ved"]:
        return "vedeta"
    return "bs" if RK2[r["k"]] <= quota(r) - NFX.get(r["z"] + r["fam"], 0) else "scoate"


def role1(r):
    return DEC.get(r["k"], {}).get("r") or rec(r)


ALTOF = {r["alt"]: r["k"] for r in rows if r.get("alt")}


def role(r):
    b = role1(r)
    if not P2 or r["z"] != "Exterior":
        return b
    if r.get("lc") and r.get("alt") in BY_K:
        return "scoate"
    src = BY_K.get(ALTOF.get(r["k"]))
    if src and role1(src) != "scoate":
        return "vedeta" if "vedeta" in (b, role1(src)) else (b if b != "scoate" else "bs")
    if r.get("lc") and b == "vedeta":
        return "bs"
    return b


def sub(k):
    r = BY_K.get(k)
    return r["alt"] if P2 and r and r.get("lc") and r.get("alt") in BY_K else k


def target(r):
    if not r["p"] or r["z"] != "Exterior" or role(r) != "vedeta":
        return r["p"]
    ref = [r["p"]]
    if r.get("ded"):
        ref.append(r["ded"][0] * (1 + SET["diy"] / 100))
    if r.get("tg") and r["tg"][0]:
        ref.append(r["tg"][0])
    floor = r["cost"] * 1.21 * SET["marj"] if r.get("cost") else r["p"] * 0.8
    t = p90(min(ref))
    return t if t >= floor else p90(floor + 5)


def align(r):
    """Propunerea 3: (preț, stare, reper). Stări: aliniat, prag (oprit la pragul de marjă), sub (suntem deja la sau sub piață), fara (fără reper)."""
    refs = [o for o in ((r.get("cc") or {}).get(x) for x in ("fh", "fp")) if o and o.get("eq") and o["sc"] <= 0.3]
    if r["z"] != "Exterior" or r.get("use") or not r["p"] or not refs:
        return r["p"], "fara", None
    eqs = [o["eq"] for o in refs]
    ref = min(eqs) if SET["cref"] == "min" else sum(eqs) / len(eqs)
    t = p90(ref * (1 + SET["cprem"] / 100) + 1)  # la nivelul lor, cu terminația ,90
    if t >= r["p"]:
        return r["p"], "sub", ref
    floor = r["cost"] * 1.21 * SET["marj"] if r.get("cost") else r["p"] * 0.8
    if t < floor:
        return min(r["p"], p90(floor + 5)), "prag", ref
    return t, "aliniat", ref


def disc(r):
    if r["z"] != "Interior" or r.get("nmc"):
        return 0  # Noël & Marquet: prețul de listă nu se modifică
    d = DEC.get(r["k"], {}).get("disc")
    return min(20, d if d is not None else (SET["disc"] if role(r) == "vedeta" else 0))


def price(r):
    if not r:
        return None
    if r["z"] == "Interior":
        return round(r["p"] * (1 - disc(r) / 100), 2) if r["p"] else None
    p = DEC.get(r["k"], {}).get("p")
    if P3:
        return p if p is not None else align(r)[0]
    if P2:
        return p if p is not None else r["p"]
    return p if p is not None else target(r)


listare = [r for r in rows if role(r) != "scoate"]
listare.sort(key=lambda r: (r["z"], r["fam"], r["rk"]))
MONTAJ = [("Adro-Fix1.5", "lipire"), ("ADRo-Kit A+B", "îmbinare"), ("Adro-Quartz1.5", "finisare")]
m = KITS.get("montaj", {})
m_full = sum(m.get("q", {}).get(k, 1) * (price(BY_K.get(k)) or 0) for k, _ in MONTAJ)
m_kit = p90(m_full * (1 - m.get("disc", 10) / 100))
kituri = []
for kid, k in sorted(KITS.items(), key=lambda kv: kv[1].get("t", 0)):
    a, s = BY_K.get(sub(k.get("a"))), BY_K.get(sub(k.get("s")))
    if kid == "montaj" or not a or not s:
        continue
    qa, qs, kd, cu = k.get("qa", 3), k.get("qs", 1), k.get("disc", SET["kdisc"]), k.get("m", True) is not False
    full = qa * (price(a) or 0) + qs * (price(s) or 0)
    kituri.append({"ancadrament": a["n"], "ancadrament_vechi": a["c"], "solbanc": s["n"], "solbanc_vechi": s["c"],
                   "buc_ancadrament": qa, "buc_solbanc": qs, "reducere_procent": kd, "cu_kit_montaj": cu,
                   "pret_intreg": round(full + (m_full if cu else 0), 2),
                   "pret_kit": p90(full * (1 - kd / 100) + (m_kit if cu else 0))})

out = {
    "sursa": "Foaia „Decizie decoflairhub.ro” din aplicația comună de listare (privată); regenerat de sincronizeaza.py",
    "actualizat": date.today().isoformat(),
    "reguli": {"vedete_pe_familie": SET["ved"], "vedete_fata_de_dedeman_procent": SET["diy"],
               "discount_vedete_interior": SET["disc"], "reducere_kit_implicita": SET["kdisc"],
               "cote_modificate": SET["quota"]},
    "rezumat": {"listate": len(listare), "exterior": sum(r["z"] == "Exterior" for r in listare),
                "interior": sum(r["z"] == "Interior" for r in listare),
                "vedete": sum(role(r) == "vedeta" for r in listare), "kituri": len(kituri),
                "alegeri_manuale": len(DEC)},
    "listare": [{"zona": r["z"], "familie": r["fam"], "cod_nou": r["n"], "cod_vechi": r["c"], "denumire": r["h1"] or r["nm"],
                 "rol": ROLES[role(r)], "pret_final": price(r), "pret_nivel_sau_lista": r["p"],
                 "discount_procent": disc(r), "montaj": r.get("mt") or r.get("use") or "",
                 "noel_marquet": bool(r.get("nmc")), "produs_nou": bool(r.get("nou")),
                 "nota_pret": r.get("calc") or "", "ales_manual": r["k"] in DEC,
                 "nota": DEC.get(r["k"], {}).get("note", "") or r.get("nota_adaugare", ""),
                 "inlocuieste": r.get("inlocuieste", "") or (BY_K[ALTOF[r["k"]]]["c"] if P2 and r["k"] in ALTOF else ""),
                 "la_lanturi": r.get("lc", [])} for r in listare],
    "scoase": sorted(r["n"] for r in rows if role(r) == "scoate"),
    "kit_montaj_exterior": {"componente": [{"cod": k, "rol": u, "buc": m.get("q", {}).get(k, 1), "pret": price(BY_K.get(k))} for k, u in MONTAJ],
                            "reducere_procent": m.get("disc", 10), "pret_intreg": round(m_full, 2), "pret_kit": m_kit,
                            "regula": "doar pentru exterior; ADRo-EPS doar baghete LX (Dynamic); interior N&M: Adefix + Adefix Plus"},
    "kituri_fereastra": kituri,
}
if P2:
    out["sursa"] = "Propunerea 2 (fără codurile din lanțuri) din aplicația comună de listare; regenerat de sincronizeaza.py --p2"
    out["inlocuiri"] = [{"scos": r["c"], "la_lanturi": r["lc"], "inlocuit_cu": BY_K[r["alt"]]["c"], "cod_nou": BY_K[r["alt"]]["n"],
                         "dimensiuni": [f"{r['w']}x{r['d']}", f"{BY_K[r['alt']]['w']}x{BY_K[r['alt']]['d']}"], "pret": price(BY_K[r["alt"]])}
                        for r in rows if r.get("lc") and r.get("alt") in BY_K and role1(r) != "scoate" and not r.get("use")]
    if P3:
        out["sursa"] = "Propunerea 3 (lista din propunerea 2, prețuri de exterior aliniate la Freshouse / Fabrica de Profile); regenerat de sincronizeaza.py --p3"
        out["reguli"]["aliniere"] = {"reper": "cel mai ieftin similar" if SET["cref"] == "min" else "media celor doi", "prima_procent": SET["cprem"],
                                     "regula": "prețul coboară la reper (terminația ,90), nu urcă și nu coboară sub pragul de marjă"}
        out["aliniere"] = []
        for r in listare:
            pr, st, ref = align(r)
            if st != "fara":
                out["aliniere"].append({"cod": r["c"], "cod_nou": r["n"], "familie": r["fam"], "pret_p2": r["p"], "pret_p3": price(r),
                                        "reper_concurenta": round(ref, 2), "stare": st,
                                        "freshouse": (r["cc"].get("fh") or {}).get("c"), "fabrica_de_profile": (r["cc"].get("fp") or {}).get("c")})
    out["raman_fara_geaman"] = [{"cod": r["c"], "la_lanturi": r["lc"]} for r in listare if r.get("lc")]
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print(f"{len(listare)} listate, {len(out['scoase'])} scoase, {len(kituri)} kituri, {len(DEC)} alegeri manuale → {OUT}")
