"""Sheet-ul „Niveluri de preț” (exterior decoflairhub.ro) în Excel, din calculul aplicației comune.

Calculul se face în aplicație (vederea #niveluri); JSON-ul de intrare se scoate din pagină
cu nCalc/nRows (vezi README). Utilizare: python3 niveluri_pret_xlsx.py niveluri.json iesire.xlsx
Foi: Rezumat (pe categorie), Niveluri (prag și preț pe nivel), Produse (toate produsele încărcate, pe variantă).
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

d = json.load(open(sys.argv[1]))
wb = Workbook()
H = Font(bold=True, color='FFFFFF')
F = PatternFill('solid', fgColor='2E2A26')
NIV = [PatternFill('solid', fgColor=c) for c in ('F3EDE3', 'E3EEF5', 'EAF2E3', 'F6E7E7', 'EFE9F5', 'FFF4D6', 'E6F0EF', 'F2F2F2')]


def foaie(ws, cap, rows, lat, fmt=None):
    ws.append(cap)
    for c in ws[1]:
        c.font, c.fill, c.alignment = H, F, Alignment(wrap_text=True, vertical='center')
    for r in rows:
        ws.append(r)
    for i, w in enumerate(lat, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = 'A2'
    ws.auto_filter.ref = ws.dimensions
    for col, f in (fmt or {}).items():
        for c in ws[col][1:]:
            c.number_format = f


dim = lambda x: '' if not x else (f"{x['W']:g} × {x['D']:g} mm, L {x['L'] / 1000:g} m" if x['L'] >= 900 else f"{x['W']:g} × {x['D']:g} × {x['L']:g} mm")
pc = lambda v: None if v is None else round(v, 3)

ws = wb.active
ws.title = 'Rezumat'
foaie(ws, ['Categorie', 'Produse', 'Fără dimensiuni', 'Excepții (rămân la prețul lor)', 'Niveluri folosite', 'Niveluri recomandate', 'Prețuri pe nivel (lei cu TVA)', 'Abatere medie față de referință', 'Produse în toleranță ±20%'],
      [[s['f'].replace('Exterior · ', ''), s['n'], s['fara'], ', '.join(s['exc']), s['k'], s['rec'], ' / '.join('—' if t['p'] is None else f"{t['p']:.2f}".replace('.', ',') for t in s['T']), pc(s['dev']), pc(s['ok'])] for s in d['sum']],
      [28, 10, 14, 26, 12, 14, 40, 16, 16], {'H': '0%', 'I': '0%'})

ws = wb.create_sheet('Niveluri')
foaie(ws, ['Categorie', 'Nivel', 'Preț nivel (lei cu TVA)', 'Produse', 'De la gabaritul', 'Până la gabaritul', 'Propunere (mediana referinței)', 'Abatere medie'],
      [[s['f'].replace('Exterior · ', ''), t['g'], t['p'], t['n'], dim(t['de']), dim(t['la']), None if t['auto'] is None else round(t['auto'], 2), pc(t['dev'])] for s in d['sum'] for t in s['T']],
      [28, 8, 16, 10, 26, 26, 18, 14], {'C': '#,##0.00', 'G': '#,##0.00', 'H': '0%'})

ws = wb.create_sheet('Produse')
cap = ['Categorie', 'Cod bază', 'Cod vechi', 'Cod nou', 'Nume', 'Lățime mm', 'Adâncime mm', 'Lungime mm', 'Volum gabarit dm³', 'Nivel', 'Preț nivel (bară/bucată de bază)', 'Preț decoflairhub.ro cu TVA', 'Preț actual decoflair.ro cu TVA', 'Referință folosită', 'Listat']
rows = [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[7], r[8], r[9], r[10], r[11], r[12], r[13], r[14]] for r in d['rows']]
foaie(ws, cap, [[None if v == '' else v for v in r] for r in rows], [20, 12, 14, 14, 56, 10, 11, 11, 12, 7, 14, 14, 14, 12, 7], {'K': '#,##0.00', 'L': '#,##0.00', 'M': '#,##0.00', 'N': '#,##0.00'})
for row in ws.iter_rows(min_row=2):
    n = row[9].value
    if isinstance(n, int):
        for c in row[9:12]:
            c.fill = NIV[(n - 1) % len(NIV)]
wb.save(sys.argv[2])
print(sys.argv[2], len(d['rows']), 'rânduri')
