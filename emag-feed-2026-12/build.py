#!/usr/bin/env python3
"""Feed special de listare eMAG — coduri noi DF, imagini noi, prețuri live decoflair.ro.

Rulare (din rădăcina repo-ului):
    python3 emag-feed-2026-12/build.py            # preia prețurile live de pe decoflair.ro
    python3 emag-feed-2026-12/build.py --offline  # folosește prețurile din exportul de catalog

Scrie în emag-feed-2026-12/out/:
    feed-emag.tsv   – rânduri separate prin TAB, se lipesc direct în șablonul Excel eMAG
    feed-emag.xlsx  – aceleași date, o foaie
    feed-emag.html  – previzualizare cu poze și butoane „Copiază”
"""
import csv, html, json, re, sys, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent / "out"
SEO = json.load(open(ROOT / "decoflairhub-comparator-preturi/seo/seo.json", encoding="utf-8"))
CAT = {x["c"]: x for x in json.load(open(ROOT / "nmc-calculator-oferta/data/catalog-decoflair.json", encoding="utf-8"))}
NM = json.load(open(ROOT / "noel-marquet/produse-noel-marquet.json", encoding="utf-8"))
LIST = {r["cod_vechi"]: r for r in csv.DictReader(open(
    ROOT / "decoflairhub-comparator-preturi/propunere-listare/listare-decoflairhub.csv", encoding="utf-8-sig"))}
TVA = 0.21

# (grupa, cod vechi în SEO/catalog, cod de pe decoflair.ro după care se ia prețul, notă)
# Codurile care nu sunt pe decoflair.ro iau prețul celui mai asemănător produs de pe site.
SELECTIE = [
    ("Exterior · Ancadramente", "NA147", "NA147", "vedetă"),
    ("Exterior · Ancadramente", "NA175", "NA175", "vedetă"),
    ("Exterior · Ancadramente", "NA108", "NA108", "vedetă clasa A"),
    ("Exterior · Ancadramente", "NA211", "NA211", "vedetă clasa A"),
    ("Exterior · Ancadramente", "NA129", "NA129", "vedetă clasa A"),
    ("Exterior · Termosistem", "Sidding Panel 3 - 4cm", "Sidding Panel 3 - 4cm", ""),
    ("Exterior · Termosistem", "Fuga panel 1- 4 cm", "Fuga panel 1- 4 cm", ""),
    ("Exterior · Vedete", "NC158", "NC158", "vedetă"),
    ("Exterior · Vedete", "NC164", "NC164", "vedetă"),
    ("Exterior · Vedete", "NS117", "NS117", "vedetă (solbanc kit tablou)"),
    ("Interior · Iluminat LED", "IL10", "IL10", ""),
    ("Interior · Iluminat LED", "IL11", "IL11", ""),
    ("Interior · Iluminat LED", "IL12", "IL12", ""),
    ("Interior · Iluminat LED", "IL10 BLACK", "IL10", "nu e pe decoflair.ro: preț IL10 (aceeași secțiune)"),
    ("Interior · Iluminat LED", "IL11 BLACK", "IL11", "nu e pe decoflair.ro: preț IL11 (aceeași secțiune)"),
    ("Interior · Iluminat LED", "IL3", "IL3", ""),
    ("Interior · Iluminat LED", "IL4", "IL4", ""),
    ("Interior · Brâuri", "WL11", "WL1", "nu e pe decoflair.ro: preț WL1/WL2 (49×15 între 38×18 și 40×20)"),
    ("Interior · Brâuri", "WL12", "WL7", "nu e pe decoflair.ro: preț WL7 (25×13, cel mai apropiat)"),
    ("Interior · Brâuri", "WD5", "WD5", ""),
    ("Interior · Plinte", "FL12", "FL12", ""),
    ("Interior · Plinte", "FL13", "FL13", ""),
    ("Interior · Plinte", "FL1", "FL1", ""),
    ("Interior · Plinte", "FB2", "FB2", ""),
    ("Interior · Plinte", "FD2", "FD2", ""),
    ("Interior · Plinte", "FL9", "FL9", ""),
    ("Interior · Cornișe", "WT5", "WT5", ""),
    ("Interior · Cornișe", "WT10", "WT10", ""),
    ("Interior · Cornișe", "GL", "GL", ""),
    ("Interior · Cornișe", "GP", "GP", ""),
    ("Interior · Cornișe", "Z1220", "Z1220", ""),
    ("Interior · Cornișe", "Z17", "Z17", ""),
]

# Categorii eMAG propuse — se confirmă la încărcare în selectorul de categorii eMAG.
CAT_EMAG = {
    "Exterior · Ancadramente": "Profile decorative exterior",
    "Exterior · Termosistem": "Termosisteme / panouri decorative fatada",
    "Exterior · Vedete": "Profile decorative exterior",
    "Interior · Iluminat LED": "Profile decorative interior (banda LED)",
    "Interior · Brâuri": "Profile decorative interior",
    "Interior · Plinte": "Plinte",
    "Interior · Cornișe": "Cornise decorative",
}

# Secțiuni din descrierea SEO care nu au loc pe eMAG (trimiteri la magazin / alte produse).
SCOT = ("Din același proiect", "Adezivi și unelte recomandate", "Sistem complet", "Cu ce produse se folosește",
        "Produse asemănătoare", "Cumpărate împreună", "Se combină bine cu", "Sistemul",
        "Completează-l cu", "Profile care se potrivesc", "Deco&Flair Hub")  # ultimul: promovarea magazinului

# Variantele BLACK vin cu finisaj negru semimat din fabrică (fișa NOËL & MARQUET), nu doar preamorsate.
BLACK_FIX = [
    ("fața profilului e deja amorsată", "fața profilului are din fabrică un finisaj negru semimat"),
    ("<td>preamorsat, gata de vopsit</td>", "<td>negru semimat, gata de montat</td>"),
    ("<td>Da, cu vopsea pe bază de apă</td>", "<td>Nu este necesar; se poate revopsi cu vopsea pe bază de apă</td>"),
    ("Profilul este preamorsat: după ce adezivul s-a uscat, îl vopsești direct cu vopsea pe bază de apă.",
     "Profilul are finisaj negru semimat din fabrică: nu trebuie vopsit."),
    ("Da. Profilul vine preamorsat din fabrică; se vopsește cu vopsea pe bază de apă, după uscarea adezivului.",
     "Nu este nevoie: are finisaj negru semimat din fabrică. Dacă vrei altă culoare, se poate revopsi cu vopsea pe bază de apă."),
]


def seo_entry(cod):
    for x in SEO:
        if x["c"] == cod:
            return x
    return None


def slugify(s):
    s = s.lower()
    for a, b in zip("ăâîșşțţ", "aaissstt"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def resolve(t):
    t = re.sub(r"⟪(\d+)⟫", lambda m: slugify(SEO[int(m.group(1))]["cd"]), t)
    t = re.sub(r"⟦(\d+)⟧", lambda m: SEO[int(m.group(1))]["cd"], t)
    return t.replace("{B}", "")


def emag_html(d, black=False):
    d = resolve(d)
    if black:
        for a, b in BLACK_FIX:
            d = d.replace(a, b)
    parts = re.split(r"(?=<h2>)", d)
    keep = [p for p in parts if not any(k in p[:p.find("</h2>")] for k in SCOT if p.startswith("<h2>"))]
    d = "".join(keep)
    d = re.sub(r"<a\b[^>]*>(.*?)</a>", r"\1", d, flags=re.S)           # eMAG nu acceptă linkuri
    d = re.sub(r"<tr><th>(Comercializat de|Cod produs magazin)</th><td>.*?</td></tr>", "", d)
    d = re.sub(r"\s*\(distribuitor\)", "", d)
    d = re.sub(r"[\t\r\n]+", " ", d)
    return d.strip()


def black_from(base, cod):
    """IL10 BLACK nu are fișă SEO: o derivăm din IL10, cu finisaj negru."""
    x = dict(base)
    cd = "DF" + cod.replace(" ", "-")
    rep = lambda s: (s.replace("⟦%d⟧" % base["i"], cd).replace("albă", "neagră").replace(" alb,", " negru,")
                     .replace(">alb<", ">negru<").replace(">IL10<", ">IL10 BLACK<"))
    x.update(c=cod, cd=cd, h1=rep(base["h1"]), d=rep(base["d"]))
    x["atr"] = [[g, k, ("negru" if k == "Culoare" else ("IL10 BLACK" if k == "Model" else v))] for g, k, v in base["atr"]]
    x["faq"] = [[rep(q), rep(a)] for q, a in base.get("faq", [])]
    x["_nofaq"] = True
    return x


def nm_images(cod):
    key = cod.upper() + " "
    for p in NM:
        if p["nume"].upper().startswith(key) or p["nume"].upper().startswith(cod.upper() + " WALLSTYL"):
            return p["imagini"], p.get("ean", "")
    return [], ""


def live_price(slug):
    url = "https://decoflair.ro/" + slug
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (feed-check)"})
    s = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    new = re.search(r'product-price-new">\s*([\d.,]+)\s*Lei', s)
    old = re.search(r'product-price-old">\s*([\d.,]+)\s*Lei', s)
    cur = re.search(r'product-price">\s*([\d.,]+)\s*Lei', s)
    num = lambda m: float(m.group(1).replace(".", "").replace(",", ".")) if m else None
    stoc = re.search(r'class="product-stock[^"]*"[^>]*>.*?<span[^>]*>([^<]+)</span>', s, re.S)
    if new:
        return num(new), num(old), url, stoc and stoc.group(1).strip()
    return num(cur), None, url, stoc and stoc.group(1).strip()


def atr_val(atr, *keys):
    for g, k, v in atr:
        if k in keys:
            return v
    return ""


def main():
    offline = "--offline" in sys.argv
    OUT.mkdir(exist_ok=True)
    rows = []
    for grupa, cod, pcod, nota in SELECTIE:
        e = seo_entry(cod)
        if e is None and cod.endswith(" BLACK"):
            e = black_from(seo_entry(cod.split()[0]), cod)
        assert e, cod
        cat = CAT[pcod]
        if offline:
            pret, vechi, url, stoc_site = cat["p"], cat["o"], "https://decoflair.ro/" + cat["l"], ""
        else:
            pret, vechi, url, stoc_site = live_price(cat["l"])
            time.sleep(0.5)
        lr = LIST.get(cod)
        imgs, ean = [], ""
        if lr:
            imgs = [u.strip() for u in lr["imagini_url"].split("|") if u.strip()]
            ean = lr["ean"]
        if len(imgs) < 3:  # completăm din galeria noel-marquet.net
            extra, ean2 = nm_images(cod)
            imgs += [u for u in extra if u not in imgs]
            ean = ean or ean2
        if not ean:
            ean = re.search(r"EAN / GTIN-13</th><td>(\d+)", e["d"]) and re.search(r"EAN / GTIN-13</th><td>(\d+)", e["d"]).group(1) or ""
        imgs = [u for u in imgs if not u.lower().split("?")[0].endswith(".svg")]  # eMAG: doar JPG/PNG
        atr = e.get("atr", [])
        desc = emag_html(e["d"], black=cod.endswith(" BLACK"))
        rows.append({
            "Grupa": grupa,
            "Categorie eMAG (propusă)": CAT_EMAG[grupa],
            "Cod produs vânzător (part number)": e["cd"],
            "Nume produs": resolve(e["h1"]),
            "Brand": e.get("b") or atr_val(atr, "Brand"),
            "EAN": ean,
            "Preț vânzare cu TVA (lei)": f"{pret:.2f}",
            "Preț vânzare fără TVA (lei)": f"{pret / (1 + TVA):.2f}",
            "Cotă TVA": "21%",
            "Preț recomandat / vechi cu TVA (lei)": f"{vechi:.2f}" if vechi else "",
            "Unitate": "buc (bară)",
            "Garanție (luni)": "24",
            "Termen expediere (zile lucrătoare)": "3",
            "Stoc": (lr or {}).get("stoc", "").split(" ")[0] if lr else "",
            "Culoare": atr_val(atr, "Culoare"),
            "Material": atr_val(atr, "Material"),
            "Înălțime / lățime": atr_val(atr, "Înălțime", "Lățime", "Lățime vizibilă"),
            "Adâncime / grosime": atr_val(atr, "Lățime / adâncime", "Grosime", "Adâncime", "Proiecție"),
            "Lungime": atr_val(atr, "Lungime", "Lungime bară"),
            "Utilizare": atr_val(atr, "Utilizare"),
            "Descriere (HTML)": desc,
            **{f"Imagine {i}": (imgs[i - 1] if len(imgs) >= i else "") for i in range(1, 7)},
            "Sursa preț (decoflair.ro)": url,
            "Notă": nota,
        })
        print(f"{e['cd']:<16} {pret:>8.2f}  {len(imgs)} img  {nota}")

    cols = list(rows[0].keys())
    with open(OUT / "feed-emag.tsv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
        w.writerow(cols)
        for r in rows:
            w.writerow([str(r[c]).replace("\t", " ") for c in cols])
    write_xlsx(rows, cols)
    write_html(rows, cols)
    print(len(rows), "produse ->", OUT)


def write_xlsx(rows, cols):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print("openpyxl lipsește: sar peste XLSX"); return
    wb = Workbook(); ws = wb.active; ws.title = "Feed eMAG"
    ws.append(cols)
    for r in rows:
        ws.append([r[c] for c in cols])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="58403C")
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, c in enumerate(cols, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = 60 if "Nume" in c else (40 if "Descriere" in c else 18)
    ws.freeze_panes = "D2"
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            if cell.column_letter and cols[cell.column - 1] == "EAN":
                cell.number_format = "@"
    wb.save(OUT / "feed-emag.xlsx")


def write_html(rows, cols):
    tsv = (OUT / "feed-emag.tsv").read_text(encoding="utf-8")
    body_rows = (OUT / "feed-emag.tsv").read_text(encoding="utf-8").split("\n", 1)[1]
    cards = []
    for r in rows:
        img = r["Imagine 1"]
        cards.append(f"""<tr><td><img src="{html.escape(img)}" loading="lazy" alt=""></td>
<td><b>{html.escape(r['Cod produs vânzător (part number)'])}</b><br><small>{html.escape(r['Grupa'])}</small></td>
<td>{html.escape(r['Nume produs'])}<br><small>{html.escape(r['Notă'])}</small></td>
<td class="n">{r['Preț vânzare cu TVA (lei)']}</td><td class="n">{r['Preț vânzare fără TVA (lei)']}</td>
<td>{html.escape(r['EAN'])}</td><td class="n">{sum(1 for i in range(1,7) if r[f'Imagine {i}'])}</td></tr>""")
    page = f"""<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8"><meta name="robots" content="noindex">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Feed eMAG — Deco&amp;Flair Hub</title>
<style>
:root{{--bg:#FAF7F2;--pan:#EEE3E0;--ink:#3A2F2C;--cta:#58403C}}
body{{margin:0;font:15px/1.45 system-ui,sans-serif;background:var(--bg);color:var(--ink)}}
header{{padding:24px 20px 8px;max-width:1200px;margin:auto}} h1{{margin:0 0 6px;font-size:24px}}
.bar{{display:flex;gap:10px;flex-wrap:wrap;margin:14px 0}}
button{{background:var(--cta);color:#fff;border:0;border-radius:8px;padding:11px 16px;font-size:15px;cursor:pointer}}
button.alt{{background:var(--pan);color:var(--ink)}}
main{{max-width:1200px;margin:auto;padding:0 20px 40px;overflow-x:auto}}
table{{border-collapse:collapse;width:100%;background:#fff}} th,td{{padding:8px;border-bottom:1px solid #eee;text-align:left;vertical-align:top}}
th{{background:var(--pan);position:sticky;top:0}} td.n{{text-align:right;white-space:nowrap}}
img{{width:72px;height:72px;object-fit:contain;background:#f4f1ec;border-radius:6px}} small{{color:#7a6c68}}
#ok{{color:#2e6b3a;font-weight:600}}
</style></head><body><header><h1>Feed listare eMAG — {len(rows)} produse</h1>
<div>Coduri noi DF, imagini noi, prețuri actuale decoflair.ro (cu TVA 21% și fără TVA). Lipește în șablonul eMAG din celula A1 (cu antet) sau A2 (fără antet).</div>
<div class="bar"><button onclick="cp(1)">Copiază tot (cu antet)</button><button class="alt" onclick="cp(0)">Copiază doar rândurile</button><span id="ok"></span></div></header>
<main><table><thead><tr><th></th><th>Cod</th><th>Nume produs</th><th>Preț cu TVA</th><th>Fără TVA</th><th>EAN</th><th>Poze</th></tr></thead>
<tbody>{''.join(cards)}</tbody></table></main>
<textarea id="all" hidden>{html.escape(tsv)}</textarea><textarea id="rows" hidden>{html.escape(body_rows)}</textarea>
<script>
function cp(h){{const t=document.getElementById(h?'all':'rows').value;
const done=()=>{{document.getElementById('ok').textContent='Copiat — lipește în Excel (Ctrl+V)';}};
if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText(t).then(done,()=>fb(t,done))}}else fb(t,done)}}
function fb(t,done){{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove();done()}}
</script></body></html>"""
    (OUT / "feed-emag.html").write_text(page, encoding="utf-8")


if __name__ == "__main__":
    main()
