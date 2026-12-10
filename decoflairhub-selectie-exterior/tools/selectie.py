#!/usr/bin/env python3
"""Selecția de produse de EXTERIOR pentru decoflairhub („crème de la crème”), fără concurență cu lanțurile DIY.

Intrări:
  date/vanzari-2-ani-scai-20261210.csv          vânzări NMC pe 2 ani (sum(cantit), codmare), export DistribNet
  date/dedeman-listari-20261210.json            produsele NMC/ADRo listate pe dedeman.ro (tools/dedeman_scrape.js)
  ../decoflair-export-migrare/produse/produse-complet.csv   catalogul decoflair.ro (exportul din 09.12)
  date-interne/centralizator-matrite.xlsx       matrițe + costuri de producție (NU se comite: costuri interne)
Rulare:  python3 tools/selectie.py      -> selectie/*.csv, selectie/selectie-exterior.xlsx, selectie/RAPORT.md
"""
import csv, json, os, re, collections

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(H, 'selectie')

# prefixe de produse proprii de exterior (familia NMC / ADRo)
EXT_PREFIX = {'NA': 'Ancadramente', 'REMA': 'Ancadramente', 'NS': 'Solbancuri', 'REFA': 'Solbancuri', 'NC': 'Cornișe',
              'NCL': 'Colțare / bosaje', 'NCB': 'Chei de boltă', 'NCC': 'Capiteluri', 'NCD': 'Console / decor',
              'NFC': 'Coloane', 'NPC': 'Capiteluri pilastru', 'NPP': 'Pilaștri', 'NPB': 'Baze pilastru', 'NP': 'Panouri / plăci',
              'ST': 'Capace gard', 'RZ': 'Rozete exterior', 'A': 'Ornamente 3D', 'NCO': 'Coloane / ornamente',
              'SIDDING': 'Termosistem decorativ', 'FUGA': 'Termosistem decorativ', 'FA': 'Ornamente', 'MA': 'Ornamente',
              'NAE': 'XPS 1,2 m (linie DIY)', 'NSE': 'XPS 1,2 m (linie DIY)', 'NCE': 'XPS 1,2 m (linie DIY)'}
# linii private-label pentru lanțuri, identificate în vânzări (prefix lanț + număr = profilul NMC cu același număr; DE CONFIRMAT)
PRIVATE_LABEL = {'BDA': ('NA', 'Brico Depot'), 'BDC': ('NC', 'Brico Depot'),
                 'BDS': ('NS', 'Brico Depot'), 'BDCB': ('NCB', 'Brico Depot'),
                 'BDCL': ('NCL', 'Brico Depot'),
                 'HNA': ('NA', 'Hornbach'), 'HNC': ('NC', 'Hornbach'), 'HNS': ('NS', 'Hornbach'),
                 'HNSE': ('NSE', 'Hornbach'), 'HCL': ('NCL', 'Hornbach'),
                 'ADA': ('NA', 'AD (lanț de confirmat)'), 'ADC': ('NC', 'AD (lanț de confirmat)'), 'ADS': ('NS', 'AD (lanț de confirmat)'),
                 'ADCL': ('NCL', 'AD (lanț de confirmat)'), 'ADMA': ('MA', 'AD (lanț de confirmat)')}
# cod pe decoflair.ro -> fragment de căutat în denumirea Dedeman (pentru comparația de preț)
ACCESORII = {'ADRo-Kit A+B': 'adro-kit', 'Adro-Fix1.5': '', 'Adro-Fix4': 'adro-fix, exterior, 4 kg', 'Adro-Quartz1.5': 'quartz 1.5',
             'Adro-Prime1': 'prime, interior / exterior, 1 l', 'Adro-Prime4': 'prime, interior / exterior, 4 l',
             'Adro-Optim4': '', 'AD MITRE BOX': '', 'FIERASTRAU 60CM': ''}
DIY_LINES = {'NAE', 'NSE', 'NCE'}  # linia XPS 1,2 m există pentru retail (Dedeman)


def split(code):
    """'NA102 1.25' -> ('NA', '102', '1.25'); 'NS111CFC' -> ('NS', '111', 'CFC'); 'SIDDING1' -> ('SIDDING','1','')"""
    c = re.sub(r'\s+', ' ', (code or '').upper().strip())
    m = re.match(r'^([A-Z]+)\s?-?(\d+)\s*(.*)$', c)
    if not m:
        return c, '', ''
    return m.group(1), m.group(2).lstrip('0') or '0', m.group(3).strip()


def base(code):
    p, n, _ = split(code)
    if 'FUGA' in code.upper() and 'PANEL' in code.upper():
        return 'FUGA PANEL' + (re.search(r'PANEL\s*(\d)', code.upper()) or [None, ''])[1]
    if 'SIDDING' in code.upper().replace(' ', ''):
        m = re.search(r'(\d)', code)
        return 'SIDDING' + (m.group(1) if m else '')
    return p + n if n else p


def num(s):
    try:
        return float(str(s).replace(',', '.'))
    except Exception:
        return None


def main():
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter

    # ---- vânzări
    sales, pl_sales, pl_chain = collections.Counter(), collections.Counter(), collections.defaultdict(set)
    variants = collections.defaultdict(dict)
    with open(os.path.join(H, 'date', 'vanzari-2-ani-scai-20261210.csv'), encoding='utf-8-sig') as f:
        for row in list(csv.reader(f))[1:]:
            if len(row) < 2 or not row[1].strip():
                continue
            q, code = num(row[0]) or 0, row[1].strip()
            p, n, suf = split(code)
            if p in PRIVATE_LABEL and n:
                bp, chain = PRIVATE_LABEL[p]
                b = bp + n
                pl_sales[b] += q
                pl_chain[b].add(chain + ': ' + code)
            else:
                b = base(code)
                sales[b] += q
                variants[b][code] = q
    # ---- Dedeman
    ded = {}
    for x in json.load(open(os.path.join(H, 'date', 'dedeman-listari-20261210.json'), encoding='utf-8')):
        for c in re.findall(r'\b(N[A-Z]{0,3}\d{1,3}|REMA\d+|REFA\d+|ST\d{3}|NP[A-Z]?\d+)\b', x['name']):
            b = base(c)
            pr = num(x['price'].replace(' lei', '').replace('.', '').replace(',', '.')) if x['price'].count('.') > 1 else num(x['price'].replace(' lei', ''))
            ded.setdefault(b, {'pret': pr, 'nume': x['name']})
    ded_names = {x['name']: {'pret': num(x['price'].replace(' lei', '')), 'nume': x['name']}
                 for x in json.load(open(os.path.join(H, 'date', 'dedeman-listari-20261210.json'), encoding='utf-8'))}
    # ---- site decoflair.ro
    site = collections.defaultdict(list)
    acc_rows = []
    with open(os.path.join(H, '..', 'decoflair-export-migrare', 'produse', 'produse-complet.csv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['cod_produs'].strip() in ACCESORII:
                acc_rows.append(r)
            if r['este_exterior'] != 'DA':
                continue
            site[base(r['cod_produs'])].append(r)
    # ---- matrițe + costuri (fișier intern)
    mat, cost = collections.defaultdict(list), {}
    mp = os.path.join(H, 'date-interne', 'centralizator-matrite.xlsx')
    if os.path.exists(mp):
        wb = openpyxl.load_workbook(mp, data_only=True)
        nr = None
        for r in wb['Matrite'].iter_rows(min_row=4, values_only=True):
            if r[1] is not None:
                nr = r[1]
            if r[3]:
                mat[base(str(r[3]))].append({'nr': nr, 'cod': str(r[3]).strip(), 'cod_initial': r[2] or '',
                                             'dim': (r[5] or '').replace('\n', ' ')})
        for r in wb['Costuri'].iter_rows(min_row=2, values_only=True):
            if r[1] and isinstance(r[4], (int, float)):
                cost.setdefault(base(str(r[1])), {'cost': r[4], 'H': r[2], 'G': r[3]})

    # ---- universul de coduri de exterior
    codes = set(site) | {b for b in mat} | {b for b in sales if split(b)[0] in EXT_PREFIX} | set(pl_sales) | set(ded)
    codes = {c for c in codes if split(c)[0] in EXT_PREFIX or c.startswith(('SIDDING', 'FUGA'))}
    rows = []
    for c in sorted(codes, key=lambda c: (split(c)[0], int(split(c)[1] or 0))):
        p, n, _ = split(c)
        sp = site.get(c, [])
        # pagina principală: varianta de 2 m (fără sufix), cu preț > 0 (ex. NA214 are și o „Arcadă” cu preț 0 pe același cod)
        main_ = (sorted(sp, key=lambda r: (bool(split(r['cod_produs'])[2]) or '1.25' in r['cod_produs'] or 'X1250' in r['nume'].upper(), not num(r['pret_cu_tva']), r['nume']))[0]
                 if sp else None)
        price = num(main_['pret_cu_tva']) if main_ else None
        price_ex = num(main_['pret_fara_tva']) if main_ else None
        cst = cost.get(c, {}).get('cost')
        mult = round(price_ex / cst, 2) if price_ex and cst else None
        d = ded.get(c)
        chains = sorted(pl_chain.get(c, []))
        in_diy = bool(d) or bool(chains) or p in DIY_LINES
        s_own, s_pl = sales.get(c, 0), pl_sales.get(c, 0)
        m_ = mat.get(c, [])
        dims = m_[0]['dim'] if m_ else ''
        hmm = None
        mm = re.match(r'(\d+)\s*x\s*(\d+)', dims)
        if mm:
            hmm = int(mm.group(1))
        elif cost.get(c, {}).get('H'):
            hmm = num(cost[c]['H'])
        # ---- decizie
        motive = []
        if in_diy:
            tier = 'X - EXCLUS (lanturi DIY)'
            if d:
                motive.append(f"Dedeman {d['pret']:.2f} lei" if d['pret'] else 'Dedeman')
            if chains:
                motive.append('private-label ' + ', '.join(chains))
            if p in DIY_LINES:
                motive.append('linie XPS 1,2 m pentru retail')
        else:
            premium = (price or 0) >= 150 or (hmm or 0) >= 180 or p in ('NFC', 'NPC', 'NCC', 'NCD', 'NPP', 'NPB', 'A', 'NCO')
            fabricabil = bool(m_) or bool(sp) or s_own > 0
            marja_ok = mult is None or mult >= 2
            if (s_own >= 40 or (premium and s_own >= 15)) and fabricabil and marja_ok:
                tier = 'A - CREM DE LA CREM'
                motive.append(f'cerere dovedita: {s_own:.0f} buc in 2 ani, fara concurenta DIY')
                if premium:
                    motive.append('profil premium (sectiune mare / ornamental / pret >= 150 lei)')
            elif s_own > 0 or (sp and premium):
                tier = 'B - COMPLETARE GAMA'
                motive.append(f'{s_own:.0f} buc in 2 ani' if s_own > 0 else 'profil premium pe site, fara vanzari in 2 ani')
            else:
                tier = 'C - LA CERERE / PROIECT'
                motive.append('fara vanzari in 2 ani' + ('' if sp else ', nu e pe site') + ('' if m_ else ', fara matrita in centralizator'))
            if mult is not None and mult < 2:
                motive.append(f'ATENTIE marja: pret fara TVA = {mult}x costul')
            if sp and main_ and main_['recomandare'] != 'OK':
                motive.append('pagina de produs de curatat: ' + main_['probleme'])
            if not sp:
                motive.append('NU e pe decoflair.ro: necesita pagina noua (poze, descriere)')
        rows.append({
            'nivel': tier, 'familie': 'Termosistem decorativ' if c.startswith(('FUGA', 'SIDDING')) else EXT_PREFIX.get(p, p), 'cod': c, 'cod_nou': '',
            'variante_vandute': ' | '.join(f'{k}: {v:.0f}' for k, v in sorted(variants.get(c, {}).items())),
            'vanzari_2ani_cod_nmc': round(s_own), 'vanzari_2ani_private_label': round(s_pl),
            'pe_decoflair_ro': 'DA' if sp else 'NU', 'nr_pagini_site': len(sp),
            'nume_site': main_['nume'] if main_ else '', 'pret_site_cu_tva': price, 'pret_site_fara_tva': price_ex,
            'dedeman_pret': d['pret'] if d else None, 'dedeman_produs': d['nume'] if d else '',
            'private_label': ', '.join(chains), 'matrita_nr': ', '.join(str(x['nr']) for x in m_ if x['nr'] is not None),
            'cod_initial_matrita': ', '.join(x['cod_initial'] for x in m_ if x['cod_initial']), 'dimensiuni_matrita': dims,
            'cost_cunoscut': 'DA' if cst else 'NU', 'marja_categorie': ('mare (>=3x)' if mult >= 3 else 'medie (2-3x)' if mult >= 2 else 'MICA (<2x)') if mult else '',
            'scor_pagina_site': main_['scor_calitate'] if main_ else '', 'url_site': main_['url_vechi'] if main_ else '',
            'motive': '; '.join(motive), 'decizie_finala': '', 'nr_imagini': '', 'are_sectiune': '', 'folder_imagini': '',
            '_mult': mult, '_cost': cst,
        })
    # accesorii: adezivii / consumabilele ADRo rămân pe site ca accesorii (decizia clientului, 10.12.2026), deși sunt și la Dedeman
    for r in acc_rows:
        d = next((v for k, v in ded_names.items() if ACCESORII[r['cod_produs'].strip()] and ACCESORII[r['cod_produs'].strip()] in k.lower()), None)
        if '6kg' in r['nume'].lower().replace(' ', ''):
            d = None  # Dedeman are doar varianta de 3 kg
        rows.append({'nivel': 'ACC - ACCESORII', 'familie': 'Accesorii montaj (ADRo)', 'cod': r['cod_produs'].strip(), 'cod_nou': '',
                     'variante_vandute': '', 'vanzari_2ani_cod_nmc': 0, 'vanzari_2ani_private_label': 0, 'pe_decoflair_ro': 'DA',
                     'nr_pagini_site': 1, 'nume_site': r['nume'], 'pret_site_cu_tva': num(r['pret_cu_tva']),
                     'pret_site_fara_tva': num(r['pret_fara_tva']), 'dedeman_pret': d['pret'] if d else None,
                     'dedeman_produs': d['nume'] if d else '', 'private_label': '', 'matrita_nr': '', 'cod_initial_matrita': '',
                     'dimensiuni_matrita': '', 'cost_cunoscut': '', 'marja_categorie': '', 'scor_pagina_site': r['scor_calitate'],
                     'url_site': r['url_vechi'], 'motive': 'accesoriu de montaj pastrat la cererea clientului (si pe Dedeman)',
                     'decizie_finala': '', 'nr_imagini': '', 'are_sectiune': '', 'folder_imagini': '',
                     '_mult': None, '_cost': None})
    # imagini adunate de tools/imagini.py (dacă au fost generate)
    ip = os.path.join(H, 'imagini', 'imagini.csv')
    if os.path.exists(ip):
        im = collections.defaultdict(list)
        for x in csv.DictReader(open(ip, encoding='utf-8-sig')):
            im[(x['cod'], x['folder'])].append(x)
        for r in rows:
            folder = re.sub(r'[^A-Za-z0-9._-]+', '-', r['cod'] if not r['nivel'].startswith('ACC') else r['nume_site'][:40]).strip('-')
            xs = im.get((r['cod'], folder), [])
            r['nr_imagini'] = len(xs)
            r['are_sectiune'] = 'DA' if any(x['tip'] == 'sectiune' for x in xs) else ('NU' if xs else '')
            r['folder_imagini'] = 'imagini/' + folder if xs else ''
    order = {'A': 0, 'B': 1, 'ACC': 2, 'C': 3, 'X': 4}
    rows.sort(key=lambda r: (order[r['nivel'].split(' ')[0]], r['familie'], -r['vanzari_2ani_cod_nmc'], r['cod']))
    os.makedirs(OUT, exist_ok=True)
    pub = [k for k in rows[0] if not k.startswith('_')]
    with open(os.path.join(OUT, 'selectie-exterior.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=pub, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    # Excel: foaie pe nivel + foaie internă cu multiplicatorul preț/cost (doar local)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = 'Rezumat'
    cnt = collections.Counter(r['nivel'] for r in rows)
    for l in ['Selectie exterior decoflairhub - ' + '2026-12-10', ''] + [f'{k}: {v} coduri' for k, v in sorted(cnt.items())] + [
            '', 'Coloanele aurii (cod_nou, decizie_finala) sunt de completat.', 'Detalii si reguli: RAPORT.md']:
        ws.append([l])
    ws.column_dimensions['A'].width = 100
    for name, pre in (('A - Crem de la crem', 'A'), ('B - Completare gama', 'B'), ('Accesorii', 'ACC'), ('C - La cerere', 'C'), ('X - Exclus DIY', 'X')):
        rs = [r for r in rows if r['nivel'].split(' ')[0] == pre]
        s = wb.create_sheet(name)
        cols = pub + (['multiplicator_pret_cost', 'cost_productie'] if os.path.exists(mp) and INTERNAL else [])
        s.append(cols)
        for c in s[1]:
            c.font = Font(bold=True, color='FFFFFF')
            c.fill = PatternFill('solid', fgColor='B8860B' if c.value in ('cod_nou', 'decizie_finala') else '3A3A3A')
            c.alignment = Alignment(wrap_text=True, vertical='top')
        for r in rs:
            s.append([r.get(k) for k in pub] + ([r['_mult'], r['_cost']] if len(cols) > len(pub) else []))
        s.freeze_panes = 'D2'
        s.auto_filter.ref = s.dimensions
        for i, k in enumerate(cols, 1):
            s.column_dimensions[get_column_letter(i)].width = {'motive': 70, 'nume_site': 45, 'dedeman_produs': 45,
                                                               'variante_vandute': 30, 'url_site': 40, 'nivel': 24}.get(k, 14)
    fn = 'selectie-exterior-INTERN.xlsx' if INTERNAL else 'selectie-exterior.xlsx'
    wb.save(os.path.join(OUT if not INTERNAL else os.path.join(H, 'date-interne'), fn))
    return rows, cnt


INTERNAL = False

if __name__ == '__main__':
    rows, cnt = main()
    INTERNAL = True
    main()
    print(dict(cnt))
