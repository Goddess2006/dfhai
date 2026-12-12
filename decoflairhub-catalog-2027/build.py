"""Generate the self-contained brochure and interactive catalog from one selection."""
from base64 import b64encode
import csv
from functools import lru_cache
from html import escape
from pathlib import Path
import re
import sys
from urllib.parse import urlparse

from selection import CHAPTERS

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "noel-marquet"))
from media import gallery
sys.path.insert(0, str(ROOT.parent / "decoflairhub-demo"))
from ambients import interior_picture

OUT = ROOT / "livrare"
EXPORT = ROOT.parent / "decoflair-export-migrare/produse/produse-complet.csv"
DOMAIN = "decoflairhub.ro"
DEMO = "https://decoflairhub-demo.nmcromania-5784.chatgpt.site"
PORTFOLIO = "https://decoflair.ro/portofoliu"
with EXPORT.open(encoding="utf-8-sig", newline="") as source:
    PRODUCTS = {row["product_id"]: row for row in csv.DictReader(source)}

SERVICES = (
    ("Consultanță", "Alegem profilul după proporții, suport și finisaj. O fotografie și câteva cote sunt suficiente pentru prima discuție.", "consultanta-premium", "01-consultanta-specializata.jpg"),
    ("Parteneriate", "Lucrăm cu arhitecți, designeri și echipe de execuție pentru a coordona selecția și datele de produs.", "parteneriate", "02-parteneriate.jpg"),
    ("Produse personalizate", "Pentru piese atipice, trimite desenul și cotele. Confirmăm ce se poate executa înainte de ofertare.", "produse-personalizate", "03-produse-personalizate.jpg"),
    ("Randări 3D", "Verifici proporțiile și relația dintre profile, culori și suprafețe înainte de montaj.", "randare-3d", "04-randari-3d.jpg"),
)
INTERIOR_AMBIENTS = {"plinte": "plinte", "tavan": "tavan", "chenare": "caroiaj", "lumina": "lumina", "panouri": "panouri"}

AMBIENTS = {
    "plinte": ("Plintă albă cu detaliu vizibil la pardoseală", "Ambient ilustrativ"),
    "tavan": ("Rozetă și cornișe într-o zonă de dining", "Ambient ilustrativ"),
    "chenare": ("Chenare decorative aplicate pe perete", "Portofoliul Deco&Flair"),
    "lumina": ("Lumină indirectă de-a lungul tavanului", "Portofoliul Deco&Flair"),
    "panouri": ("Panouri decorative cu relief vertical", "Ambient din biblioteca Deco&Flair"),
    "riflaje": ("Perete cu riflaje verticale de stejar, în lumină naturală", "Ambient ilustrativ"),
    "ferestre": ("Fereastră cu ancadrament și solbanc", "Ambient ilustrativ"),
    "cornise-exterior": ("Detaliu de cornișă pe o fațadă deschisă", "Ambient ilustrativ"),
    "volume": ("Intrare accentuată cu profile verticale", "Ambient ilustrativ"),
    "fatada": ("Fațadă taupe cu bosaje și ritm orizontal", "Imagine de inspirație"),
    "tapet": ("Perete decorat cu tapet botanic", "Ambient din biblioteca Deco&Flair"),
    "adezivi": ("Detaliu de lucru pe un profil decorativ", "Scenă ilustrativă de atelier"),
}


@lru_cache(maxsize=None)
def asset(name):
    path = ROOT / "assets" / name
    key = path.stem
    if isinstance(name, str) and name == f"{key}.jpg" and key in INTERIOR_AMBIENTS:
        relative, *_ = interior_picture(INTERIOR_AMBIENTS[key])
        path = ROOT.parent / "decoflairhub-demo" / relative
    if name == "sectiune-fd2.jpg":
        photos, _, _ = gallery(PRODUCTS["75780"])
        path = next(photo.file for photo in photos if photo.role == "sectiune")
    content_type = {".png": "image/png", ".webp": "image/webp"}.get(path.suffix, "image/jpeg")
    return f'data:{content_type};base64,' + b64encode(path.read_bytes()).decode()


def image(name, alt, classes="", eager=False):
    mode = "eager" if eager else "lazy"
    return f'<img class="{classes}" loading="{mode}" src="{asset(name)}" alt="{escape(alt)}">'


def ambient(key):
    alt, credit = AMBIENTS[key]
    if key in INTERIOR_AMBIENTS:
        alt, credit = interior_picture(INTERIOR_AMBIENTS[key])[1], "Ambient ilustrativ Deco&Flair"
    mode = "interior" if key in {"chenare", "lumina", "plinte", "tavan"} else key
    return (f'<figure class="ambient ambient-{mode}">{image(key + ".jpg", alt)}'
            f'<figcaption>{escape(credit)}</figcaption></figure>')


def logo():
    return (f'<div class="brand" aria-label="Deco și Flair Hub" role="img">{image("sigla-simbol.png", "", eager=True)}'
            '<span aria-hidden="true">Deco<b>&amp;</b>Flair<small>HUB</small></span></div>')


def leaf(number, key, heading, content, classes=""):
    return (f'<section class="leaf {classes}" id="{key}" aria-label="{escape(heading)}">'
            f'{content}<footer class="folio"><span>DECO&amp;FLAIR HUB</span><strong>{DOMAIN}</strong>'
            f'<span>{number:02d}</span></footer></section>')


def product_details(row):
    fields = (
        ("Lungime", "atr: Lungime (mm)", " mm"),
        ("Lățime", "atr: Lățime (mm)", " mm"),
        ("Înălțime", "atr: Înălțime (mm)", " mm"),
        ("Diametru", "atr: Diametru (mm)", " mm"),
    )
    detail = [f'{label} {row[key]}{unit}' for label, key, unit in fields if re.fullmatch(r"\d+(?:[.,]\d+)?", row[key])]
    if not detail and row.get("atr: Dimensiune rola"):
        detail.append(row["atr: Dimensiune rola"].strip())
    if not detail and row["atr: Lungime (mm)"].strip().casefold() == "la comanda":
        detail.append("Dimensiuni la comandă")
    return " · ".join(detail)


def product(pid, title, chapter_title, family):
    row = PRODUCTS[pid]
    source = row["url_vechi"]
    assert urlparse(source).hostname == "decoflair.ro", source
    code = row["cod_produs"]
    official, _, _ = gallery(row) if family == "Interior" or pid in {"77207", "83016"} else ([], "", "")
    photo = official[0].file if official else f"produse/{pid}.jpg"
    specifications = product_details(row)
    spec = f'<p class="spec">{escape(specifications)}</p>' if specifications else ""
    search = " ".join((title, code, chapter_title, family, row["nume"], row["producator"]))
    return (f'<article class="product" id="produs-{pid}" data-product="{pid}" data-search="{escape(search)}">'
            f'<a class="product-image" href="{escape(source)}" aria-label="Fișă de produs: {escape(title)}">'
            f'{image(photo, title)}</a><div class="product-info"><h3>{escape(title)}</h3>'
            f'<p class="product-code">{escape(code) if len(code) < 31 else f"Ref. {pid}"}</p>'
            f'{spec}'
            f'<div class="product-actions screen"><a href="{escape(source)}">Fișa produsului</a>'
            f'<button type="button" class="save" aria-pressed="false" aria-label="Salvează {escape(title)}">Salvează</button>'
            '</div></div></article>')


def chapter(number, entry):
    key, family, title, line, intro, tip, items = entry
    products = "".join(product(pid, name, title, family) for pid, name in items)
    return leaf(number, key, title,
        f'<header class="chapter-heading"><p class="eyebrow">{escape(family)}</p><h2>{escape(title)}</h2>'
        f'<p class="summary">{escape(line)}</p></header>{ambient(key)}'
        f'<p class="chapter-intro">{escape(intro)}</p>'
        f'<div class="product-grid{" compact" if len(items) == 5 else ""}">{products}</div>'
        f'<p class="chapter-tip">{escape(tip)}</p>', "chapter family-" + family.lower())


def editorial_leaf(number, key, eyebrow, heading, lead, content, classes=""):
    return leaf(number, key, heading,
        f'<header class="chapter-heading"><p class="eyebrow">{eyebrow}</p><h2>{heading}</h2>'
        f'<p class="summary">{lead}</p></header>{content}', f"editorial {classes}")


def book():
    cover = leaf(1, "coperta", "Copertă", f'''{logo()}
        <p class="eyebrow">Catalog de selecție · 2027</p>
        <h1>De la interior<br>până la fațadă.</h1>
        <p class="summary">Profile decorative, finisaje și servicii pentru proiecte de amenajare.</p>
        <figure class="cover-image">{image("coperta.jpg", "Living contemporan deschis spre o fațadă cu profile discrete", eager=True)}
        <figcaption>Ambient ilustrativ</figcaption></figure>''', "cover")
    directory = [(entry[0], entry[2], number) for number, entry in enumerate(CHAPTERS, 3)] + [
        ("servicii", "Servicii pentru proiect", 15), ("experienta", "Experiență și portofoliu", 16),
        ("combinatii", "Trei combinații", 17), ("calitate", "Controlul detaliilor", 18), ("proiect", "Pregătește proiectul", 19)]
    contents = "".join(f'<li><a href="#{key}">{escape(label)}<span>{number:02d}</span></a></li>'
                       for key, label, number in directory)
    index = editorial_leaf(2, "cuprins", "Cuprins", "Alege după aplicație",
        "Începe cu zona pe care vrei s-o amenajezi. Fiecare capitol adună câteva repere și o idee de folosire.",
        f'<nav aria-label="Cuprinsul catalogului"><ol class="contents">{contents}</ol></nav>'
        '<aside class="callout"><h3>Cum am ales produsele</h3><p>Selecția editorială acoperă aplicații diferite, '
        'de la profile lineare la elemente de fațadă și consumabile. Modelele ilustrate în ambient '
        'pot diferi de reperele din fișele de produs.</p></aside>')
    pages = "".join(chapter(number, entry) for number, entry in enumerate(CHAPTERS, 3))
    service_tiles = "".join(
        f'<article>{image(file, "")}<h3>{title}</h3><p>{description}</p>'
        f'<a class="screen" href="{DEMO}/servicii/{path}/">Vezi serviciul</a></article>'
        for title, description, path, file in SERVICES)
    services = editorial_leaf(15, "servicii", "Servicii", "Sprijin pentru proiect",
        "De la alegerea mostrei până la o soluție desenată după cotele tale.",
        f'<div class="service-grid">{service_tiles}</div>')
    experience = editorial_leaf(16, "experienta", "Experiență", "Din proiect, în practică",
        "Echipa Deco&Flair lucrează cu producători, arhitecți, designeri și constructori.",
        f'<figure class="wide-photo">{image("portofoliu.jpg", "Interior cu profile decorative din portofoliul Deco&Flair")}'
        f'<figcaption><a href="{PORTFOLIO}">Imagine din portofoliul Deco&amp;Flair</a></figcaption></figure>'
        '<div class="two-col"><div><h3>Proporții și secțiuni</h3><p>Comparăm profilul cu dimensiunile reale ale spațiului, '
        'punctele de racord și linia ferestrelor sau a ușilor.</p></div><div><h3>Material și montaj</h3>'
        '<p>Verificăm ce suport ai, cum se îmbină elementele și ce documentație trebuie urmărită înainte de execuție.</p></div></div>'
        '<p class="chapter-tip">O mostră privită în lumina proiectului spune mai mult decât o imagine de ecran.</p>')
    pairs = [
        ("Pardoseală și tavan", "FD2 + Z11", "Repetă același alb mat la pardoseală și la tavan. Verifică pe mostră adâncimea de lângă toc.", "plinte.jpg", "75780", "75217"),
        ("Perete decorativ și lumină", "WL1 + IL18", "Construiește chenarele cu WL1, apoi folosește lumina indirectă din IL18 pentru a evidenția muchiile.", "lumina.jpg", "75935", "83996"),
        ("Ancadrament și solbanc", "NA147 + NS110", "Lasă solbancul să închidă compoziția sub fereastră. Măsoară separat fiecare latură.", "ferestre.jpg", "78705", "77714"),
    ]
    combination_tiles = "".join(
        f'<article>{image(photo, title)}<div><h3>{title}</h3><strong>{pair}</strong><p>{description}</p>'
        f'<a class="screen" href="#produs-{a}">Primul model</a> <a class="screen" href="#produs-{b}">Al doilea model</a>'
        '</div></article>'
        for title, pair, description, photo, a, b in pairs)
    combinations = editorial_leaf(17, "combinatii", "Asocieri", "Trei combinații de pornire",
        "Verifică proporțiile și compatibilitatea cu proiectul tău înainte de comandă.",
        f'<div class="pair-grid">{combination_tiles}</div>')
    quality = editorial_leaf(18, "calitate", "Materiale și execuție", "Calitatea se vede la îmbinare",
        "Verifică detaliile pe mostră și în fișa variantei pe care o vei folosi.",
        f'<figure class="wide-photo">{image("calitate.jpg", "Profil verificat și finisat pe bancul de atelier")}'
        '<figcaption>Scenă ilustrativă de atelier</figcaption></figure>'
        '<div class="two-col"><div><h3>Pe fișă</h3><p>Verifică materialul, secțiunea, lungimea, '
        'utilizarea la interior sau exterior și recomandarea de montaj.</p></div>'
        '<div><h3>Pe mostră</h3><p>Urmărește umbra profilului, suprafața finisată, racordul la suport și felul '
        'în care arată o îmbinare de probă.</p></div></div>'
        f'<div class="two-col technical"><figure>{image("sectiune-fd2.jpg", "Desen de secțiune pentru plinta FD2")}'
        '<figcaption>Secțiune FD2 · plintă interioară</figcaption></figure>'
        f'<figure>{image("sectiune-na147.jpg", "Desen de secțiune pentru ancadramentul NA147")}'
        '<figcaption>Secțiune NA147 · ancadrament de exterior</figcaption></figure></div>'
        '<p class="chapter-tip">La cerințe de rezistență, acustică sau termoizolație, cere datele tehnice ale produsului și ale ansamblului.</p>', "quality")
    project = editorial_leaf(19, "proiect", "Înainte de ofertă", "Ce ne trimiți pentru proiect",
        "Patru informații scurte ne ajută să discutăm despre soluția potrivită.",
        '<ol class="project-list"><li><strong>Zona</strong><span>Interior sau exterior, camera, fațada ori peretele vizat.</span></li>'
        '<li><strong>Cotele</strong><span>Lățimi, înălțimi, goluri, colțuri și lungimi de acoperit.</span></li>'
        '<li><strong>Suportul</strong><span>Materialul peretelui, finisajul și condițiile de montaj.</span></li>'
        '<li><strong>Imaginea</strong><span>O fotografie, un desen sau o referință de atmosferă.</span></li></ol>'
        '<div class="callout"><h3>Discută cu un consultant</h3><p><a href="tel:+40765740280">0765 740 280</a></p>'
        '<p>Punct de ridicare · Str. Comerțului f.n., Domnești, Ilfov</p>'
        f'<a class="screen" href="{DEMO}/configuratoare/">Încearcă configuratoarele</a></div>')
    back = leaf(20, "contact", "Contact", f'''{logo()}
        <h2>Continuăm de la<br>detaliul tău.</h2>
        <figure class="back-image">{image("coperta-spate.jpg", "Fațadă modernă cu ancadramente și solbancuri deschise")}
        <figcaption>Ambient ilustrativ</figcaption></figure>
        <p class="back-domain">{DOMAIN}</p><p><a href="tel:+40765740280">0765 740 280</a></p>
        <p class="source-note">Selecție editorială 2027. Fișele, variantele și disponibilitatea se confirmă înainte de comandă.</p>''', "back")
    return cover + index + pages + services + experience + combinations + quality + project + back


def main():
    OUT.mkdir(exist_ok=True)
    css = (ROOT / "catalog.css").read_text()
    js = (ROOT / "catalog.js").read_text()
    filters = ''.join(f'<option value="{escape(key)}">{escape(title)}</option>' for key, _, title, *_ in CHAPTERS)
    toolbar = f'''<div class="toolbar screen"><div class="toolbar-inner">
      <a href="#cuprins">Cuprins</a><a href="#servicii">Servicii</a>
      <a class="print-link" href="DecoFlairHub-Catalog-2027-A4.pdf" download>Descarcă PDF A4</a>
      <label>Caută produse<input id="cautare" type="search" placeholder="Cod sau nume"></label>
      <label>Categorie<select id="categorie"><option value="">Toate</option>{filters}</select></label>
      <button id="doar-salvate" type="button" aria-pressed="false">Salvate <span>0</span></button>
      <p class="filter-result" id="rezultate" role="status"></p></div></div>'''
    html = f'''<!doctype html><html lang="ro"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex, nofollow">
    <title>Deco&amp;Flair Hub · Catalog 2027</title><style>{css}</style></head>
    <body>{toolbar}<main>{book()}</main><script>{js}</script></body></html>'''
    (OUT / "DecoFlairHub-Catalog-2027-interactiv.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
