#!/usr/bin/env python3
"""Pagina de alegere cu poze: vedete, kituri și tot catalogul de exterior.

Scrie în <iesire>/: img/p<N>.json (pachete de poze de max. 640 px, ca data: URI) și data.json; index.html se copiază din tools/pagina/.
Scrie și selectie/vedete-si-kituri.csv (pentru Codex / import).
Rulare: python3 tools/pagina_selectie.py <iesire>
"""
import base64, csv, io, json, os, shutil, sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == '__main__' else os.path.join(H, 'selectie', 'pagina')
R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-exterior.csv'), encoding='utf-8-sig')))
M = list(csv.DictReader(open(os.path.join(H, 'imagini', 'imagini.csv'), encoding='utf-8-sig')))
BY = {r['cod']: r for r in R}

# Alegerile clientului din 10.12.2026 (textele sunt ale lui, ușor îngrijite)
VEDETE = [
    ('NA147', 'Ancadrament mic și ieftin, pentru orice buzunar.'),
    ('NA175', 'Ramă de fereastră în stil tablou, pentru case cu personalitate.'),
    ('NA206', 'Modernism minimalist, la ancadrament.'),
    ('NC158', 'Cornișă bună și la frontoane, deasupra ușii.'),
    ('NC164', 'Face pereche cu NA175 și duce clasicul la alt nivel.'),
    ('NA210', 'Super preț.'),
]
KITURI = [
    {'id': 'K1', 'nume': 'Kit clasic: NA110 + NS109', 'idee': 'Ancadrament și solbanc foarte asemănătoare, care fac pereche.',
     'membri': [('NA110', 'ancadrament', 3), ('NS109', 'solbanc', 1)], 'optiuni': []},
    {'id': 'K2', 'nume': 'Kit NA225 + NC104 + NC168', 'idee': 'NC168 poate fi și solbanc, și cornișă.',
     'membri': [('NA225', 'ancadrament', 3), ('NC104', 'cornișă', 1), ('NC168', 'solbanc sau cornișă', 1)], 'optiuni': []},
    {'id': 'K3', 'nume': 'Kit tablou: NA175 + NC164', 'idee': 'Perechea indicată de tine; solbancul e propunerea mea, de ales.',
     'membri': [('NA175', 'ancadrament', 3), ('NC164', 'cornișă', 1)],
     'optiuni': [('NS117', 'solbanc'), ('NS143', 'solbanc'), ('NS136', 'solbanc')]},
]
ADEZIV = 'Adro-Fix1.5'


def pret(c):
    p = BY.get(c, {}).get('pret_site_cu_tva', '')
    return float(p) if p and float(p) > 0 else None


def conflict(r):
    out = []
    if r.get('dedeman_pret'):
        out.append(f"Pe Dedeman la {float(r['dedeman_pret']):.2f} lei")
    pl = r.get('private_label', '')
    if 'Hornbach' in pl:
        out.append('Vândut la Hornbach ca ' + ', '.join(sorted({x.split(': ')[1] for x in pl.split(', ') if 'Hornbach' in x})))
    if 'Brico' in pl:
        out.append('Vândut la Brico Dépôt ca ' + ', '.join(sorted({x.split(': ')[1] for x in pl.split(', ') if 'Brico' in x})))
    if 'AD (' in pl:
        out.append('Prefix AD (lanț neconfirmat)')
    return out


def build_packs(out):
    """Scrie out/img/p<N>.json; întoarce (imgs, pack): pozele pe cod și pachetul fiecărui cod."""
    from PIL import Image

    os.makedirs(os.path.join(out, 'img'), exist_ok=True)
    imgs, blob = {}, {}
    for m in M:
        rel = os.path.splitext(m['fisier'])[0] + '.jpg'
        im = Image.open(os.path.join(H, 'imagini', m['fisier']))
        if im.mode != 'RGB':
            bg = Image.new('RGB', im.size, (255, 255, 255))
            im = im.convert('RGBA')
            bg.paste(im, mask=im.split()[-1])
            im = bg
        if m['tip'] == 'sectiune':  # desenele au mult alb în jur: decupez pe contur, cu o margine mică
            g = im.convert('L').point(lambda v: 255 if v < 240 else 0)
            bb = g.getbbox()
            if bb:
                pad = max(8, int(0.04 * max(im.size)))
                im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad)))
        im.thumbnail((640, 640))
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=76, optimize=True, progressive=True)
        blob[rel] = b.getvalue()
        imgs.setdefault(m['cod'], []).append({'f': rel, 't': m['tip']})
    # pachete de ~1,5 MB: întâi vedetele și kiturile, apoi nivelurile în ordinea catalogului
    first = [c for c, _ in VEDETE] + [c for k in KITURI for c, *_ in k['membri']] + [c for k in KITURI for c, _ in k['optiuni']]
    rank = {'A': 0, 'B': 1, 'ACC': 2, 'C': 3, 'X': 4}
    rest = sorted((r['cod'] for r in R if r['cod'] not in first), key=lambda c: (rank[BY[c]['nivel'].split(' ')[0]], BY[c]['familie'], c))
    pack, cur, size, n = {}, {}, 0, 0
    for c in list(dict.fromkeys(first)) + rest:
        if c not in imgs:
            continue
        if size > 1_500_000:
            json.dump(cur, open(os.path.join(out, 'img', f'p{n}.json'), 'w'), separators=(',', ':'))
            cur, size, n = {}, 0, n + 1
        for x in imgs[c]:
            cur[x['f']] = 'data:image/jpeg;base64,' + base64.b64encode(blob[x['f']]).decode()
            size += len(blob[x['f']])
        pack[c] = n
    json.dump(cur, open(os.path.join(out, 'img', f'p{n}.json'), 'w'), separators=(',', ':'))
    return imgs, pack


def main():
    imgs, pack = build_packs(OUT)
    ordine = {'produs': 0, 'aplicare': 1, 'sectiune': 2}
    prod = []
    for r in R:
        im = sorted(imgs.get(r['cod'], []), key=lambda x: ordine.get(x['t'], 3))
        prod.append({'cod': r['cod'], 'niv': r['nivel'].split(' ')[0], 'fam': r['familie'], 'nume': r['nume_site'],
                     'pret': pret(r['cod']), 'vanz': int(r['vanzari_2ani_cod_nmc'] or 0),
                     'pl': int(r['vanzari_2ani_private_label'] or 0), 'dim': r['dimensiuni_matrita'],
                     'marja': r['marja_categorie'], 'url': r['url_site'], 'conf': conflict(r), 'img': im, 'pk': pack.get(r['cod'])})
    adeziv = pret(ADEZIV)
    kit_rows = []
    for k in KITURI:
        tot, lipsa = 0, []
        for c, rol, n in k['membri']:
            p = pret(c)
            if p is None:
                lipsa.append(c)
            else:
                tot += p * n
            kit_rows.append({'kit': k['id'], 'nume_kit': k['nume'], 'cod': c, 'rol': rol, 'bare_2m': n, 'pret_bara': p or '',
                             'conflict_diy': '; '.join(conflict(BY[c]))})
        for c, rol in k['optiuni']:
            kit_rows.append({'kit': k['id'], 'nume_kit': k['nume'], 'cod': c, 'rol': rol + ' (opțiune)', 'bare_2m': 1,
                             'pret_bara': pret(c) or '', 'conflict_diy': '; '.join(conflict(BY[c]))})
        k['total'] = round(tot + adeziv, 2)
        k['lipsa'] = lipsa
    data = {'vedete': [{'cod': c, 'nota': n} for c, n in VEDETE], 'kituri': KITURI, 'adeziv': {'cod': ADEZIV, 'pret': adeziv},
            'produse': prod, 'generat': '2026-12-10'}
    json.dump(data, open(os.path.join(OUT, 'data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    shutil.copy(os.path.join(H, 'tools', 'pagina', 'index.html'), os.path.join(OUT, 'index.html'))
    with open(os.path.join(H, 'selectie', 'vedete-si-kituri.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['tip', 'kit', 'cod', 'rol', 'bare_2m_pe_fereastra_120x150', 'pret_bara_site', 'nivel_selectie', 'nota', 'conflict_diy'])
        for c, n in VEDETE:
            w.writerow(['vedeta', '', c, '', '', pret(c) or '', BY[c]['nivel'], n, '; '.join(conflict(BY[c]))])
        for x in kit_rows:
            w.writerow(['kit', x['kit'] + ' ' + x['nume_kit'], x['cod'], x['rol'], x['bare_2m'], x['pret_bara'], BY[x['cod']]['nivel'], '', x['conflict_diy']])
    print(len(prod), 'produse,', sum(len(v) for v in imgs.values()), 'imagini ->', OUT)


if __name__ == '__main__':
    main()
