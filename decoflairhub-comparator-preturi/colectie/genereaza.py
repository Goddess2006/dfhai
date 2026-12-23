#!/usr/bin/env python3
"""Colecția decoflairhub: profilele-vedetă (stoc la fabrică) și redenumirea bestseller-urilor din lanțuri.

    python3 colectie/genereaza.py <comuna-construita> date-interne/listare-din-cont.json --vanzari date-interne/vanzari.json

(<decizie-finala.json> poate fi și colecția decizie-finala exportată din cont: {cod: {...}})

1. Vedete, alese doar din Decizia finală: 6 ancadramente + NA147 (impus), 4 solbancuri, 2 cornișe, 1 colțar, 1 cheie de boltă.
   Codurile DF deja stabilite în Decizia finală / Listarea manuală nu se schimbă; redenumirea e doar pentru coduri noi.
   Regulile pentru ambient (toate verificate și în aplicație):
   - fiecare ancadrament are cel puțin 2 solbancuri și 1 cornișă potrivite;
   - fiecare solbanc se potrivește cu cel puțin 2 ancadramente;
   - solbanc: înălțimea feței ≥ lățimea ancadramentului, dar nu exagerată (≤ 1,6× și ≤ +70 mm);
     iese din perete cu 15–75 mm mai mult decât grosimea ancadramentului;
   - cornișă peste fereastră: înălțimea 1,2–2,2× lățimea ancadramentului, iese cu cel puțin 20 mm mai mult;
   - cel puțin un element comun de formă (rotund, scoție, S / ogee, linii / trepte) — din elemente.json,
     notate după desenul secțiunii fiecărui profil.
   Între combinațiile valide câștigă cea cu vânzări mai mari, cu elemente comune „puternice” (rotund, scoție, S)
   și cu dimensiuni diferite între ele.
2. Redenumire: profilele de bază ale codurilor vândute în lanțuri (legătura din centralizatorul de matrițe,
   cod_initial, verificată pe dimensiuni), ordonate după vânzările totale (decoflair + lanțuri): 4 ancadramente,
   3 solbancuri, 2 cornișe, cu coduri noi din seria 300 (DFA301…, DFS301…, DFC301…).

Scrie <comuna>/colectie.json (fără cantități; doar ranguri și coduri) și, cu --vanzari, colectie-intern.json
cu cifrele de vânzări (date-interne, ignorat de git).
"""
import argparse, itertools, json, math, re
from pathlib import Path

HERE = Path(__file__).resolve().parent
EL = json.load(open(HERE / 'elemente.json'))
TARE = {'R', 'C', 'S'}  # elemente „puternice”; T (linii / trepte) contează și el ca element comun
NUME_EL = {'R': 'rotund', 'C': 'scoție', 'S': 'S / ogee', 'T': 'linii / trepte', 'P': 'plat'}

ap = argparse.ArgumentParser()
ap.add_argument('comuna')
ap.add_argument('fd')
ap.add_argument('--vanzari')
a = ap.parse_args()
C = Path(a.comuna)
D = json.load(open(C / 'data.json'))
I = {x['k']: x for x in D['items']}
BYC = {x['cod']: x for x in D['items']}
FD = json.load(open(a.fd))
SEED = FD if isinstance(FD.get('fd'), dict) else {'fd': FD}  # acceptă și date-interne/listare-din-cont.json
FD = SEED['fd']
# codurile DF deja stabilite (Decizia finală / Listarea manuală) NU se schimbă: redenumirea e doar pentru produsele fără cod stabilit
STABILIT = {k for k, v in FD.items() if (v or {}).get('src') != 'colectie'} | set(SEED.get('ml') or {})  # cele scrise de colecție nu blochează redenumirea
# vedete impuse de voi (intră obligatoriu, peste numărul de bază)
FIX = {'ancadrament': ['NA147']}
NB = {'ancadrament': 6, 'solbanc': 4, 'cornișă': 2}
MAT = json.load(open(HERE.parent / 'matrite' / 'sectiuni.json'))

base = lambda c: re.sub(r'(\s*1[.,]25M?|C90|CFC|\.)$', '', c.strip().upper()).strip()
OWN, CHS = {}, {}
if a.vanzari:
    V = json.load(open(a.vanzari))
    for r in V['r']:
        if re.match(r'^(BD|H[NC]|ADA|ADS|ADC)', r[0]):
            CHS[r[0]] = r[2:6]
            continue
        o = OWN.setdefault(base(r[0]), [0, 0, 0, 0])
        for i in range(4):
            o[i] += r[2 + i]
q = lambda c: sum(OWN.get(c, [0, 0])[:2])
CP = HERE.parent / 'date-interne' / 'costuri-matrite.json'
COST = json.load(open(CP)) if CP.exists() else {}

def dims(it):
    m = re.match(r'\s*(\d+(?:[.,]\d+)?)\s*x\s*(\d+(?:[.,]\d+)?)', it.get('dim') or '')
    return (float(m.group(1).replace(',', '.')), float(m.group(2).replace(',', '.'))) if m else None

SITE = {'Exterior · Ancadramente': 'Ancadramente ferestre', 'Exterior · Solbancuri': 'Solbancuri', 'Exterior · Cornișe': 'Cornișe de fațadă',
        'Exterior · Chei de boltă': 'Chei de boltă', 'Exterior · Colțare / bosaje': 'Colțare / bosaje'}
def cat(k):
    return FD[k].get('cat') or SITE.get(I[k]['fam'], I[k]['fam'])
G = {}
for k in FD:
    if k in I:
        G.setdefault(cat(k), []).append(k)

def el(k):
    return set(EL.get(I[k]['cod'], ''))
def comun(x, y):
    return sorted(el(x) & el(y) - {'P'}) or (['P'] if el(x) == el(y) == {'P'} else [])

def fit_s(an, so):  # ancadrament (w, d) — solbanc (h înălțimea feței, p cât iese din perete)
    A, S = dims(I[an]), dims(I[so])
    if not A or not S:
        return None
    w, d = A; h, p = S
    if not (w <= h <= min(1.6 * w, w + 70) and d + 15 <= p <= d + 75):
        return None
    c = comun(an, so)
    return c or None
def fit_c(an, co):
    A, K = dims(I[an]), dims(I[co])
    if not A or not K:
        return None
    w, d = A; h, p = K
    if not (1.2 * w <= h <= 2.2 * w and p >= d + 20):
        return None
    c = comun(an, co)
    return c or None

lg = lambda k: math.log1p(q(I[k]['cod']))
ANC = [k for k in G.get('Ancadramente ferestre', []) if dims(I[k]) and I[k]['cod'] in EL]
SOL = [k for k in G.get('Solbancuri', []) if dims(I[k]) and I[k]['cod'] in EL]
COR = [k for k in G.get('Cornișe de fațadă', []) if dims(I[k]) and I[k]['cod'] in EL]
best = None
for ss in itertools.combinations(SOL, 4):
    for cc in itertools.combinations(COR, 2):
        el_ok = []
        for an in ANC:
            fs = [s for s in ss if fit_s(an, s)]
            fc = [c for c in cc if fit_c(an, c)]
            if len(fs) >= 2 and fc:
                tare = sum(bool(set(fit_s(an, s)) & TARE) for s in fs) + sum(bool(set(fit_c(an, c)) & TARE) for c in fc)
                el_ok.append((lg(an) + 0.6 * tare, an))
        el_ok.sort(reverse=True)
        fix = [BYC[c]['k'] for c in FIX['ancadrament']]
        if any(f not in [an for _, an in el_ok] for f in fix):
            continue
        sel, vaz = list(fix), {dims(I[f]) for f in fix}
        for sc, an in el_ok:
            dd = dims(I[an])
            if dd in vaz:
                continue
            sel.append(an); vaz.add(dd)
            if len(sel) == NB['ancadrament'] + len(fix):
                break
        if len(sel) < NB['ancadrament'] + len(fix):
            continue
        if any(sum(1 for an in sel if fit_s(an, s)) < 2 for s in ss):
            continue
        widths = {dims(I[an])[0] for an in sel}
        sc = sum(lg(x) for x in sel) + sum(lg(x) for x in ss) + sum(lg(x) for x in cc) + 0.5 * len(widths) \
            + 0.3 * sum(bool(set(fit_s(an, s) or []) & TARE) for an in sel for s in ss)
        if not best or sc > best[0]:
            best = (sc, sel, ss, cc)
assert best, 'nicio combinație nu respectă regulile'
_, sel, ss, cc = best
chei = sorted(G.get('Chei de boltă', []), key=lambda k: -q(I[k]['cod']))
cheie = next(k for k in chei if I[k]['cod'] in ('NCB118', 'NCB119'))
colt = sorted(G.get('Colțare / bosaje', []), key=lambda k: -(sum(OWN.get(I[k]['cod'], [0, 0, 0, 0])[2:])))[0]

def row(k, rol):
    it = I[k]
    return {'k': k, 'cod': it['cod'], 'rol': rol, 'el': sorted(el(k)), 'dim': list(dims(it)) if dims(it) else None}
ved = [row(k, 'ancadrament') for k in sorted(sel, key=lambda k: dims(I[k])[0])] + [row(k, 'solbanc') for k in sorted(ss, key=lambda k: dims(I[k])[0])] \
    + [row(k, 'cornișă') for k in cc] + [row(colt, 'colțar'), row(cheie, 'cheie de boltă')]
amb = []
for an in sorted(sel, key=lambda k: dims(I[k])[0]):
    amb.append({'a': an, 's': [[s, fit_s(an, s)] for s in ss if fit_s(an, s)], 'c': [[c, fit_c(an, c)] for c in cc if fit_c(an, c)]})

# 2. redenumire: profilele de bază vândute în lanțuri
CH, DIMM = {}, {}
for k, x in MAT.items():
    if re.match(r'^(BD|H)[A-Z]', k) and x.get('cod_initial') in BYC:
        b = BYC[x['cod_initial']]
        bd = dims(b)
        if bd and x.get('w') and (abs(bd[0] - x['w']) > 1 or abs(bd[1] - x['d']) > 1):
            continue  # legătura nu se confirmă pe dimensiuni
        CH.setdefault(x['cod_initial'], []).append(k)
        if x.get('w'):
            DIMM[x['cod_initial']] = (float(x['w']), float(x['d']))
# ordinea: valoarea vânzărilor (lei, decoflair + lanțuri) — arată și cât cere piața, nu doar câte bare
tot = lambda c: sum(OWN.get(c, [0, 0, 0, 0])[2:]) + sum(sum(CHS.get(k, [0, 0, 0, 0])[2:]) for k in CH.get(c, []))
totq = lambda c: q(c) + sum(sum(CHS.get(k, [0, 0])[:2]) for k in CH.get(c, []))
FAM = {'Exterior · Ancadramente': ('A', 4), 'Exterior · Solbancuri': ('S', 3), 'Exterior · Cornișe': ('C', 2)}
# cerute de voi: profilele cunoscute de achizitorii din lanțuri. (cod listat, profilul a cărui cerere o acoperă, de ce)
FORTE = {'Exterior · Ancadramente': [('NA102', 'NA102', 'cerut de voi: bestseller cunoscut în lanțuri'),
                                     ('NA187', 'NA107', 'aproape identic cu NA107 (aceeași secțiune în S cu treaptă, 120 × 45 în loc de 120 × 40)')],
         'Exterior · Solbancuri': [('NS111', 'NS111', 'cerut de voi: bestseller cunoscut în lanțuri')]}
# adăugate după ce s-a fixat seria (cod fix, ca să nu se renumeroteze celelalte)
ADAUGATE = {'Exterior · Ancadramente': [('NA107', 'DFA307', 'Ravello', 'cerut de voi: bestseller cunoscut în lanțuri, listat și el, cu cod propriu')]}
# denumiri de model, total diferite de numele din lanțuri (fără codul NMC)
MODEL = {'A': ['Siena', 'Verona', 'Lucca', 'Parma', 'Aurora', 'Toscana', 'Ravello', 'Amalfi'],
         'S': ['Carrara', 'Modena', 'Ravenna', 'Pisa', 'Arezzo'], 'C': ['Firenze', 'Roma', 'Assisi']}
TIP = {'A': 'Ancadrament fereastră', 'S': 'Solbanc fereastră', 'C': 'Cornișă fațadă'}
fdim = lambda d: f'{d[0]:g} × {d[1]:g} mm' if d else ''
ren = []
for fam, (lit, n) in FAM.items():
    # întâi profilele cu vânzări reale în lanțuri, apoi cele care au doar cod de lanț în centralizator
    L = sorted([c for c in CH if BYC[c]['fam'] == fam and BYC[c]['k'] not in STABILIT], key=lambda c: (-(totq(c) > q(c)), -tot(c)))
    # aceeași secțiune (dimensiune) o singură dată: două profile 120 x 40 redenumite nu aduc nimic în plus
    F = [x for x in FORTE.get(fam, []) if x[0] in BYC]
    F.sort(key=lambda x: -tot(x[1]))  # după cererea profilului acoperit
    fc = {x[0] for x in F}
    L = [c for c in L if c not in fc and c not in {x[1] for x in F}]
    n += len(F)
    ales, vaz = [x[0] for x in F], {dims(BYC[x[0]]) for x in F}
    for c in L:
        d0 = dims(BYC[c]) or DIMM.get(c) or ('?', c)
        if d0 in vaz:
            continue
        ales.append(c); vaz.add(d0)
        if len(ales) == n:
            break
    FM = {x[0]: x for x in F}
    for i, c in enumerate(ales, 1):
        nou = f'DF{lit}{300 + i}'
        r = {'k': BYC[c]['k'], 'cod': c, 'nou': nou, 'lant': CH.get(c, []), 'rang': i, 'din': len(ales), 'vl': int(totq(c) > q(c)),
             'nume': f'{TIP[lit]} {MODEL[lit][i - 1]} {nou}, {fdim(dims(BYC[c]))}'.strip(', ')}
        if c in FM:
            r.update({'cerut': 1, 'motiv': FM[c][2], 'pentru': FM[c][1]})
        ren.append(r)
    for c, nou, model, motiv in ADAUGATE.get(fam, []):
        if c in BYC:
            ren.append({'k': BYC[c]['k'], 'cod': c, 'nou': nou, 'lant': CH.get(c, []), 'rang': len(ales) + 1, 'din': len(ales) + 1, 'vl': int(totq(c) > q(c)),
                        'nume': f'{TIP[lit]} {model} {nou}, {fdim(dims(BYC[c]))}', 'cerut': 1, 'motiv': motiv, 'pentru': c})
    fa = {x[0] for x in ADAUGATE.get(fam, [])}
    for _, dem, _m in F:
        if dem not in fc and dem not in fa and dem in BYC:
            ren.append({'k': BYC[dem]['k'], 'cod': dem, 'nou': '', 'lant': CH.get(dem, []), 'rang': '–', 'din': len(ales), 'rezerva': 1, 'vl': 0,
                        'motiv': f'acoperit de {next(x[0] for x in F if x[1] == dem)} (aproape identic); îl puteți lista în loc'})
    for c in L:
        if c not in ales and c not in {x[0] for x in ADAUGATE.get(fam, [])}:
            d0 = dims(BYC[c]) or DIMM.get(c)
            twin = next((x for x in ales if (dims(BYC[x]) or DIMM.get(x)) == d0), None)
            motiv = f'aceeași secțiune {d0[0]:g} × {d0[1]:g} ca {twin}' if twin and d0 else ('fără vânzări în lanț' if totq(c) <= q(c) else f'după primele {n}')
            ren.append({'k': BYC[c]['k'], 'cod': c, 'nou': '', 'lant': CH[c], 'rang': '–', 'din': len(ales), 'rezerva': 1, 'vl': int(totq(c) > q(c)), 'motiv': motiv})

# 3. prețuri și similarități cu piața (Dedeman: scor de formă și dimensiuni din comparator; Freshouse: formă verificată pe desen, altfel doar dimensiuni)
SRC = json.load(open(HERE.parent / 'decizie-listare' / 'concurenta-surse.json'))
FHP = {x['c']: x for x in SRC['freshouse']['p']}
FHOK = {k: v for k, v in json.load(open(HERE / 'forme-concurenta.json')).items() if k != '_'}
FAMFH = {'Exterior · Ancadramente': 'Ancadramente', 'Exterior · Solbancuri': 'Solbancuri', 'Exterior · Cornișe': 'Cornișe de fațadă'}
def comps(c):
    it = BYC[c]; cm = it.get('cmp') or {}; out = []
    if cm.get('same'):
        out.append({'src': 'Dedeman', 'cod': c, 'p': cm['same']['pret'], 'tip': 'același cod', 'u': ''})
    for x in cm.get('alt', []):
        if x['xps'] or (x.get('forma') or 0) < 0.7 or (x.get('dim') or 0) < 0.75 or x['cod'] == c:
            continue
        out.append({'src': 'Dedeman', 'cod': x['cod'], 'p': round(x['pret'] * 2000 / x['L'], 2), 'tip': f"formă {round(x['forma'] * 100)}%, dimensiuni {round(x['dim'] * 100)}%", 'u': x['url']})
    for f in FHOK.get(c, []):
        x = FHP[f]
        out.append({'src': 'Freshouse', 'cod': f, 'p': round(x['p'] * 2000 / (x['L'] or 2000), 2), 'tip': f"formă verificată pe desen, {x['w']} × {x['d']} mm", 'u': x['url']})
    d = dims(it); fam = FAMFH.get(it['fam'])
    if c not in FHOK and d and fam and not any(o['tip'] != 'același cod' for o in out):
        W, Dd = d
        for x in SRC['freshouse']['p']:
            if x['fam'] == fam and x['w'] and x['d'] and abs(x['w'] - W) / W <= 0.12 and abs(x['d'] - Dd) / Dd <= 0.3:
                out.append({'src': 'Freshouse', 'cod': x['c'], 'p': round(x['p'] * 2000 / (x['L'] or 2000), 2), 'tip': f"doar dimensiuni ({x['w']} × {x['d']} mm), formă neverificată", 'u': x['url']})
    return sorted(out, key=lambda o: o['p'])
sub90 = lambda v: round(math.ceil(v) - 1.1 if math.ceil(v) - 1.1 < v - 1e-9 else math.ceil(v) - 2.1, 2)  # cel mai mare X,90 strict sub v
le90 = lambda v: round(math.floor(v - 0.9 + 1e-9) + 0.9, 2)                                             # cel mai mare X,90 cel mult v
PRET = {}
VC = [v['cod'] for v in ved]
for r in [{'cod': v['cod']} for v in ved] + [r for r in ren if r.get('nou')]:
    c = r['cod']; L = comps(c); same = (BYC[c].get('cmp') or {}).get('same')
    if c not in VC and same:
        p, reg = round(same['pret'], 2), 'același preț ca la Dedeman: același cod în lanțul DIY'
    elif L:
        mn = L[0]['p']
        if c in VC:
            p, reg = sub90(mn), f"sub cel mai mic preț comparabil din piață ({L[0]['src']} {L[0]['cod']}, {mn:.2f} lei; {L[0]['tip']})"
        else:
            p, reg = le90(mn), f"la cel mai bun preț din piață ({L[0]['src']} {L[0]['cod']}, {mn:.2f} lei; {L[0]['tip']})"
    else:
        p, reg = None, 'fără produs comparabil în piață: rămâne prețul din grilă'
    PRET[BYC[c]['k']] = {'p': p, 'regula': reg, 'rol': 'vedetă' if c in VC else 'redenumit'}
SIM = {k: comps(I[k]['cod'])[:4] for k in FD if k in I and I[k]['fam'].startswith('Exterior')}
SIM.update({BYC[r['cod']]['k']: comps(r['cod'])[:4] for r in ren if r.get('nou')})
SIM = {k: v for k, v in SIM.items() if v}
STAB = sorted(c for c in CH if BYC[c]['k'] in STABILIT)  # bestseller-uri din lanțuri care au deja cod DF stabilit
out = {'pret': PRET, 'sim': SIM, 'surse': {'Dedeman': 'dedeman.ro (comparatorul de prețuri)', 'Freshouse': f"freshouse.ro, {SRC['freshouse']['data']}"}, 'stabilit': [BYC[c]['k'] for c in STAB], 'n': {r: sum(1 for v in ved if v['rol'] == r) for r in ['ancadrament', 'solbanc', 'cornișă', 'colțar', 'cheie de boltă']}, 'fix': [BYC[c]['k'] for c in FIX['ancadrament']], 'ved': ved, 'amb': amb, 'ren': ren, 'el': NUME_EL,
       'reguli': {'s': [1, 1.6, 70, 15, 75], 'c': [1.2, 2.2, 20]}, 'elemente': {**{c: v for c, v in json.load(open(HERE / 'elemente-redenumite.json')).items() if c != '_'}, **EL}}
(C / 'colectie.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print('vedete:', ', '.join(f"{v['cod']} ({v['rol']})" for v in ved))
print('cu cod DF deja stabilit (neschimbat):', ', '.join(STAB))
print('redenumite:', ', '.join(f"{r['cod']}→{r['nou']}" for r in ren if r['nou']))
if a.vanzari:
    for k, v in PRET.items():
        print('  preț', I[k]['cod'], v['p'], v['regula'][:60], 'cost', COST.get(I[k]['cod']))
    intern = {r['cod']: {'pentru': r.get('pentru'), 'own_pentru': int(q(r['pentru'])) if r.get('pentru') else None, 'own': int(q(r['cod'])), 'lant': int(totq(r['cod']) - q(r['cod'])), 'lei': int(tot(r['cod']))} for r in ren}
    for v in ved:
        intern.setdefault(v['cod'], {}).update({'own': int(q(v['cod']))})
    (HERE.parent / 'date-interne' / 'colectie-intern.json').write_text(json.dumps(intern, ensure_ascii=False))
    for r in ren:
        print(' ', r['cod'], r.get('nou') or 'rezervă', 'rang', r['rang'], intern[r['cod']])
