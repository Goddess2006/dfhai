"""Build the Deco&Flair Hub storefront prototype from the public migration export."""
import csv
import json
import shutil
import sys
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from migration_data import EXPORT, POLICIES, SERVICES, Migration, source_image
from inventory import availability, stock_details, stock_line, stock_request
from project_tools import materials_view, product_data, quotation_view
from source_content import editorial, old_key

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
OUT = ROOT / "dist"
sys.path.insert(0, str(REPO / "noel-marquet"))
from media import ARTICLE_SECTIONS, CATEGORY_SECTIONS, OFFICIAL, SECTIONS, gallery, section
from ambients import MODERN_INTERIORS, interior_picture
from showroom import (ACCENTS, CORNER, CORNICE, GUIDES, NCL113, RAILS, SOCIAL, THERMO, WINDOW,
                      accessible_controls, custom_entry, editorial_card, exterior_zones, footer,
                      guide_cards, picture, thermo_gallery, wall_section, whatsapp)

DOMAIN = "https://decoflairhub.ro"
BRAND = "Deco&Flair Hub"

CATEGORIES = {
    "interior": ("Profile decorative de interior", "Chenare de perete, plinte și cornișe pentru lumină indirectă.",
                 "interior-chenare", "Dormitor cu chenare decorative"),
    "exterior": ("Profile decorative de exterior", "Ancadramente și cornișe care definesc conturul fațadei.",
                 "fatada-ancadrament", "Fereastră închisă la culoare cu ancadrament discret pe o fațadă deschisă"),
    "riflaje": ("Riflaje acustice", "Panouri cu lamele din lemn pentru un perete cu ritm și căldură.",
                "riflaj-stejar-ambient", "Colț de lectură cu fotoliu deschis și perete cu riflaj din lemn"),
}

PREMIUM_SERVICES = (
    ("consultanta-premium", "Consultanta specializata", "01-consultanta-specializata.jpg"),
    ("parteneriate", "Parteneriate", "02-parteneriate.jpg"),
    ("produse-personalizate", "Produse personalizate", "03-produse-personalizate.jpg"),
    ("randare-3d", "Randari 3D", "04-randari-3d.jpg"),
)

SELECTION = {
    "75935": ("interior", "Brâu decorativ WL1", ["nmc-newsletter-decembrie-2026/assets/wl1-1.jpg",
                                              "nmc-newsletter-decembrie-2026/assets/wl1-2.jpg"]),
    "75780": ("interior", "Plintă decorativă FD2", ["altex-marketplace-nmc/imagini/FD2/NMC-FD2-1.jpg",
                                                 "altex-marketplace-nmc/imagini/FD2/NMC-FD2-2.jpg"]),
    "83996": ("interior", "Cornișă pentru LED IL18", ["nmc-newsletter-decembrie-2026/assets/il18-1.jpg",
                                                   "nmc-newsletter-decembrie-2026/assets/il18-2.jpg"]),
    "78705": ("exterior", "Ancadrament de fereastră NA147", []),
    "79222": ("exterior", "Cornișă de exterior NC158", [
        "decoflairhub-selectie-exterior/imagini/NC158/NC158-01-produs.jpg",
        "decoflairhub-selectie-exterior/imagini/NC158/NC158-02-sectiune.jpg"]),
    "82922": ("exterior", "Accent decorativ 3D A113", ["decoflairhub-demo/assets/showroom/a113-produs.jpg"]),
    "75687": ("exterior", "Termosistem decorativ FUGA PANEL 1", ["decoflairhub-catalog-2027/assets/produse/75687.jpg"]),
    "75943": ("interior", "Brâu decorativ WL2", ["decoflairhub-catalog-2027/assets/produse/75943.jpg"]),
    "75217": ("interior", "Cornișă decorativă Z11", ["decoflairhub-catalog-2027/assets/produse/75217.jpg"]),
    "84556": ("riflaje", "Riflaj acustic stejar deschis", ["decoflair-trend-2027/assets/riflaj.jpg"]),
}

SITE_PAGES = []
RENDERED = set()
PHOTO_LABELS = {"produs": "Fotografie de produs", "sectiune": "Desen de secțiune", "aplicare": "Exemplu de montaj"}
WINDOW_PROFILE_CODES = {"78705": "NA147", "76409": "NA108", "77544": "NA118"}
WINDOW_GALLERY = (
    ("produs-alb", "Fotografie de produs"),
    ("ambient-nisipiu", "Fereastră în contextul fațadei"),
    ("detaliu-nisipiu", "Detaliu de montaj"),
    ("sectiune-originala", "Desen de secțiune"),
)


def window_profile_gallery(code):
    return [f"assets/ancadramente/{code}-{name}.jpg" for name, _ in WINDOW_GALLERY]


def copy_window_profiles():
    (OUT / "assets/ancadramente").mkdir(parents=True, exist_ok=True)
    for code in WINDOW_PROFILE_CODES.values():
        for photo in window_profile_gallery(code):
            source = REPO / "decoflairhub-test-nisipiu" / code / Path(photo).name
            shutil.copyfile(source, OUT / photo)


def anchor(path):
    return f"{path}index.html"


def url(path):
    return f"{DOMAIN}/{path}"


def currency(value):
    return f"{value / 100:,.2f}".replace(",", " ").replace(".", ",") + " lei"


def ambient(base, name, alt, hero=False, square=False):
    sizes = '(max-width: 600px) 95vw, (max-width: 980px) 50vw, 820px' if hero else '(max-width: 600px) 95vw, 36vw'
    small, large, height = (800, 1440, 810) if hero else (480, 800, 1000)
    if square:
        height = large
    loading = 'fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    src = f"{base}assets/{name}"
    return (f'<img src="{src}-{large}.webp" srcset="{src}-{small}.webp {small}w, '
            f'{src}-{large}.webp {large}w" sizes="{sizes}" width="{large}" height="{height}" '
            f'alt="{escape(alt)}" {loading}>')


def breadcrumbs(base, *trail):
    items = [("Acasă", ""), *trail]
    html = []
    schema = []
    for position, (label, path) in enumerate(items, start=1):
        content = escape(label)
        if position < len(items):
            content = f'<a href="{base}{anchor(path)}">{content}</a>'
        html.append(f"<span>{content}</span>")
        schema.append({"@type": "ListItem", "position": position, "name": label, "item": url(path)})
    return ('<nav class="crumb" aria-label="Traseu în site">' + "".join(html) + "</nav>",
            {"@type": "BreadcrumbList", "itemListElement": schema})


def emit(path, title, description, main, schema=(), catalog=True, canonical_preview=False):
    if path in RENDERED:
        raise ValueError(f"Rută duplicată: {path}")
    RENDERED.add(path)
    base = "../" * path.count("/")
    canonical = f'<link rel="canonical" href="{url(path)}">' if catalog or canonical_preview else ""
    if catalog:
        SITE_PAGES.append(path)
    structured = ""
    if schema:
        data = {"@context": "https://schema.org", "@graph": schema}
        structured = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    menu = "".join(f'<a href="{base}{key}/index.html">{name}</a>' for key, name in
                   (("interior", "Interior"), ("exterior", "Exterior"), ("categorii", "Categorii"),
                    ("servicii", "Servicii"), ("ghiduri", "Ghiduri"), ("catalog-2027", "Catalog 2027")))
    brand = (f'<a class="brand" href="{base}index.html" aria-label="Deco&amp;Flair Hub · Acasă">'
             '<span class="brand-symbol" aria-hidden="true"></span>'
             f'<img class="brand-original" src="{base}assets/logo-decoflair.png" width="450" height="173" alt="">'
             '<span class="brand-type" aria-hidden="true">Deco<span>&amp;</span>Flair<small>HUB</small></span>'
             '<small class="brand-original-hub" aria-hidden="true">HUB</small></a>')
    page = f"""<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Deco&amp;Flair Hub</title>
<meta name="description" content="{escape(description)}">
<meta name="robots" content="noindex, follow">
{canonical}
<link rel="stylesheet" href="{base}store.css">
<script src="{base}catalog.js" defer></script>
<script src="{base}store.js" defer></script>
<script src="{base}showroom.js" defer></script>
{structured}
</head>
<body data-base="{base}"{(' class="home-page"' if not path else '')}>
<a class="skip button" href="#continut">Sari la conținut</a>
<div class="demo">Previzualizare magazin · Prețuri din catalogul de migrare</div>
<header class="sitehead">
  <div class="wrap headrow">
    {brand}
    <nav class="nav" aria-label="Navigare principală">{menu}
      <a href="{base}configuratoare/index.html">Configuratoare</a>
    </nav>
    <div class="actions"><a href="{base}catalog/index.html">Caută</a><a href="{base}cont/index.html">Cont</a>
    <a href="{base}cos/index.html">Coș <span class="count" data-cart-count>0</span></a></div>
  </div>
</header>
<main id="continut">{main}</main>
{footer(base, brand)}
{accessible_controls()}
</body>
</html>
"""
    dest = OUT / anchor(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")


def interior_image(base, key, css="editorial-image"):
    path, alt, width, height = interior_picture(key)
    return (f'<img class="{css}" src="{base}{path}" width="{width}" height="{height}" '
            f'alt="{escape(alt)}" loading="lazy" decoding="async">')


def gallery_markup(base, photos, title, labels=None, credit=False):
    labeled = bool(labels)
    labels = labels or ["Imagine"] * len(photos)
    thumbs = []
    for i, (photo, label) in enumerate(zip(photos, labels), 1):
        alt = f"{label} · {title}" if labeled else (title if i == 1 else f"{title} · imaginea {i}")
        thumbs.append(f'<button type="button" data-photo="{base}{photo}" data-photo-alt="{escape(alt)}" '
                      f'aria-label="{escape(label)} {i}" aria-pressed="{str(i == 1).lower()}">'
                      f'<img src="{base}{photo}" width="76" height="57" alt="" loading="lazy"></button>')
    credit_text = f'<p class="image-note">Imagini <a href="{OFFICIAL}">NOËL &amp; MARQUET</a></p>' if credit else ""
    controls = f'<div class="thumbs">{"".join(thumbs)}</div>' if len(photos) > 1 else ""
    return (f'<div class="gallery"><img data-gallery src="{base}{photos[0]}" width="700" height="525" alt="{escape(title)}">'
            f'{controls}{credit_text}</div>')


def products(site, noel):
    catalog = site.products
    for pid, (category, name, sources) in SELECTION.items():
        row = catalog[pid]
        official = noel.get(pid, [])
        photos = [photo.public for photo in official]
        if pid in WINDOW_PROFILE_CODES:
            photos = window_profile_gallery(WINDOW_PROFILE_CODES[pid])
        if not photos:
            for number, source in enumerate(sources, start=1):
                photo = f"assets/produs-{pid}-{number}.jpg"
                shutil.copyfile(REPO / source, OUT / photo)
                photos.append(photo)
        yield {
            "id": pid, "category": category, "name": name, "images": photos,
            "photo_labels": ([label for _, label in WINDOW_GALLERY] if pid in WINDOW_PROFILE_CODES
                             else [PHOTO_LABELS[photo.role] for photo in official]),
            "section_photo": (photos[-1] if pid in WINDOW_PROFILE_CODES else
                              next((photo.public for photo in official if photo.role == "sectiune"), "")),
            "path": f'produse/{row["slug_propus"]}/', "sku": row["cod_produs"],
            "cents": round(float(row["pret_cu_tva"]) * 100),
            "old_url": row["url_vechi"], "stock": availability(row),
            "specs": {label: row.get(f"atr: {field}", "") for label, field in (
                ("Lungime", "Lungime (mm)"), ("Înălțime", "Înălțime (mm)"),
                ("Lățime", "Lățime (mm)"), ("Material", "Material"), ("Finisaj", "Finisaj"),
                ("Unitate", "Unitate de masura")) if row.get(f"atr: {field}")},
        }


def window_profile_cards(site):
    for pid, code in WINDOW_PROFILE_CODES.items():
        if pid in SELECTION:
            continue
        row = site.products[pid]
        yield {
            "id": pid, "category": "exterior", "name": f"Ancadrament de fereastră {code}", "sku": code,
            "images": window_profile_gallery(code), "path": site.product_path(pid),
            "cents": round(float(row["pret_cu_tva"]) * 100), "stock": availability(row),
        }


def cards(items, base):
    return "".join(
        f'<article class="card" data-tile="{p["id"]}"><a href="{base}{anchor(p["path"])}">'
        f'<img src="{base}{p["images"][0]}" width="480" height="360" loading="lazy" alt="{escape(p["name"])}">'
        f'<div class="card-copy"><h3>{escape(p["name"])}</h3>'
        f'<strong>{currency(p["cents"])}</strong><small>TVA inclus</small>{stock_line(p["stock"])}</div></a></article>'
        for p in items
    )


def home_application_sections():
    shortcuts = (("Tapet", "tapet", "tapet"), ("Riflaje", "riflaje", "riflaje"),
                 ("Inspirație", "ghiduri", "interior-cover"))
    applications = (
        ("Tavan", "Cornișe discrete și rozete pentru tavan.", "tavan",
         "interior/cornisa-decorativa-interior/", "Vezi cornisele"),
        ("Perete", "Chenare care dau ritm unui perete simplu.", "perete",
         "interior/chenare-decorative-perete/", "Vezi chenarele"),
        ("Pardoseală", "Plinte care leagă peretele de pardoseală.", "pardoseala",
         "interior/plinta-polimer-decorativa/", "Vezi plintele"),
        ("Lumină", "Profile pentru benzi LED și iluminat indirect.", "lumina",
         "interior/profil-banda-led/", "Vezi profilele LED"),
    )
    quick_links = []
    for title, slug, image in shortcuts:
        photo = (interior_image("", image) if image in SECTIONS else
                 f'<img src="assets/amenajare/{image}.webp" width="640" height="252" alt="" loading="lazy" decoding="async">')
        quick_links.append(f'<a href="{slug}/index.html">{photo}<span>{title}</span></a>')
    tiles = "".join(
        f'<article class="application-card">{interior_image("", image)}<h3>{title}</h3><p>{description}</p>'
        f'<a class="button secondary" href="{anchor(path)}">{label}</a></article>'
        for title, description, image, path, label in applications
    )
    return f'''<nav class="wrap collection-shortcuts" aria-label="Colectii Deco&amp;Flair">{"".join(quick_links)}</nav>
        <section class="section application-section" id="colectii" aria-labelledby="aplicatii-titlu">
          <div class="wrap"><h2 id="aplicatii-titlu">Alege zona din interior</h2>
            <div class="application-grid">{tiles}</div>
          </div>
        </section>'''


def premium_services(site, base):
    cards_html = "".join(
        f'<li><a href="{base}{anchor(site.page_path(slug))}">'
        f'<img src="{base}assets/servicii/{image}" width="512" height="768" '
        f'alt="" loading="lazy" decoding="async"><h3>{escape(title)}</h3></a></li>'
        for slug, title, image in PREMIUM_SERVICES
    )
    return (
        '<section class="premium-services" id="servicii-premium" aria-labelledby="servicii-premium-titlu">'
        '<h2 id="servicii-premium-titlu">Servicii Premium Deco&amp;Flair</h2>'
        f'<ul class="premium-services-grid">{cards_html}</ul></section>'
    )


def carousel(title, section_id, path, product_cards):
    return f'''<section class="section wrap" id="{section_id}" data-carousel aria-labelledby="{section_id}-titlu">
      <div class="sectionhead"><div><h2 id="{section_id}-titlu">{title}</h2>
        <a class="textlink" href="{anchor(path)}">Explorează gama →</a></div>
        <div class="carousel-controls" hidden>
          <button type="button" class="button secondary" data-scroll="-1" aria-controls="{section_id}-lista" aria-label="Produsele anterioare">←</button>
          <button type="button" class="button secondary" data-scroll="1" aria-controls="{section_id}-lista" aria-label="Produsele următoare">→</button>
        </div></div>
      <div class="carousel-track" id="{section_id}-lista" tabindex="0" role="group" aria-label="{title}">{product_cards}</div>
    </section>'''


def home(items, site):
    selected = {item["id"]: item for item in items}
    interior = cards([selected[key] for key in ("75935", "75780", "83996", "75943", "75217")], "")
    exterior = cards([selected[key] for key in ("75687", "78705", "79222", "82922")], "")
    accent = site.product_path("82922")
    exterior += ('<article class="card"><a href="' + anchor(NCL113) + '">'
                 '<img src="assets/showroom/ncl113.jpg" alt="Colțar de exterior NCL113" width="480" height="360" loading="lazy">'
                 '<div class="card-copy"><h3>Colțar de exterior NCL113</h3><small>Cere detalii</small></div></a></article>')
    stories = (
        ("Lumina ascunsă în cornișă", "O lumină mai blândă pentru living, cu profile pentru bandă LED.", "lumina",
         "interior/profil-banda-led/", "Vezi cornișele LED"),
        ("Ancadrament și solbanc", "Finisează fereastra cu două profile care urmăresc aceleași linii.", "ferestre",
         WINDOW, "Vezi ancadramentele"),
        ("NCL113 la colț de fațadă", "Ia ca reper muchiile clădirii și alege ritmul bosajelor.", "colturi",
         NCL113, "Descoperă NCL113", (CORNER, "Vezi toate colțarele")),
        ("Accent 3D de mari dimensiuni", "Un singur element poate da proporție unui perete exterior amplu.", "accent",
         accent, "Vezi A113", (ACCENTS, "Vezi ornamentele 3D")),
    )
    story_cards = "".join(editorial_card("", *story) for story in stories)
    emit("", "Profile decorative pentru interior și exterior",
         "Profile decorative pentru interior și fațadă, termosistem, ancadramente, cornișe, brâuri și ghiduri cu modele de amenajare.",
         f'''<section class="hero wrap" aria-labelledby="titlu-homepage">
          <div class="hero-copy">
            <h1 id="titlu-homepage">Profile decorative, de la interior la fațadă.</h1>
            <p>De la un perete cu chenare la o fațadă cu relief. Vezi cum se potrivesc profilele în proiectul tău.</p>
            <a class="textlink" href="catalog-2027/">Răsfoiește catalogul 2027</a>
          </div>
          <picture class="hero-photo">
            <source media="(max-width: 700px)" srcset="assets/amenajare/prag-mobil.webp" width="720" height="570">
            <img src="assets/amenajare/prag-larg.webp" width="1086" height="487" fetchpriority="high"
              alt="Living cu chenare deschis spre terasa unei case moderne cu ancadramente simple">
          </picture>
        </section>
        <div class="wrap">{thermo_gallery()}</div>
        <section class="wrap section project-stories" id="idei-pentru-proiect">
          <div class="sectionhead"><h2>Detalii care fac proiectul</h2>
            <a class="textlink" href="ghiduri/index.html">Vezi ghidurile →</a></div>
          <div class="story-grid">{story_cards}</div>
        </section>
        {carousel("Selecție de interior", "produse-interior", "interior/", interior)}
        {wall_section()}
        {carousel("Selecție de exterior", "produse-exterior", "exterior/", exterior)}
        <div class="wrap">{exterior_zones()}</div>
        {home_application_sections()}
        <section class="wrap service-strip"><div><h2>Alege după proiect</h2>
          <p>Compară formele profilelor sau estimează câte bare îți trebuie.</p></div>
          <div class="inline"><a class="button secondary" href="cauta-dupa-forma/index.html">Caută după formă</a>
          <a class="button secondary" href="configuratoare/index.html">Configuratoare</a>
          <a class="button secondary" href="necesar-materiale/">Necesar materiale</a></div>
        </section>
        {custom_entry()}
        <section class="wrap section home-ambient" id="ambient" aria-labelledby="ambient-titlu">
          <picture>
            <source media="(max-width: 700px)" srcset="assets/amenajare/ambient-mobil.webp" width="768" height="600">
            <img src="assets/amenajare/ambient-larg.webp" width="1440" height="720" loading="lazy" decoding="async"
              alt="Living contemporan cu chenare în tonuri de fildeș și lumină indirectă la tavan">
          </picture>
          <div class="home-ambient-copy">
            <h2 id="ambient-titlu">Detaliile schimba spatiul</h2>
            <p>Alege profile care leaga proportiile camerelor de liniile fatadei.</p>
            <a class="button secondary" href="inspiratie/interior-si-fatada/index.html">Citeste ghidul de amenajare</a>
          </div>
        </section>
        <section class="wrap section" id="ghiduri"><div class="sectionhead"><h2>Ghiduri de amenajare</h2>
          <a class="textlink" href="ghiduri/index.html">Toate ghidurile →</a></div>{guide_cards(limit=3)}</section>
        <div class="wrap section">{premium_services(site, "")}</div>''',
         [{"@type": "WebSite", "name": BRAND, "url": url("")},
          {"@type": "OnlineStore", "name": BRAND, "legalName": "Deco & Flair Hub SRL", "url": url(""),
           "vatID": "RO54681700", "telephone": "+40765740280", "email": "office@decoflair.ro",
           "address": {"@type": "PostalAddress", "streetAddress": "Str. Renului nr. 3, Sector 2",
                       "addressLocality": "București", "addressCountry": "RO"},
           "sameAs": [address for _, address, _ in SOCIAL]}])


def product_page(product):
    p = product
    base = "../../"
    title = p["name"]
    category = p["category"]
    crumb, schema = breadcrumbs(base, (CATEGORIES[category][0], f"{category}/"), (title, p["path"]))
    specs = "".join(f"<dt>{escape(label)}</dt><dd>{escape(value)}"
                    f'{" mm" if value.isdecimal() and label in {"Lungime", "Înălțime", "Lățime"} else ""}</dd>'
                    for label, value in p["specs"].items())
    description = f'{title}. Consultă fotografiile, prețul și datele tehnice pentru proiectul tău.'
    stock = p["stock"]
    if stock["state"] == "available":
        max_units = min(999, stock["quantity"] or 999)
        action = f'''<form class="inline" data-add="{p["id"]}">
            <label>Cantitate<input class="quantity" name="quantity" type="number" value="1" min="1" max="{max_units}" required></label>
            <button class="button" type="submit">Adaugă în coș</button>
          </form><p role="status" data-add-status></p>'''
    else:
        action = stock_request(stock, title, p["sku"])
    emit(p["path"], title, description, f'''<div class="wrap inner">{crumb}
      <div class="detail">
        {gallery_markup(base, p["images"], title, p["photo_labels"],
                        credit=bool(p["photo_labels"]) and p["id"] not in WINDOW_PROFILE_CODES)}
        <div><h1>{escape(title)}</h1><p class="muted">Cod {escape(p["sku"])}</p>
          <p><span class="price">{currency(p["cents"])}</span> <small>TVA inclus</small></p>
          {stock_details(stock, p["old_url"])}
          {action}
          {whatsapp(title, p["sku"])}
          <h2>Detalii produs</h2><dl class="specs">{specs}</dl>
          <a class="textlink" href="{base}informatii/index.html">Informații despre livrare și retur</a>
        </div></div></div>''', [schema, {
            "@type": "Product", "name": title, "description": description,
            "sku": p["sku"], "image": [url(photo) for photo in p["images"]], "url": url(p["path"]),
        }])


def supporting_pages(items):
    base = "../"
    crumb, _ = breadcrumbs(base, ("Catalog", "catalog/"))
    options = "".join(f'<option value="{key}">{c[0]}</option>' for key, c in CATEGORIES.items())
    emit("catalog/", "Catalog și căutare", "Caută după denumire sau cod și filtrează catalogul.",
         f'''<div class="wrap inner">{crumb}<h1>Catalog</h1>
         <form class="filter" data-filter>
           <label>Caută produs<input type="search" name="q" placeholder="Denumire sau cod"></label>
           <div class="filter-field"><label for="catalog-category">Categorie</label><select id="catalog-category" name="category"><option value="">Toate</option>{options}</select></div>
           <div class="filter-field"><label for="catalog-sort">Ordonează</label><select id="catalog-sort" name="sort"><option value="">Selecția magazinului</option>
           <option value="asc">Preț crescător</option><option value="desc">Preț descrescător</option></select></div>
         </form>
         <p role="status" data-results></p>
         <div class="grid products" data-products>{cards(items, base)}</div>
         <p class="inline"><a class="textlink" href="../categorii/index.html">Toate categoriile →</a>
         <a class="textlink" href="../cauta-dupa-forma/index.html">Caută după formă →</a></p></div>''', catalog=False)
    crumb, _ = breadcrumbs(base, ("Coș", "cos/"))
    emit("cos/", "Coșul tău", "Revizuiește produsele și modifică numărul de bucăți.",
         f'''<div class="wrap inner">{crumb}<h1>Coșul tău</h1><div data-cart-lines></div>
         <p class="price" data-total aria-live="polite"></p>
         <p class="help">Coș de test. Prețurile provin din exportul din 9 decembrie 2026.</p>
         <div class="inline"><a class="button secondary" href="../catalog/index.html">Continuă cumpărăturile</a>
         <a class="button" data-checkout href="../finalizare/index.html" hidden>Vezi finalizarea</a></div></div>''', catalog=False)
    crumb, _ = breadcrumbs(base, ("Coș", "cos/"), ("Finalizare", "finalizare/"))
    emit("finalizare/", "Finalizare demonstrativă", "Rezumat al coșului pentru previzualizarea magazinului.",
         f'''<div class="wrap inner">{crumb}<h1>Rezumatul comenzii</h1>
         <div data-cart-lines></div><p class="price" data-total aria-live="polite"></p>
         <p class="help">În demo poți verifica produsele și cantitățile. Trimiterea comenzii și plata se activează după conectarea platformei.</p>
         <a class="button secondary" href="../cos/index.html">Înapoi la coș</a></div>''', catalog=False)
    base = "../../"
    guide = "inspiratie/interior-si-fatada/"
    crumb, schema = breadcrumbs(base, ("Inspirație", "inspiratie/"), ("Interior și fațadă", guide))
    emit(guide, "Cum alegi profilele decorative pentru interior și fațadă",
         "Un ghid pentru alegerea proporțiilor, a finisajului și a profilelor potrivite pentru interior și exterior.",
         f'''<div class="wrap inner">{crumb}
         <section class="landing"><div><span class="kicker">Ghid de amenajare</span>
         <h1>Cum asortezi profilele de interior cu cele de fațadă</h1></div>
         {interior_image(base, "interior-cover")}</section>
         <article class="prose">
         <h2>Pornește de la ferestre</h2><p>Într-o cameră cu ferestre înalte, păstrează aceeași direcție verticală când trasezi chenarele. La exterior, repetă aceeași lățime vizuală a ramei pe ferestre de dimensiuni apropiate.</p>
         <p><a href="{base}interior/index.html">Vezi profilele de interior</a> · <a href="{base}exterior/index.html">Vezi profilele de exterior</a></p>
         <h2>Verifică proporțiile pe perete</h2><p>Marchează conturul cu bandă de hârtie și privește-l din locul din care intri în cameră. Compară lățimi diferite lângă plintă, toc și mobilier înainte să stabilești cantitatea.</p>
         <h2>Lasă materialele să se vadă</h2><p>Un chenar vopsit în nuanța peretelui se citește prin umbră. Într-un colț de lectură poți folosi un singur perete cu <a href="{base}riflaje/index.html">riflaj</a>, ca accent de textură.</p>
         </article></div>''', [schema])

def link(base, path, title):
    return f'<a href="{base}{anchor(path)}">{escape(title)}</a>'


def link_tiles(base, entries):
    return '<ul class="link-tiles">' + "".join(
        f'<li><a href="{base}{anchor(path)}"><span>{escape(title)}</span>'
        f'<span aria-hidden="true">→</span></a></li>' for title, path in entries
    ) + "</ul>"


def intro(crumb, title, description="", image="", action=""):
    picture = f'<div class="page-visual">{image}</div>' if image else ""
    copy = f"<p>{escape(description)}</p>" if description else ""
    return (f'{crumb}<header class="page-intro{" with-visual" if picture else ""}">'
            f'<div><h1>{escape(title)}</h1>{copy}{action}</div>{picture}</header>')


def in_wrap(content):
    return f'<div class="wrap inner">{content}</div>'


def archive_list(site, base, ids, title="Modele din catalogul de migrare"):
    if not ids:
        return '<p class="muted">Momentan nu sunt modele în această categorie a exportului.</p>'
    listing = "".join(
        f'<li>{link(base, site.product_path(key), site.products[key]["nume"])}</li>' for key in ids
    )
    return (f'<details class="archive"><summary>{escape(title)} <span>({len(ids)})</span></summary>'
            f'<ul>{listing}</ul></details>')


def category_pages(site, items):
    overview = link_tiles("../", [(site.category_label(key), site.category_path(key))
                                  for key in site.children[""]])
    overview += link_tiles("../", [("Tablouri decorative handmade", "tablouri-decorative/")])
    crumb, schema = breadcrumbs("../", ("Categorii", "categorii/"))
    emit("categorii/", "Toate categoriile", "Explorează gamele Deco&Flair pentru interior și exterior.",
         in_wrap(intro(crumb, "Toate categoriile", "Alege o gamă și răsfoiește modelele după utilizare.")
                 + overview + archive_list(site, "../", [key for key, row in site.products.items()
                    if row["categorie_id"] not in site.categories], "Modele fără categorie în export")), [schema])
    for key, row in site.categories.items():
        path = site.category_path(key)
        base = "../" * path.count("/")
        title = site.category_label(key)
        crumb, schema = breadcrumbs(base, *site.category_trail(key))
        root = path.split("/")[0]
        theme = CATEGORIES.get(root)
        description = theme[1] if theme and row["parent_id"] == "" else row["meta_description"]
        picture = ambient(base, theme[2], theme[3]) if theme and row["parent_id"] == "" else ""
        if key in CATEGORY_SECTIONS:
            visual = CATEGORY_SECTIONS[key]
            css = "editorial-image technical-image" if visual in {"flexibil", "adezivi"} else "editorial-image"
            picture = interior_image(base, visual, css)
        exterior_root = path == "exterior/"
        action = ""
        if exterior_root:
            picture = (
                f'<img class="exterior-cover" src="{base}assets/configuratoare/fatada.webp" width="720" height="840" '
                'alt="Fațadă modernă cu ancadramente, solbancuri și cornișă discretă">'
            )
            action = f'<a class="button secondary" href="{base}configuratoare/ferestre/index.html">Calculează ancadramentele</a>'
        ids = site.category_items(key)
        featured = [item for item in items if item["id"] in ids]
        sections = link_tiles(base, [(site.category_label(child), site.category_path(child))
                                     for child in site.children[key]]) if site.children[key] else ""
        if sections:
            sections = '<section class="page-block"><h2>Explorează gama</h2>' + sections + "</section>"
        selection_id = ' id="selectie-demo"' if path == WINDOW else ""
        selection = (f'<section class="page-block"{selection_id}><h2>Din selecția demo</h2><div class="grid products">'
                     + cards(featured, base) + "</div></section>") if featured else ""
        source_text = editorial(row["descriere_html"], row["url_vechi"], base, site.routes, include_images=key not in CATEGORY_SECTIONS)
        reading = f'<section class="prose rich-body">{source_text}</section>' if source_text.strip() else ""
        showcase = ""
        if exterior_root:
            showcase = thermo_gallery(base) + exterior_zones(base)
        elif path == THERMO:
            showcase = thermo_gallery(base, category=True)
        elif path == RAILS:
            showcase = wall_section(base, category=True)
        elif path == CORNER:
            showcase = '<section class="page-block"><h2>Colțar în prim-plan</h2>' + editorial_card(
                base, "Colțar NCL113", "Vezi profilul și cere detalii pentru proiectul tău.", "colturi",
                NCL113, "Descoperă NCL113") + "</section>"
        content = (intro(crumb, title, description, picture, action) + showcase + sections + selection
                   + archive_list(site, base, ids) + reading)
        seo_title = row["meta_title"].split(" | Deco")[0] or title
        emit(path, seo_title, description or title, in_wrap(content), [schema],
             catalog=not (row["promo"] == "DA"))


def archive_products(site, featured, noel):
    live_preview = {p["id"] for p in featured}
    for key, row in site.products.items():
        if key in live_preview:
            continue
        path = site.product_path(key)
        base = "../../"
        title = row["nume"]
        category = row["categorie_id"]
        stock = availability(row)
        action = (f'<a class="button" href="{escape(row["url_vechi"])}">Comandă pe Deco&amp;Flair.ro</a>'
                  if stock["state"] == "available" else stock_request(stock, title, row["cod_produs"]))
        trail = site.category_trail(category) if category in site.categories else [("Categorii", "categorii/")]
        crumb, schema = breadcrumbs(base, *trail, (title, path))
        image = source_image(row["imagine_principala"])
        picture = f'<img src="{escape(image)}" width="640" height="480" alt="{escape(title)}">' if image else ""
        official = noel.get(key, [])
        window_photos = window_profile_gallery(WINDOW_PROFILE_CODES[key]) if key in WINDOW_PROFILE_CODES else []
        if window_photos:
            picture = gallery_markup(base, window_photos, title, [label for _, label in WINDOW_GALLERY])
        elif official:
            picture = gallery_markup(base, [photo.public for photo in official], title,
                                     [PHOTO_LABELS[photo.role] for photo in official], credit=True)
        details = editorial(row["descriere_html"], row["url_vechi"], base, site.routes,
                            include_images=not (official or window_photos))
        parts = [f'<dt>{label}</dt><dd>{escape(row[field])}</dd>' for label, field in (
            ("Producător", "producator"), ("Material", "atr: Material"), ("Lungime (mm)", "atr: Lungime (mm)"),
            ("Înălțime (mm)", "atr: Înălțime (mm)"), ("Lățime (mm)", "atr: Lățime (mm)"),
            ("Aplicabilitate", "atr: Aplicabilitate")) if row[field]]
        tech = '<dl class="specs">' + "".join(parts) + "</dl>" if parts else ""
        product_data = {"@type": "Product", "name": title, "sku": row["cod_produs"], "url": url(path)}
        if window_photos:
            product_data["image"] = [url(photo) for photo in window_photos]
        elif official:
            product_data["image"] = [url(photo.public) for photo in official]
        elif image:
            product_data["image"] = image
        summary = (f'<p>Cod produs: <strong>{escape(row["cod_produs"])}</strong></p>'
                   + stock_details(stock, row["url_vechi"]) + action + " " + whatsapp(title, row["cod_produs"]))
        emit(path, title, row["meta_description"] or title, in_wrap(intro(crumb, title, image=picture, action=summary)
             + f'<div class="prose rich-body">{tech}{details}</div>'), [schema, product_data], catalog=False, canonical_preview=True)


def service_pages(site):
    entries = [(detail[0], site.page_path(slug)) for slug, detail in SERVICES.items()]
    crumb, schema = breadcrumbs("../", ("Servicii", "servicii/"))
    content = intro(crumb, "Servicii pentru proiectul tău",
                    "Alege sprijinul de care ai nevoie, de la selecția profilelor la personalizarea fațadei.",
                    ambient("../", "living-chenare", "Living cu chenare decorative și canapea din in", hero=True))
    emit("servicii/", "Servicii de amenajare și proiectare", "Consultanță, randări 3D, profile la comandă și parteneriate.",
         in_wrap(content + premium_services(site, "../")), [schema])
    for slug, (name, desc, asset, cta) in SERVICES.items():
        path = site.page_path(slug)
        base = "../../"
        crumb, schema = breadcrumbs(base, ("Servicii", "servicii/"), (name, path))
        picture = ambient(base, asset, "", hero=asset == "living-chenare", square=asset == "fatada-ghid")
        action = f'<a class="button" href="{base}contact/index.html">{escape(cta)} →</a>'
        row = site.pages[slug]
        body = editorial(row["content_html"], row["url"], base, site.routes)
        other = [(title, dest) for title, dest in entries if dest != path]
        emit(path, name, desc, in_wrap(intro(crumb, name, desc, picture, action)
             + f'<section class="prose rich-body">{body}</section><section class="page-block"><h2>Alte servicii</h2>'
             + link_tiles(base, other) + "</section>"), [schema, {
                 "@type": "Service", "name": name, "description": desc, "url": url(path),
                 "provider": {"@type": "Organization", "name": BRAND, "url": url("")},
             }])


def article_media(article):
    local = {}
    hero = ""
    if not article["imagini"]:
        return local, hero
    folder = f'assets/editorial/{article["slug"]}/'
    for asset in article["imagini"]:
        original = asset["fisier"]
        source = EXPORT / "blog" / "articole" / article["slug"] / original
        if not source.is_file():
            continue
        target = folder + source.name
        dest = OUT / target
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        local[original] = target
        if asset["rol"] == "principala":
            hero = target
    return local, hero


def blog_pages(site):
    article_media_by_slug = {row["slug"]: article_media(row) for row in site.articles}
    for theme in site.blog_categories:
        path = site.blog_path(theme)
        base = "../" * path.count("/")
        main = path == "inspiratie/"
        title = "Inspirație și ghiduri" if main else theme["name"]
        trail = [("Inspirație", "inspiratie/")]
        if not main:
            trail.append((title, path))
        crumb, schema = breadcrumbs(base, *trail)
        description = "Idei de amenajare, detalii de montaj și proiecte pentru interior și fațadă." if main else theme["meta_description"]
        subjects = link_tiles(base, [(x["name"], site.blog_path(x)) for x in site.blog_categories if x["slug"] != "blog"]) if main else ""
        topic_rows = site.articles if main else [row for row in site.articles if row["url"] in theme["post_urls"]]
        listing = []
        for i, row in enumerate(topic_rows):
            _, hero = article_media_by_slug[row["slug"]]
            section_key = ARTICLE_SECTIONS.get(row["slug"])
            photo = (interior_image(base, section_key) if section_key else
                     f'<img src="{base}{hero}" alt="" width="360" height="224" loading="lazy">' if hero and i < 3 else "")
            listing.append(f'<article class="feature">{photo}<h2>{link(base, site.article_path(row), row["title"])}</h2>'
                           f'<p>{escape(row["meta_description"])}</p></article>')
        guide = ""
        if main:
            guide = link_tiles(base, [
                ("Cum asortezi profilele de interior cu cele de fațadă", "inspiratie/interior-si-fatada/"),
                ("Portofoliu", "inspiratie/portofoliu/"),
                ("Ghiduri de amenajare", "ghiduri/"),
            ])
        content = intro(crumb, title, description) + subjects + guide + '<div class="feature-grid">' + "".join(listing) + "</div>"
        emit(path, title, description, in_wrap(content), [schema])
    for row in site.articles:
        title = row["title"]
        path = site.article_path(row)
        base = "../../../"
        crumb, schema = breadcrumbs(base, ("Inspirație", "inspiratie/"), (title, path))
        media, hero = article_media_by_slug[row["slug"]]
        local = {name: base + target for name, target in media.items()}
        section_key = ARTICLE_SECTIONS.get(row["slug"])
        image = (interior_image(base, section_key) if section_key else
                 f'<img src="{base}{hero}" alt="" width="640" height="440">' if hero else "")
        body = editorial(row["content_html_local"], row["url"], base, site.routes, local)
        markup = {"@type": "BlogPosting", "headline": title, "description": row["meta_description"], "url": url(path)}
        if section_key:
            markup["image"] = url(interior_picture(section_key)[0])
        elif hero:
            markup["image"] = url(hero)
        for field, attr in (("date_published", "datePublished"), ("date_modified", "dateModified")):
            if row[field]:
                markup[attr] = row[field].replace(" ", "T")
        if row["author"]:
            markup["author"] = {"@type": "Person", "name": row["author"]}
        emit(path, row["meta_title"] or title, row["meta_description"], in_wrap(
             intro(crumb, title, row["meta_description"], image)
             + f'<article class="prose rich-body">{body}</article>'
             + "".join(f'<p class="inline"><a class="button secondary" href="{base}{category}index.html">{label}</a>'
                       f'<a class="textlink" href="{base}ghiduri/index.html">Toate ghidurile →</a></p>'
                       for _, _, _, story, category, label in GUIDES if story == path)), [schema, markup])


def information_pages(site):
    for slug, row in site.pages.items():
        if not slug or slug in SERVICES or slug == "catalog-produse-decoflair":
            continue
        path = site.page_path(slug)
        base = "../" * path.count("/")
        title = row["title"].split(" – Deco&Flair")[0]
        legal = slug in POLICIES
        trail = [(title, path)]
        if path.startswith("informatii/"):
            trail.insert(0, ("Informații", "informatii/"))
        if path.startswith("inspiratie/"):
            trail.insert(0, ("Inspirație", "inspiratie/"))
        crumb, schema = breadcrumbs(base, *trail)
        body = editorial(row["content_html"], row["url"], base, site.routes)
        note = (f'<p class="help">Text din magazinul actual, disponibil aici pentru revizie înainte de lansare. '
                f'<a href="{escape(row["url"])}">Consultă pagina în vigoare</a>.</p>') if legal else ""
        emit(path, title, row["meta_description"], in_wrap(intro(crumb, title)
             + f'<article class="prose rich-body">{note}{body}</article>'), [schema], catalog=not legal)
    contact = '''<div class="feature-grid"><section class="feature"><h2>Consultanță și comenzi</h2>
      <p><a href="tel:+40765740280">0765 740 280</a><br>Luni–vineri, 07:30–16:00</p>
      <a class="button secondary" href="https://decoflair.ro/contact">Deschide formularul de contact</a></section>
      <section class="feature"><h2>Deco &amp; Flair Hub SRL</h2><p>Str. Renului nr. 3, Sector 2, București<br>
      CUI RO 54681700 · ONRC J2026031505008</p></section></div>'''
    contact_crumb, contact_schema = breadcrumbs("../", ("Contact", "contact/"))
    emit("contact/", "Contact", "Contactează echipa Deco&Flair pentru produse, proiecte și comenzi.",
         in_wrap(intro(contact_crumb, "Contact", "Spune-ne ce vrei să amenajezi și în ce etapă e proiectul.") + contact), [contact_schema])
    info = [(site.pages[slug]["title"].split(" – Deco&Flair")[0], site.page_path(slug)) for slug in (
        "plata-si-livrare", "politica-retur", "sugestii-si-reclamatii", "termeni-si-conditii",
        "politica-de-confidentialitate", "politica-de-utilizare-a-cookie-urilor")]
    info.extend([("Contact", "contact/"), ("Formular de retur", "retur/")])
    crumb, schema = breadcrumbs("../", ("Informații magazin", "informatii/"))
    emit("informatii/", "Informații magazin", "Plată, livrare, retur și termeni.",
         in_wrap(intro(crumb, "Informații magazin", "Găsește informații despre comenzi, livrare, retur și datele tale.")
                 + link_tiles("../", info)), [schema], catalog=False)
    utilities = [
        ("cont/", "Contul tău", "Autentifică-te pe magazinul actual pentru a consulta datele și istoricul comenzilor.", "contul-meu"),
        ("retur/", "Formular de retur", "Folosește formularul magazinului actual pentru o comandă existentă.", "formular-retur"),
        ("newsletter/", "Newsletter", "Gestionează abonarea prin contul de pe magazinul actual.", "newsletter"),
    ]
    for path, title, desc, source in utilities:
        crumb, _ = breadcrumbs("../", (title, path))
        action = f'<a class="button secondary" href="https://decoflair.ro/{source}">Continuă pe decoflair.ro →</a>'
        emit(path, title, desc, in_wrap(intro(crumb, title, desc, action=action)), catalog=False)


def brand_pages(site):
    crumb, schema = breadcrumbs("../", ("Branduri", "branduri/"))
    entries = sorted([(row["name"], site.brand_path(row)) for row in site.brands])
    emit("branduri/", "Branduri", "Găsește producătorii din catalogul Deco&Flair.",
         in_wrap(intro(crumb, "Branduri", "Alege producătorul pentru a vedea modelele disponibile în export.")
                 + link_tiles("../", entries)), [schema])
    for row in site.brands:
        path = site.brand_path(row)
        title = row["name"]
        crumb, schema = breadcrumbs("../../", ("Branduri", "branduri/"), (title, path))
        ids = [str(pid) for pid in row["product_ids"] if str(pid) in site.products]
        description = row["meta_description"] or f"Modele {title} în catalogul Deco&Flair."
        emit(path, title, description, in_wrap(intro(crumb, title, description)
             + archive_list(site, "../../", ids)), [schema])


def tool_pages(items, site):
    by_id = {p["id"]: p for p in items}
    shapes = [
        ("plat", "Plat", "Profil cu față plană, potrivit pentru o linie discretă.", "75780"),
        ("curb", "Rotunjit", "Brâu cu relief rotunjit pentru chenare și accente interioare.", "75935"),
        ("trepte", "În trepte", "Profil de fațadă cu retrageri și muchii distincte.", "78705"),
        ("trepte", "În trepte", "Cornișă cu relief pronunțat pentru partea superioară a fațadei.", "79222"),
        ("lumina", "Scafă curbată pentru LED", "Secțiune curbată pentru lumină indirectă.", "83996"),
    ]
    options = dict((code, title) for code, title, _, _ in shapes)
    choices = "".join(f'<option value="{code}">{title}</option>' for code, title in options.items())
    shape_cards = "".join(
        f'<article class="card shape-card" data-shape="{code}" data-zone="{by_id[pid]["category"]}">'
        f'<a href="../{anchor(by_id[pid]["path"])}"><img src="../{by_id[pid]["section_photo"] or by_id[pid]["images"][0 if pid == "83996" else 1]}" '
        f'alt="Imagine de catalog pentru {escape(by_id[pid]["name"])}" width="480" height="360" loading="lazy">'
        f'<div class="card-copy"><h3>{escape(by_id[pid]["name"])}</h3><p>{desc}</p></div></a></article>'
        for code, _, desc, pid in shapes
    )
    crumb, _ = breadcrumbs("../", ("Caută după formă", "cauta-dupa-forma/"))
    shape_panel = f'''<form class="filter" data-shape-filter>
      <div class="filter-field"><label for="profile-shape">Forma</label><select id="profile-shape" name="shape">
        <option value="">Toate formele</option>{choices}</select></div>
      <div class="filter-field"><label for="profile-zone">Utilizare</label><select id="profile-zone" name="zone">
        <option value="">Interior și exterior</option><option value="interior">Interior</option>
        <option value="exterior">Exterior</option></select></div></form>
      <p role="status" data-shape-status></p><div class="grid products shape-grid">{shape_cards}</div>
      <p><a class="textlink" href="../configuratoare/index.html">Calculează necesarul pentru proiect →</a></p>'''
    emit("cauta-dupa-forma/", "Caută profile decorative după formă",
         "Filtrează selecția de profile după geometrie și utilizare.",
         in_wrap(intro(crumb, "Caută după formă",
                       "Compară forma profilelor din selecția demo și verifică secțiunea din fișa produsului.")
                 + shape_panel), catalog=False)

    calculators = [
        ("plinte", "Plinte pentru o cameră", "Calculează din perimetru sau din lungimile măsurate pe fiecare tronson.",
         "75780", "Plintă albă profilată la întâlnirea peretelui cu pardoseala",
         "Alătură plinta FD2 și cornișa Z11. Repetă același alb la pardoseală și la tavan.",
         "75217", "Vezi cornișa Z11"),
        ("chenare", "Chenare de perete", "Calculează barele pentru chenare de aceeași dimensiune, refolosind resturile potrivite.",
         "75935", "Perete cu chenare decorative și ușă cu ancadrament",
         "Construiește un perete decorativ din brâuri WL1. Dacă vrei să pui în valoare relieful, completează-l cu lumină indirectă din cornișa IL18.",
         "83996", "Vezi cornișa LED IL18"),
        ("ferestre", "Ancadramente de fereastră", "Calculează barele pentru trei sau patru laturi la ferestre de aceeași dimensiune.",
         "78705", "Fereastră de vilă cu ancadrament pe fațadă și solbanc",
         "Asociază ancadramentul NA147 pe trei laturi cu solbancul NS110. Măsoară solbancul separat și verifică secțiunile înainte de comandă.",
         "77714", "Vezi solbancul NS110"),
    ]
    crumb, schema = breadcrumbs("../", ("Configuratoare", "configuratoare/"))
    entries = "".join(f'<article class="feature config-card">{config_image("../", key, alt)}'
                      f'<h2>{link("../", f"configuratoare/{key}/", title)}</h2>'
                      f'<p>{escape(desc)}</p></article>' for key, title, desc, _, alt, *_ in calculators)
    if (REPO / "decoflairhub-configurator-chenare/dist/index.html").exists():
        entries += ('<article class="feature config-card">'
                    '<img class="config-image" src="compozitie-perete/imagini/inspiratie/lambriu-brau-verde.webp" '
                    'width="768" height="490" alt="Perete cu chenare sus și jos, despărțite de un brâu" decoding="async">'
                    '<h2><a href="compozitie-perete/index.html">Compoziție pe perete</a></h2>'
                    '<p>Alege câte chenare pui pe perete, vezi compoziția la scară și primește necesarul de baghete.</p></article>')
    emit("configuratoare/", "Configuratoare pentru profile decorative", "Estimează necesarul pentru plinte, chenare și ferestre.",
         in_wrap(intro(crumb, "Configuratoare", "Introdu cotele proiectului și vezi de câte bare ai nevoie.")
                 + f'<div class="feature-grid">{entries}</div>'
                 '<div class="inline"><a class="button secondary" href="../necesar-materiale/">Necesar materiale</a>'
                 '<a class="button secondary" href="../produse-la-comanda/">Arcade și coloane la comandă</a></div>'), [schema])
    for key, title, desc, pid, alt, pairing, related_id, related_title in calculators:
        path = f"configuratoare/{key}/"
        base = "../../"
        crumb, schema = breadcrumbs(base, ("Configuratoare", "configuratoare/"), (title, path))
        width = "Lățimea camerei" if key == "plinte" else "Lățimea pe linia de tăiere"
        height = "Lungimea camerei" if key == "plinte" else "Înălțimea pe linia de tăiere"
        width_default, height_default = ("4", "5") if key == "plinte" else ("1.2", "1.5")
        controls = ('''<label>Goluri de ușă, total (m)<input name="openings" type="number" min="0"
                     max="100" step="0.001" value="0.9" required></label>
                     <label class="config-wide">Tronsoane măsurate (m), opțional
                       <textarea name="runs" rows="2" maxlength="1600" placeholder="4; 5; 4; 2,1; 2"></textarea>
                       <small>Separă cotele prin punct și virgulă. Dacă le introduci, folosim tronsoanele, cu golurile deja scăzute.</small>
                     </label>''' if key == "plinte" else
                    '''<label>Număr de rame<input name="count" type="number" min="1" max="200" value="1" required></label>''')
        if key == "ferestre":
            controls += '''<label for="window-sides">Contur</label><select id="window-sides" name="sides">
              <option value="3">Trei laturi, fără baza ferestrei</option>
              <option value="4">Patru laturi</option></select>'''
        product = by_id[pid]
        bar = float(site.products[pid]["atr: Lungime (mm)"]) / 1000
        guide = {
            "plinte": "Pentru un necesar mai apropiat de montaj, măsoară separat porțiunile dintre colțuri și uși. Tronsoanele mai lungi decât o bară includ îmbinări.",
            "chenare": "Măsoară toate laturile pe aceeași linie a profilului. Pentru dimensiuni diferite, calculează separat fiecare grup.",
            "ferestre": "Introdu cotele profilului după trasaj. Dacă alegi trei laturi, solbancul se calculează separat.",
        }[key]
        panel = f'''<div class="config-layout"><form class="config-form" data-config="{key}">
          <label>{width} (m)<input name="width" type="number" min="0.01" max="100" step="0.001" value="{width_default}" required></label>
          <label>{height} (m)<input name="height" type="number" min="0.01" max="100" step="0.001" value="{height_default}" required></label>
          {controls}
          <label>Lungimea unei bare (m)<input name="bar" type="number" min="0.1" max="12" step="0.001" value="{bar:g}" required></label>
          <label>Grosimea tăieturii (mm)<input name="kerf" type="number" min="0" max="10" step="1" value="3" required></label>
          <label>Rezervă liniară (%)<input name="reserve" type="number" min="0" max="50" step="1" value="0" required></label>
          <button type="submit" class="button">Calculează necesarul</button>
        </form><div class="config-note">
          <h2>Necesar orientativ</h2><p data-config-result role="status">Completează dimensiunile și calculează.</p>
          <p>{escape(guide)}</p>
          <p>Model de referință: {link(base, product["path"], product["name"])}</p>
        </div></div>
        <section class="page-block config-pairing"><h2>Cu ce îl poți combina</h2>
          <p>{escape(pairing)}</p>{link(base, site.product_path(related_id), related_title)}
        </section>'''
        emit(path, title, desc, in_wrap(intro(crumb, title, desc, config_image(base, key, alt))
             + panel + config_adhesives(site, base, key)), [schema])


def config_image(base, key, alt):
    return (f'<img class="config-image" src="{base}assets/configuratoare/{key}.webp" width="768" height="490" '
            f'alt="{escape(alt)}" decoding="async">')


def config_adhesives(site, base, key):
    if key == "ferestre":
        material = "Pentru modelul NA147, din polistiren expandat acoperit cu rășină."
        products = (
            ("77239", "ADRO-FIX pentru exterior", "Lipirea profilului pe suportul pregătit conform fișei sistemului.", ""),
            ("84467", "ADRo-Kit A+B", "Material bicomponent pentru îmbinările dintre profile.", ""),
        )
        controls = ""
    else:
        model = "FD2" if key == "plinte" else "WL1"
        material = f"Pentru modelul {model} WALLSTYL, din polimer dur HDPS."
        products = (
            ("77207", "ADEFIX 310 ml", "Lipire pe suport absorbant, la interior uscat.", "absorbant"),
            ("83016", "ADEFIX PLUS 290 ml", "Lipire pe suport neabsorbant sau în spații umede la interior, conform fișei producătorului.", "special"),
        )
        controls = '''<label>Condiții de montaj<select data-substrate>
          <option value="absorbant">Suport absorbant, interior uscat</option>
          <option value="special">Suport neabsorbant sau spațiu umed</option>
        </select></label>'''
    cards = []
    for pid, title, detail, variant in products:
        preferred = variant == "absorbant"
        match = f' data-adhesive-for="{variant}"' if variant else ""
        status = (f'<small data-adhesive-selected{"" if preferred else " hidden"}>Pentru condițiile alese</small>'
                  if variant else "")
        cards.append(f'<article class="feature{" adhesive-preferred" if preferred else ""}"{match}>'
                     f'<h3>{link(base, site.product_path(pid), title)}</h3>{status}<p>{escape(detail)}</p></article>')
    return (f'<section class="page-block config-adhesives"><h2>Adezivi recomandați</h2>'
            f'<p>{material}</p>{controls}<div class="feature-grid">{"".join(cards)}</div>'
            f'<a class="textlink" href="{base}servicii/consultanta-premium/index.html">Cere ajutor pentru montaj</a></section>')


def showroom_pages():
    title = "Ghiduri și idei de amenajare"
    crumb, schema = breadcrumbs("../", (title, "ghiduri/"))
    desc = "Pornește de la o amenajare, vezi proporțiile și găsește profilele pentru proiectul tău."
    emit("ghiduri/", title, desc, in_wrap(intro(crumb, title, desc) + guide_cards("../")), [schema])
    for path, title, description, label, destination in (
        ("tablouri-decorative/", "Tablouri decorative handmade",
         "În curând, tablouri lucrate manual din lemn și alte materiale, pentru pereți cu textură.", "Idei pentru pereți", "ghiduri/"),
        ("b2b/", "Deco&Flair Hub pentru profesioniști",
         "În curând, un spațiu pentru arhitecți, designeri, echipe de montaj și viitorii parteneri ai Deco&Flair Hub.",
         "Contactează echipa", "contact/"),
    ):
        crumb, schema = breadcrumbs("../", (title, path))
        action = f'<a class="button secondary" href="../{anchor(destination)}">{label}</a>'
        emit(path, title, description, in_wrap(intro(crumb, title, description, action=action)), [schema], catalog=False)
    title = "Accesibilitate"
    crumb, schema = breadcrumbs("../", (title, "accesibilitate/"))
    desc = "Opțiuni de afișare și contact pentru asistență."
    emit("accesibilitate/", title, desc, in_wrap(intro(crumb, title, desc) + """
       <section class="prose rich-body"><h2>Opțiuni de afișare</h2>
       <p>Din butonul Accesibilitate poți mări textul, crește contrastul, sublinia legăturile și reduce mișcarea.
       Setările se aplică pe paginile vizitate din același browser. Poți reveni oricând la setările inițiale.</p>
       <h2>Cere ajutor</h2><p>Dacă întâmpini dificultăți, scrie la
       <a href="mailto:office@decoflair.ro">office@decoflair.ro</a> sau sună la
       <a href="tel:+40765740280">0765 740 280</a>. Include pagina și acțiunea pe care doreai să o faci.</p></section>
       """), [schema], catalog=False)
    title = "Colțar decorativ de exterior NCL113"
    base = "../../"
    crumb, schema = breadcrumbs(base, ("Exterior", "exterior/"), ("Colțare", CORNER), (title, NCL113))
    desc = "Profil de accent pentru colțurile fațadelor. Consultă imaginile produsului și cere o ofertă pentru proiectul tău."
    photos = '<div class="guide-grid">' + "".join(
        f'<img src="{base}assets/showroom/ncl113{suffix}.jpg" width="480" height="360" alt="{alt}">'
        for suffix, alt in (("", "Colțar NCL113"), ("-sectiune-1", "Secțiunea colțarului NCL113"),
                            ("-sectiune-2", "Vedere tehnică NCL113"))) + "</div>"
    status = stock_line({"state": "confirm", "quantity": None})
    action = f'<p class="stock-details">{status}</p>' + stock_request({"state": "order"}, title, "NCL113") + whatsapp(title, "NCL113")
    emit(NCL113, title, desc, in_wrap(intro(crumb, title, desc, action=action) + photos
         + f'<section class="section"><h2>Idee de aplicare pe fațadă</h2>{picture(base, "colturi", "Fațadă cu bosaje la colț")} '
           '<p>Ambianță ilustrativă pentru amplasarea colțarelor.</p></section>'), [schema, {
             "@type": "Product", "name": title, "sku": "NCL113", "image": url("assets/showroom/ncl113.jpg"), "url": url(NCL113),
         }], canonical_preview=True)


def site_map(site):
    crumb, schema = breadcrumbs("../", ("Harta site-ului", "harta-site/"))
    content = intro(crumb, "Harta site-ului", "Explorează catalogul, serviciile, ghidurile și informațiile magazinului.")
    sections = [
        ("Categorii", [(site.category_label(key), site.category_path(key)) for key in site.categories]),
        ("Alegere și servicii", [("Caută după formă", "cauta-dupa-forma/"), ("Configuratoare", "configuratoare/"),
                               ("Catalog 2027", "catalog-2027/"), ("Necesar materiale", "necesar-materiale/"),
                               ("Arcade și coloane la comandă", "produse-la-comanda/"),
                               *((details[0], site.page_path(slug)) for slug, details in SERVICES.items())]),
        ("Inspirație și magazin", [("Articole", "inspiratie/"), ("Ghiduri", "ghiduri/"), ("Portofoliu", "inspiratie/portofoliu/"),
                                  ("Parteneri B2B", "b2b/"), ("Tablouri decorative", "tablouri-decorative/"),
                                  ("Contact", "contact/"), ("Despre Deco&Flair", "despre-noi/"),
                                  ("Branduri", "branduri/"), ("Informații magazin", "informatii/"),
                                  ("Cont", "cont/"), ("Formular de retur", "retur/"), ("Newsletter", "newsletter/")]),
    ]
    for title, entries in sections:
        content += f'<section class="page-block"><h2>{title}</h2>{link_tiles("../", entries)}</section>'
    emit("harta-site/", "Harta site-ului", "Categorii, servicii și informații pentru clienți.",
         in_wrap(content), [schema])


def brand_preview():
    title = "Variante de antet"
    crumb, _ = breadcrumbs("../", (title, "identitate/"))
    variants = [
        ("studio", "Simbol original, antet ivoriu", "Simbolul auriu și numele Deco&Flair Hub formează o singură semnătură."),
        ("heritage", "Logo original, antet cărbune", "Sigla aurie integrală și meniul împart același fundal închis."),
        ("type", "Semnătură tipografică", "Numele complet, într-o singură linie, pe fundalul deschis al magazinului."),
    ]
    content = [intro(crumb, title, "Alege o variantă pentru a o vedea în antet. Varianta aleasă se păstrează când navighezi în fila curentă.")]
    content.append('<fieldset class="brand-options"><legend>Previzualizează sigla</legend>')
    for i, (key, name, desc) in enumerate(variants):
        checked = " checked" if i == 0 else ""
        content.append(f'''<label class="brand-option"><input type="radio" name="header-design" value="{key}"{checked}>
          <span><strong>{name}</strong><span class="brand-description">{desc}</span></span></label>''')
    content.append('</fieldset>')
    content.append('<p><a class="textlink" href="../index.html">Înapoi la demo →</a></p>')
    emit("identitate/", title, "Compară cele trei direcții pentru sigla Deco&Flair Hub.",
         in_wrap("".join(content)), catalog=False)


def migration(site, featured):
    display_ids = {row["id"] for row in featured}
    with (OUT / "mapare-migrare.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["tip", "id", "url_vechi", "url_destinatie_propusa", "stare", "recomandare_sursa"])
        seen = set()
        for row, target in site.redirect_rows():
            kind, key = row["tip"], row["id"]
            if target not in RENDERED:
                raise ValueError(f'Rută nemapată: {row["url_vechi"]}')
            status = "verificare destinație înainte de 301"
            if kind == "produs" and key not in display_ids:
                status = "decizie de listare înainte de 301"
            elif target not in SITE_PAGES:
                status = "verificare pagină comercială sau utilitară"
            writer.writerow([kind, key, row["url_vechi"], url(target), status, row["recomandare"]])
            seen.add(old_key(row["url_vechi"]))
        for old, target in site.routes.items():
            if old not in seen and target in RENDERED:
                old_path, query = old
                source = "https://decoflair.ro" + old_path + (f"?{query}" if query else "")
                writer.writerow(["rută suplimentară", "", source, url(target), "verificare înainte de 301", ""])
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in SITE_PAGES:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = url(path)
    ET.ElementTree(sitemap).write(OUT / "sitemap-lansare.xml", encoding="utf-8", xml_declaration=True)
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    copy_window_profiles()
    showroom_assets = OUT / "assets/showroom"
    showroom_assets.mkdir(exist_ok=True)
    for name, file in (
        ("ncl113.jpg", "NCL113-01-produs.jpg"), ("ncl113-sectiune-1.jpg", "NCL113-02-sectiune.jpg"),
        ("ncl113-sectiune-2.jpg", "NCL113-03-sectiune.jpg"),
    ):
        shutil.copyfile(REPO / "decoflairhub-selectie-exterior/imagini/NCL113" / file, showroom_assets / name)
    service_assets = OUT / "assets/servicii"
    service_assets.mkdir(exist_ok=True)
    for _, _, image in PREMIUM_SERVICES:
        shutil.copyfile(REPO / "decoflair-servicii-2027-panorama" / image, service_assets / image)
    for name in ("store.css", "store.js", "project-tools.js", "showroom.js"):
        shutil.copyfile(ROOT / name, OUT / name)
    site = Migration()
    noel = {}
    available = {section(key)[0] for key in SECTIONS.keys() - MODERN_INTERIORS.keys()}
    for key in site.category_items("136"):
        photos, _, _ = gallery(site.products[key])
        if photos:
            noel[key] = photos
            available.update(photos)
    asset_dir = OUT / "assets/noel-marquet"
    asset_dir.mkdir(exist_ok=True)
    for photo in available:
        shutil.copyfile(photo.file, OUT / photo.public)
    print(f"NOËL & MARQUET: {len(noel)}/{len(site.category_items('136'))} fișe, {len(available)} imagini.")
    product_data(site, OUT, noel)
    shutil.copyfile(REPO / "decoflair-film-brand/assets/logo-wide.png", OUT / "assets/logo-decoflair.png")
    items = list(products(site, noel))
    item_ids = {item["id"] for item in items}
    listed = items + [item for item in window_profile_cards(site) if item["id"] not in item_ids]
    (OUT / "catalog.js").write_text("window.catalog = " + json.dumps(listed, ensure_ascii=False) + ";\n", encoding="utf-8")
    home(items, site)
    category_pages(site, listed)
    for item in items:
        product_page(item)
    supporting_pages(listed)
    archive_products(site, items, noel)
    service_pages(site)
    blog_pages(site)
    information_pages(site)
    brand_pages(site)
    tool_pages(items, site)
    for path, title, description, view in (
        ("necesar-materiale/", "Necesar de materiale", "Calculează consumabilele pentru profile de interior și exterior.", materials_view),
        ("produse-la-comanda/", "Arcade și coloane la comandă", "Alege modelul și adaugă cotele pentru cererea de ofertă.", quotation_view),
    ):
        crumb, schema = breadcrumbs("../", (title, path))
        content = intro(crumb, title, description) + view("../")
        if view is materials_view:
            content = f'<div class="materials-page">{content}</div>'
        emit(path, title, description, in_wrap(content), [schema], catalog=False)
    configurator = REPO / "decoflairhub-configurator-chenare/dist"
    if (configurator / "index.html").exists():
        shutil.copytree(configurator, OUT / "configuratoare/compozitie-perete", dirs_exist_ok=True)
    showroom_pages()
    site_map(site)
    brand_preview()
    migration(site, items)


if __name__ == "__main__":
    main()
