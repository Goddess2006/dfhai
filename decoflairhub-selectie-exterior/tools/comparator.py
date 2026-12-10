#!/usr/bin/env python3
"""Comparator de preț: profilele noastre față de profilele asemănătoare de pe Dedeman (formă și dimensiuni).

Intrări: selectie/selectie-exterior.csv, imagini/ (desenele de secțiune), date/dedeman-listari-*.json,
         date-interne/selectie-exterior-INTERN.xlsx (doar pentru verificarea marjei; costurile nu ies din script).
Ieșiri:  selectie/comparator-pret.csv, date/comparator.json (pentru aplicația de listare).
Rulare:  python3 tools/comparator.py
"""
import csv, glob, json, math, os, re
import numpy as np
from PIL import Image
from scipy import ndimage

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-exterior.csv'), encoding='utf-8-sig')))
M = list(csv.DictReader(open(os.path.join(H, 'imagini', 'imagini.csv'), encoding='utf-8-sig')))
FAM = {'Ancadramente': 'anc', 'Cornișe': 'cor', 'Solbancuri': 'sol', 'Colțare / bosaje': 'col'}
FAM_NUME = {'anc': 'Ancadramente', 'cor': 'Cornișe', 'sol': 'Solbancuri', 'col': 'Colțare'}
VEDETE = {'NA147', 'NA175', 'NA206', 'NC158', 'NC164', 'NA210'}
KIT = {'NA110', 'NS109', 'NA225', 'NC104', 'NC168', 'NA175', 'NC164', 'NS117', 'NS143', 'NS136'}


# ---------- forma secțiunii: siluetă din desen, comparată prin suprapunere (IoU), cu oglindire ----------
def mask_of(path):
    a = np.asarray(Image.open(path).convert('L'), dtype=np.float32)
    ys, xs = np.where(a < 248)
    if len(ys) < 50:
        return None
    im = Image.fromarray(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8))
    s = 300 / max(im.size)
    im = im.resize((max(1, int(im.size[0] * s)), max(1, int(im.size[1] * s))), Image.LANCZOS)
    m = np.asarray(im, dtype=np.float32) < 244
    m = ndimage.binary_closing(m, structure=np.ones((3, 3)), iterations=2)  # hașura devine suprafață plină
    m = ndimage.binary_fill_holes(m)
    m = ndimage.binary_opening(m, structure=np.ones((7, 7)))  # scot cotele, săgețile și textul
    lab, n = ndimage.label(m)
    if not n:
        return None
    k = int(np.argmax(ndimage.sum(m, lab, range(1, n + 1)))) + 1
    m = lab == k
    ys, xs = np.where(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    if m.sum() < 300:
        return None
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((40, 40), Image.BILINEAR)) > 127


def iou(a, b):
    best = 0
    for bb in (b, b[:, ::-1]):
        u = (a | bb).sum()
        best = max(best, (a & bb).sum() / u if u else 0)
    return float(best)


SEC = {}
for m in M:
    if m['tip'] == 'sectiune' and m['cod'] not in SEC:
        SEC[m['cod']] = os.path.join(H, 'imagini', m['fisier'])
SHAPE = {}


def shape(cod):
    if cod not in SHAPE:
        SHAPE[cod] = mask_of(SEC[cod]) if cod in SEC else None
    return SHAPE[cod]


# ---------- Dedeman: profile de exterior (toate sunt NMC; linia XPS de 1,2 m e marcată separat) ----------
def dims_mm(name):
    m = re.search(r'(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)\s*(mm|cm)', name, re.I)
    if not m:
        return None
    f = 10 if m.group(4).lower() == 'cm' else 1
    v = [float(m.group(i).replace(',', '.')) * f for i in (1, 2, 3)]
    L = max(v) if max(v) in (1000, 1200, 2000) else v[0]
    rest = list(v)
    rest.remove(L)
    return L, max(rest), min(rest)


def ded_family(name):
    n = name.lower()
    if 'adeziv' in n or 'amorsa' in n or 'brau' in n:
        return None
    if n.startswith('ancadrament ferestre') or n.startswith('profil decorativ exterior'):
        return 'anc'
    if n.startswith('cornisa decorativa, polistiren'):
        return 'cor'
    if n.startswith('solbanc'):
        return 'sol'
    if n.startswith('coltar decorativ'):
        return 'col'
    return None


ded, seen = [], set()
for f in sorted(glob.glob(os.path.join(H, 'date', 'dedeman-listari-*.json'))):
    for it in json.load(open(f)):
        fam = ded_family(it['name'])
        if not fam or it['name'] in seen:
            continue
        seen.add(it['name'])
        d = dims_mm(it['name'])
        cm = re.search(r'\b((?:NAE|NCE|NSE|NCL|REMA|REFA|NA|NC|NS)\s?\d{2,3})\b', it['name'])
        if not d or not cm:
            continue
        cod = cm.group(1).replace(' ', '')
        L, W, D = d
        price = float(it['price'].split()[0].replace(',', '.'))
        twin = re.sub(r'^(NA|NC|NS)E', r'\1', cod)  # NAE102 (XPS 1,2 m) are aceeași secțiune ca NA102
        ded.append({'cod': cod, 'fam': fam, 'nume': it['name'], 'pret': price, 'L': L, 'W': W, 'D': D,
                    'ml': round(price / (L / 1000), 2), 'xps': L == 1200 or 'extrudat' in it['name'].lower() or 'XPS' in it['name'],
                    'url': it.get('href', ''), 'sec': twin})

# ---------- curba de preț a pieței (Dedeman, EPS): lei/ml în funcție de suprafața secțiunii ----------
curve = {}
for fam in FAM_NUME:
    pts = [(math.log(x['W'] * x['D']), math.log(x['ml'])) for x in ded if x['fam'] == fam and not x['xps']]
    if len(pts) < 5:
        continue
    X, Y = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])
    b, a = np.polyfit(X, Y, 1)
    r2 = 1 - ((Y - (a + b * X)) ** 2).sum() / ((Y - Y.mean()) ** 2).sum()
    curve[fam] = {'a': float(a), 'b': float(b), 'r2': round(float(r2), 2), 'n': len(pts)}


def market(fam, W, D):
    c = curve.get(fam)
    return math.exp(c['a'] + c['b'] * math.log(W * D)) if c and W and D else None


# ---------- costuri interne (doar pentru verificarea marjei prețului țintă) ----------
cost = {}
try:
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(H, 'date-interne', 'selectie-exterior-INTERN.xlsx'), read_only=True, data_only=True)
    for ws in wb.worksheets[1:]:
        rows = list(ws.iter_rows(values_only=True))
        if not rows:
            continue
        hd = list(rows[0])
        if 'cost_productie' not in hd:
            continue
        ic, ip = hd.index('cod'), hd.index('cost_productie')
        for r in rows[1:]:
            if r[ic] and r[ip]:
                cost[r[ic]] = float(r[ip])
except Exception:
    pass


def our_dims(r):
    m = re.search(r'(\d+)\s*x\s*(\d+)\s*mm', r['dimensiuni_matrita'])
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        return max(a, b), min(a, b), 2000.0
    m = re.search(r'(\d+)\s*[xX×]\s*(\d+)\s*[xX×]\s*(\d+)', r['nume_site'])
    if m:
        v = sorted(float(m.group(i)) for i in (1, 2, 3))
        return v[1], v[0], v[2]
    return None


def round_price(x):
    return math.floor(x) + 0.99 if x >= 20 else round(x, 2)


out, rows = [], []
for r in R:
    fam = FAM.get(r['familie'])
    niv = r['nivel'].split(' ')[0]
    if not fam:
        continue
    d = our_dims(r)
    p = float(r['pret_site_cu_tva']) if r['pret_site_cu_tva'] and float(r['pret_site_cu_tva']) > 0 else None
    W, D, L = d if d else (None, None, 2000.0)
    if L not in (1000.0, 1200.0, 2000.0):
        L = 2000.0
    ml = round(p / (L / 1000), 2) if p else None
    sh = shape(r['cod'])
    cands = []
    for x in ded:
        if x['fam'] != fam or x['cod'] == r['cod']:
            continue
        ds = None
        if W and D:
            dd = (abs(W - x['W']) / max(W, x['W']) + abs(D - x['D']) / max(D, x['D'])) / 2
            ds = max(0.0, 1 - 2 * dd)
        ss = iou(sh, shape(x['sec'])) if sh is not None and shape(x['sec']) is not None else None
        if ds is None and ss is None:
            continue
        score = 0.5 * ss + 0.5 * ds if ss is not None and ds is not None else (ds if ds is not None else ss * 0.8)
        cands.append({'cod': x['cod'], 'scor': round(score, 2), 'forma': None if ss is None else round(ss, 2),
                      'dim': None if ds is None else round(ds, 2), 'pret': x['pret'], 'ml': x['ml'], 'L': x['L'],
                      'W': x['W'], 'D': x['D'], 'xps': x['xps'], 'sec': x['sec'], 'url': x['url']})
    eps = sorted([c for c in cands if not c['xps']], key=lambda c: -c['scor'])[:4]
    xps = sorted([c for c in cands if c['xps']], key=lambda c: -c['scor'])[:1]
    alt = eps + [c for c in xps if c['scor'] >= 0.6]
    same = next((x for x in ded if x['cod'] == r['cod'] and not x['xps']), None)
    # nivelul pieței = media prețurilor/ml ale celor mai asemănătoare 3 profile Dedeman (ponderată cu asemănarea);
    # dacă nu sunt destul de asemănătoare, curba pieței după suprafața secțiunii
    top = [c for c in eps[:3] if c['scor'] >= 0.5]
    mk = sum(c['ml'] * c['scor'] for c in top) / sum(c['scor'] for c in top) if top else market(fam, W, D)
    idx = round(ml / mk, 2) if ml and mk else None
    twin = eps[0] if eps and eps[0]['scor'] >= 0.72 else None
    gap = round(ml / twin['ml'] - 1, 2) if ml and twin else None
    # verdict
    if same:
        verdict, why = 'la Dedeman', f"Același cod e la Dedeman la {same['pret']:.2f} lei"
    elif not ml:
        verdict, why = 'fără preț', 'Nu are preț pe decoflair.ro'
    elif not twin and idx is not None and idx <= 1.25:
        verdict, why = 'competitiv', 'Formă fără pereche la Dedeman; prețul e rezonabil pentru mărimea lui'
    elif not twin and idx is not None and idx <= 1.55:
        verdict, why = 'ușor peste', 'Formă fără pereche la Dedeman, dar scumpă pentru mărimea ei'
    elif (idx is None or idx <= 1.10) and (gap is None or gap <= 0.10):
        verdict, why = 'competitiv', 'Prețul e la nivelul pieței pentru un profil de mărimea asta'
    elif (idx is None or idx <= 1.30) and (gap is None or gap <= 0.25):
        verdict, why = 'ușor peste', 'Puțin peste ce cere Dedeman pentru profile asemănătoare'
    else:
        verdict, why = 'scump', 'Mult peste profilele asemănătoare de la Dedeman'
    target = None
    if ml and mk and verdict in ('ușor peste', 'scump'):
        ref = min(mk, twin['ml']) * 1.05 if twin else mk * 1.20
        target = round_price(min(p, ref * L / 1000))
    marja_ok = None
    c = cost.get(r['cod'])
    if c and (target or p):
        marja_ok = ((target or p) / 1.21) >= 2 * c
    rec = {'competitiv': 'Listează la prețul actual.', 'ușor peste': f'Coboară la ~{target} lei/bară sau vinde-l în kit.' if target else 'Vinde-l în kit.',
           'scump': (f'Coboară la ~{target} lei/bară' + ('' if marja_ok is not False else ' (marja ar scădea sub 2×: mai bine kit sau premium cu argument de formă)') + '.') if target else 'Vinde-l doar în kit sau ca profil premium.',
           'la Dedeman': 'Nu-l lista separat: clientul îl găsește mai ieftin la Dedeman.', 'fără preț': 'Stabilește prețul pornind de la piață.'}[verdict]
    if verdict == 'fără preț' and mk:
        rec = f'Preț de pornire propus: ~{round_price(mk * L / 1000)} lei/bară (nivelul pieței pentru mărimea asta).'
    o = {'cod': r['cod'], 'fam': fam, 'niv': niv, 'W': W, 'D': D, 'L': L, 'pret': p, 'ml': ml, 'piata_ml': round(mk, 2) if mk else None,
         'index': idx, 'twin': twin['cod'] if twin else None, 'gap': gap, 'verdict': verdict, 'motiv': why, 'tinta': target,
         'marja_ok': marja_ok, 'rec': rec, 'alt': alt, 'same': {'pret': same['pret'], 'ml': same['ml']} if same else None,
         'unic': not twin, 'vanz': int(r['vanzari_2ani_cod_nmc'] or 0), 'ved': r['cod'] in VEDETE, 'kit': r['cod'] in KIT}
    out.append(o)
    rows.append({'cod': r['cod'], 'familie': r['familie'], 'clasa': niv, 'dimensiuni_mm': f'{W:g} x {D:g}' if W else '',
                 'pret_decoflair_bara': p or '', 'pret_decoflair_ml': ml or '', 'piata_dedeman_ml_estimat': o['piata_ml'] or '',
                 'index_fata_de_piata': idx or '', 'cel_mai_asemanator_dedeman': twin['cod'] if twin else (eps[0]['cod'] if eps else ''),
                 'asemanare': (twin or (eps[0] if eps else {})).get('scor', ''), 'pret_dedeman_asemanator_bara': (twin or (eps[0] if eps else {})).get('pret', ''),
                 'pret_dedeman_asemanator_ml': (twin or (eps[0] if eps else {})).get('ml', ''), 'diferenta_fata_de_asemanator': gap if gap is not None else '',
                 'acelasi_cod_la_dedeman': same['pret'] if same else '', 'verdict': verdict, 'pret_tinta_bara': target or '',
                 'marja_tinta_peste_2x': {True: 'DA', False: 'NU', None: ''}[marja_ok], 'recomandare': rec,
                 'alte_alternative': ' | '.join(f"{c['cod']} {c['pret']:.2f} lei ({c['scor']})" for c in alt[1:])})

json.dump({'curbe': curve, 'dedeman': ded, 'produse': out}, open(os.path.join(H, 'date', 'comparator.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
with open(os.path.join(H, 'selectie', 'comparator-pret.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
import collections
print('dedeman:', len(ded), collections.Counter(x['fam'] for x in ded), 'curbe:', curve)
print('noi:', len(out), collections.Counter(o['verdict'] for o in out))
