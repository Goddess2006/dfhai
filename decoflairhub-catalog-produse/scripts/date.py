#!/usr/bin/env python3
"""Adună produsele publicate pe decoflairhub.ro și imaginile lor.

    python3 decoflairhub-catalog-produse/scripts/date.py [--fara-descarcare]

Scrie date/produse.json (lista din catalog, cu zona, familia și imaginile) și
descarcă imaginile în cache/ (ignorat de git).
"""
import concurrent.futures as cf
import io
import json
import re
import ssl
import sys
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent
CACHE = HERE / "cache"
SITE = "https://decoflairhub.ro"
CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
UA = {"User-Agent": "Mozilla/5.0 (catalog builder)"}


def get(url):
    req = urllib.request.Request(url.replace(" ", "%20"), headers=UA)
    return urllib.request.urlopen(req, context=CTX, timeout=60).read()


def site_products():
    html = get(SITE + "/").decode("utf-8", "ignore")
    m = re.search(r"const products=\[", html)
    start = m.end() - 1
    depth, i = 0, start
    while True:
        c = html[i]
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                break
        elif c == '"':
            i += 1
            while html[i] != '"':
                i += 2 if html[i] == "\\" else 1
        i += 1
    return json.loads(html[start:i + 1])


# Exterior: codul nou DF… → folderul de imagini din selecția de exterior (cod vechi).
EXT_PREFIX = [("DFREMA", "REMA"), ("DFREFA", "REFA"), ("DFFUGA-PANEL", "FUGA-PANEL"), ("DFSIDDING", "SIDDING"),
              ("DFCB", "NCB"), ("DFCL", "NCL"), ("DFCC", "NCC"), ("DFFC", "NFC"), ("DFST", "NST"), ("DFPB", "NPB"),
              ("DFPC", "NPC"), ("DFPP", "NPP"), ("DF3D", "A"), ("DFA", "NA"), ("DFC", "NC"), ("DFS", "NS"), ("DFP", "NP")]


def ext_local(sku):
    base = REPO / "decoflairhub-selectie-exterior/imagini"
    for new, old in EXT_PREFIX:
        if sku.startswith(new):
            folder = base / (old + sku[len(new):])
            if folder.is_dir():
                return sorted(str(p.relative_to(REPO)) for p in folder.glob("*.jpg"))
    return []


def fetch(task):
    url, dest, size = task
    if dest.exists():
        return dest
    try:
        im = Image.open(io.BytesIO(get(url)))
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGBA")
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        im = im.convert("RGB")
        im.thumbnail((size, size), Image.LANCZOS)
        dest.parent.mkdir(parents=True, exist_ok=True)
        im.save(dest, "JPEG", quality=86, optimize=True, progressive=True)
        return dest
    except Exception as e:  # noqa: BLE001
        print("eroare", url, e, file=sys.stderr)
        return None


def main():
    products = site_products()
    nm = {x["sap"]: x for x in json.loads((REPO / "noel-marquet/produse-noel-marquet.json").read_text())}
    out, tasks = [], []
    for p in products:
        n = nm.get(p["code"])
        item = dict(p)
        item["photos"] = [SITE + u for u in p["photos"]]
        if n:
            item["nm"] = {k: n.get(k) for k in ("imagini", "desen", "tip_en", "avantaje_en", "descriere_en", "dimensiuni", "ean")}
            imgs = n["imagini"]
            item["packshot"] = f"cache/nm/{p['code']}-0.jpg" if imgs else None
            item["gallery"] = []
            for k, u in enumerate(imgs):
                dest = HERE / f"cache/nm/{p['code']}-{k}.jpg"
                tasks.append((u, dest, 1000 if k == 0 else 2000))
                if k:
                    item["gallery"].append(f"cache/nm/{p['code']}-{k}.jpg")
            if n.get("desen"):
                item["drawing"] = f"cache/nm/{p['code']}.svg"
        else:
            item["local"] = ext_local(p["sku"]) if p["zone"] == "Exterior" else []
            item["gallery"] = []
            for k, u in enumerate(item["photos"]):
                dest = HERE / f"cache/site/{p['sku']}-{k}.jpg"
                tasks.append((u, dest, 2000))
                item["gallery"].append(f"cache/site/{p['sku']}-{k}.jpg")
        out.append(item)
    (HERE / "date/produse.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(out), "produse;", len(tasks), "imagini")
    if "--fara-descarcare" in sys.argv:
        return
    with cf.ThreadPoolExecutor(12) as ex:
        done = sum(1 for r in ex.map(fetch, tasks) if r)
    for item in out:
        if item.get("drawing"):
            dest = HERE / item["drawing"]
            if not dest.exists():
                try:
                    dest.write_bytes(get(item["nm"]["desen"]))
                except Exception as e:  # noqa: BLE001
                    print("desen", item["sku"], e, file=sys.stderr)
    print(done, "imagini în cache")


if __name__ == "__main__":
    main()
