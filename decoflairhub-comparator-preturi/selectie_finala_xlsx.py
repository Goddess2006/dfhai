"""Excelul selecției finale decoflairhub.ro, în tonul site-ului nou (hârtie, oliv, auriu).

Intrare: JSON scos din aplicația comună (versiunea INTERN, cu vânzări), cu hRowsX('ext'), hRowsX('int') și rezumatul nivelurilor.
Utilizare: python3 selectie_finala_xlsx.py selectie.json date-interne/selectie-finala-decoflairhub-INTERN.xlsx
Foi:
- Selecție exterior: preț țintă (nivel / colecția specială), Dedeman, lanțuri, status, în listă DA/NU.
- Listare interior: preț de listă neschimbat, discount editabil, preț promo calculat cu formulă, status, în listă DA/NU.
- Niveluri de preț: pragurile și prețurile pe categorie.
Conține vânzări și prețuri către lanțuri: doar în date-interne/ (ignorat de git), nu se trimite în afara firmei.
"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

d = json.load(open(sys.argv[1]))
PAPER, INK, OLIVE, GOLD, WASH, LINE, TERRA, NAVY = 'F9F8F4', '232720', '424A38', '88643A', 'EDEDE4', 'DEDFD4', '7D5036', '23374B'
fill = lambda c: PatternFill('solid', fgColor=c)
HF, TF = Font(bold=True, color='FFFFFF', name='Calibri'), Font(name='Georgia', size=18, color=INK)
CATF = Font(name='Georgia', size=13, color=INK, bold=False)
LINEB = Border(bottom=Side(style='thin', color=LINE))
ST = {'Best seller': (OLIVE, 'FFFFFF'), 'Vedetă': (GOLD, 'FFFFFF'), 'Best-of (se vinde)': (WASH, OLIVE), 'În gamă': (WASH, INK),
      'Colecția specială': ('FBEFE8', TERRA), 'Nou pe site': ('E8EEF4', NAVY), 'Scos din listă': ('F2F2F2', '8A8A80')}
wb = Workbook()


def foaie(ws, titlu, sub, H, rows, lat, fmt, st_col, lst_col, dupa=None):
    ws.sheet_properties.tabColor = OLIVE
    ws['A1'] = titlu
    ws['A1'].font = TF
    ws['A2'] = sub
    ws['A2'].font = Font(color='565A50', italic=True)
    ws['A2'].alignment = Alignment(wrap_text=True, vertical='top')
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(H))
    ws.row_dimensions[2].height = 46
    ws.append([])
    ws.append(H)
    for c in ws[4]:
        c.font, c.fill, c.alignment = HF, fill(OLIVE), Alignment(wrap_text=True, vertical='center')
    ws.row_dimensions[4].height = 34
    cat = None
    for r in rows:
        if r[0] != cat:  # rând de categorie, ca pe site: „Exterior › Ancadramente ferestre”
            cat = r[0]
            ws.append([cat])
            c = ws.cell(ws.max_row, 1)
            c.font = CATF
            for i in range(1, len(H) + 1):
                ws.cell(ws.max_row, i).fill = fill(WASH)
        ws.append([None if v == '' else v for v in r])
        n = ws.max_row
        for i in range(1, len(H) + 1):
            ws.cell(n, i).border = LINEB
        s = ws.cell(n, st_col).value
        if s in ST:
            bg, fg = ST[s]
            ws.cell(n, st_col).fill, ws.cell(n, st_col).font = fill(bg), Font(color=fg, bold=True)
        if dupa:
            dupa(ws, n)
    for i, w in enumerate(lat, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for col, f in fmt.items():
        for c in ws[col][4:]:
            c.number_format = f
    ws.freeze_panes = 'D5'
    ws.auto_filter.ref = f"A4:{get_column_letter(len(H))}{ws.max_row}"
    dv = DataValidation(type='list', formula1='"DA,NU"', allow_blank=False, showDropDown=False)
    ws.add_data_validation(dv)
    L = get_column_letter(lst_col)
    dv.add(f"{L}5:{L}{ws.max_row}")
    ws.conditional_formatting.add(f"A5:{get_column_letter(len(H))}{ws.max_row}",
                                  FormulaRule(formula=[f'${L}5="NU"'], font=Font(color='9A9A90', strike=True)))


X = d['ext']
foaie(wb.active, 'Selecția finală · profile de exterior · decoflairhub.ro',
      'Tot ce se vinde intră la prețul de nivel; restul merge în Colecția specială, cu prețul special al aceluiași nivel. Prețul țintă e același în toate sheet-urile. '
      'Coloana „În listă” (DA/NU) scoate produsul din listare. Prețurile către lanțuri sunt prețuri medii de vânzare NMC către lanț, fără TVA, nu prețuri de raft.',
      ['Categorie', 'Cod vechi', 'Cod nou', 'Nume', 'Status', 'În listă', 'Nivel', 'Preț țintă decoflairhub (cu TVA)', 'Preț nivel', 'Preț colecția specială',
       'Preț actual decoflair.ro', 'Dedeman același cod', 'Dedeman cel mai asemănător', 'Preț Dedeman asemănător', 'Dedeman lei/ml', 'Asemănare %',
       'Lanțuri (preț mediu, fără TVA)', 'Buc. vândute 2 ani'],
      X, [24, 12, 13, 50, 18, 9, 7, 16, 11, 13, 13, 13, 15, 13, 11, 10, 30, 12],
      {c: '#,##0.00' for c in 'HIJKLNO'} | {'R': '#,##0'}, 5, 6)
wb.active.title = 'Selecție exterior'


def promo(ws, n):  # preț promo calculat în Excel din preț listă × (1 − discount)
    ws.cell(n, 9).value = f'=IF(AND(H{n}>0,G{n}>0),ROUND(G{n}*(1-H{n}/100),2),"")'


ws = wb.create_sheet('Listare interior')
foaie(ws, 'Listare · profile de interior · decoflairhub.ro',
      'Toate profilele de interior, pe categoriile site-ului nou. Prețul de listă de pe decoflair.ro rămâne neschimbat pe decoflairhub.ro. '
      'Se poate da doar discount: scrie procentul în coloana „Discount %”, iar prețul promo se calculează singur. „În listă” = NU scoate produsul.',
      ['Categorie', 'Cod vechi', 'Cod nou', 'Nume', 'Status', 'În listă', 'Preț listă (rămâne)', 'Discount %', 'Preț promo', 'Discount sugerat %', 'Dedeman același cod', 'Buc. vândute 2 ani'],
      d['int'], [26, 12, 13, 52, 18, 9, 14, 11, 12, 13, 14, 12], {'G': '#,##0.00', 'I': '#,##0.00', 'K': '#,##0.00', 'L': '#,##0'}, 5, 6, promo)
for c in ws['H'][4:]:
    c.fill = fill('FFF8E8')

ws = wb.create_sheet('Niveluri de preț')
ws.append(['Categorie', 'Nivel', 'Preț nivel (cu TVA)', 'Preț colecția specială', 'Produse', 'din care best-of', 'De la gabaritul', 'Până la gabaritul'])
for c in ws[1]:
    c.font, c.fill = HF, fill(OLIVE)
dim = lambda x: '' if not x else (f"{x['W']:g} × {x['D']:g} mm, L {x['L'] / 1000:g} m" if x['L'] >= 900 else f"{x['W']:g} × {x['D']:g} × {x['L']:g} mm")
for s in d['niv']:
    for t in s['T']:
        ws.append([s['f'].replace('Exterior · ', ''), t['g'], t['p'], t['ps'], t['n'], t['nb'], dim(t['de']), dim(t['la'])])
for i, w in enumerate([26, 8, 16, 18, 10, 12, 26, 26], 1):
    ws.column_dimensions[get_column_letter(i)].width = w
for col in 'CD':
    for c in ws[col][1:]:
        c.number_format = '#,##0.00'
ws.freeze_panes = 'A2'
for w in wb:
    w.sheet_view.showGridLines = False
wb.save(sys.argv[2])
print(sys.argv[2], len(X), 'exterior,', len(d['int']), 'interior')
