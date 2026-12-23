#!/usr/bin/env python3
"""Construiește configuratorul de chenare decorative pentru decoflairhub.ro.

    python3 decoflairhub-configurator-chenare/build.py

Citește prețurile și dimensiunile din exportul public decoflair.ro
(`decoflair-export-migrare/produse/produse-complet.csv`), consumul de adeziv
din `decoflairhub-demo/consum-interior.json` și randările din
`imagini/compozitii/`. Scrie `date/produse.json` și `dist/` (index.html +
imagini), gata de copiat pe site sau în demo la `configuratoare/compozitie-perete/`.
"""
import base64
import csv
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
EXPORT = REPO / "decoflair-export-migrare/produse/produse-complet.csv"
CONSUM = REPO / "decoflairhub-demo/consum-interior.json"
DIST = HERE / "dist"

# Rolul fiecărui profil în compoziție și stilurile în care îl recomandăm.
# rama = conturul chenarului, interior = chenarul subțire de dublare, brau = brâul orizontal.
PROFILE = {
    "WL7": (["rama", "interior"], ["modern"], "Bagheta cea mai fină, pentru pereți mici și dublări."),
    "SP2": (["rama", "interior"], ["clasic"], "Relief clasic fin, are colțare ornamentale SP2-4."),
    "SP1": (["rama", "interior"], ["clasic", "premium"], "Profil clasic subțire, pentru dublări elegante."),
    "SP3": (["rama"], ["clasic"], "Profil clasic cu colțare ornamentale SP3-3."),
    "WD5": (["rama", "interior"], ["modern", "premium"], "Linie dreaptă și discretă, potrivită interioarelor moderne."),
    "WL3": (["rama"], ["modern", "premium"], "Profil mediu, echilibrat pentru majoritatea pereților."),
    "WL1": (["rama"], ["premium", "clasic"], "Relief rotunjit, frumos vopsit în culoarea peretelui."),
    "WO1": (["rama"], ["clasic"], "Profil cu ove, pentru boiserie clasică."),
    "Z10": (["rama"], ["clasic"], "Profil clasic cu mai multe niveluri."),
    "WL2": (["rama"], ["premium"], "Profil plin, pentru pereți lungi."),
    "FL10": (["rama", "brau"], ["modern"], "Bandă plată, pentru compoziții minimaliste."),
    "W1": (["rama", "brau"], ["clasic", "premium"], "Profil lat, pentru pereți mari și tavane înalte."),
    "WD4": (["rama", "brau"], ["modern", "premium"], "Profil lat cu linii curate, pentru pereți mari."),
    "WD1": (["brau", "rama"], ["modern", "premium"], "Brâu lat cu relief geometric."),
    "WD2": (["brau"], ["modern"], "Brâu cu canelură, pentru lambriu modern."),
    "WL5": (["brau"], ["premium", "clasic"], "Brâu generos, separă lambriul de partea de sus."),
    "Z13": (["brau"], ["clasic"], "Brâu clasic profilat, pentru boiserie."),
}
COLTARE = {"SP2": "SP2-4", "SP3": "SP3-3"}
ADEZIVI = {"lipire": "Adefix", "imbinare": "Adefix+"}

# Randările Codex se pun în imagini/compozitii/<cheie>.webp (vezi PROMPTURI-CODEX.md).
INSPIRATIE = {
    "serie": ("hol-serie-verticala", "Hol cu chenare verticale egale, vopsite în culoarea peretelui"),
    "central": ("living-central-laterale", "Living cu un chenar central lat și chenare laterale"),
    "registru": ("lambriu-brau-verde", "Boiserie cu chenare sus și jos, despărțite de brâu"),
    "lambriu": ("usa-chenare", "Lambriu cu casete joase și brâu, perete liber deasupra"),
    "mobilier": ("living-chenar-canapea", "Chenar lat centrat pe canapea"),
    "dormitor": ("dormitor-central-laterale", "Dormitor cu chenar pe pat și chenare laterale"),
    "doua": ("doua-chenare-lungi", "Două chenare lungi pe un perete îngust"),
    "colorat": ("perete-albastru-chenare", "Chenare în aceeași culoare intensă cu peretele"),
    "pat": ("dormitor-chenar-pat", "Chenar lat deasupra patului"),
}


def price(row):
    special = row["pret_special_cu_tva"]
    return round(float(special or row["pret_cu_tva"]), 2)


def main():
    rows = {r["cod_produs"]: r for r in csv.DictReader(EXPORT.open(encoding="utf-8-sig"))}
    consum = json.loads(CONSUM.read_text())
    products = {}
    for code, (roles, styles, note) in PROFILE.items():
        r = rows[code]
        c = consum.get(r["product_id"], {})
        products[code] = {
            "code": code,
            "name": r["nume"],
            "brand": r["atr: Brand"] or ("ARSTYL" if code.startswith(("SP", "Z")) else "WALLSTYL"),
            "price": price(r),
            "face": int(float(r["atr: Înălțime (mm)"])),
            "depth": int(float(r["atr: Lățime (mm)"] or 0)),
            "bar": int(float(r["atr: Lungime (mm)"])) / 1000,
            "url": r["url_vechi"],
            "img": f"imagini/produse/{code.lower()}.webp",
            "stock": r["in_stoc"] == "DA",
            "roles": roles,
            "styles": styles,
            "note": note,
            "glue": c.get("perUnit", 0.142),
            "jointGlue": c.get("joint", "ADEFIX®"),
            "joint": c.get("jointPerUnit", 1 / 130),
            "corner": COLTARE.get(code),
        }
    extras = {}
    for code in list(COLTARE.values()) + list(ADEZIVI.values()):
        r = rows[code]
        extras[code] = {"code": code, "name": r["nume"], "price": price(r), "url": r["url_vechi"],
                        "img": f"imagini/produse/{code.lower().replace('+', '-plus')}.webp",
                        "stock": r["in_stoc"] == "DA",
                        "leg": int(float(r["atr: Lungime (mm)"] or 80)) / 1000}
    renders = sorted(p.stem for p in (HERE / "imagini/compozitii").glob("*.webp"))
    data = {
        "source": "Prețuri decoflair.ro cu TVA, export public din 9 decembrie 2026",
        "products": products,
        "extras": extras,
        "inspiration": {k: {"img": f"imagini/inspiratie/{f}.webp", "alt": a} for k, (f, a) in INSPIRATIE.items()},
        "renders": renders,
    }
    (HERE / "date").mkdir(exist_ok=True)
    (HERE / "date/produse.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")

    template = (HERE / "src/index.html").read_text(encoding="utf-8")
    css = (HERE / "src/configurator.css").read_text(encoding="utf-8")
    js = (HERE / "src/configurator.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    page = (template.replace("/*CSS*/", css)
            .replace("/*DATA*/", f"window.DF_DATA = {payload};")
            .replace("/*JS*/", js))
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    (DIST / "index.html").write_text(page, encoding="utf-8")
    shutil.copytree(HERE / "imagini", DIST / "imagini")
    print(f"{len(products)} profile, {len(renders)} randări → {DIST / 'index.html'}")

    # Varianta într-un singur fișier: imaginile intră ca data URI, pagina se deschide oriunde.
    def inline(path):
        return "data:image/webp;base64," + base64.b64encode((HERE / path).read_bytes()).decode()
    single = json.loads(json.dumps(data))
    for group in (single["products"], single["extras"], single["inspiration"]):
        for item in group.values():
            item["img"] = inline(item["img"])
    single["renderData"] = {key: inline(f"imagini/compozitii/{key}.webp") for key in renders}
    payload = json.dumps(single, ensure_ascii=False).replace("<", "\\u003c")
    page = (template.replace("/*CSS*/", css)
            .replace("/*DATA*/", f"window.DF_DATA = {payload};")
            .replace("/*JS*/", js))
    out = HERE / "livrare/configurator-chenare-complet.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"Fișier unic: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
