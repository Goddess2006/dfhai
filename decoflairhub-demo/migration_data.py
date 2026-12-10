"""Public migration snapshot and proposed routes for the new store."""
import csv
import json
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

from source_content import OLD_SITE, old_key

EXPORT = Path(__file__).resolve().parent.parent / "decoflair-export-migrare"
ROOT_CATEGORIES = {
    "136": ("interior", "Profile decorative de interior"),
    "144": ("exterior", "Profile decorative de exterior"),
    "221": ("riflaje", "Riflaje acustice"),
    "177": ("tapet", "Tapet"),
    "225": ("adezivi-si-accesorii", "Adezivi și accesorii"),
    "217": ("noutati", "Noutăți"),
    "171": ("oferte", "Oferte"),
}
CATEGORY_LABELS = {
    "148": "Ancadramente ferestre", "151": "Solbancuri", "153": "Cornișe de fațadă",
    "137": "Cornișe decorative", "138": "Plinte", "139": "Brâuri decorative",
    "143": "Chenare de perete", "163": "Profile pentru bandă LED",
    "172": "Baghete decorative", "224": "Scafe de tavan",
}
SERVICES = {
    "consultanta-premium": ("Consultanță de amenajare", "Alege profilele și proporțiile potrivite pentru spațiul tău.",
                            "interior-chenare", "Cere consultanță"),
    "randare-3d": ("Randări 3D", "Vezi cum se potrivesc profilele cu tâmplăria, culorile și suprafețele proiectului.",
                   "living-chenare", "Discută o randare"),
    "produse-personalizate": ("Profile de exterior la comandă", "Discută soluția pornind de la o schiță, o fotografie și cote.",
                              "fatada-ancadrament", "Cere o ofertă"),
    "parteneriate": ("Parteneriate pentru profesioniști", "O pagină de contact pentru arhitecți, designeri și echipe de montaj.",
                     "fatada-ghid", "Discută un parteneriat"),
}
EDITORIAL_ROUTES = {
    "pereti-decorativi-cu-chenare-si-brauri": "inspiratie/chenare-si-brauri/",
    "ghid-cornise-premium": "inspiratie/ghid-cornise/",
    "termosisteme-decorative-polistiren": "inspiratie/termosisteme-decorative/",
    "portofoliu": "inspiratie/portofoliu/",
    "despre-noi": "despre-noi/",
}
POLICIES = {
    "plata-si-livrare", "politica-retur", "termeni-si-conditii",
    "politica-de-confidentialitate", "politica-de-utilizare-a-cookie-urilor",
}


def rows(path):
    with (EXPORT / path).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def load(path):
    return json.loads((EXPORT / path).read_text(encoding="utf-8"))


class Migration:
    def __init__(self):
        self.categories = {row["category_id"]: row for row in load("categorii/categorii.json")}
        self.products = {row["product_id"]: row for row in rows("produse/produse-complet.csv")}
        self.pages = {row["slug"]: row for row in load("pagini-informatii/pagini.json")}
        self.articles = load("blog/articole.json")
        self.blog_categories = load("blog/blog-categorii.json")
        self.brands = load("producatori/producatori.json")
        self.source_map = rows("mapare-url/redirect-301.csv")
        self.children = defaultdict(list)
        self.members = defaultdict(dict)
        for key, row in self.categories.items():
            self.children[row["parent_id"]].append(key)
        for row in rows("produse/produse-categorii.csv"):
            if row["category_id"] in self.categories and row["product_id"] in self.products:
                self.members[row["category_id"]][row["product_id"]] = None
        self.build_routes()

    def category_path(self, key):
        if key in ROOT_CATEGORIES:
            return ROOT_CATEGORIES[key][0] + "/"
        row = self.categories[key]
        parent = row["parent_id"]
        return (self.category_path(parent) if parent else "categorii/") + row["slug"] + "/"

    def category_label(self, key):
        if key in ROOT_CATEGORIES:
            return ROOT_CATEGORIES[key][1]
        return CATEGORY_LABELS.get(key, self.categories[key]["nume"])

    def category_trail(self, key):
        path = []
        while key:
            path.append((self.category_label(key), self.category_path(key)))
            key = self.categories[key]["parent_id"]
        return list(reversed(path))

    def category_items(self, key):
        ids = dict(self.members[key])
        for child in self.children[key]:
            ids.update(dict.fromkeys(self.category_items(child)))
        return list(ids)

    def product_path(self, key):
        return "produse/" + self.products[key]["slug_propus"] + "/"

    def page_path(self, slug):
        if slug in SERVICES:
            return f"servicii/{slug}/"
        if slug in EDITORIAL_ROUTES:
            return EDITORIAL_ROUTES[slug]
        if slug == "catalog-produse-decoflair":
            return "catalog/"
        return f"informatii/{slug}/" if slug else ""

    @staticmethod
    def article_path(row):
        return f'inspiratie/articole/{row["slug"]}/'

    @staticmethod
    def blog_path(row):
        return f'inspiratie/teme/{row["slug"]}/' if row["slug"] != "blog" else "inspiratie/"

    @staticmethod
    def brand_path(row):
        return f'branduri/{row["slug"]}/'

    def build_routes(self):
        self.routes = {}
        for source in self.source_map:
            key = source["id"]
            kind = source["tip"]
            if kind.startswith("categorie") and key in self.categories:
                self.routes[old_key(source["url_vechi"])] = self.category_path(key)
        records = [
            *((row["url_vechi"], self.product_path(key)) for key, row in self.products.items()),
            *((row["url"], self.page_path(slug)) for slug, row in self.pages.items()),
            *((row["url"], self.article_path(row)) for row in self.articles),
            *((row["url"], self.blog_path(row)) for row in self.blog_categories),
            *((row["url"], self.brand_path(row)) for row in self.brands),
            (OLD_SITE + "contact", "contact/"),
            (OLD_SITE + "index.php?route=information/contact", "contact/"),
            (OLD_SITE + "index.php?route=account/account", "cont/"),
            (OLD_SITE + "index.php?route=product/manufacturer", "branduri/"),
            (OLD_SITE + "producatori", "branduri/"),
            (OLD_SITE + "contul-meu", "cont/"),
            (OLD_SITE + "intra-in-cont", "cont/"),
            (OLD_SITE + "formular-retur", "retur/"),
            (OLD_SITE + "newsletter", "newsletter/"),
            (OLD_SITE + "index.php?route=information/sitemap", "harta-site/"),
        ]
        for source, target in records:
            self.routes[old_key(source)] = target

    def redirect_rows(self):
        for row in self.source_map:
            target = self.routes.get(old_key(row["url_vechi"]))
            yield row, target


def source_image(address):
    parsed = urlsplit(address)
    if parsed.scheme == "https" and parsed.hostname in {"decoflair.ro", "www.decoflair.ro"}:
        return address
    return ""
