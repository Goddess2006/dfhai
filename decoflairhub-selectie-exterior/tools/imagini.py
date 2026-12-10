#!/usr/bin/env python3
"""Adună pozele și secțiunile profilelor din selecție (nivelurile A, B și ACC) în imagini/<COD>/.

Surse, în ordine:
  1. decoflair.ro: fișierele originale din exportul ../decoflair-export-migrare/produse/produse-imagini.csv
  2. nmcromania.ro: site-ul NMC; imaginile din sitemap-urile de produs (identificate după cod în titlu)
  3. centralizatorul de matrițe (date-interne/): desenul secțiunii (schiță mică, doar dacă nu există altă secțiune)
Pozele mari sunt reduse la max. 1600 px (JPEG q85), ca repo-ul să rămână rezonabil.
Rulare: python3 tools/imagini.py [--niveluri A,B,ACC]
Rezultat: imagini/<COD>/<COD>-<nn>-<tip>.jpg|png, imagini/imagini.csv (manifest), imagini/lipsa.csv.
"""
import argparse, csv, hashlib, io, json, os, re, sys, time, urllib.parse, urllib.request, collections, concurrent.futures as cf
from PIL import Image

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(H, 'tools'))
from selectie import base, split  # noqa: E402

UA = {'User-Agent': 'Mozilla/5.0 catalog-export'}
CACHE = os.environ.get('IMG_CACHE', '/tmp/decoflairhub-img-cache')
MAXPX = 1600


def fetch(u):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(p):
        d = open(p, 'rb').read()
        return d or None
    for i in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers=UA), timeout=60).read()
            open(p, 'wb').write(d)
            return d
        except urllib.error.HTTPError as e:
            if e.code == 404:
                open(p, 'wb').write(b'')
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return None


def original(u):
    o = re.sub(r'/image/cache/', '/image/', u)
    return re.sub(r'-\d+x\d+[a-z]?(\.[A-Za-z0-9]+)$', r'\1', o)


def key(u):
    """cheie de deduplicare: calea din catalog/, fără domeniu și dimensiuni"""
    p = urllib.parse.unquote(urllib.parse.urlparse(original(u)).path).lower()
    return re.sub(r'^.*?/image/', '', p)


def tip(u, src):
    f = urllib.parse.unquote(u.rsplit('/', 1)[-1]).lower()
    if src == 'matrita' or re.search(r'sectiun|section|desen|profil-?sect|schita', f):
        return 'sectiune'
    if re.search(r'fereastra|closeup|close-up|casa|fatada|aplicat|frontal|-colt|montaj|ambient|randare|exemplu', f):
        return 'aplicare'
    return 'produs'


def nmc_sitemap():
    items = []
    for i in (1, 2):
        x = fetch(f'https://www.nmcromania.ro/sitemap-product-{i}.xml')
        if not x:
            continue
        for u in re.findall(r'<url>(.*?)</url>', x.decode('utf-8', 'replace'), re.S):
            loc = re.search(r'<loc><!\[CDATA\[(.*?)\]\]>', u)
            t = re.findall(r'<image:title>(.*?)</image:title>', u)
            items.append({'url': loc.group(1) if loc else '', 'title': (t[0] if t else '').strip(),
                          'imgs': re.findall(r'<image:loc>(.*?)</image:loc>', u)})
    return items


def matrite_imgs():
    p = os.path.join(H, 'date-interne', 'centralizator-matrite.xlsx')
    out = collections.defaultdict(list)
    if not os.path.exists(p):
        return out
    import openpyxl
    ws = openpyxl.load_workbook(p)['Matrite']
    codes = {r: str(ws.cell(r, 4).value).strip() for r in range(4, ws.max_row + 1) if ws.cell(r, 4).value}
    for im in ws._images:
        r = im.anchor._from.row + 1
        if r in codes:
            out[base(codes[r])].append(im._data())
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--niveluri', default='A,B,ACC')
    a = ap.parse_args()
    niv = set(a.niveluri.split(','))
    sel = [r for r in csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-exterior.csv'), encoding='utf-8-sig'))
           if r['nivel'].split(' ')[0] in niv]
    E = os.path.join(H, '..', 'decoflair-export-migrare', 'produse')
    prod = {r['product_id']: r for r in csv.DictReader(open(os.path.join(E, 'produse-complet.csv'), encoding='utf-8-sig'))}
    dimg = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(E, 'produse-imagini.csv'), encoding='utf-8-sig')):
        dimg[r['product_id']].append(r)
    by_base = collections.defaultdict(list)
    for pid, r in prod.items():
        by_base[base(r['cod_produs'])].append(pid)
    acc_pid = {r['url_site']: r for r in sel if r['nivel'].startswith('ACC')}
    nmc = nmc_sitemap()
    mats = matrite_imgs()
    O = os.path.join(H, 'imagini')
    manifest, lipsa, jobs = [], [], []
    for r in sel:
        c = r['cod']
        folder = re.sub(r'[^A-Za-z0-9._-]+', '-', c if not r['nivel'].startswith('ACC') else r['nume_site'][:40]).strip('-')
        cands, seen = [], set()

        def add(u, src, alt=''):
            k = key(u)
            if k not in seen:
                seen.add(k)
                cands.append((u, src, alt))
        if r['nivel'].startswith('ACC'):
            pids = [pid for pid, p in prod.items() if p['url_vechi'] == r['url_site']]
        else:
            # doar paginile al căror cod de bază e exact codul (nu și variantele C90/CFC: au poze proprii, le includem după)
            pids = sorted(by_base.get(c, []), key=lambda pid: (bool(split(prod[pid]['cod_produs'])[2]), pid))
        for pid in pids:
            for x in dimg.get(pid, []):
                add(x['url_original'], 'decoflair.ro', x['alt'])
        if not r['nivel'].startswith('ACC'):
            rx = re.compile(r'(?<![A-Z0-9])' + re.escape(c).replace('\\ ', r'\s*') + r'(?!\d)', re.I)
            for it in nmc:
                if rx.search(it['title']) or rx.search(it['url'].rsplit('/', 1)[-1].replace('-', ' ')):
                    for u in it['imgs']:
                        add(original(u), 'nmcromania.ro', it['title'])
        files = []
        for u, src, alt in cands:
            jobs.append((r, folder, u, src, alt))
            files.append(u)
        has_sect = any(tip(u, s) == 'sectiune' for u, s, _ in cands)
        if not has_sect and c in mats:
            for i, data in enumerate(mats[c][:1]):
                jobs.append((r, folder, data, 'matrita', 'schita sectiune din centralizatorul de matrite'))
        if not cands and c not in mats:
            lipsa.append({'nivel': r['nivel'], 'cod': c, 'nume_site': r['nume_site'], 'motiv': 'nicio imagine gasita'})

    def work(job):
        r, folder, u, src, alt = job
        data = u if isinstance(u, (bytes, bytearray)) else fetch(u)
        if not data and src == 'decoflair.ro':  # originalul lipsește -> varianta din cache
            data = fetch(re.sub(r'(\.[A-Za-z0-9]+)$', r'-1500x1500\1', u.replace('/image/', '/image/cache/')))
        if not data:
            return None
        try:
            im = Image.open(io.BytesIO(data))
            im.load()
        except Exception:
            return None
        return (r, folder, u if isinstance(u, str) else '', src, alt, im)

    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(work, jobs))
    count = collections.Counter()
    failed = collections.Counter()
    for job, x in zip(jobs, res):
        if x is None:
            failed[job[0]['cod']] += 1
            continue
        r, folder, u, src, alt, im = x
        t = tip(u, src)
        count[folder] += 1
        alpha = im.mode in ('RGBA', 'LA', 'P') and src != 'decoflair.ro' and (t == 'sectiune')
        if max(im.size) > MAXPX:
            im.thumbnail((MAXPX, MAXPX))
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
    for r in sel:
        f = re.sub(r'[^A-Za-z0-9._-]+', '-', r['cod'] if not r['nivel'].startswith('ACC') else r['nume_site'][:40]).strip('-')
        ms = [m for m in manifest if m['folder'] == f]
        if ms and not any(m['tip'] == 'sectiune' for m in ms) and not r['nivel'].startswith('ACC'):
            lipsa.append({'nivel': r['nivel'], 'cod': r['cod'], 'nume_site': r['nume_site'], 'motiv': 'fara sectiune'})
        elif not ms and not any(l['cod'] == r['cod'] for l in lipsa):
            lipsa.append({'nivel': r['nivel'], 'cod': r['cod'], 'nume_site': r['nume_site'], 'motiv': 'nicio imagine descarcata'})
    os.makedirs(O, exist_ok=True)
    for name, rows, cols in (('imagini.csv', manifest, list(manifest[0].keys())),
                             ('lipsa.csv', lipsa, ['nivel', 'cod', 'nume_site', 'motiv'])):
        with open(os.path.join(O, name), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            w.writerows(rows)
    print(len(manifest), 'imagini;', len({m['folder'] for m in manifest}), 'coduri;',
          collections.Counter(m['sursa'] for m in manifest), collections.Counter(m['tip'] for m in manifest),
          'lipsa:', collections.Counter(l['motiv'] for l in lipsa), 'esuate:', sum(failed.values()))


if __name__ == '__main__':
    main()
