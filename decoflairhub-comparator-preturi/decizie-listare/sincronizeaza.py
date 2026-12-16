#!/usr/bin/env python3
"""Aduce deciziile din aplicația „Decizie listare decoflairhub.ro” în repo, pentru Codex.

Claude citește baza aplicației (colecțiile decizii, kituri și documentul setari/app)
și o salvează ca JSON: {"decizii": [...], "kituri": {id: {...}}, "setari": {...}}.
Scriptul refă aceeași logică de recomandare ca pagina și scrie decizii.json
doar cu coduri, roluri și prețuri: fără vânzări, costuri sau date interne.

Utilizare: python3 decizie-listare/sincronizeaza.py <date.json> <baza.json> <decizii.json>
"""
import json
import math
import sys
from datetime import date
from pathlib import Path

DATE, BAZA, OUT = (Path(a) for a in sys.argv[1:4])
rows = json.loads(DATE.read_text())["rows"]
baza = json.loads(BAZA.read_text()) if BAZA.exists() else {}
DEF = {"ved": 2, "diy": 0, "disc": 10, "kdisc": 12, "marj": 2, "quota": {}}
SET = {**DEF, **baza.get("setari", {})}
SET["quota"] = {**baza.get("setari", {}).get("quota", {})}
DEC = {d["k"]: d for d in baza.get("decizii", []) if d.get("k")}
KITS = baza.get("kituri", {})
BY_K = {r["k"]: r for r in rows}
ROLES = {"vedeta": "Vedetă", "bs": "Best-seller", "gama": "În gamă", "nou": "Nou", "scoate": "Scoate"}


def p90(x):
    return round(math.floor(x + 0.1) - 0.1, 2) if x > 10 else round(x, 2)


def sales(r):
    return r["s"][2] + r["s"][3]


def quota(r):
    return SET["quota"].get(r["fam"], r["q"])


def rec(r):
    if sales(r) <= 0:
        return "scoate"
    if r["rk"] <= SET["ved"]:
        return "vedeta"
    return "bs" if r["rk"] <= quota(r) else "scoate"


def role(r):
    return DEC.get(r["k"], {}).get("r") or rec(r)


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


def disc(r):
    if r["z"] != "Interior":
        return 0
    d = DEC.get(r["k"], {}).get("disc")
    return min(20, d if d is not None else (SET["disc"] if role(r) == "vedeta" else 0))


def price(r):
    if r["z"] == "Interior":
        return round(r["p"] * (1 - disc(r) / 100), 2) if r["p"] else None
    p = DEC.get(r["k"], {}).get("p")
    return p if p is not None else target(r)


listare = [r for r in rows if role(r) != "scoate"]
listare.sort(key=lambda r: (r["z"], r["fam"], r["rk"]))
kituri = []
for k in sorted(KITS.values(), key=lambda k: k.get("t", 0)):
    a, s = BY_K.get(k.get("a")), BY_K.get(k.get("s"))
    if not a or not s:
        continue
    qa, qs, kd = k.get("qa", 3), k.get("qs", 1), k.get("disc", SET["kdisc"])
    full = qa * (price(a) or 0) + qs * (price(s) or 0)
    kituri.append({"ancadrament": a["n"], "ancadrament_vechi": a["c"], "solbanc": s["n"], "solbanc_vechi": s["c"],
                   "buc_ancadrament": qa, "buc_solbanc": qs, "reducere_procent": kd,
                   "pret_intreg": round(full, 2), "pret_kit": p90(full * (1 - kd / 100))})

out = {
    "sursa": "Aplicația „Decizie listare decoflairhub.ro” (artifact privat); regenerat de sincronizeaza.py",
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
                 "discount_procent": disc(r), "ales_manual": r["k"] in DEC,
                 "nota": DEC.get(r["k"], {}).get("note", "")} for r in listare],
    "scoase": sorted(r["n"] for r in rows if role(r) == "scoate"),
    "kituri": kituri,
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
print(f"{len(listare)} listate, {len(out['scoase'])} scoase, {len(kituri)} kituri, {len(DEC)} alegeri manuale → {OUT}")
