#!/usr/bin/env python3
"""Pune lângă fiecare cod de exterior din decizie.json produsul cel mai apropiat de la Freshouse și Fabrica de Profile.

Utilizare: python3 decizie-listare/concurenta.py <decizie.json> [concurenta-surse.json]
Scrie în decizie.json: r["cc"] = {"fh": {...}, "fp": {...}} și d["conc"] = metadatele surselor.
Prețurile concurenței se aduc la lungimea codului nostru (lei pe aceeași lungime), ca să fie comparabile.
"""
import json
import re
import sys
from pathlib import Path

DEC = Path(sys.argv[1])
SRC = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).with_name('concurenta-surse.json')
FAM = {'Chei de boltă', 'Ancadramente', 'Solbancuri', 'Cornișe de fațadă', 'Panouri și plăci', 'Colțare și bosaje'}
PRAG = 0.55  # peste prag nu e „similar”


def dim_nm(nm):
    m = re.search(r'(\d+)(?:/\d+)?\s*[xX×]\s*(\d+)\s*[xX×]\s*(\d+)', nm or '')
    return [int(m[1]), int(m[2]), int(m[3])] if m else None


def scor(r, x):
    return abs(x['w'] - r['w']) / r['w'] + 0.7 * abs(x['d'] - r['d']) / r['d']


def main():
    d = json.loads(DEC.read_text())
    src = json.loads(SRC.read_text())
    n = 0
    for r in d['rows']:
        r.pop('cc', None)
        if r.get('root') != 'exterior' or r['fam'] not in FAM or r.get('use') or not r.get('p'):
            continue
        bucata = r['fam'] == 'Chei de boltă'  # se vând la bucată: comparăm prețul pe bucată
        dn = None if bucata else dim_nm(r.get('nm'))
        w, dd, L = (dn if dn and dn[0] < 1500 else [r.get('w'), r.get('d'), None if bucata else 2000])
        if not (w and dd):
            continue
        rr = {'w': w, 'd': dd}
        cc = {}
        for key in ('fh', 'fp'):
            S = src['freshouse' if key == 'fh' else 'fabricadeprofile']['p']
            pool = [x for x in S if x['fam'] == r['fam'] and x['w'] and x['d']]
            if not pool:
                continue
            x = min(pool, key=lambda x: scor(rr, x))
            sc = scor(rr, x)
            if sc > PRAG:
                continue
            xl = x.get('L') or None
            eq = x['p'] if bucata else (round(x['p'] * L / xl, 2) if xl else None)
            cc[key] = {'c': x['c'], 'nm': x['nm'], 'w': x['w'], 'd': x['d'], 'L': xl, 'p': x['p'], 'eq': eq,
                       'sc': round(sc, 2), 'url': x.get('url') or src['freshouse' if key == 'fh' else 'fabricadeprofile']['site']}
        if cc:
            r['cc'] = cc
            r['ccL'] = L
            n += 1
    d['conc'] = {k: {f: v[f] for f in ('nume', 'site', 'data', 'metoda')} for k, v in src.items()}
    DEC.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    print(f'concurență: {n} coduri de exterior au cel puțin un produs similar')


if __name__ == '__main__':
    main()
