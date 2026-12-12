#!/usr/bin/env python3
"""Pozele produselor din selecțiile decoflairhub (exterior + interior) înlocuite cu cele de pe noel-marquet.net.

Rulare:  python3 noel-marquet/imagini_selectie.py      (după tools/imagini.py din fiecare selecție)
Pentru fiecare cod potrivit (nm.potrivire: EAN, apoi cod) folderul decoflairhub-selectie-*/imagini/<FOLDER>/ e golit și
rescris din galeria noel-marquet.net: poza 01 = packshot-ul producătorului (produs), apoi desenul tehnic (sectiune, din SVG)
și pozele de aplicare. imagini/imagini.csv primește rândurile noi (sursa = noel-marquet.net); codurile fără corespondent
își păstrează pozele de pe decoflair.ro / nmcromania.ro.
"""
import csv, io, os, re, sys, base64, collections
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
sys.path.insert(0, H)
import nm  # noqa: E402

MAXPX = 1200   # în repo; la dev merg URL-urile 1600x1600 din imagini.csv / listare
MAX_APLICARE = 4


def deschide(d):
    im = Image.open(io.BytesIO(d)); im.load()
    if im.mode != 'RGB':
        bg = Image.new('RGB', im.size, (255, 255, 255)); im = im.convert('RGBA'); bg.paste(im, mask=im.split()[-1]); im = bg
    if max(im.size) > MAXPX:
        im.thumbnail((MAXPX, MAXPX))
    return im


def tip(u, i):
    f = u.rsplit('/', 1)[-1].lower()
    return 'produs' if i == 0 or re.search(r'-a-tbs|-tbs\.|packshot', f) else 'aplicare'


def main():
    import subprocess, hashlib

    def svg_png(u):
        nm.fetch(u)
        f = os.path.join(nm.CACHE, hashlib.sha1(u.encode()).hexdigest() + '.svg')
        if not os.path.exists(f + '.png') and os.path.exists(f):
            subprocess.run(['node', os.path.join(H, 'desene.cjs'), f], check=False)
        return open(f + '.png', 'rb').read() if os.path.exists(f + '.png') else None

    tot = collections.Counter()
    for z, col in (('exterior', 'folder_imagini'), ('interior', 'folder')):
        D = os.path.join(ROOT, f'decoflairhub-selectie-{z}')
        sel = list(csv.DictReader(open(os.path.join(D, 'selectie', f'selectie-{z}.csv'), encoding='utf-8-sig')))
        man_f = os.path.join(D, 'imagini', 'imagini.csv')
        man = list(csv.DictReader(open(man_f, encoding='utf-8-sig')))
        cols = list(man[0].keys())
        jobs = {}
        for r in sel:
            p, cum = nm.potrivire(r['cod'], nm.ean_decoflair(r['cod']))
            folder = re.sub(r'^imagini/|/$', '', (r.get(col) or '').strip())
            if p and p['imagini'] and folder:
                jobs[r['cod']] = (r, folder, p, cum)
        urls = [nm.marime(u) for _, _, p, _ in jobs.values() for u in p['imagini']]
        with ThreadPoolExecutor(6) as ex:
            list(ex.map(nm.fetch, urls))
        noi, gata = [], set()
        for cod, (r, folder, p, cum) in jobs.items():
            if folder in gata:
                continue
            fd = os.path.join(D, 'imagini', folder)
            files = []
            for i, u in enumerate(p['imagini']):
                d = nm.fetch(nm.marime(u))
                if d:
                    files.append((tip(u, i), deschide(d), nm.marime(u)))
            if not files:
                continue
            # desenul tehnic doar la profile (la panouri 3D / rozete SVG-ul e doar conturul plin)
            fara_desen = r['familie'] in ('Rozete', 'Panouri 3D', 'Riflaje acustice', 'Colțare / seturi chenar', 'Adezivi') \
                or re.search(r'panneau|rosace|colle|outil|[ée]l[ée]ments? d[ée]coratifs', p['tip'], re.I)
            if p['desen'] and not fara_desen:
                png = svg_png(p['desen'])
                if png:
                    files.insert(1, ('sectiune', Image.open(io.BytesIO(png)).convert('RGB'), p['desen']))
            ap = [x for x in files if x[0] == 'aplicare']
            files = [x for x in files if x[0] != 'aplicare'] + ap[:MAX_APLICARE]
            files.sort(key=lambda x: {'produs': 0, 'sectiune': 1}.get(x[0], 2))
            os.makedirs(fd, exist_ok=True)
            for f in os.listdir(fd):
                os.remove(os.path.join(fd, f))
            gata.add(folder)
            for n, (t, im, u) in enumerate(files, 1):
                fn = f'{folder}-{n:02d}-{t}.jpg'
                im.save(os.path.join(fd, fn), quality=82, optimize=True, progressive=True)
                noi.append({'nivel': r['nivel'], 'familie': r['familie'], 'cod': r['cod'], 'folder': folder, 'fisier': f'{folder}/{fn}',
                            'tip': t, 'sursa': 'noel-marquet.net', 'url_original': u, 'latime': im.size[0], 'inaltime': im.size[1],
                            'alt': p['nume']})
                tot[(z, t)] += 1
        man = [m for m in man if m['folder'] not in gata] + noi
        man.sort(key=lambda m: (m['folder'], m['fisier']))
        with open(man_f, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(man)
        print(z, len(gata), 'coduri cu poze noel-marquet.net;', len(noi), 'poze')
    print(dict(tot))


if __name__ == '__main__':
    main()
