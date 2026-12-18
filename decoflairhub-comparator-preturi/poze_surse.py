#!/usr/bin/env python3
"""Pozele pentru produsele fără nicio imagine, preluate de pe sursele de date (decoflair.ro, nmcromania.ro).

    python3 poze_surse.py <comuna-construita>/data.json [--max 4]

Caută fiecare cod fără poze în sitemap-urile de produse ale surselor (pagini publice, cu poze
și titluri) și descarcă primele imagini ale produsului găsit, micșorate (JPEG, max 1000 px),
în poze-surse/<COD>/. Preia și pozele găsite înainte pe nmcromania.ro (previzualizare/poze-noi),
în afară de imaginile generice de categorie. Sursele stau în poze-surse/surse.csv.
aplicatie_comuna.py pune aceste poze în aplicație la produsele care nu au altele.
"""
import argparse, csv, io, json, re, shutil, sys, time, urllib.request
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'poze-surse'
VECHI = HERE / 'previzualizare' / 'poze-noi'
SURSE = ['https://decoflair.ro/', 'https://www.nmcromania.ro/']
UA = {'User-Agent': 'Mozilla/5.0 (decoflairhub catalog)'}


def get(url, t=60):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t) as r:
        return r.read()


def produse(site):
    idx = get(site + 'sitemap.xml').decode('utf8', 'replace')
    P = []
    for sm in re.findall(r'(https?://[^\]<\s]*sitemap-product-\d+\.xml)', idx):
        s = get(sm).decode('utf8', 'replace')
        for u in re.findall(r'<url>(.*?)</url>', s, re.S):
            loc = re.search(r'<loc>(?:<!\[CDATA\[)?([^<\]]+)', u).group(1).strip()
            ims = [(a.strip(), b.strip()) for a, b in re.findall(r'<image:loc>(?:<!\[CDATA\[)?([^<\]]+).*?<image:caption>(?:<!\[CDATA\[)?([^<\]]*)', u, re.S)]
            P.append({'url': loc, 'img': ims, 'site': site})
        time.sleep(1)
    return P


def toks(p):
    t = (p['url'].rsplit('/', 1)[-1] + ' ' + ' '.join(b for _, b in p['img'][:1])).upper()
    return set(re.findall(r'[A-Z]+\d+[A-Z]*', re.sub(r'[-_/.]', ' ', t)))


def salveaza(blob, f):
    im = Image.open(io.BytesIO(blob))
    if im.mode != 'RGB':
        bg = Image.new('RGB', im.size, 'white')
        bg.paste(im, mask=im.convert('RGBA').split()[-1])
        im = bg
    im.thumbnail((1000, 1000))
    f.parent.mkdir(parents=True, exist_ok=True)
    im.save(f, 'JPEG', quality=85, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('data')
    ap.add_argument('--max', type=int, default=4)
    a = ap.parse_args()
    items = json.load(open(a.data))['items']
    fara = sorted({it['cod'] for it in items if not it['img'] and re.fullmatch(r'[A-Za-z]+\d+[A-Za-z]*', it['cod'])})
    rows = list(csv.DictReader(open(OUT / 'surse.csv'))) if (OUT / 'surse.csv').exists() else []
    gata = {r['cod'] for r in rows}
    # 1. pozele găsite deja pe nmcromania.ro (fără imaginile generice de categorie)
    if (VECHI / 'surse.csv').exists():
        for r in csv.DictReader(open(VECHI / 'surse.csv')):
            if r['cod'] in fara and r['cod'] not in gata and '/catalog/category/' not in r['sursa']:
                f = OUT / r['cod'] / Path(r['fisier']).name
                f.parent.mkdir(parents=True, exist_ok=True)
                salveaza((VECHI / r['fisier']).read_bytes(), f)
                rows.append({'cod': r['cod'], 'fisier': f'{r["cod"]}/{f.name}', 'sursa': r['sursa'], 'pagina': ''})
        gata = {r['cod'] for r in rows}
    # 2. sitemap-urile surselor
    P = []
    for s in SURSE:
        try:
            P += produse(s)
        except Exception as e:
            print('sursa indisponibilă', s, e, file=sys.stderr)
    T = [(p, toks(p)) for p in P]
    gasite, lipsa = [], []
    for c in fara:
        if c in gata:
            continue
        h = [p for p, t in T if c.upper() in t and p['img']]
        if not h:
            lipsa.append(c)
            continue
        p = h[0]
        for i, (u, _) in enumerate(p['img'][:a.max], 1):
            tip = 'sectiune' if 'sectiune' in u.lower() else 'produs' if i == 1 else 'aplicare'
            f = OUT / c / f'{c}-{i:02d}-{tip}.jpg'
            try:
                salveaza(get(u), f)
                rows.append({'cod': c, 'fisier': f'{c}/{f.name}', 'sursa': u, 'pagina': p['url']})
            except Exception as e:
                print('nu s-a descărcat', u, e, file=sys.stderr)
            time.sleep(.5)
        gasite.append(c)
    OUT.mkdir(exist_ok=True)
    with open(OUT / 'surse.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, ['cod', 'fisier', 'sursa', 'pagina'])
        w.writeheader()
        w.writerows(rows)
    print(f'{len(fara)} produse fără poze; cu poze din surse: {len({r["cod"] for r in rows} & set(fara))}; '
          f'descărcate acum: {", ".join(gasite) or "—"}; negăsite pe {", ".join(SURSE)}: {len(lipsa)}')
    (OUT / 'negasite.txt').write_text('\n'.join(lipsa) + '\n')


if __name__ == '__main__':
    main()
