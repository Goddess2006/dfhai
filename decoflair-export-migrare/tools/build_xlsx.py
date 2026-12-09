#!/usr/bin/env python3
"""Creează produse/decoflair-catalog.xlsx din CSV-urile generate (o foaie pe categorie rădăcină + foi de lucru).
  python3 tools/build_xlsx.py --out <folder-proiect>
"""
import argparse, csv, json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

MAXC = 32000  # limita Excel pe celulă e 32 767 caractere


def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def sheet(wb, title, rows, cols, widths=None, editable=()):
    ws = wb.create_sheet(re.sub(r'[\\/*?:\[\]]', '', title)[:31])
    ws.append(cols)
    for c in ws[1]:
        c.font = Font(bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor='3A3A3A' if c.value not in editable else 'B8860B')
        c.alignment = Alignment(wrap_text=True, vertical='top')
    for r in rows:
        vals = []
        for k in cols:
            v = r.get(k, '')
            if isinstance(v, str):
                v = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', v)
                if len(v) > MAXC:
                    v = v[:MAXC] + ' …[trunchiat, vezi CSV/JSON]'
                if re.fullmatch(r'-?\d+(\.\d+)?', v) and k in NUMERIC:
                    v = float(v) if '.' in v else int(v)
            vals.append(v)
        ws.append(vals)
    ws.freeze_panes = 'C2' if len(cols) > 4 else 'A2'
    ws.auto_filter.ref = ws.dimensions
    for i, k in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = (widths or {}).get(k, 14 if k.startswith('atr: ') else 18)
    return ws


NUMERIC = {'product_id', 'pret_cu_tva', 'pret_special_cu_tva', 'pret_fara_tva', 'stoc_cantitate', 'nr_imagini', 'nr_atribute',
           'scor_calitate', 'nr_produse', 'nr_produse_listate', 'nr_produse_principala', 'nivel', 'pozitie', 'ordine',
           'produs_legat_id', 'nr_recenzii', 'rating', 'cantitate_minima', 'views'}
W = {'categorie_cale': 40, 'nume': 45, 'descriere_text': 60, 'descriere_html': 30, 'probleme': 45, 'recomandare': 30,
     'url_vechi': 45, 'imagini': 40, 'toate_categoriile': 40, 'cod_nou': 14, 'decizie_finala': 18, 'title': 50}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    O = ap.parse_args().out
    P = os.path.join(O, 'produse')
    prods = rd(os.path.join(P, 'produse-complet.csv'))
    cols = list(prods[0].keys())
    wb = Workbook()
    ws = wb.active
    ws.title = 'Citeste-ma'
    meta = json.load(open(os.path.join(O, 'meta.json'), encoding='utf-8'))
    lines = ['Export decoflair.ro pentru migrare – generat ' + meta['generat'], '',
             f"Produse: {meta['produse']} | Categorii: {meta['categorii']} | Produse exterior: {meta['produse_exterior']} | Articole blog: {meta['articole_blog']}", '',
             'Foi:', '- câte o foaie pe categoria rădăcină (toate coloanele, inclusiv atributele „atr: …”), ordonată pe categorie și cod',
             '- Exterior recodificare: coloanele aurii (prefix_nou, cod_nou) sunt de completat (ex. NA102 → DHA102, NS102 → DFS102)',
             '- Prefixe exterior: un rând pe prefix; completezi prefix_nou o dată și se poate propaga la toate produsele',
             '- Curatenie: produsele ordonate de la scorul cel mai mic; coloana decizie_finala e pentru tine (PASTREAZA / STERGE / CORECTEAZA)',
             '- Categorii, Legaturi, Atribute, Imagini, Redirect 301, Blog',
             '', 'Coloanele aurii sunt de completat. Detalii în README.md din folderul decoflair-export-migrare.']
    for l in lines:
        ws.append([l])
    ws.column_dimensions['A'].width = 120
    roots = []
    for r in prods:
        if r['categorie_radacina'] not in roots:
            roots.append(r['categorie_radacina'])
    for root in roots:
        rs = [r for r in prods if r['categorie_radacina'] == root]
        used = [c for c in cols if not c.startswith('atr: ') or any(x[c] for x in rs)]
        sheet(wb, root, rs, used, W, editable=('cod_nou', 'url_nou', 'decizie_finala'))
    E = os.path.join(O, 'exterior-recodificare')
    r = rd(os.path.join(E, 'exterior-recodificare.csv'))
    sheet(wb, 'Exterior recodificare', r, list(r[0].keys()), W, editable=('prefix_nou', 'cod_nou'))
    r = rd(os.path.join(E, 'prefixe-exterior.csv'))
    sheet(wb, 'Prefixe exterior', r, list(r[0].keys()), {'categorii': 80}, editable=('prefix_nou',))
    r = rd(os.path.join(O, 'curatenie', 'curatenie-produse.csv'))
    sheet(wb, 'Curatenie', r, list(r[0].keys()), W, editable=('decizie_finala',))
    r = rd(os.path.join(O, 'categorii', 'categorii.csv'))
    sheet(wb, 'Categorii', r, list(r[0].keys()), {'cale': 50, 'descriere_html': 40}, editable=('url_nou',))
    for name, fn in (('Legaturi', 'produse-legaturi.csv'), ('Atribute', 'produse-atribute.csv'), ('Imagini', 'produse-imagini.csv'),
                     ('Categorii produs', 'produse-categorii.csv')):
        r = rd(os.path.join(P, fn))
        sheet(wb, name, r, list(r[0].keys()), {'url_original': 70, 'produs_legat_nume': 45, 'categorie_cale': 50})
    r = rd(os.path.join(O, 'mapare-url', 'redirect-301.csv'))
    sheet(wb, 'Redirect 301', r, list(r[0].keys()), {'url_vechi': 60, 'cale_veche': 45, 'slug_propus': 45, 'url_nou': 45},
          editable=('url_nou',))
    bp = os.path.join(O, 'blog', 'articole.csv')
    if os.path.exists(bp):
        r = rd(bp)
        sheet(wb, 'Blog', r, list(r[0].keys()), W)
    wb.save(os.path.join(P, 'decoflair-catalog.xlsx'))
    print('xlsx:', len(wb.sheetnames), 'foi')


if __name__ == '__main__':
    main()
