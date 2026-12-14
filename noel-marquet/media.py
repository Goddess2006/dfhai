"""Approved local copies of product and application pictures from Noël & Marquet."""
import csv
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from nm import potrivire

ROOT = Path(__file__).resolve().parent
LIBRARY = ROOT.parent / "decoflairhub-selectie-interior" / "imagini"
OFFICIAL = "https://noel-marquet.net/en/"
PUBLIC_ASSETS = "assets/noel-marquet/"

SECTIONS = {
    "tavan": ("Z42/Z42-06-aplicare.jpg", "Cornișe deschise și rozetă într-un interior cu pereți roz mineral"),
    "perete": ("WL1/WL1-03-aplicare.jpg", "Living deschis cu chenare verticale WL1"),
    "pardoseala": ("FD2/FD2-06-aplicare.jpg", "Plintă albă FD2 la baza unui perete decorativ"),
    "lumina": ("IL18/IL18-07-aplicare.jpg", "Profil IL18 pentru lumină caldă pe tavan lângă perdea"),
    "caroiaj": ("WL2/WL2-05-aplicare.jpg", "Perete cu chenare WL2 în două registre"),
    "chenare-hol": ("WL1/WL1-03-aplicare.jpg", "Chenare înalte WL1 pe un perete luminos"),
    "chenare-dormitor": ("WL3/WL3-04-aplicare.jpg", "Chenare WL3 peste un registru inferior închis la culoare"),
    "interior-cover": ("WL2/WL2-03-aplicare.jpg", "Dormitor cu chenare decorative WL2"),
    "plinte": ("FD2/FD2-05-aplicare.jpg", "Plintă albă FD2 pe un perete gri într-un interior contemporan"),
    "panouri": ("CANELEL/CANELEL-03-aplicare.jpg", "Panouri CANELÉ L cu relief vertical"),
    "rozete": ("R12/R12-02-aplicare.jpg", "Rozetă R12 montată pe tavan deasupra unui corp de iluminat"),
    "scafe": ("IL18/IL18-04-aplicare.jpg", "Scafă IL18 cu lumină orientată spre tavan"),
    "flexibil": ("Z1360FLEX/Z1360FLEX-02-sectiune.jpg", "Desen de secțiune al profilului Z1360 FLEX"),
    "baghete": ("NE4/NE4-03-aplicare.jpg", "Aplicare de baghetă decorativă NE4"),
    "adezivi": ("ADEFIX/ADEFIX-01-produs.jpg", "Cartuș de adeziv ADEFIX"),
}

CATEGORY_SECTIONS = {
    "136": "interior-cover", "137": "tavan", "138": "plinte", "139": "perete", "140": "panouri",
    "141": "rozete", "143": "caroiaj", "157": "adezivi", "163": "lumina", "164": "flexibil",
    "172": "baghete", "224": "scafe",
}

ARTICLE_SECTIONS = {
    "chenare-decorative-perete-modele-dimensiuni-proportii": "caroiaj",
    "cornisa-led-iluminat-indirect-eleganta-interior": "lumina",
    "cum-alegi-plinta-decorativa-perfecta": "plinte",
    "de-ce-plintele-inalte-fac-un-interior-sa-para-mai-elegant": "pardoseala",
}


@dataclass(frozen=True)
class Photo:
    file: Path
    source: str
    role: str

    @property
    def public(self):
        return PUBLIC_ASSETS + self.file.name


def asset_id(address):
    return urlsplit(address).path.split("/")[2]


@lru_cache(maxsize=1)
def files():
    data = {}
    with (LIBRARY / "imagini.csv").open(encoding="utf-8-sig", newline="") as stream:
        for record in csv.DictReader(stream):
            if record["sursa"] != "noel-marquet.net":
                continue
            data[record["fisier"]] = Photo(LIBRARY / record["fisier"], record["url_original"], record["tip"])
    for filename, key in (
        ("ADEFIX-PLUS-01-produs.jpg", "https://noel-marquet.net/assets/2f6ed2e2-c789-429a-8150-8d0a2178eda3/nmc-02-accessory-adefix-plus-290-ml-glues-a-tbs.png"),
    ):
        photo = Photo(ROOT / "media" / filename, key, "produs")
        if photo.file.is_file():
            data[filename] = photo
    return data


@lru_cache(maxsize=1)
def by_asset_id():
    return {asset_id(photo.source): photo for photo in files().values() if photo.file.is_file()}


def gallery(row):
    """Match the exact model and resolve image bytes by the manufacturer's asset ID."""
    product, method = potrivire(row["cod_produs"], row["ean"])
    if not product or not product["imagini"]:
        return [], "", ""
    index = by_asset_id()
    main = index.get(asset_id(product["imagini"][0]))
    if not main:
        return [], "", ""
    section = index.get(asset_id(product["desen"])) if product["desen"] else None
    alternates = [index[asset_id(address)] for address in product["imagini"][1:] if asset_id(address) in index]
    applications = [photo for photo in alternates if photo.role == "aplicare"][:2]
    extra_product = [photo for photo in alternates if photo.role == "produs"][:1]
    photos = [main, *([section] if section else []), *extra_product, *applications]
    return list(dict.fromkeys(photos)), method, product["url"]


def section(key):
    filename, alt = SECTIONS[key]
    return files()[filename], alt
