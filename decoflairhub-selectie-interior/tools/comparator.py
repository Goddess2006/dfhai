#!/usr/bin/env python3
"""Comparator de preț pentru INTERIOR: profilele liniare (cornișe, scafe, plinte, brâuri, profile flexibile) față de
produsele asemănătoare de pe Dedeman, după tip, material și dimensiunile secțiunii.

Spre deosebire de exterior, Dedeman vinde aici multe mărci (nu doar NMC), deci nu avem desenul secțiunii pentru
produsele lor: asemănarea = 60% dimensiuni (fața vizibilă și adâncimea) + 40% material (poliuretan / polimer dur
sunt comparabile între ele; polistirenul și MDF-ul / PVC-ul sunt altă clasă de preț).
Intrări: selectie/selectie-interior.csv, date/dedeman-interior-20261210.json
Ieșiri:  selectie/comparator-pret.csv, date/comparator.json
"""
import collections, csv, json, math, os, re
import numpy as np

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-interior.csv'), encoding='utf-8-sig')))
DED = json.load(open(os.path.join(H, 'date', 'dedeman-interior-20261210.json')))
FAM_NUME = {'cor': 'Cornișe', 'sca': 'Scafe și LED', 'pli': 'Plinte', 'bra': 'Brâuri'}
GAMA_FAM = {'Cornișe': 'cor', 'Scafe și lumină indirectă': 'sca', 'Plinte': 'pli', 'Brâuri': 'bra'}
TIP_FAM = {'cornisa': 'cor', 'scafa': 'sca', 'plinta': 'pli', 'brau': 'bra'}


def mat_cls(s):
    s = (s or '').lower()
    if re.search(r'poliuretan|polimer|duropolimer|hdps|xps|polistiren extrudat|compozit', s):
        return 'dur'
    if re.search(r'polistiren|eps', s):
        return 'eps'
    if re.search(r'mdf|lemn|pvc', s):
        return 'alt'
    return ''


def fam_of(r):
    f = GAMA_FAM.get(r['familie'])
    if f or r['familie'] != 'Profile flexibile':
        return f
    n = r['nume_site'].lower()
    return 'pli' if 'plint' in n else 'cor' if 'corn' in n or 'corin' in n else 'bra'


def label(x):
    m = re.search(r'\b(Arstyl|Wallstyl|Nomastyl|Decosa|Hexim|Orac|Gaudi|NMC)\b\s*([A-Z]{1,3}\d{0,4}[A-Z]?)?', x['nume'], re.I)
    if m:
        return (m.group(1).capitalize() + (' ' + m.group(2) if m.group(2) else '')).strip()
    return re.sub(r'\s+', ' ', re.sub(r'\d.*$', '', x['nume'])).strip()[:28]


ded = []
NEMAT = r'aluminiu|otel|oțel|tabla|tablă|sticla|teracota|ceramic|lemn|pin|stejar'
for i, x in enumerate(DED):
    if 'exterior' in (x.get('spec', {}).get('Utilizare', '') or '').lower() or re.search(r'\bN[ACS]E?\d{3}\b|\bREMA\d|\bREFA\d', x['nume']):
        continue
    if not x.get('pret') or not x.get('W') or not x.get('D') or not x.get('L') or x['L'] < 500 or re.search(NEMAT, (x['material'] or '').lower()):
        continue
    if x['tip'] == 'scafa' and re.search(r'pvc|terminal', (x['material'] + ' ' + x['nume']).lower()):
        continue  # profile de finisaj din PVC, nu scafe decorative
    fams = [TIP_FAM.get(x['tip'])]
    if 'baghet' in x['nume'].lower() and x['tip'] == 'brau':
        fams = ['bra', 'cor']  # baghetele Dedeman sunt și cornișe mici, și brâuri
    W, D = max(x['W'], x['D']), min(x['W'], x['D'])
    mc = mat_cls(x['material'] + ' ' + x['nume'])
    for fam in fams:
        if not fam:
            continue
        ded.append({'cod': label(x), 'nume': x['nume'], 'fam': fam, 'pret': x['pret'], 'ml': round(x['pret'] / (x['L'] / 1000), 2),
                    'W': W, 'D': D, 'L': x['L'], 'mat': mc, 'material': x['material'], 'brand': x.get('brand', ''),
                    'xps': False, 'sec': f'ded{i}', 'url': x['url'], 'img': x.get('img', '')})
# etichete unice
secs = collections.defaultdict(set)
for d in ded:
    secs[d['cod']].add(d['sec'])
for d in ded:
    if len(secs[d['cod']]) > 1:
        d['cod'] = f"{d['cod']} {d['W']:g}×{d['D']:g}"

# curba pieței pe familie și clasă de material (dacă sunt destule puncte), altfel pe familie
curve = {}
for fam in FAM_NUME:
    for mc in ('dur', 'eps', ''):
        pts = [(math.log(x['W'] * x['D']), math.log(x['ml'])) for x in ded if x['fam'] == fam and (not mc or x['mat'] == mc) and 'flex' not in x['nume'].lower()]
        if len(pts) < 5:
            continue
        X, Y = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
        b, a = np.polyfit(X, Y, 1)
        r2 = 1 - ((Y - (a + b * X)) ** 2).sum() / max(((Y - Y.mean()) ** 2).sum(), 1e-9)
        curve[fam + (':' + mc if mc else '')] = {'a': float(a), 'b': float(b), 'r2': round(float(r2), 2), 'n': len(pts)}


def market(fam, mc, W, D):
    c = curve.get(f'{fam}:{mc}') or curve.get(fam)
    return math.exp(c['a'] + c['b'] * math.log(W * D)) if c and W and D else None


# prețul de listă NMC pentru parteneri (EUR fără TVA) -> lei cu TVA: ținta de sub el primește o atenționare (valoarea nu iese din script)
CURS = 5.1
PART = {}
try:
    for it in json.load(open(os.path.join(H, '..', 'nmc-calculator-oferta', 'data', 'parteneri-eur.json')))['items']:
        if it.get('src') == 'Interior Premium' and it.get('e'):
            PART.setdefault(re.sub(r'[^A-Z0-9]', '', str(it['m']).upper()), it['e'] * CURS * 1.21)
except Exception:
    pass


def round_price(x):
    return math.floor(x) + 0.99 if x >= 20 else round(x, 2)


out, rows = [], []
for r in R:
    fam = fam_of(r)
    if not fam:
        continue
    niv = r['nivel'].split(' ')[0]
    p = float(r['pret_site_cu_tva']) if r['pret_site_cu_tva'] and float(r['pret_site_cu_tva']) > 0 else None
    W0, D0 = float(r['W'] or 0) or None, float(r['D'] or 0) or None
    W, D = (max(W0, D0), min(W0, D0)) if W0 and D0 else (None, None)
    L = float(r['L'] or 2000)
    ml = round(p / (L / 1000), 2) if p else None
    mc = mat_cls(r['material'])
    cands = []
    flex = 'flex' in r['cod'].lower()
    for x in ded:
        if x['fam'] != fam or ('flex' in x['nume'].lower()) != flex:
            continue  # profilele flexibile se compară doar între ele
        if not W:
            continue
        dd = (abs(W - x['W']) / max(W, x['W']) + abs(D - x['D']) / max(D, x['D'])) / 2
        ds = max(0.0, 1 - 2 * dd)
        ms = 1.0 if mc == x['mat'] else 0.7 if {mc, x['mat']} == {'dur', 'eps'} else 0.5
        score = 0.6 * ds + 0.4 * ms
        cands.append({'cod': x['cod'], 'scor': round(score, 2), 'forma': None, 'dim': round(ds, 2), 'mat': x['mat'], 'pret': x['pret'],
                      'ml': x['ml'], 'L': x['L'], 'W': x['W'], 'D': x['D'], 'xps': False, 'sec': x['sec'], 'url': x['url'], 'nume': x['nume']})
    alt = sorted(cands, key=lambda c: -c['scor'])[:4]
    same = r['dedeman_pret'] and {'pret': float(r['dedeman_pret']), 'ml': round(float(r['dedeman_pret']) / (L / 1000), 2)} or None
    top = [c for c in alt[:3] if c['scor'] >= 0.6]
    mk = sum(c['ml'] * c['scor'] for c in top) / sum(c['scor'] for c in top) if top else market(fam, mc, W, D)
    idx = round(ml / mk, 2) if ml and mk else None
    twin = alt[0] if alt and alt[0]['scor'] >= 0.8 else None
    fe = not top  # niciun produs Dedeman cu asemănare >= 60%: nu are sens comparația
    gap = round(ml / twin['ml'] - 1, 2) if ml and twin else None
    if same:
        verdict, why = 'la Dedeman', f"Același cod e la Dedeman la {same['pret']:.2f} lei"
    elif not ml:
        verdict, why = 'fără preț', 'Nu are preț pe decoflair.ro'
    elif fe:
        verdict, why = 'fără echivalent', 'Dedeman nu are un produs comparabil (asemănare sub 60%)'
    elif not twin and idx is not None and idx <= 1.25:
        verdict, why = 'competitiv', 'Fără echivalent apropiat la Dedeman; prețul e rezonabil pentru mărimea lui'
    elif not twin and idx is not None and idx <= 1.55:
        verdict, why = 'ușor peste', 'Fără echivalent apropiat la Dedeman, dar scump pentru mărimea lui'
    elif (idx is None or idx <= 1.10) and (gap is None or gap <= 0.10):
        verdict, why = 'competitiv', 'Prețul e la nivelul pieței pentru un profil de mărimea și materialul ăsta'
    elif (idx is None or idx <= 1.30) and (gap is None or gap <= 0.25):
        verdict, why = 'ușor peste', 'Puțin peste ce cere Dedeman pentru profile asemănătoare'
    else:
        verdict, why = 'scump', 'Mult peste profilele asemănătoare de la Dedeman'
    target = None
    if ml and mk and verdict in ('ușor peste', 'scump'):
        ref = min(mk, twin['ml']) * 1.05 if twin else mk * 1.20
        target = round_price(min(p, ref * L / 1000))
    floor = PART.get(re.sub(r'[^A-Z0-9]', '', r['cod'].upper()))
    marja_ok = None
    if target and floor:
        marja_ok = target >= floor
    rec = {'competitiv': 'Listează la prețul actual.', 'fără echivalent': 'Păstrează prețul: Dedeman nu are ceva comparabil, e argument de unicitate.',
           'ușor peste': f'Coboară la ~{target} lei/bară sau vinde-l în pereche (colțare, varianta flex).' if target else 'Vinde-l în pereche.',
           'scump': f'Coboară la ~{target} lei/bară sau argumentează materialul (poliuretan / polimer dur, nu polistiren).' if target else 'Vinde-l ca produs premium.',
           'la Dedeman': 'Nu-l lista separat: clientul îl găsește la Dedeman.', 'fără preț': 'Stabilește prețul pornind de la piață.'}[verdict]
    if marja_ok is False:
        rec += ' Atenție: ținta e sub prețul de listă NMC pentru parteneri (decizie de politică comercială).'
    if verdict == 'fără preț' and mk:
        rec = f'Preț de pornire propus: ~{round_price(mk * L / 1000)} lei/bară (nivelul pieței pentru mărimea asta).'
    o = {'cod': r['cod'], 'fam': fam, 'niv': niv, 'W': W, 'D': D, 'L': L, 'pret': p, 'ml': ml, 'piata_ml': round(mk, 2) if mk else None,
         'index': idx, 'twin': twin['cod'] if twin else None, 'gap': gap, 'verdict': verdict, 'motiv': why, 'tinta': target,
         'marja_ok': marja_ok, 'rec': rec, 'fe': fe, 'alt': alt, 'same': same, 'unic': not twin}
    out.append(o)
    b = twin or (alt[0] if alt else {})
    rows.append({'cod': r['cod'], 'familie': r['familie'], 'clasa': niv, 'material': r['material'], 'dimensiuni_mm': f'{W:g} x {D:g}' if W else '',
                 'pret_decoflair_bara': p or '', 'pret_decoflair_ml': ml or '', 'piata_dedeman_ml_estimat': o['piata_ml'] or '',
                 'index_fata_de_piata': idx or '', 'cel_mai_asemanator_dedeman': b.get('nume', ''), 'asemanare': b.get('scor', ''),
                 'pret_dedeman_asemanator_bara': b.get('pret', ''), 'pret_dedeman_asemanator_ml': b.get('ml', ''),
                 'diferenta_fata_de_asemanator': gap if gap is not None else '', 'acelasi_cod_la_dedeman': same['pret'] if same else '',
                 'verdict': verdict, 'pret_tinta_bara': target or '', 'tinta_peste_pret_partener': {True: 'DA', False: 'NU', None: ''}[marja_ok], 'recomandare': rec, 'url_dedeman': b.get('url', '')})

json.dump({'curbe': {k: v for k, v in curve.items() if ':' not in k} | {k.replace(':', '_'): v for k, v in curve.items() if ':' in k},
           'dedeman': ded, 'produse': out}, open(os.path.join(H, 'date', 'comparator.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(H, 'selectie', 'comparator-pret.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print('dedeman:', len(ded), collections.Counter((x['fam'], x['mat']) for x in ded))
print('curbe:', {k: (v['n'], v['r2']) for k, v in curve.items()})
print('noi:', len(out), collections.Counter(o['verdict'] for o in out), 'cu țintă:', sum(1 for o in out if o['tinta']))
