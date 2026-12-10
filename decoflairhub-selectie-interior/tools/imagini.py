#!/usr/bin/env python3
"""Pozele produselor de INTERIOR din selecție, în imagini/<COD>/.

Surse: decoflair.ro (fișierele originale din ../decoflair-export-migrare/produse/produse-imagini.csv, pe product_id)
și nmcromania.ro (sitemap-urile de produs, după cod + brand în titlu).
Rulare: python3 tools/imagini.py      (după tools/selectie.py)
Rezultat: imagini/<COD>/<COD>-<nn>-<tip>.jpg|png, imagini/imagini.csv, imagini/lipsa.csv
"""
import csv, collections, concurrent.futures as cf, io, os, re, sys
import numpy as np
from PIL import Image

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXT = os.path.join(H, '..', 'decoflairhub-selectie-exterior', 'tools')
sys.path.insert(0, EXT)
os.environ.setdefault('IMG_CACHE', '/tmp/decoflairhub-img-cache')
import imagini as X  # noqa: E402  fetch(), original(), key(), nmc_sitemap() din pipeline-ul de exterior

MAXPX = 1600


def tip(u, src):
    f = re.sub(r'%20', ' ', u.rsplit('/', 1)[-1]).lower()
    if re.search(r'sectiun|section|desen|schita|_\d{6}|-0035\d\d|nmc-02-00\d{4}|dimensiun|tehnic', f):
        return 'sectiune'
    if re.search(r'ambient|aplicat|room|living|interior-|randare|exemplu|montaj|-cbs|skirtings|chair-rails|cornices|scene|decor-', f):
        return 'aplicare'
    return 'produs'


def e_desen(im):
    """desen tehnic: fundal alb, fără culoare, aproape fără tonuri medii (pozele de produs au umbre și culoare)"""
    a = im.convert('RGB')
    a.thumbnail((300, 300))
    a = np.asarray(a).astype(float)
    g, sat = a.mean(2), a.max(2) - a.min(2)
    return (g > 235).mean() > 0.85 and ((g > 60) & (g < 225)).mean() < 0.12 and sat.mean() < 0.05


def main():
    sel = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-interior.csv'), encoding='utf-8-sig')))
    E = os.path.join(H, '..', 'decoflair-export-migrare', 'produse')
    dimg = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(E, 'produse-imagini.csv'), encoding='utf-8-sig')):
        dimg[r['product_id']].append(r)
    nmc = X.nmc_sitemap()
    jobs, lipsa = [], []
    for r in sel:
        folder = r['folder']
        cands, seen = [], set()

        def add(u, src, alt=''):
            k = X.key(u)
            if k not in seen:
                seen.add(k)
                cands.append((u, src, alt))
        for x in sorted(dimg.get(r['product_id'], []), key=lambda x: int(x['pozitie'] or 0)):
            add(x['url_original'], 'decoflair.ro', x['alt'])
        # nmcromania.ro: cod exact + brand (codurile de interior sunt scurte: „A”, „C”, „E”)
        brand = r['brand'].lower()
        if brand in ('arstyl', 'wallstyl', 'nomastyl') and r['familie'] not in ('Adezivi',):
            c = r['cod'].rstrip('.').replace('FLEX', 'Flex')
            rx = re.compile(r'(?<![A-Za-z0-9])' + re.escape(c).replace('\\ ', r'\s*') + r'(?![A-Za-z0-9])', re.I)
            for it in nmc:
                t = it['title'] + ' ' + it['url'].rsplit('/', 1)[-1].replace('-', ' ')
                if brand in t.lower() and rx.search(t):
                    for u in it['imgs']:
                        add(X.original(u), 'nmcromania.ro', it['title'])
        for u, src, alt in cands:
            jobs.append((r, folder, u, src, alt))
        if not cands:
            lipsa.append({'nivel': r['nivel'], 'cod': r['cod'], 'nume_site': r['nume_site'], 'motiv': 'nicio imagine gasita'})

    def work(job):
        r, folder, u, src, alt = job
        data = X.fetch(u)
        if not data and src == 'decoflair.ro':
            data = X.fetch(re.sub(r'(\.[A-Za-z0-9]+)$', r'-1500x1500\1', u.replace('/image/', '/image/cache/')))
        if not data:
            return None
        try:
            im = Image.open(io.BytesIO(data))
            im.load()
        except Exception:
            return None
        return im

    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(work, jobs))
    O = os.path.join(H, 'imagini')
    manifest, count, failed = [], collections.Counter(), 0
    for (r, folder, u, src, alt), im in zip(jobs, res):
        if im is None:
            failed += 1
            continue
        t = tip(u, src)
        if t != 'sectiune' and e_desen(im):
            t = 'sectiune'
        count[folder] += 1
        if max(im.size) > MAXPX:
            im.thumbnail((MAXPX, MAXPX))
        alpha = im.mode in ('RGBA', 'LA', 'P') and t == 'sectiune'
        ext = 'png' if alpha else 'jpg'
        fn = f"{folder}-{count[folder]:02d}-{t}.{ext}"
        os.makedirs(os.path.join(O, folder), exist_ok=True)
        if ext == 'png':
            im.save(os.path.join(O, folder, fn), optimize=True)
        else:
            if im.mode != 'RGB':
                bg = Image.new('RGB', im.size, (255, 255, 255))
                im = im.convert('RGBA')
                bg.paste(im, mask=im.split()[-1])
                im = bg
            im.save(os.path.join(O, folder, fn), quality=85, optimize=True, progressive=True)
        manifest.append({'nivel': r['nivel'], 'familie': r['familie'], 'cod': r['cod'], 'folder': folder, 'fisier': f'{folder}/{fn}',
                         'tip': t, 'sursa': src, 'url_original': u, 'latime': im.size[0], 'inaltime': im.size[1], 'alt': alt})
    have = {m['folder'] for m in manifest}
    for r in sel:
        if r['folder'] not in have and not any(l['cod'] == r['cod'] for l in lipsa):
            lipsa.append({'nivel': r['nivel'], 'cod': r['cod'], 'nume_site': r['nume_site'], 'motiv': 'nicio imagine descarcata'})
        elif r['folder'] in have and r['familie'] not in ('Adezivi', 'Rozete', 'Panouri 3D', 'Riflaje acustice', 'Colțare / seturi chenar') \
                and not any(m['folder'] == r['folder'] and m['tip'] == 'sectiune' for m in manifest):
            lipsa.append({'nivel': r['nivel'], 'cod': r['cod'], 'nume_site': r['nume_site'], 'motiv': 'fara sectiune'})
    for name, rows, cols in (('imagini.csv', manifest, list(manifest[0].keys())),
                             ('lipsa.csv', lipsa, ['nivel', 'cod', 'nume_site', 'motiv'])):
        with open(os.path.join(O, name), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    print(len(manifest), 'imagini;', len(have), 'coduri;', collections.Counter(m['sursa'] for m in manifest),
          collections.Counter(m['tip'] for m in manifest), 'lipsa:', collections.Counter(l['motiv'] for l in lipsa), 'esuate:', failed)


if __name__ == '__main__':
    main()
