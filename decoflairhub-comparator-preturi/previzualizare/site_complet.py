"""Site-ul complet decoflairhub.ro (build-ul Codex) cu toate produsele noastre.

Rulează build.py din decoflairhub-demo FĂRĂ să-l modifice: importă modulul, schimbă
directorul de ieșire și înlocuiește doar trei funcții:
  - products()        → selecția demo + toate cele 765 de produse (cod nou, preț unic, poze);
  - category_pages()  → aceeași pagină de categorie, cu produsele noastre în grilă;
  - product_page()    → fișa în stilul demo-ului, cu descrierea SEO, FAQ și variante.
Homepage-ul, configuratoarele, necesarul de materiale, ghidurile, serviciile, catalogul 2027
și restul rutelor se generează exact cu funcțiile lui Codex.

    python3 previzualizare/site_complet.py <comuna-construita> <iesire> [--poze-noi DIR]

DIR/<COD>/*.jpg|png|webp sunt poze găsite separat pentru codurile fără fotografie.
Apoi `impacheteaza.py <iesire>/dist <artifact>` face varianta care se deschide în artifact.
"""
import argparse
import base64
import io
import json
import re
import shutil
import sys
from collections import Counter
from html import escape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
DEMO = REPO / "decoflairhub-demo"
sys.path.insert(0, str(DEMO))
sys.path.insert(0, str(HERE))

import build as B  # noqa: E402  (modulul lui Codex, nemodificat)
from genereaza import dump  # noqa: E402
import aerisit as A  # noqa: E402

# categoria de site (aplicația comună) → categoria din arborele demo-ului (export decoflair.ro)
CAT_ID = {
    "Ancadramente ferestre": "148", "Solbancuri": "151", "Cornișe de fațadă": "153", "Brâuri de fațadă": "154",
    "Colțare / bosaje": "149", "Chei de boltă": "150", "Termosistem decorativ": "145", "Panouri / plăci": "145",
    "Ornamente 3D": "147", "Ornamente": "147", "Console / decor": "147", "Rozete exterior": "147",
    "Coloane": "152", "Coloane / ornamente": "152", "Pilaștri": "152", "Baze pilastru": "152",
    "Capiteluri": "223", "Capiteluri pilastru": "223", "Capace gard": "162", "XPS 1,2 m (linie DIY)": "144",
    "Cornișe decorative": "137", "Profile pentru bandă LED": "163", "Scafe de tavan": "224", "Plinte": "138",
    "Brâuri decorative": "139", "Chenare de perete": "143", "Kituri pentru o cameră": "143",
    "Baghete decorative (la bax)": "172", "Rozete": "141", "Panouri decorative 3D": "140", "Profile flexibile": "164",
    "Riflaje acustice": "221", "Adezivi și accesorii": "225", "Accesorii montaj (ADRo)": "225",
}
# categorii pe care nu le listăm pe decoflairhub.ro (polistirenul extrudat XPS)
EXCLUDE_CATS = {"XPS 1,2 m (linie DIY)"}
ST = {"bs": "Best seller", "ved": "Vedetă", "spec": "Colecția specială", "nou": "Nou"}
ORD = {"bs": 0, "ved": 1, "bo": 2, "gama": 2, "nou": 3, "spec": 4}
MAXIMG = 4
EXTRA = {}       # id → date suplimentare (descriere, FAQ, variante, status)
BY_SEO = {}      # slug SEO → id


# fotografiile noi generate de Codex: decoflairhub-test-nisipiu/<cod>/<cod>-produs-alb.jpg etc., în ordinea galeriei
STUDIO = REPO / "decoflairhub-test-nisipiu"
STUDIO_ORDER = ("produs-alb", "ambient-nisipiu", "detaliu-nisipiu", "sectiune-originala")
STUDIO_LABELS = {"produs-alb": "Fotografie de produs", "ambient-nisipiu": "Fereastră în contextul fațadei",
                 "detaliu-nisipiu": "Detaliu de montaj", "sectiune-originala": "Desen de secțiune"}


def photo_type(f):
    """Tipul fotografiei după nume: NA147-01-aplicare.jpg sau NA147-ambient-nisipiu.jpg."""
    last = f.stem.rsplit("-", 1)[-1]
    if last in B.PHOTO_LABELS:
        return last
    return {"produs-alb": "produs", "ambient-nisipiu": "aplicare", "detaliu-nisipiu": "aplicare",
            "sectiune-originala": "sectiune"}.get(f.stem.split("-", 1)[-1])


def studio_photos():
    out = {}
    for d in sorted(STUDIO.iterdir()) if STUDIO.is_dir() else []:
        files = [d / f"{d.name}-{n}.jpg" for n in STUDIO_ORDER]
        files = [f for f in files if f.exists()]
        if d.is_dir() and files:
            out[d.name] = files
    return out


def save_image(data, dest):
    im = Image.open(io.BytesIO(data))
    im.load()
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    im.thumbnail((900, 900))
    dest.parent.mkdir(parents=True, exist_ok=True)
    im.save(dest, "WEBP", quality=74, method=4)


def short_name(x):
    return re.sub(r"\s*\|\s*Deco&Flair.*$", "", x["t"]) if x["t"] else x["nm"] or x["n"]


def our_products(site, dump_items, packs, new_photos):
    """Transformă produsele din aplicația comună în elemente de catalog ale demo-ului."""
    by_code = {}
    for pid, row in site.products.items():
        by_code.setdefault(row["cod_produs"].strip().casefold(), pid)
    by_slug = {row["slug_propus"]: pid for pid, row in site.products.items()}
    by_ean = {row["ean"]: pid for pid, row in site.products.items() if row["ean"]}
    image_roots = {zone: REPO / f"decoflairhub-selectie-{zone}" / "imagini"
                   for zone in ("exterior", "interior")}
    code_counts = Counter(x["c"] for x in dump_items)
    out, used, paths = [], set(), {site.product_path(k) for k in site.products}
    for x in dump_items:
        if not x["l"] or x["cat"] in EXCLUDE_CATS:
            continue
        pid = next((p for v in x["V"] if (p := by_slug.get(v.get("slug")) or by_ean.get(v["ean"])
                                         or by_code.get(v["c"].casefold()))), None)
        pid = pid or by_code.get(x["c"].casefold())
        if pid in used:
            pid = None
        used.add(pid)
        iid = pid or "df-" + re.sub(r"[^A-Za-z0-9]+", "-", x["k"])
        path = site.product_path(pid) if pid else f'produse/{x["s"] or re.sub(r"[^a-z0-9]+", "-", (x["nm"] + " " + x["n"]).lower()).strip("-")}/'
        while not pid and path in paths:
            path = path[:-1] + "-2/"
        paths.add(path)
        code = B.WINDOW_PROFILE_CODES.get(pid)
        photos = B.window_profile_gallery(code) if code else []
        labels = [label for _, label in B.WINDOW_GALLERY] if code else []
        # poze noi cu tipul în nume (NA147-01-aplicare.jpg) înlocuiesc pozele vechi ale produsului
        typed = [f for f in new_photos.get(x["c"], []) if not code and photo_type(f)]
        for i, f in enumerate(typed[:MAXIMG], 1):
            rel = f"assets/df/{x['c']}/{x['c']}-nou-{i:02d}.webp"
            save_image(f.read_bytes(), B.OUT / rel)
            photos.append(rel)
            labels.append(STUDIO_LABELS.get(f.stem.split("-", 1)[-1]) or B.PHOTO_LABELS[photo_type(f)])
        originals = x["img"][:MAXIMG] if not photos else []
        if typed and len(photos) < MAXIMG and B.PHOTO_LABELS["sectiune"] not in labels:
            originals = [(f, t) for f, t in x["img"] if t == "sectiune"]
        for f, t in originals:
            if len(photos) >= MAXIMG:
                break
            uri = packs.get(f)
            local = image_roots["exterior" if x["zona"] == "ext" else "interior"] / f
            if not local.is_file() and not uri:
                # Exporturile cu pachete au extensie JPEG și pentru unele surse PNG.
                local = local.with_suffix(".png")
            if not local.is_file() and not uri:
                continue
            rel = f"assets/df/{iid}/" + Path(f).with_suffix(".webp").name
            save_image(base64.b64decode(uri.split(",", 1)[1]) if uri else local.read_bytes(), B.OUT / rel)
            photos.append(rel)
            labels.append(B.PHOTO_LABELS.get(t, "Imagine"))
        if not photos and x["c"] in new_photos:
            for i, f in enumerate(new_photos[x["c"]][:MAXIMG], 1):
                rel = f"assets/df/{x['c']}/{x['c']}-{i:02d}.webp"
                save_image(f.read_bytes(), B.OUT / rel)
                photos.append(rel)
                labels.append("Fotografie de produs")
        if not photos and pid:
            official, _, _ = B.gallery(site.products[pid])
            for photo in official[:MAXIMG]:
                shutil.copyfile(photo.file, B.OUT / photo.public)
                photos.append(photo.public)
                labels.append(B.PHOTO_LABELS[photo.role])
        if not photos:  # fără fotografie: o planșă cu codul și gabaritul, în culorile site-ului
            rel = f"assets/df/ph/{re.sub(r'[^A-Za-z0-9]+', '-', x['k'])}.svg"
            (B.OUT / rel).parent.mkdir(parents=True, exist_ok=True)
            m = re.search(r"(\d+)\s*[x×X]\s*(\d+)", x["dim"] or "")
            a_, b_ = (int(m[1]), int(m[2])) if m else (100, 60)
            k = 150 / max(a_, b_)
            w, h = max(24, b_ * k), max(24, a_ * k)
            (B.OUT / rel).write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 360"><rect width="480" height="360" fill="#edede4"/>'
                f'<rect x="{240 - w / 2:.0f}" y="{150 - h / 2:.0f}" width="{w:.0f}" height="{h:.0f}" fill="#fff" stroke="#88643a" stroke-width="3"/>'
                f'<text x="240" y="290" text-anchor="middle" font-family="Georgia,serif" font-size="30" fill="#232720">{escape(x["n"])}</text>'
                f'<text x="240" y="322" text-anchor="middle" font-family="system-ui,sans-serif" font-size="15" fill="#565a50">'
                f'{escape(x["dim"] or "")} · fotografie în lucru</text></svg>', encoding="utf-8")
            photos.append(rel)
            labels.append("Fotografie în lucru")
        stock = B.availability(site.products[pid]) if pid else {"state": "order", "quantity": None, "lead": ""}
        name = x["V"][0]["nm"] if x["V"] and code_counts[x["c"]] > 1 else short_name(x)
        item = {
            "id": iid, "category": x["root"], "name": name,
            "images": photos, "photo_labels": labels,
            "section_photo": photos[-1] if code else
                next((p for p, l in zip(photos, labels) if l == B.PHOTO_LABELS["sectiune"]), ""),
            "path": path, "sku": x["n"], "cents": round((x["p"] or 0) * 100),
            "promo_cents": round(x["pr"] * 100) if x["pr"] else None,
            "old_url": site.products[pid]["url_vechi"] if pid else "", "stock": stock, "specs": {},
            "codes": list(dict.fromkeys(c for c in [x["c"]] + [v[k] for v in x["V"] for k in ("c", "n")] if c and c != x["n"])),
        }
        EXTRA[iid] = {**x, "cat_id": CAT_ID.get(x["cat"], "144" if x["root"] == "exterior" else "136")}
        if code_counts[x["c"]] > 1:
            EXTRA[iid]["h1"] = name
        if x["s"]:
            BY_SEO[x["s"]] = iid
        out.append(item)
    return out


def install(dump_items, packs, new_photos):
    original_products = B.products

    def products(site, noel):
        selection = list(original_products(site, noel))
        ours = {o["id"]: o for o in our_products(site, dump_items, packs, new_photos)}
        merged = []
        for item in selection:  # selecția demo rămâne (homepage, căutare după formă), cu cod nou și preț unic
            o = ours.pop(item["id"], None)
            if o:
                # Păstrează secțiunea pentru căutarea după formă dacă listarea are doar fotografia.
                fallback_section = item["section_photo"] or (item["images"][1] if len(item["images"]) > 1 else "")
                item = {**item, **o, "section_photo": o["section_photo"] or fallback_section}
            merged.append(item)
        missing = [o for o in ours.values() if o["images"][0].endswith(".svg")]
        print(f"produse: {len(merged) + len(ours)} (fără poză: {len(missing)})")
        ALL[:] = merged + list(ours.values())
        return list(ALL)

    B.products = products
    B.product_page = product_page
    B.category_pages = category_pages
    B.cards = cards
    B.CATEGORIES["adezivi"] = ("Adezivi și accesorii", "", "", "")


def badge(item):
    st = EXTRA.get(item["id"], {}).get("st")
    return f'<span class="df-badge df-{st}">{ST[st]}</span>' if st in ST else ""


def cards(items, base):
    """Cardul demo-ului (B.cards), cu eticheta de status deasupra imaginii."""
    html = []
    for p in items:
        img = (f'<img src="{base}{p["images"][0]}" width="480" height="360" loading="lazy" alt="{escape(p["name"])}">'
               if p["images"] else
               f'<div class="df-ph" role="img" aria-label="Fotografie în lucru"><span>{escape(p["sku"])}</span></div>')
        price = price_markup(p)
        html.append(f'<article class="card" data-tile="{p["id"]}"><a href="{base}{B.anchor(p["path"])}">{badge(p)}{img}'
                    f'<div class="card-copy"><small class="df-code">{escape(p["sku"])}</small><h3>{escape(p["name"])}</h3>'
                    f'<strong>{price}</strong><small>TVA inclus</small>{B.stock_line(p["stock"])}</div></a></article>')
    return "".join(html)


def order(items):
    return sorted(items, key=lambda p: (ORD.get(EXTRA.get(p["id"], {}).get("st"), 5), p["sku"]))


def price_markup(item):
    listed = B.currency(item["cents"]) if item["cents"] else "Preț la cerere"
    promo = item.get("promo_cents")
    return f'<del>{listed}</del> <span>{B.currency(promo)}</span>' if promo else listed


CATALOG_CSS = ('.df-badge{position:absolute;margin:10px;padding:.3rem .5rem;font:650 .68rem/1 system-ui,sans-serif;'
         'color:#fff;background:#424a38;z-index:1}.df-bs{background:#88643a}.df-ved{background:#7d5036}'
         '.card a{position:relative}.df-code{display:block;letter-spacing:.06em}'
         '.df-ph{display:grid;place-items:center;aspect-ratio:4/3;background:#edede4;color:#565a50;font:1.2rem Georgia,serif}'
         '.df-var{width:100%;border-collapse:collapse;font-size:.9rem}.df-var td,.df-var th{border-bottom:1px solid #dedfd4;'
         'padding:.4rem;text-align:left}.df-faq details{border-top:1px solid #dedfd4;padding:.5rem 0}'
         '.df-faq summary{cursor:pointer;font-weight:600}')


def category_pages(site, items):
    """Copia funcției din build.py; diferă doar grila de produse (produsele noastre, pe categorii)."""
    overview = B.link_tiles("../", [(site.category_label(key), site.category_path(key)) for key in site.children[""]])
    overview += B.link_tiles("../", [("Tablouri decorative handmade", "tablouri-decorative/")])
    crumb, schema = B.breadcrumbs("../", ("Categorii", "categorii/"))
    B.emit("categorii/", "Toate categoriile", "Explorează gamele Deco&Flair pentru interior și exterior.",
           B.in_wrap(B.intro(crumb, "Toate categoriile", "Alege o gamă și răsfoiește modelele după utilizare.")
                     + overview + B.archive_list(site, "../", [key for key, row in site.products.items()
                                                                if row["categorie_id"] not in site.categories],
                                                  "Modele fără categorie în export")), [schema])
    ours = [p for p in items if p["id"] in EXTRA]
    for key, row in site.categories.items():
        path = site.category_path(key)
        base = "../" * path.count("/")
        title = site.category_label(key)
        crumb, schema = B.breadcrumbs(base, *site.category_trail(key))
        root = path.split("/")[0]
        theme = B.CATEGORIES.get(root)
        description = theme[1] if theme and row["parent_id"] == "" else row["meta_description"]
        picture = B.ambient(base, theme[2], theme[3]) if theme and row["parent_id"] == "" else ""
        if key in B.CATEGORY_SECTIONS:
            visual = B.CATEGORY_SECTIONS[key]
            css = "editorial-image technical-image" if visual in {"flexibil", "adezivi"} else "editorial-image"
            picture = B.interior_image(base, visual, css)
        exterior_root = path == "exterior/"
        action = ""
        if exterior_root:
            picture = (f'<img class="exterior-cover" src="{base}assets/configuratoare/fatada.webp" width="720" height="840" '
                       'alt="Fațadă modernă cu ancadramente, solbancuri și cornișă discretă">')
            action = f'<a class="button secondary" href="{base}configuratoare/ferestre/index.html">Calculează ancadramentele</a>'
        ids = site.category_items(key)
        sub = {key, *site.children[key]}
        for child in list(site.children[key]):
            sub.update(site.children[child])
        mine = order([p for p in ours if EXTRA[p["id"]]["cat_id"] == key])
        if row["parent_id"] == "" and site.children[key]:
            # pagina de gamă: best seller și vedete din toate subcategoriile; restul în subcategorii
            group = order([p for p in ours if EXTRA[p["id"]]["cat_id"] in sub and EXTRA[p["id"]]["st"] in ("bs", "ved")])
            heading = "Best seller și vedete"
            featured = list({p["id"]: p for p in (mine + group)}.values())
        else:
            heading = "Produse"
            featured = mine
        sections = B.link_tiles(base, [(site.category_label(child), site.category_path(child))
                                       for child in site.children[key]]) if site.children[key] else ""
        if sections:
            sections = '<section class="page-block"><h2>Explorează gama</h2>' + sections + "</section>"
        selection_id = ' id="selectie-demo"' if path == B.WINDOW else ""
        selection = (f'<section class="page-block"{selection_id}><h2>{heading} <small class="muted">({len(featured)})</small></h2>'
                     '<div class="grid products">' + cards(featured, base) + "</div></section>") if featured else ""
        source_text = B.editorial(row["descriere_html"], row["url_vechi"], base, site.routes,
                                  include_images=key not in B.CATEGORY_SECTIONS)
        reading = f'<section class="prose rich-body">{source_text}</section>' if source_text.strip() else ""
        showcase = ""
        if exterior_root:
            showcase = B.thermo_gallery(base) + B.exterior_zones(base)
        elif path == B.THERMO:
            showcase = B.thermo_gallery(base, category=True)
        elif path == B.RAILS:
            showcase = B.wall_section(base, category=True)
        elif path == B.CORNER:
            showcase = '<section class="page-block"><h2>Colțar în prim-plan</h2>' + B.editorial_card(
                base, "Colțar NCL113", "Vezi profilul și cere detalii pentru proiectul tău.", "colturi",
                B.NCL113, "Descoperă NCL113") + "</section>"
        content = (B.intro(crumb, title, description, picture, action) + showcase + sections + selection
                   + (B.archive_list(site, base, ids) if not mine and root not in {
                       "exterior", "interior", "riflaje", "adezivi-si-accesorii"} else "") + reading)
        seo_title = row["meta_title"].split(" | Deco")[0] or title
        B.emit(path, seo_title, description or title, B.in_wrap(content), [schema], catalog=not (row["promo"] == "DA"))


def product_page(p):
    """Fișa de produs a demo-ului, cu datele din aplicația comună (cod nou, SEO, FAQ, variante)."""
    x = EXTRA.get(p["id"])
    if x is None:
        return ORIGINAL_PRODUCT_PAGE(p)
    base = "../" * p["path"].count("/")
    site_trail = TRAIL(x["cat_id"])
    crumb, schema = B.breadcrumbs(base, *site_trail, (p["sku"], p["path"]))
    title = x["h1"] or p["name"]
    stock = p["stock"]
    if stock["state"] == "available" and p["cents"]:
        action = f'''<form class="inline" data-add="{p["id"]}">
            <label>Cantitate<input class="quantity" name="quantity" type="number" value="1" min="1" max="{min(999, stock["quantity"] or 999)}" required></label>
            <button class="button" type="submit">Adaugă în coș</button>
          </form><p role="status" data-add-status></p>'''
    elif stock["state"] != "available":
        action = B.stock_request(stock, p["name"], p["sku"])
    else:
        action = ""
    gallery = (B.gallery_markup(base, p["images"], title, p["photo_labels"]) if p["images"] else
               f'<div class="df-ph" role="img" aria-label="Fotografie în lucru"><span>{escape(p["sku"])} · fotografie în lucru</span></div>')

    def link(m):
        iid = BY_SEO.get(m.group(1))
        return f'href="{base}{B.anchor(PATHS[iid])}"' if iid in PATHS else 'href="#"'
    desc = re.sub(r'href="#/p/([^"]+)"', link, x["dd"] or "")
    variants = [v for v in x["V"] if v["p"]]
    var = ""
    if len(variants) > 1:
        var = ('<h2>Variante</h2><table class="df-var"><tr><th>Cod</th><th>Denumire</th><th>Preț</th></tr>'
               + "".join(f'<tr><td>{escape(v["n"])}</td><td>{escape(v["nm"])}</td><td>{B.currency(round(v["p"] * 100))}</td></tr>'
                         for v in variants) + "</table>")
    specs = ""
    if x["atr"] and "<table" not in desc:
        specs = '<h2>Specificații</h2><dl class="specs">' + "".join(
            f"<dt>{escape(a[1])}</dt><dd>{escape(a[2])}</dd>" for a in x["atr"]) + "</dl>"
    faq = ""
    if x["faq"] and not re.search(r"<h2>Întrebări", desc):
        faq = "<h2>Întrebări frecvente</h2>" + "".join(f"<h3>{escape(q)}</h3><p>{escape(a)}</p>" for q, a in x["faq"])
    note = ("Preț de nivel decoflairhub.ro." if x["root"] == "exterior" and x["st"] != "spec" else
            "Colecția specială · preț special pe nivelul de gabarit." if x["root"] == "exterior" else
            "Preț de listă.")
    price = price_markup(p)
    metres = A.piece_metres(x) if p["cents"] and x["root"] != "adezivi" else None
    meter = (f'<p class="df-meter" data-df-meter data-metres="{metres}" data-cents="{p.get("promo_cents") or p["cents"]}"></p>'
             if metres else "")
    extras = A.advantages_markup(A.advantages(x["atr"], x["root"])) + A.useful_links(base, x["cat_id"], x["root"])
    by_code = {EXTRA[o["id"]]["c"]: o for o in ALL if o["id"] in EXTRA}
    # kitul de montaj: exterior = ADRo-Fix (lipire) + ADRo-Quartz (finisare) + ADRo-Kit A+B (îmbinare), doar la exterior;
    # ADRo-EPS doar la baghetele LX (Dynamic); restul interiorului (Noël & Marquet) = Adefix (lipire) + Adefix Plus (îmbinare)
    kit = (["Adro-Fix1.5", "Adro-Quartz1.5", "ADRo-Kit A+B", "FIERASTRAU 60CM"] if x["root"] == "exterior" else
           ["ADROEPS1.5", "AD MITRE BOX", "FIERASTRAU 60CM"] if x.get("b") == "Dynamic" else
           ["Adefix", "Adefix+", "AD MITRE BOX", "FIERASTRAU 60CM"])
    if x["root"] != "adezivi":
        extras += A.related_markup(base, B.cards, "Ai nevoie și de", [by_code[c] for c in kit if c in by_code],
                                   "Kitul de montaj și sculele recomandate.")
    same = order([o for o in ALL if o["id"] != p["id"] and o["id"] in EXTRA and EXTRA[o["id"]]["cat_id"] == x["cat_id"]
                  and o["images"] and not o["images"][0].endswith(".svg")])[:4]
    extras += A.related_markup(base, B.cards, "Din aceeași categorie", same)
    buy = (f'<div class="df-buy" data-df-buy aria-hidden="true"><div class="wrap"><span><b>{escape(p["sku"])} · {escape(p["name"])}</b>'
           f'{price}</span><button class="button" type="button" tabindex="-1">'
           f'{"Adaugă în coș" if "data-add" in action else "Cere ofertă"}</button></div></div>')
    ean = x["V"][0]["ean"] if x["V"] else ""
    B.emit(p["path"], p["name"], x["m"] or f'{p["name"]}. Fotografii, preț și date tehnice.', f'''<div class="wrap inner">{crumb}
      <div class="detail">
        {gallery}
        <div>{badge(p).replace('df-badge', 'df-badge" style="position:static;display:inline-block;margin:0 0 .6rem')}
          <h1>{escape(title)}</h1><p class="muted">Cod {escape(p["sku"])}{f" · EAN {escape(ean)}" if ean else ""}</p>
          <p><span class="price">{price}</span> <small>TVA inclus</small></p>
          <p class="muted">{note}</p>
          {B.stock_line(stock)}
          {meter}
          {action}
          {B.whatsapp(p["name"], p["sku"])}
          {f"<p>{escape(x['m'])}</p>" if x["m"] else ""}
          <a class="textlink" href="{base}informatii/index.html">Informații despre livrare și retur</a>
        </div></div>
      {extras[:extras.find('<section class="df-links"')] if '<section class="df-links"' in extras else extras}
      <div class="prose rich-body">{desc.replace("<h2>", var + "<h2>", 1) if var and "<h2>" in desc else var + desc}{specs}{faq}</div>
      {extras[extras.find('<section class="df-links"'):] if '<section class="df-links"' in extras else ""}</div>{buy}''', [schema, {
        "@type": "Product", "name": title, "description": x["m"] or title, "sku": p["sku"],
        **({"gtin13": ean} if ean else {}),
        "image": [B.url(photo) for photo in p["images"]], "url": B.url(p["path"]),
        **({"offers": {"@type": "Offer", "price": f'{(p.get("promo_cents") or p["cents"]) / 100:.2f}', "priceCurrency": "RON",
                       "availability": "https://schema.org/InStock" if stock["state"] == "available" else
                       "https://schema.org/PreOrder", "url": B.url(p["path"])}} if p["cents"] else {}),
    }], catalog=False, canonical_preview=True)


PATHS = {}
ALL = []
TRAIL = None
ORIGINAL_PRODUCT_PAGE = B.product_page


SEARCH_CSS = """
.df-cauta{position:relative}
.df-cauta input{width:15rem;max-width:42vw;padding:.45rem .7rem;border:1px solid #c9c6b8;border-radius:999px;background:#fff;font:inherit;font-size:.9rem}
.df-cauta input:focus{outline:2px solid #3f4a35;outline-offset:1px}
.df-cauta [data-cod-results]{position:absolute;right:0;top:calc(100% + .4rem);z-index:50;width:min(26rem,92vw);background:#fff;
  border:1px solid #d9d6c8;border-radius:.5rem;box-shadow:0 12px 30px rgba(0,0,0,.12);padding:.3rem;max-height:70vh;overflow:auto}
.df-cauta [data-cod-results] a{display:flex;gap:.8rem;justify-content:space-between;align-items:center;padding:.55rem .6rem;border-radius:.35rem;
  color:inherit;text-decoration:none}
.df-cauta [data-cod-results] a:hover,.df-cauta [data-cod-results] a[aria-selected=true]{background:#f1efe6}
.df-cauta [data-cod-results] span{display:flex;flex-direction:column;min-width:0}
.df-cauta [data-cod-results] small{color:#565a50;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.df-cauta [data-cod-results] em{font-style:normal;font-weight:600;white-space:nowrap}
.df-cauta .cod-nimic{margin:.5rem .6rem;color:#565a50}
@media (max-width:760px){.df-cauta input{width:9.5rem}
  .df-cauta [data-cod-results]{position:fixed;left:.5rem;right:.5rem;width:auto;top:var(--cod-top,7rem)}}
"""


def add_code_search(out):
    """Bara de căutare după cod în antetul fiecărei pagini (în locul legăturii „Caută”)."""
    shutil.copy(HERE / "cauta-cod.js", out / "cauta-cod.js")
    with open(out / "store.css", "a", encoding="utf-8") as f:
        f.write(SEARCH_CSS)
    link = re.compile(r'<a href="((?:\.\./)*)catalog/index\.html">Caută</a>')
    script = re.compile(r'(<script src="((?:\.\./)*)showroom\.js" defer></script>)')
    for page in out.rglob("index.html"):
        html = page.read_text(encoding="utf-8")
        new = link.sub(lambda m: (
            f'<form class="df-cauta" role="search" data-cod-search action="{m[1]}catalog/index.html">'
            '<input type="search" name="q" placeholder="Caută după cod, ex. DFA147" aria-label="Caută produsul după cod" '
            'autocomplete="off" role="combobox" aria-expanded="false" aria-controls="df-cod-rezultate">'
            '<div id="df-cod-rezultate" role="listbox" data-cod-results hidden></div></form>'), html, count=1)
        new = script.sub(lambda m: m[1] + f'\n<script src="{m[2]}cauta-cod.js" defer></script>', new, count=1)
        if new != html:
            page.write_text(new, encoding="utf-8")


def make_airy(out):
    """Textele lungi devin cuprins + carduri; fișele primesc galeria mare, totalul pe metri, bara de cumpărare."""
    shutil.copy(HERE / "produs-extra.js", out / "produs-extra.js")
    with open(out / "store.css", "a", encoding="utf-8") as f:
        f.write(A.CSS)
    script = re.compile(r'(<script src="((?:\.\./)*)showroom\.js" defer></script>)')
    for page in out.rglob("index.html"):
        html = page.read_text(encoding="utf-8")
        new = A.airy(html)
        if 'data-df-' in new or "data-gallery" in new:
            new = script.sub(lambda m: m[1] + f'\n<script src="{m[2]}produs-extra.js" defer></script>', new, count=1)
        if new != html:
            page.write_text(new, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("comuna")
    ap.add_argument("iesire")
    ap.add_argument("--poze-noi")
    a = ap.parse_args()
    dest = Path(a.iesire)
    if dest.exists():
        shutil.rmtree(dest)
    app = dest / "_app"
    shutil.copytree(a.comuna, app)
    items = dump(app, dest / "_dump.json")
    packs = {}
    for f in sorted((app / "img").glob("p*.json")):
        packs.update(json.loads(f.read_text()))
    new_photos = {}
    if a.poze_noi:
        for d in sorted(Path(a.poze_noi).iterdir()):
            if d.is_dir():
                files = sorted(f for f in d.iterdir() if f.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
                if files:
                    new_photos[d.name] = files
    for code, files in studio_photos().items():
        new_photos.setdefault(code, files)
    shutil.rmtree(app)
    (dest / "_dump.json").unlink()

    B.OUT = dest / "dist"
    B.SITE_PAGES.clear()
    B.RENDERED.clear()
    install(items, packs, new_photos)
    original_main_products = B.products

    def products_with_paths(site, noel):
        global TRAIL
        TRAIL = lambda cid: site.category_trail(cid) if cid in site.categories else [("Categorii", "categorii/")]  # noqa: E731
        out = list(original_main_products(site, noel))
        PATHS.update({o["id"]: o["path"] for o in out})
        return out
    B.products = products_with_paths
    B.main()
    with (B.OUT / "store.css").open("a", encoding="utf-8") as css:
        css.write("\n" + CATALOG_CSS + "\n")
    add_code_search(B.OUT)
    make_airy(B.OUT)
    print("gata:", B.OUT, len(B.RENDERED), "pagini")


if __name__ == "__main__":
    main()
