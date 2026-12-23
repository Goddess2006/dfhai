#!/usr/bin/env python3
"""Aplicația de listare pentru exterior: toate codurile, cu variantele de pe site, poze, atribute și codurile noi.

Scrie în <iesire>/: index.html (din tools/aplicatie/), data.json, img/p<N>.json.
Scrie și selectie/listare-exterior.csv + .xlsx (starea implicită: clasele din analiză, prefixul DF).
Rulare: python3 tools/aplicatie_listare.py <iesire>
"""
import csv, json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pagina_selectie as PS  # noqa: E402
from selectie import base  # noqa: E402

H = PS.H
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, 'selectie', 'aplicatie')
E = os.path.join(H, '..', 'decoflair-export-migrare', 'produse')
PREFIX = 'DF'


def cod_nou(c, niv, prefix=PREFIX):
    """NA102 -> DFA102, NS109CFC -> DFS109CFC, NA103 1.25 -> DFA103 1.25; ornamente 3D A119 -> DF3D119;
    REMA16 -> DFMA16 (fără „RE”), MA16 -> DFMA16S; restul (ST, FA, RZ, REFA, FUGA, SIDDING) -> prefix + cod; accesoriile ADRo rămân neschimbate.
    Aceeași regulă e și în tools/aplicatie/index.html (funcția nou)."""
    if c == 'FIERASTRAU 60CM':  # lama are 55 cm
        return 'FIERASTRAU 55CM'
    if niv == 'ACC':
        return c
    m = re.match(r'^N([A-Z]+)(\d+)(.*)$', c)
    if m:
        return prefix + m.group(1) + m.group(2) + m.group(3)
    m = re.match(r'^RE(MA\d+)(.*)$', c)  # REMA16 -> DFMA16 (fără „RE”)
    if m:
        return prefix + m.group(1) + m.group(2)
    m = re.match(r'^(MA\d+)(.*)$', c)  # MA16 (același profil, fără rășină) -> DFMA16S, ca să nu se dubleze
    if m:
        return prefix + m.group(1) + 'S' + m.group(2)
    m = re.match(r'^A\s*(\d+)(.*)$', c)
    if m:
        return prefix + '3D' + m.group(1) + m.group(2)
    return prefix + re.sub(r'\s+', '', c)


def main(hub=False):
    if hub:
        os.makedirs(OUT, exist_ok=True)
        imgs, pack = {}, {}
        for m in PS.M:
            imgs.setdefault(m['cod'], []).append({'f': m['fisier'], 'src': m['url_original'], 't': m['tip']})
    else:
        imgs, pack = PS.build_packs(OUT)
    prod = list(csv.DictReader(open(os.path.join(E, 'produse-complet.csv'), encoding='utf-8-sig')))
    by_base, by_url = {}, {}
    for p in prod:
        if p['este_exterior'] == 'DA' or p['categorie_radacina'].lower().startswith('profile decorative exterior'):
            by_base.setdefault(base(p['cod_produs']), []).append(p)
        by_url.setdefault(p['url_vechi'], []).append(p)
    vedete = {c: n for c, n in PS.VEDETE}
    kit = {}
    for k in PS.KITURI:
        for c, *_ in k['membri']:
            kit.setdefault(c, []).append(k['id'])
    ordine = {'produs': 0, 'aplicare': 1, 'sectiune': 2}
    items, seen = [], set()
    for r in PS.R:
        niv = r['nivel'].split(' ')[0]
        key = r['cod'] if r['cod'] not in seen else r['cod'] + ' (' + r['nume_site'][-6:].strip() + ')'
        seen.add(key)
        if niv == 'ACC':
            var = by_url.get(r['url_site'], [])
        else:
            var = sorted(by_base.get(r['cod'], []), key=lambda p: (p['cod_produs'] != r['cod'], p['cod_produs']))
        V = []
        for p in var:
            try:
                atr = [[a['name'], a['value']] for a in json.loads(p['atribute_json'] or '[]') if a.get('value')]
            except ValueError:
                atr = []
            V.append({'cod': p['cod_produs'], 'nume': p['nume'], 'pret': float(p['pret_cu_tva'] or 0) or None,
                      'pspec': float(p['pret_special_cu_tva'] or 0) or None, 'ean': p['ean'], 'stoc': p['stoc_text'],
                      'gr': p['greutate'], 'url': p['url_vechi'], 'slug': p['slug_propus'], 'cat': p['categorie_cale'],
                      'desc': p['descriere_html'], 'atr': atr, 'img': p['imagini'],
                      'sim': [x.strip() for x in p['produse_asemanatoare_cod'].split('|') if x.strip()],
                      'imp': [x.strip() for x in p['cumparate_impreuna_cod'].split('|') if x.strip()],
                      'mt': p['meta_title'], 'md': p['meta_description']})
        im = sorted(imgs.get(r['cod'], []), key=lambda x: ordine.get(x['t'], 3))
        items.append({'k': key, 'cod': r['cod'], 'niv': niv, 'fam': r['familie'], 'nume': r['nume_site'] or (V[0]['nume'] if V else ''),
                      'pret': PS.pret(r['cod']), 'vanz': int(r['vanzari_2ani_cod_nmc'] or 0), 'pl': int(r['vanzari_2ani_private_label'] or 0),
                      'dim': r['dimensiuni_matrita'], 'marja': r['marja_categorie'], 'conf': PS.conflict(r), 'motiv': r['motive'],
                      'ved': vedete.get(r['cod'], ''), 'kit': kit.get(r['cod'], []), 'img': im, 'pk': pack.get(r['cod']), 'var': V})
    cmpf = os.path.join(H, 'date', 'comparator.json')
    C = json.load(open(cmpf)) if os.path.exists(cmpf) else {'produse': [], 'dedeman': [], 'curbe': {}}
    CP = {o['cod']: o for o in C['produse']}
    for it in items:
        o = CP.get(it['cod'])
        if o:
            it['cmp'] = {k: o[k] for k in ('fam', 'W', 'D', 'L', 'ml', 'piata_ml', 'index', 'twin', 'gap', 'verdict', 'motiv', 'tinta', 'marja_ok', 'rec', 'alt', 'same', 'unic')}
    json.dump({'generat': '2026-12-10', 'prefix': PREFIX, 'dedeman': [{k: x[k] for k in ('cod', 'fam', 'pret', 'ml', 'W', 'D', 'L', 'xps', 'sec', 'url')} for x in C['dedeman']],
               'curbe': C['curbe'], 'kituri': [{'id': k['id'], 'nume': k['nume']} for k in PS.KITURI], 'items': items},
              open(os.path.join(OUT, 'data.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    shutil.copy(os.path.join(H, 'tools', 'aplicatie', 'index.html'), os.path.join(OUT, 'index.html'))
    if hub:
        return

    # fișierul implicit de listare (un rând pe variantă de pe site; codurile fără pagină au un rând fără variantă)
    nou_map = {}
    for it in items:
        nou_map[it['cod']] = cod_nou(it['cod'], it['niv'])
        for v in it['var']:
            nou_map[v['cod']] = cod_nou(v['cod'], it['niv'])
    cols = ['listez', 'clasa', 'gama', 'cod_baza', 'cod_baza_nou', 'cod_vechi', 'cod_nou', 'nume_nou', 'pret_cu_tva', 'pret_decoflairhub', 'verdict_pret', 'ean', 'stoc',
            'vanzari_2ani', 'dimensiuni', 'vedeta', 'kit', 'conflict_diy', 'atribute', 'imagini_decoflair', 'imagini_locale',
            'produse_asemanatoare_cod_nou', 'cumparate_impreuna_cod_nou', 'url_vechi', 'slug_nou', 'descriere_html']
    rows = []
    for it in items:
        listez = 'DA' if it['niv'] in ('A', 'ACC') or it['ved'] or it['kit'] else 'NU'
        loc = ' | '.join('imagini/' + x['f'] for x in it['img'])
        for v in (it['var'] or [None]):
            cv = v['cod'] if v else it['cod']
            cn = nou_map.get(cv, cod_nou(cv, it['niv']))
            rep = (lambda s: re.sub(r'(?<![A-Za-z0-9])' + re.escape(cv) + r'(?![0-9])', cn, s or '')) if cn != cv else (lambda s: s or '')
            pv = (v or {}).get('pret') or it['pret'] or ''
            tg = (it.get('cmp') or {}).get('tinta')
            if tg and pv and it['pret']:
                # ținta e calculată pentru varianta de bază; celelalte variante păstrează același raport
                pdh = round(tg * pv / it['pret']) - 0.01 if cv != it['cod'] else tg
            else:
                pdh = pv
            rows.append({'pret_decoflairhub': pdh, 'verdict_pret': (it.get('cmp') or {}).get('verdict', ''),
                         'listez': listez, 'clasa': it['niv'], 'gama': it['fam'], 'cod_baza': it['cod'], 'cod_baza_nou': nou_map[it['cod']],
                         'cod_vechi': cv, 'cod_nou': cn, 'nume_nou': rep(v['nume'] if v else it['nume']), 'pret_cu_tva': (v or {}).get('pret') or it['pret'] or '',
                         'ean': (v or {}).get('ean', ''), 'stoc': (v or {}).get('stoc', ''), 'vanzari_2ani': it['vanz'], 'dimensiuni': it['dim'],
                         'vedeta': it['ved'], 'kit': ' '.join(it['kit']), 'conflict_diy': '; '.join(it['conf']),
                         'atribute': '; '.join(f'{a}: {b}' for a, b in (v or {}).get('atr', [])), 'imagini_decoflair': (v or {}).get('img', ''),
                         'imagini_locale': loc, 'produse_asemanatoare_cod_nou': ' | '.join(nou_map.get(x, x) for x in (v or {}).get('sim', [])),
                         'cumparate_impreuna_cod_nou': ' | '.join(nou_map.get(x, x) for x in (v or {}).get('imp', [])),
                         'url_vechi': (v or {}).get('url', ''), 'slug_nou': rep((v or {}).get('slug', '')).lower(),
                         'descriere_html': rep((v or {}).get('desc', ''))})
    path = os.path.join(H, 'selectie', 'listare-exterior')
    with open(path + '.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        wb = Workbook()
        ws = wb.active
        ws.title = 'Listare'
        ws.append(cols)
        for r in rows:
            ws.append([str(r[c])[:32000] if isinstance(r[c], str) else r[c] for c in cols])
        for c in ws[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill('solid', fgColor='EFE4CF')
        ws.freeze_panes = 'G2'
        ws.auto_filter.ref = ws.dimensions
        for col, wd in zip('ABCDEFGH', (8, 6, 20, 12, 12, 14, 14, 50)):
            ws.column_dimensions[col].width = wd
        wb.save(path + '.xlsx')
    except ImportError:
        pass
    dup = {}
    for r in rows:
        dup.setdefault(r['cod_nou'], set()).add(r['cod_vechi'])
    print(len(items), 'coduri,', len(rows), 'rânduri de listare,', sum(1 for r in rows if r['listez'] == 'DA'), 'DA;',
          'coliziuni cod nou:', {k: v for k, v in dup.items() if len(v) > 1})


if __name__ == '__main__':
    main(hub='--hub' in sys.argv[2:])
