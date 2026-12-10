"""Build the Deco&Flair Hub storefront prototype from the public migration export."""
import csv
import json
import shutil
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
EXPORT = REPO / "decoflair-export-migrare"
OUT = ROOT / "dist"
DOMAIN = "https://decoflairhub.ro"
BRAND = "Deco&Flair Hub"

CATEGORIES = {
    "interior": ("Profile decorative de interior", "Chenare de perete, plinte și cornișe pentru lumină indirectă.",
                 "interior-chenare", "Hol luminos cu chenare decorative vopsite în verde salvie"),
    "exterior": ("Profile decorative de exterior", "Ancadramente și cornișe care definesc conturul fațadei.",
                 "fatada-ancadrament", "Fereastră închisă la culoare cu ancadrament discret pe o fațadă deschisă"),
    "riflaje": ("Riflaje acustice", "Panouri cu lamele din lemn pentru un perete cu ritm și căldură.",
                "riflaj-stejar-ambient", "Colț de lectură cu fotoliu deschis și perete cu riflaj din lemn"),
}

SELECTION = {
    "75935": ("interior", "Brâu decorativ WL1", ["nmc-newsletter-decembrie-2026/assets/wl1-1.jpg",
                                              "nmc-newsletter-decembrie-2026/assets/wl1-2.jpg"]),
    "75780": ("interior", "Plintă decorativă FD2", ["altex-marketplace-nmc/imagini/FD2/NMC-FD2-1.jpg",
                                                 "altex-marketplace-nmc/imagini/FD2/NMC-FD2-2.jpg"]),
    "83996": ("interior", "Cornișă pentru LED IL18", ["nmc-newsletter-decembrie-2026/assets/il18-1.jpg",
                                                   "nmc-newsletter-decembrie-2026/assets/il18-2.jpg"]),
    "78705": ("exterior", "Ancadrament de fereastră NA147", [
        "decoflairhub-selectie-exterior/imagini/NA147/NA147-01-produs.jpg",
        "decoflairhub-selectie-exterior/imagini/NA147/NA147-02-sectiune.jpg"]),
    "79222": ("exterior", "Cornișă de exterior NC158", [
        "decoflairhub-selectie-exterior/imagini/NC158/NC158-01-produs.jpg",
        "decoflairhub-selectie-exterior/imagini/NC158/NC158-02-sectiune.jpg"]),
    "84556": ("riflaje", "Riflaj acustic stejar deschis", ["decoflair-trend-2027/assets/riflaj.jpg"]),
}

SITE_PAGES = []


def rows(path):
    with (EXPORT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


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


def emit(path, title, description, main, schema=(), catalog=True, robots="noindex, follow"):
    base = "../" * path.count("/")
    canonical = f'<link rel="canonical" href="{url(path)}">' if catalog else ""
    if catalog:
        SITE_PAGES.append(path)
    structured = ""
    if schema:
        data = {"@context": "https://schema.org", "@graph": schema}
        structured = '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    menu = "".join(f'<a href="{base}{key}/index.html">{name}</a>' for key, name in
                   (("interior", "Interior"), ("exterior", "Exterior"), ("riflaje", "Riflaje"), ("inspiratie", "Inspirație")))
    page = f"""<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)} | Deco&amp;Flair Hub</title>
<meta name="description" content="{escape(description)}">
<meta name="robots" content="{robots}">
{canonical}
<link rel="stylesheet" href="{base}store.css">
<script src="{base}catalog.js" defer></script>
<script src="{base}store.js" defer></script>
{structured}
</head>
<body data-base="{base}">
<a class="skip button" href="#continut">Sari la conținut</a>
<div class="demo">Previzualizare magazin · Prețuri din catalogul de migrare</div>
<header class="sitehead">
  <div class="wrap headrow">
    <a class="brand" href="{base}index.html">Deco&amp;Flair <small>HUB</small></a>
    <nav class="nav" aria-label="Navigare principală">{menu}</nav>
    <div class="actions"><a href="{base}catalog/index.html">Caută</a>
    <a href="{base}cos/index.html">Coș <span class="count" data-cart-count>0</span></a></div>
  </div>
</header>
<main id="continut">{main}</main>
<footer class="foot">
  <div class="wrap">
    <div><a class="brand" href="{base}index.html">Deco&amp;Flair <small>HUB</small></a></div>
    <nav aria-label="Informații magazin">
      <a href="{base}informatii/index.html">Contact, livrare și retur</a>
      <a href="{base}inspiratie/index.html">Ghiduri de amenajare</a>
      <a href="{base}catalog/index.html">Catalog</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""
    dest = OUT / anchor(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page, encoding="utf-8")


def products():
    catalog = {row["product_id"]: row for row in rows("produse/produse-complet.csv")}
    for pid, (category, name, sources) in SELECTION.items():
        row = catalog[pid]
        photos = []
        for number, source in enumerate(sources, start=1):
            photo = f"assets/produs-{pid}-{number}.jpg"
            shutil.copyfile(REPO / source, OUT / photo)
            photos.append(photo)
        yield {
            "id": pid, "category": category, "name": name, "images": photos,
            "path": f'produse/{row["slug_propus"]}/', "sku": row["cod_produs"],
            "cents": round(float(row["pret_cu_tva"]) * 100),
            "old_url": row["url_vechi"],
            "specs": {label: row.get(f"atr: {field}", "") for label, field in (
                ("Lungime", "Lungime (mm)"), ("Înălțime", "Înălțime (mm)"),
                ("Lățime", "Lățime (mm)"), ("Material", "Material"), ("Finisaj", "Finisaj"),
                ("Unitate", "Unitate de masura")) if row.get(f"atr: {field}")},
        }


def cards(items, base):
    return "".join(
        f'<article class="card" data-tile="{p["id"]}"><a href="{base}{anchor(p["path"])}">'
        f'<img src="{base}{p["images"][0]}" width="480" height="360" loading="lazy" alt="{escape(p["name"])}">'
        f'<div class="card-copy"><h3>{escape(p["name"])}</h3>'
        f'<strong>{currency(p["cents"])}</strong><small>TVA inclus</small></div></a></article>'
        for p in items
    )


def category_card(key):
    title, description, image, alt = CATEGORIES[key]
    return (f'<a class="cat" href="{key}/index.html">{ambient("", image, alt)}'
            f'<h3>{title}<span class="arrow" aria-hidden="true">↗</span></h3><p>{description}</p></a>')


def home(items):
    img = ambient("", "living-chenare", "Living modern cu chenare fine, canapea din in și pardoseală de stejar", hero=True)
    collections = "".join(category_card(key) for key in CATEGORIES)
    featured = cards([items[i] for i in [3, 0, 4, 1]], "")
    emit("", "Profile decorative pentru interior și exterior",
         "Descoperă profile decorative pentru interior și exterior: chenare, plinte, ancadramente, cornișe și riflaje.",
         f'''<section class="hero wrap">
          <div class="hero-copy"><span class="kicker">Profile decorative</span>
            <h1>De la interior<br>până la fațadă.</h1>
            <p>Chenare, plinte, riflaje și ancadramente. Alege detaliile care leagă interiorul de fațadă.</p>
            <div class="inline"><a class="button" href="interior/index.html">Vezi interiorul <span aria-hidden="true">→</span></a>
            <a class="button secondary" href="exterior/index.html">Vezi exteriorul <span aria-hidden="true">→</span></a></div></div>
          <picture>{img}</picture>
        </section>
        <section class="wrap section" id="colectii"><div class="sectionhead"><h2>Alege zona proiectului</h2></div>
          <div class="grid">{collections}</div></section>
        <section class="wrap section"><div class="sectionhead"><h2>Profile pentru proiectul tău</h2>
          <a class="textlink" href="catalog/index.html">Vezi catalogul →</a></div>
          <div class="grid products">{featured}</div></section>
        <section class="wrap section editorial">
          {ambient("", "fatada-ghid", "Fațadă crem cu ferestre înalte și ancadramente simple", square=True)}
          <div><span class="kicker">Ghid de amenajare</span><h2>O linie comună, din casă până la fațadă.</h2>
          <p>Pornește de la proporțiile ferestrelor, apoi alege cât de discret vrei să fie profilul.</p>
          <a class="button secondary" href="inspiratie/index.html">Citește ghidul →</a></div>
        </section>''',
         [{"@type": "WebSite", "name": BRAND, "url": url("")}])


def category_page(key, details, items):
    title, description, image, alt = details
    path = f"{key}/"
    crumb, schema = breadcrumbs("../", (title, path))
    linked = [p for p in items if p["category"] == key]
    listing = {"@type": "ItemList", "itemListElement": [
        {"@type": "ListItem", "position": i, "url": url(p["path"])} for i, p in enumerate(linked, 1)]}
    emit(path, title, description, f'''<div class="wrap inner">{crumb}
      <section class="landing"><div><h1>{title}</h1><p>{description}</p></div>
        {ambient("../", image, alt)}</section>
      <h2 class="listing-title">Produse din selecție</h2>
      <div class="grid products">{cards(linked, "../")}</div></div>''', [schema, listing])


def product_page(product):
    p = product
    base = "../../"
    title = p["name"]
    category = p["category"]
    crumb, schema = breadcrumbs(base, (CATEGORIES[category][0], f"{category}/"), (title, p["path"]))
    gallery = "".join(f'<button type="button" data-photo="{base}{photo}" aria-label="Imaginea {i}" '
                      f'aria-pressed="{str(i == 1).lower()}"><img src="{base}{photo}" width="76" height="57" alt=""></button>'
                      for i, photo in enumerate(p["images"], 1))
    specs = "".join(f"<dt>{escape(label)}</dt><dd>{escape(value)}"
                    f'{" mm" if value.isdecimal() and label in {"Lungime", "Înălțime", "Lățime"} else ""}</dd>'
                    for label, value in p["specs"].items())
    description = f'{title}. Consultă fotografiile, prețul și datele tehnice pentru proiectul tău.'
    emit(p["path"], title, description, f'''<div class="wrap inner">{crumb}
      <div class="detail">
        <div class="gallery"><img data-gallery src="{base}{p["images"][0]}" width="700" height="525" alt="{escape(title)}">
        <div class="thumbs">{gallery if len(p["images"]) > 1 else ""}</div></div>
        <div><h1>{escape(title)}</h1><p class="muted">Cod {escape(p["sku"])}</p>
          <p><span class="price">{currency(p["cents"])}</span> <small>TVA inclus</small></p>
          <form class="inline" data-add="{p["id"]}">
            <label>Cantitate<input class="quantity" name="quantity" type="number" value="1" min="1" max="999" required></label>
            <button class="button" type="submit">Adaugă în coș</button>
          </form>
          <p role="status" data-add-status></p>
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
         <div class="grid products" data-products>{cards(items, base)}</div></div>''', catalog=False)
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
    crumb, schema = breadcrumbs(base, ("Inspirație", "inspiratie/"))
    emit("inspiratie/", "Cum alegi profilele decorative pentru interior și fațadă",
         "Un ghid pentru alegerea proporțiilor, a finisajului și a profilelor potrivite pentru interior și exterior.",
         f'''<div class="wrap inner">{crumb}
         <section class="landing"><div><span class="kicker">Ghid de amenajare</span>
         <h1>Cum asortezi profilele de interior cu cele de fațadă</h1></div>
         {ambient(base, "interior-chenare", CATEGORIES["interior"][3])}</section>
         <article class="prose">
         <h2>Pornește de la ferestre</h2><p>Într-o cameră cu ferestre înalte, păstrează aceeași direcție verticală când trasezi chenarele. La exterior, repetă aceeași lățime vizuală a ramei pe ferestre de dimensiuni apropiate.</p>
         <p><a href="../interior/index.html">Vezi profilele de interior</a> · <a href="../exterior/index.html">Vezi profilele de exterior</a></p>
         <h2>Verifică proporțiile pe perete</h2><p>Marchează conturul cu bandă de hârtie și privește-l din locul din care intri în cameră. Compară lățimi diferite lângă plintă, toc și mobilier înainte să stabilești cantitatea.</p>
         <h2>Lasă materialele să se vadă</h2><p>Un chenar vopsit în nuanța peretelui se citește prin umbră. Într-un colț de lectură poți folosi un singur perete cu <a href="../riflaje/index.html">riflaj</a>, ca accent de textură.</p>
         </article></div>''', [schema])
    crumb, _ = breadcrumbs(base, ("Informații magazin", "informatii/"))
    emit("informatii/", "Contact, livrare și retur", "Informații comerciale și contact Deco&Flair.",
         f'''<div class="wrap inner">{crumb}<h1>Contact, livrare și retur</h1>
         <div class="prose"><p>Pentru informațiile comerciale valabile acum, consultă magazinul Deco&amp;Flair.</p>
         <ul>
           <li><a href="https://decoflair.ro/contact">Contact magazin</a></li>
           <li><a href="https://decoflair.ro/plata-si-livrare">Metode de plată și livrare</a></li>
           <li><a href="https://decoflair.ro/politica-retur">Politica de retur</a></li>
           <li><a href="https://decoflair.ro/termeni-si-conditii">Termeni și condiții</a></li>
           <li><a href="https://decoflair.ro/politica-de-confidentialitate">Confidențialitate</a></li>
         </ul></div></div>''', catalog=False)


def migration(items):
    targets = {("produs", p["id"]): p["path"] for p in items}
    category_routes = {"profile-decorative-interior": "interior/", "profile-decorative-exterior": "exterior/",
                       "riflaje-acustice-3d": "riflaje/"}
    redirects = []
    seen = set()
    for row in rows("mapare-url/redirect-301.csv"):
        key = (row["tip"], row["id"])
        target = targets.get(key)
        if row["tip"] == "categorie":
            target = category_routes.get(row["slug_propus"])
        path = urlsplit(row["url_vechi"]).path
        if target and path not in seen:
            redirects.append((row["url_vechi"], url(target), "de verificat la lansare"))
            seen.add(path)
    with (OUT / "mapare-demo.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["url_vechi", "url_nou_propus", "stare"])
        writer.writerows(redirects)
    sitemap = ET.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for path in SITE_PAGES:
        ET.SubElement(ET.SubElement(sitemap, "url"), "loc").text = url(path)
    ET.ElementTree(sitemap).write(OUT / "sitemap-lansare.xml", encoding="utf-8", xml_declaration=True)
    (OUT / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")


def main():
    OUT.mkdir(exist_ok=True)
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    for name in ("store.css", "store.js"):
        shutil.copyfile(ROOT / name, OUT / name)
    items = list(products())
    (OUT / "catalog.js").write_text("window.catalog = " + json.dumps(items, ensure_ascii=False) + ";\n", encoding="utf-8")
    home(items)
    for key, details in CATEGORIES.items():
        category_page(key, details, items)
    for item in items:
        product_page(item)
    supporting_pages(items)
    migration(items)


if __name__ == "__main__":
    main()
