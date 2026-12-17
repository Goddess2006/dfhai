#!/usr/bin/env python3
"""Importă centralizatorul de matrițe (secțiuni + dimensiuni) pentru aplicația comună.

Utilizare: python3 matrite/importa.py <Centralizator_matrite.xlsx>

Scrie:
- matrite/sectiuni.json: cod → nr. matriță, cod inițial, lățime (H), adâncime (G), lungime, desenul secțiunii (PNG, data URI).
  Fără costuri: se poate comite.
- date-interne/costuri-matrite.json: cod → cost de producție (foaia „Costuri”). Intern, ignorat de git.

Foile citite: „Matrite” și „MAGAOAIE” (coloanele Nr Matrita, Cod initial, Cod nou, Sectiune profil = poza, Dimensiuni) și „Costuri”.
"""
import base64
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import openpyxl

HERE = Path(__file__).resolve().parent
XLSX = Path(sys.argv[1])


def norm(c):
    """Cheia de potrivire: fără spații, majuscule; „Sidding Panel3” = SIDDING3, ca în aplicație."""
    k = re.sub(r'\s+', '', str(c or '')).upper().rstrip('?')
    return re.sub(r'^SIDDINGPANEL', 'SIDDING', k)


def dims(t):
    m = re.search(r'(\d+(?:[.,]\d+)?)\s*(?:/\s*\d+\s*)?[xX×]\s*(\d+(?:[.,]\d+)?)', t)
    L = re.search(r'L\s*=\s*(\d+)', t)
    if not m:
        return None
    f = lambda s: float(s.replace(',', '.'))
    return f(m[1]), f(m[2]), int(L[1]) if L else None


def cell_images(sheet):
    """Pozele puse direct în celulă (Excel „Place in cell”, valori #VALUE! cu vm=…): rând → (bytes, format).
    Lanț: celula vm → metadata.xml (valueMetadata → futureMetadata rvb) → rdrichvalue.xml → richValueRel → media."""
    z = zipfile.ZipFile(XLSX)
    names = set(z.namelist())
    if 'xl/metadata.xml' not in names:
        return {}
    X = lambda n: ET.fromstring(z.read(n))
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', 'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
          'p': 'http://schemas.openxmlformats.org/package/2006/relationships', 'rd': 'http://schemas.microsoft.com/office/spreadsheetml/2017/richdata',
          'rr': 'http://schemas.microsoft.com/office/spreadsheetml/2022/richvaluerel'}
    wbx, wrel = X('xl/workbook.xml'), X('xl/_rels/workbook.xml.rels')
    rid = next(s.get(f"{{{ns['r']}}}id") for s in wbx.iter(f"{{{ns['m']}}}sheet") if s.get('name') == sheet)
    path = 'xl/' + next(r.get('Target') for r in wrel.iter(f"{{{ns['p']}}}Relationship") if r.get('Id') == rid).lstrip('/').replace('xl/', '')
    md = X('xl/metadata.xml')
    fut = [int(e.get('i')) for e in md.iter(f"{{{ns['rd']}}}rvb")]
    vmeta = [int(rc.get('v')) for bk in md.find('m:valueMetadata', ns) for rc in bk] if md.find('m:valueMetadata', ns) is not None else list(range(len(fut)))
    rvs = [[int(v.text) for v in rv.findall('rd:v', ns)] for rv in X('xl/richData/rdrichvalue.xml').findall('rd:rv', ns)]
    rels = [e.get(f"{{{ns['r']}}}id") for e in X('xl/richData/richValueRel.xml').findall('rr:rel', ns)]
    tgt = {r.get('Id'): r.get('Target') for r in X('xl/richData/_rels/richValueRel.xml.rels').iter(f"{{{ns['p']}}}Relationship")}
    out = {}
    for c in X(path).iter(f"{{{ns['m']}}}c"):
        vm = c.get('vm')
        if not vm or not c.get('r', '').startswith('E'):
            continue
        try:
            rv = rvs[fut[vmeta[int(vm) - 1]]]
            media = 'xl/' + tgt[rels[rv[0]]].replace('../', '')
        except (IndexError, KeyError):
            continue
        row = int(re.sub(r'\D', '', c.get('r')))
        out[row] = (z.read(media), media.rsplit('.', 1)[-1].replace('jpg', 'jpeg'))
    return out


def main():
    wb = openpyxl.load_workbook(XLSX)
    out = {}
    for name in ('Matrite', 'MAGAOAIE'):
        ws = wb[name]
        pics = {}
        for im in ws._images:  # desenul secțiunii stă în coloana „Sectiune profil”, pe rândul codului
            pics.setdefault(im.anchor._from.row + 1, (im._data(), (im.format or 'png').lower()))
        for row, v in cell_images(name).items():  # plus pozele puse direct în celulă
            pics.setdefault(row, v)
        nr = ''
        for i, r in enumerate(ws.iter_rows(min_row=4, values_only=True), start=4):
            if r[1] not in (None, ''):
                nr = str(r[1])
            if not r[3]:
                continue
            k = norm(r[3])
            e = out.setdefault(k, {'cod': str(r[3]).strip().rstrip('?'), 'matrita': nr, 'cod_initial': str(r[2] or '').strip(),
                                   'obs': str(r[6] or '').strip(), 'foaie': name})
            d = dims(str(r[5] or ''))
            if d and 'w' not in e:
                e['w'], e['d'], e['L'] = d
            if i in pics and 'img' not in e:
                data, fmt = pics[i]
                e['img'] = f'data:image/{fmt};base64,' + base64.b64encode(data).decode()
    # codurile inițiale care sunt coduri NMC (ex. HNA204 ← NA210) primesc aceeași matriță, dacă nu au rândul lor
    for k, e in list(out.items()):
        ci = norm(e['cod_initial'])
        if re.match(r'^(NA|NC|NS|NP|NCL|NCB|ST|REMA|REFA|NCO)\d', ci) and ci not in out:
            out[ci] = {**e, 'cod': e['cod_initial'], 'alias_din': e['cod']}
    (HERE / 'sectiuni.json').write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n')

    wb2 = openpyxl.load_workbook(XLSX, data_only=True)
    cost = {}
    for r in wb2['Costuri'].iter_rows(min_row=2, values_only=True):
        if r[1] and isinstance(r[4], (int, float)) and r[4] > 0:
            cost[norm(r[1])] = round(float(r[4]), 2)
    intern = HERE.parent / 'date-interne'
    intern.mkdir(exist_ok=True)
    (intern / 'costuri-matrite.json').write_text(json.dumps(cost, ensure_ascii=False, indent=0) + '\n')
    print(f"{len(out)} coduri ({sum('img' in e for e in out.values())} cu secțiune, {sum('w' in e for e in out.values())} cu dimensiuni); "
          f"{len(cost)} costuri → date-interne/costuri-matrite.json")


if __name__ == '__main__':
    main()
