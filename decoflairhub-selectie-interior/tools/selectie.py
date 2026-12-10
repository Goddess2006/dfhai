#!/usr/bin/env python3
"""Selecția de produse de INTERIOR pentru decoflairhub, fără concurență directă cu lanțurile DIY.

Intrări:
  ../decoflair-export-migrare/produse/produse-complet.csv   catalogul decoflair.ro (exportul din 09.12)
  date/dedeman-interior-20261210.json                       profilele de interior listate pe dedeman.ro (tools/dedeman_detalii.py)
Rulare:  python3 tools/selectie.py      -> selectie/selectie-interior.csv / .xlsx, selectie/RAPORT.md

Nu avem încă vânzările de interior (exportul DistribNet primit acoperă doar codurile de exterior), deci clasele
se bazează pe: prezența aceluiași cod la Dedeman, tipul de produs (tendințe: lumină indirectă, plinte înalte,
panouri 3D, brâuri pentru chenare), materialul (poliuretan / polimer dur față de polistiren), calitatea paginii.
"""
import csv, json, os, re, collections
import openpyxl
from openpyxl.styles import Font, PatternFill

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(H)
OUT = os.path.join(H, 'selectie')

# categoria de pe decoflair.ro -> gama în noul magazin
GAMA = {'Cornisa decorativa interior': 'Cornișe', 'Scafa tavan': 'Scafe și lumină indirectă', 'Profil banda led': 'Scafe și lumină indirectă',
        'Plinta': 'Plinte', 'Brau decorativ interior': 'Brâuri', 'Profil Decorativ Flexibil': 'Profile flexibile',
        'Chenare decorative perete': 'Colțare / seturi chenar', 'Rozeta': 'Rozete', 'Panouri decorative 3D': 'Panouri 3D',
        'Bagheta polistiren': 'Baghete Dynamic (bax)', 'Adezivi profiluri decorative': 'Adezivi', 'Riflaje Acustice 3D': 'Riflaje acustice'}
SPECIAL = {'FL11': 'Plinte', 'WL10': 'Brâuri', 'Linea': 'Kituri cameră'}
MATERIAL = {'ARSTYL': 'poliuretan', 'WALLSTYL': 'polimer dur (HDPS)', 'NOMASTYL': 'polistiren extrudat', 'DYNAMIC': 'polistiren',
            'NMC': 'polimer dur (HDPS)', 'ADEFIX': '', 'ADRo': ''}
# cât de mult contează gama pentru un magazin nou, de nișă (tendințe 2026-2027, valoare pe comandă, puțină concurență)
POND = {'Scafe și lumină indirectă': 3, 'Plinte': 3, 'Panouri 3D': 3, 'Brâuri': 2, 'Riflaje acustice': 2, 'Cornișe': 2,
        'Profile flexibile': 1, 'Colțare / seturi chenar': 1, 'Rozete': 1, 'Kituri cameră': 1, 'Baghete Dynamic (bax)': 0}
LINIARE = {'Cornișe', 'Scafe și lumină indirectă', 'Plinte', 'Brâuri', 'Profile flexibile'}


def num(s):
    try:
        return float(str(s).replace(',', '.').split()[0])
    except (ValueError, IndexError):
        return None


def cod_curat(c):
    return re.sub(r'\.$', '', c.strip())


def cod_nou(c):
    """codul pentru noul magazin, fără prefix (prefixul se adaugă în aplicație): „A2.” -> A2, „Z1Flex” -> Z1FLEX."""
    c = cod_curat(c)
    m = re.match(r'Riflaj Acustic Panou 3D \((.*)\)', c)
    if m:
        return 'RIF-' + {'alb cenușă': 'ALB', 'stejar deschis': 'SD', 'stejar inchis': 'SI'}.get(m.group(1).lower(), 'X')
    return re.sub(r'[^A-Z0-9-]+', '', c.upper())


def perechi(cod):
    """produse care se vând împreună (cross-sell): profilul rigid cu varianta flexibilă, profilul cu colțarele lui."""
    c = cod_curat(cod)
    m = re.match(r'^(.*?)(?:S)?FLEX$', c, re.I)
    out = []
    if m and m.group(1):
        out.append(m.group(1))
    return out


def ded_index():
    p = os.path.join(H, 'date', 'dedeman-interior-20261210.json')
    return json.load(open(p)) if os.path.exists(p) else []


def same_at_dedeman(cod, brand, W, D, ded):
    """același cod (și brand sau aceleași dimensiuni) vândut pe dedeman.ro"""
    c = cod_curat(cod)
    if brand not in ('ARSTYL', 'WALLSTYL', 'NOMASTYL') or len(c) < 1:
        return None
    rx = re.compile(r'(?<![A-Za-z0-9])' + re.escape(c) + r'(?![A-Za-z0-9]|-\d)', re.I if len(c) > 2 else 0)
    flex = 'flex' in c.lower()
    for x in ded:
        n = x['nume']
        if not rx.search(n) or (('flex' in n.lower()) != flex):
            continue
        same_brand = brand.lower() in n.lower() or (x.get('brand') or '').upper() == brand
        dims_ok = bool(W and D and x.get('W') and abs(sorted([W, D])[0] - sorted([x['W'], x['D']])[0]) <= 3
                       and abs(sorted([W, D])[1] - sorted([x['W'], x['D']])[1]) <= 3)
        if same_brand or dims_ok:
            return x
    return None


def main():
    R = [r for r in csv.DictReader(open(os.path.join(ROOT, 'decoflair-export-migrare', 'produse', 'produse-complet.csv'), encoding='utf-8-sig'))
         if r['categorie_cale'].startswith(('Profile decorative interior', 'Riflaje'))]
    ded = ded_index()
    rows = []
    for r in R:
        cod = cod_curat(r['cod_produs'])
        cat = r['categorie_cale'].split(' > ')[-1]
        gama = SPECIAL.get(cod) or GAMA.get(cat, cat)
        brand = r['producator']
        pret = num(r['pret_cu_tva'])
        W, D = num(r['atr: Înălțime (mm)']), num(r['atr: Lățime (mm)'])  # pe site: „Înălțime” = fața vizibilă, „Lățime” = adâncimea
        L = num(r['atr: Lungime (mm)']) or 2000
        m = re.search(r'(\d+)\s*[xX×]\s*(\d+)\s*[xX×]\s*(\d{3,4})', r['nume'])
        if m and gama in LINIARE | {'Baghete Dynamic (bax)'}:
            W, D, L = float(m.group(1)), float(m.group(2)), float(m.group(3))
        d = same_at_dedeman(cod, brand, W, D, ded)
        motive = []
        if gama == 'Adezivi':
            nivel = 'ACC - ACCESORII'
            motive.append('adeziv de montaj, se vinde împreună cu profilele')
        elif d:
            nivel = 'X - EXCLUS (lanturi DIY)'
            motive.append(f"același cod la Dedeman: {d['pret']:.2f} lei")
        elif gama == 'Baghete Dynamic (bax)':
            nivel = 'C - LA CERERE / PROIECT'
            motive.append('dublură Dynamic a unei baghete Nomastyl, preț pe bax: de vândut doar la proiect')
        else:
            p = POND.get(gama, 1)
            premium = brand in ('ARSTYL', 'WALLSTYL', 'NMC')
            ok_pag = r['recomandare'] == 'OK' and int(r['nr_imagini'] or 0) >= 2 and (pret or 0) > 0
            if p >= 3 or (p == 2 and premium):
                nivel = 'A - CREM DE LA CREM'
                motive.append({3: 'gamă în tendințe, valoare mare pe comandă', 2: 'linie premium (' + MATERIAL.get(brand, '') + ')'}[p])
            elif p >= 1 or premium:
                nivel = 'B - COMPLETARE GAMA'
                motive.append('completează gama' + (' (polistiren, concurență de preț mare)' if brand == 'NOMASTYL' else ''))
            else:
                nivel = 'C - LA CERERE / PROIECT'
            if not ok_pag:
                motive.append('pagina de produs de curățat: ' + (r['probleme'] or 'puține poze'))
            motive.append('nu e listat la Dedeman')
        rows.append({'nivel': nivel, 'familie': gama, 'cod': cod, 'cod_nou': cod_nou(cod), 'product_id': r['product_id'],
                     'folder': re.sub(r'[^A-Za-z0-9._-]+', '-', cod_nou(cod)).strip('-'), 'brand': brand,
                     'material': MATERIAL.get(brand, '') if brand != 'NMC' or gama != 'Riflaje acustice' else 'PET reciclat',
                     'nume_site': r['nume'], 'pret_site_cu_tva': pret, 'pret_special': num(r['pret_special_cu_tva']),
                     'W': W, 'D': D, 'L': L, 'dimensiuni': f'{W:g} x {D:g} x {L:g} mm' if W and D else '',
                     'dedeman_pret': d['pret'] if d else None, 'dedeman_produs': d['nume'] if d else '', 'dedeman_url': d['url'] if d else '',
                     'perechi': ' '.join(perechi(cod)), 'scor_pagina_site': r['scor_calitate'], 'nr_imagini_site': r['nr_imagini'],
                     'url_site': r['url_vechi'], 'motive': '; '.join(motive), 'decizie_finala': ''})
    # seturile de colțare -> profilul lor (din denumire: „pentru profil Z10”, „pentru bagheta O”)
    by = {x['cod']: x for x in rows}
    for x in rows:
        m = re.search(r'pentru (?:profil|bagheta)\s+([A-Z0-9]+)', x['nume_site'], re.I)
        if x['familie'] == 'Colțare / seturi chenar' and m and m.group(1).upper() in by:
            x['perechi'] = m.group(1).upper()
    for x in rows:  # simetric
        for p in x['perechi'].split():
            if p in by and x['cod'] not in by[p]['perechi'].split():
                by[p]['perechi'] = (by[p]['perechi'] + ' ' + x['cod']).strip()
    order = {'A': 0, 'B': 1, 'ACC': 2, 'C': 3, 'X': 4}
    rows.sort(key=lambda x: (order[x['nivel'].split(' ')[0]], x['familie'], x['cod']))
    cols = list(rows[0].keys())
    with open(os.path.join(OUT, 'selectie-interior.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Selectie interior'
    ws.append(cols)
    for x in rows:
        ws.append([x[c] for c in cols])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='EFE4CF')
    ws.freeze_panes = 'D2'
    ws.auto_filter.ref = ws.dimensions
    wb.save(os.path.join(OUT, 'selectie-interior.xlsx'))
    cnt = collections.Counter(x['nivel'].split(' ')[0] for x in rows)
    fam = collections.defaultdict(collections.Counter)
    for x in rows:
        fam[x['familie']][x['nivel'].split(' ')[0]] += 1
    rap = ['# Selecție interior decoflairhub', '', f'{len(rows)} produse de interior de pe decoflair.ro. Dedeman: {len(ded)} produse de interior citite.', '',
           '| Clasa | Produse |', '|---|---|'] + [f'| {k} | {cnt[k]} |' for k in ('A', 'B', 'ACC', 'C', 'X')] + [
           '', '| Gamă | A | B | ACC | C | X |', '|---|---|---|---|---|---|'] + [
           f"| {g} | " + ' | '.join(str(c[k]) for k in ('A', 'B', 'ACC', 'C', 'X')) + ' |' for g, c in sorted(fam.items())] + [
           '', '## Excluse: același cod la Dedeman', ''] + [f"- **{x['cod']}** ({x['brand']}): {x['pret_site_cu_tva']} lei la noi, {x['dedeman_pret']} lei la Dedeman"
                                                         for x in rows if x['nivel'].startswith('X')] + [
           '', '## Limite', '', '- Nu avem încă vânzările de interior pe 2 ani: clasele A/B sunt propuneri după gamă, material și concurență, nu după cerere dovedită.',
           '- Baghetele Dynamic LX au prețul pe bax și sunt dubluri ale baghetelor Nomastyl (aceleași poze).']
    open(os.path.join(OUT, 'RAPORT.md'), 'w').write('\n'.join(rap) + '\n')
    print(len(rows), 'produse', dict(cnt))


if __name__ == '__main__':
    main()
