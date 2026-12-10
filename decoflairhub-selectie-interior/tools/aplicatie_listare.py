#!/usr/bin/env python3
"""Aplicația de listare pentru INTERIOR (aceeași aplicație ca la exterior, cu datele de interior).

Scrie în <iesire>/: index.html (din tools/aplicatie/), data.json, img/p<N>.json (pozele noastre + pozele Dedeman din comparator).
Scrie și selectie/listare-interior.csv + .xlsx (starea implicită: clasele din analiză, prefixul DF, prețul țintă).
Rulare: python3 tools/aplicatie_listare.py <iesire>
"""
import base64, csv, hashlib, io, json, os, re, shutil, sys, urllib.request

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, 'selectie', 'aplicatie')
E = os.path.join(H, '..', 'decoflair-export-migrare', 'produse')
PREFIX = 'DF'
CACHE = os.environ.get('IMG_CACHE', '/tmp/decoflairhub-img-cache')


def fetch(u):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(p):
        return open(p, 'rb').read() or None
    try:
        d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
    except Exception:
        d = b''
    open(p, 'wb').write(d)
    return d or None


def jpeg(im, px=640, crop=False):
    from PIL import Image

    if im.mode != 'RGB':
        bg = Image.new('RGB', im.size, (255, 255, 255))
        im = im.convert('RGBA')
        bg.paste(im, mask=im.split()[-1])
        im = bg
    if crop:
        g = im.convert('L').point(lambda v: 255 if v < 240 else 0)
        bb = g.getbbox()
        if bb:
            pad = max(8, int(0.04 * max(im.size)))
            im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad)))
    im.thumbnail((px, px))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=76, optimize=True, progressive=True)
    return b.getvalue()


def main(hub=False):
    if not hub:
        from PIL import Image

    R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-interior.csv'), encoding='utf-8-sig')))
    M = list(csv.DictReader(open(os.path.join(H, 'imagini', 'imagini.csv'), encoding='utf-8-sig')))
    C = json.load(open(os.path.join(H, 'date', 'comparator.json')))
    prod = {p['product_id']: p for p in csv.DictReader(open(os.path.join(E, 'produse-complet.csv'), encoding='utf-8-sig'))}
    os.makedirs(os.path.join(OUT, 'img'), exist_ok=True)
    # ---- pozele noastre
    imgs, blob = {}, {}
    for m in M:
        if hub:
            imgs.setdefault(m['cod'], []).append({'f': m['fisier'], 'src': m['url_original'], 't': m['tip']})
            continue
        rel = os.path.splitext(m['fisier'])[0] + '.jpg'
        blob[rel] = jpeg(Image.open(os.path.join(H, 'imagini', m['fisier'])), crop=m['tip'] == 'sectiune')
        imgs.setdefault(m['cod'], []).append({'f': rel, 't': m['tip']})
    # ---- pozele Dedeman folosite în comparator
    used = {a['sec'] for o in C['produse'] for a in o['alt']}
    dimg = {}
    for x in C['dedeman']:
        if x['sec'] in used and x.get('img'):
            if hub:
                dimg[x['sec']] = x['img']
                continue
            d = fetch(x['img'])
            if d:
                try:
                    rel = f"ded/{x['sec']}.jpg"
                    blob[rel] = jpeg(Image.open(io.BytesIO(d)), px=360)
                    dimg[x['sec']] = rel
                except Exception:
                    pass
    rank = {'A': 0, 'B': 1, 'ACC': 2, 'C': 3, 'X': 4}
    order = sorted(R, key=lambda r: (rank[r['nivel'].split(' ')[0]], r['familie'], r['cod']))
    pack, ext, cur, size, n = {}, {}, {}, 0, 0

    def flush():
        json.dump(cur, open(os.path.join(OUT, 'img', f'p{n}.json'), 'w'), separators=(',', ':'))
    for r in ([] if hub else order):
        if r['cod'] not in imgs:
            continue
        if size > 1_500_000:
            flush()
            cur, size, n = {}, 0, n + 1
        for x in imgs[r['cod']]:
            cur[x['f']] = 'data:image/jpeg;base64,' + base64.b64encode(blob[x['f']]).decode()
            size += len(blob[x['f']])
        pack[r['cod']] = n
    for sec, rel in dimg.items():
        if hub:
            ext[sec] = {'f': f'ded/{sec}.jpg', 'src': rel}
            continue
        if size > 1_500_000:
            flush()
            cur, size, n = {}, 0, n + 1
        cur[rel] = 'data:image/jpeg;base64,' + base64.b64encode(blob[rel]).decode()
        size += len(blob[rel])
        ext[sec] = {'f': rel, 'pk': n}
    if not hub:
        flush()
    # ---- produsele
    CP = {o['cod']: o for o in C['produse']}
    ordine = {'produs': 0, 'aplicare': 1, 'sectiune': 2}
    nou = {r['cod']: r['cod_nou'] for r in R}
    items = []
    for r in R:
        niv = r['nivel'].split(' ')[0]
        p = prod[r['product_id']]
        try:
            atr = [[a['name'], a['value']] for a in json.loads(p['atribute_json'] or '[]') if a.get('value')]
        except ValueError:
            atr = []
        imp = [x.strip() for x in p['cumparate_impreuna_cod'].split('|') if x.strip()]
        imp = list(dict.fromkeys(r['perechi'].split() + imp))
        V = [{'cod': r['cod'], 'nume': p['nume'], 'pret': float(p['pret_cu_tva'] or 0) or None, 'pspec': float(p['pret_special_cu_tva'] or 0) or None,
              'ean': p['ean'], 'stoc': p['stoc_text'], 'gr': p['greutate'], 'url': p['url_vechi'], 'slug': p['slug_propus'],
              'cat': p['categorie_cale'], 'desc': p['descriere_html'], 'atr': atr, 'img': p['imagini'],
              'sim': [x.strip() for x in p['produse_asemanatoare_cod'].split('|') if x.strip()], 'imp': imp,
              'mt': p['meta_title'], 'md': p['meta_description']}]
        conf = [f"Dedeman {float(r['dedeman_pret']):.2f} lei"] if r['dedeman_pret'] else []
        im = sorted(imgs.get(r['cod'], []), key=lambda x: ordine.get(x['t'], 3))
        it = {'k': r['cod'], 'cod': r['cod'], 'niv': niv, 'fam': r['familie'], 'brand': r['brand'].capitalize() if r['brand'] != 'NMC' else 'NMC',
              'nume': r['nume_site'], 'pret': float(r['pret_site_cu_tva']) if r['pret_site_cu_tva'] else None, 'vanz': 0, 'pl': 0,
              'dim': r['dimensiuni'], 'marja': '', 'conf': conf, 'motiv': r['motive'], 'ved': '', 'kit': [], 'img': im,
              'pk': pack.get(r['cod']), 'var': V}
        o = CP.get(r['cod'])
        if o:
            it['cmp'] = {k: o[k] for k in ('fam', 'W', 'D', 'L', 'ml', 'piata_ml', 'index', 'twin', 'gap', 'verdict', 'motiv', 'tinta', 'marja_ok', 'rec', 'alt', 'same', 'unic', 'fe')}
        items.append(it)
    fn = {'cor': 'Cornișe', 'sca': 'Scafe și LED', 'pli': 'Plinte', 'bra': 'Brâuri'}
    json.dump({'generat': '2026-12-10', 'prefix': PREFIX, 'fn': fn, 'coduri': nou, 'ext': ext,
               'dedeman': [{k: x[k] for k in ('cod', 'fam', 'pret', 'ml', 'W', 'D', 'L', 'xps', 'sec', 'url')} for x in C['dedeman']],
               'curbe': C['curbe'], 'kituri': [], 'items': items},
              open(os.path.join(OUT, 'data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    shutil.copy(os.path.join(H, 'tools', 'aplicatie', 'index.html'), os.path.join(OUT, 'index.html'))
    if hub:
        return

    # ---- fișierul implicit de listare
    cols = ['listez', 'clasa', 'gama', 'brand', 'material', 'cod_vechi', 'cod_nou', 'nume_nou', 'pret_cu_tva', 'pret_decoflairhub', 'verdict_pret',
            'cel_mai_asemanator_dedeman', 'pret_dedeman_asemanator', 'ean', 'stoc', 'dimensiuni', 'perechi_cross_sell', 'conflict_diy', 'motive',
            'atribute', 'imagini_decoflair', 'imagini_locale', 'produse_asemanatoare_cod_nou', 'cumparate_impreuna_cod_nou', 'url_vechi', 'slug_nou', 'descriere_html']
    rows = []
    BY = {r['cod']: r for r in R}
    for it in items:
        r, v = BY[it['cod']], it['var'][0]
        cv, cn = it['cod'], (it['cod'] if it['niv'] == 'ACC' else PREFIX + nou[it['cod']])
        rep = (lambda s: re.sub(r'(?<![A-Za-z0-9])' + re.escape(cv) + r'(?![A-Za-z0-9])', cn, s or '')) if cn != cv and len(cv) > 2 else (lambda s: s or '')
        c = it.get('cmp') or {}
        a = (c.get('alt') or [{}])[0]
        mapn = lambda x: (x if BY[x]['nivel'].startswith('ACC') else PREFIX + nou[x]) if x in nou else x
        rows.append({'listez': 'DA' if it['niv'] in ('A', 'ACC') else 'NU', 'clasa': it['niv'], 'gama': it['fam'], 'brand': r['brand'], 'material': r['material'],
                     'cod_vechi': cv, 'cod_nou': cn, 'nume_nou': rep(v['nume']), 'pret_cu_tva': it['pret'] or '',
                     'pret_decoflairhub': c.get('tinta') or it['pret'] or '', 'verdict_pret': c.get('verdict', ''),
                     'cel_mai_asemanator_dedeman': a.get('nume', ''), 'pret_dedeman_asemanator': a.get('pret', ''), 'ean': v['ean'], 'stoc': v['stoc'],
                     'dimensiuni': it['dim'], 'perechi_cross_sell': ' | '.join(mapn(x) for x in r['perechi'].split()), 'conflict_diy': '; '.join(it['conf']),
                     'motive': r['motive'], 'atribute': '; '.join(f'{x}: {y}' for x, y in v['atr']), 'imagini_decoflair': v['img'],
                     'imagini_locale': ' | '.join('imagini/' + x['f'] for x in it['img']),
                     'produse_asemanatoare_cod_nou': ' | '.join(mapn(x) for x in v['sim']), 'cumparate_impreuna_cod_nou': ' | '.join(mapn(x) for x in v['imp']),
                     'url_vechi': v['url'], 'slug_nou': rep(v['slug']).lower(), 'descriere_html': rep(v['desc'])})
    path = os.path.join(H, 'selectie', 'listare-interior')
    with open(path + '.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = 'Listare'
    ws.append(cols)
    for x in rows:
        ws.append([str(x[k])[:32000] if isinstance(x[k], str) else x[k] for k in cols])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='EFE4CF')
    ws.freeze_panes = 'G2'
    ws.auto_filter.ref = ws.dimensions
    wb.save(path + '.xlsx')
    # coliziuni cu codurile noi de exterior
    ext_codes = set()
    pe = os.path.join(H, '..', 'decoflairhub-selectie-exterior', 'selectie', 'listare-exterior.csv')
    if os.path.exists(pe):
        ext_codes = {x['cod_nou'] for x in csv.DictReader(open(pe, encoding='utf-8-sig'))}
    dup = {}
    for x in rows:
        dup.setdefault(x['cod_nou'], []).append(x['cod_vechi'])
    print(len(items), 'produse,', sum(1 for x in rows if x['listez'] == 'DA'), 'DA;', n + 1, 'pachete de poze;', len(dimg), 'poze Dedeman;',
          'coliziuni:', {k: v for k, v in dup.items() if len(v) > 1}, 'coliziuni cu exteriorul:', sorted(set(dup) & ext_codes))


if __name__ == '__main__':
    main(hub='--hub' in sys.argv[2:])
