"""Sheet-ul „Niveluri de preț” (exterior decoflairhub.ro) în Excel, din calculul aplicației comune.

Calculul se face în aplicație (vederea #niveluri); JSON-ul de intrare se scoate din pagină
cu nCalc/nRows (vezi README). Utilizare: python3 niveluri_pret_xlsx.py niveluri.json iesire.xlsx
Foi: Rezumat (pe categorie), Niveluri (prag, preț și preț special pe nivel), Produse (toate produsele încărcate, pe variantă, fără 1,25 m).
Conține bucățile vândute: scrie fișierul în date-interne/ (ignorat de git).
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
lv = lambda T, k: ' / '.join('—' if t[k] is None else f"{t[k]:.2f}".replace('.', ',') for t in T)

ws = wb.active
ws.title = 'Rezumat'
foaie(ws, ['Categorie', 'Produse', 'Best-of (se vând)', 'Colecția specială', 'Fără dimensiuni', 'Excepții (rămân la prețul lor)', 'Niveluri folosite', 'Niveluri recomandate', 'Prețuri pe nivel (lei cu TVA)', 'Prețuri colecția specială', 'Abatere medie față de referință', 'Produse în toleranță ±20%'],
      [[s['f'].replace('Exterior · ', ''), s['n'], s['nb'], s['n'] - s['nb'], s['fara'], ', '.join(s['exc']), s['k'], s['rec'], lv(s['T'], 'p'), lv(s['T'], 'ps'), pc(s['dev']), pc(s['ok'])] for s in d['sum']],
      [28, 10, 12, 12, 14, 26, 12, 14, 34, 34, 16, 16], {'K': '0%', 'L': '0%'})

ws = wb.create_sheet('Niveluri')
foaie(ws, ['Categorie', 'Nivel', 'Preț nivel (lei cu TVA)', 'Preț colecția specială', 'Produse', 'din care best-of', 'De la gabaritul', 'Până la gabaritul', 'Propunere (mediana referinței)', 'Abatere medie'],
      [[s['f'].replace('Exterior · ', ''), t['g'], t['p'], t['ps'], t['n'], t['nb'], dim(t['de']), dim(t['la']), None if t['auto'] is None else round(t['auto'], 2), pc(t['dev'])] for s in d['sum'] for t in s['T']],
      [28, 8, 16, 16, 10, 12, 26, 26, 18, 14], {'C': '#,##0.00', 'D': '#,##0.00', 'I': '#,##0.00', 'J': '0%'})

ws = wb.create_sheet('Produse')
cap = ['Categorie', 'Cod bază', 'Cod vechi', 'Cod nou', 'Nume', 'Lățime mm', 'Adâncime mm', 'Lungime mm', 'Volum gabarit dm³', 'Nivel', 'Colecție', 'Preț nivel', 'Preț colecția specială', 'Preț decoflairhub.ro cu TVA', 'Preț actual decoflair.ro cu TVA', 'Referință folosită', 'Buc. vândute 2 ani', 'Listat']
foaie(ws, cap, [[None if v == '' else v for v in r] for r in d['rows']], [20, 12, 14, 14, 52, 10, 11, 11, 12, 7, 18, 12, 14, 14, 14, 12, 12, 7], {c: '#,##0.00' for c in 'LMNOP'})
SPEC = PatternFill('solid', fgColor='FBE3D6')
for row in ws.iter_rows(min_row=2):
    n = row[9].value
    if isinstance(n, int):
        for c in row[9:10]:
            c.fill = NIV[(n - 1) % len(NIV)]
    if row[10].value == 'Colecția specială':
        for c in row[10:14]:
            c.fill = SPEC
wb.save(sys.argv[2])
print(sys.argv[2], len(d['rows']), 'rânduri')
