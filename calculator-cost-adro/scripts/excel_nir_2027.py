"""Adaugă foile „PARAMETRI 2027” și „NIR 2027” (cu formule) la macheta Excel.

Utilizare (după scripts/extract.py):
    python3 -I scripts/excel_nir_2027.py MACHETA.xlsx date-interne/produse.json date-interne/parametri.json date-interne/MACHETA_NIR_2027.xlsx
Apoi recalculare (LibreOffice sau deschidere în Excel; fișierul cere recalcul complet la deschidere).
"""
import json, sys
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.comments import Comment

src, prod_json, par_json, out = sys.argv[1:5]
wb = openpyxl.load_workbook(src)
prods = json.load(open(prod_json, encoding='utf-8'))
par = json.load(open(par_json, encoding='utf-8'))['defaults']
pool = par['pools']['2027']

F = 'Arial'
BLUE = Font(name=F, size=10, color='0000FF')
BLK = Font(name=F, size=10)
BOLD = Font(name=F, size=10, bold=True)
HDR = Font(name=F, size=10, bold=True, color='FFFFFF')
TITLE = Font(name=F, size=14, bold=True)
NOTE = Font(name=F, size=9, italic=True, color='595959')
YEL = PatternFill('solid', fgColor='FFFF00')
HFILL = PatternFill('solid', fgColor='262626')
SEC = PatternFill('solid', fgColor='E8DCC4')
CALC = PatternFill('solid', fgColor='F2F2F2')
thin = Side(style='thin', color='BFBFBF')

for n in ('PARAMETRI 2027', 'NIR 2027'):
    if n in wb.sheetnames:
        del wb[n]
ps = wb.create_sheet('PARAMETRI 2027', 0)
ns = wb.create_sheet('NIR 2027', 1)
PS = "'PARAMETRI 2027'!"

ps.column_dimensions['A'].width = 14
ps.column_dimensions['B'].width = 52
ps.column_dimensions['C'].width = 16
ps.column_dimensions['D'].width = 16
ps.column_dimensions['E'].width = 70

def sec(r, text):
    for col in 'ABCDE':
        ps[f'{col}{r}'].fill = SEC
    ps[f'A{r}'] = text; ps[f'A{r}'].font = BOLD

def inp(r, label, val, fmt, note='', key=False, col='C'):
    ps[f'B{r}'] = label; ps[f'B{r}'].font = BLK
    c = ps[f'{col}{r}']; c.value = val; c.font = BLUE; c.number_format = fmt
    if key: c.fill = YEL
    if note:
        ps[f'E{r}'] = note; ps[f'E{r}'].font = NOTE

def calc(r, label, formula, fmt, note=''):
    ps[f'B{r}'] = label; ps[f'B{r}'].font = BLK
    c = ps[f'C{r}']; c.value = formula; c.font = BLK; c.number_format = fmt; c.fill = CALC
    if note:
        ps[f'E{r}'] = note; ps[f'E{r}'].font = NOTE

ps['A1'] = 'Parametri pentru prețurile de NIR 2027'; ps['A1'].font = TITLE
ps['A2'] = ('Modifică doar celulele cu text albastru (cele galbene sunt ipotezele principale). Foaia „NIR 2027” se recalculează automat. '
            'Valorile implicite vin din foile existente ale machetei; sursa fiecăreia este în coloana E.')
ps['A2'].font = NOTE

LEI = '#,##0.00;(#,##0.00);"-"'
LEI0 = '#,##0;(#,##0);"-"'
PCT = '0.0%;(0.0%);"-"'

# Polistiren
sec(4, 'Polistiren')
for col, h in zip('ABCD', ['Cod', 'Denumire', 'Preț lei/mc', 'Densitate kg/mc']):
    ps[f'{col}5'] = h; ps[f'{col}5'].font = BOLD
order = ['POLIA120', 'POLIA100', 'POLIA150', 'POLIA200', 'POLIEXTR']
for i, k in enumerate(order):
    r = 6 + i
    ps[f'A{r}'] = k; ps[f'A{r}'].font = BLK
    ps[f'B{r}'] = par['poly'][k]['n']; ps[f'B{r}'].font = BLK
    ps[f'C{r}'] = par['poly'][k]['p']; ps[f'C{r}'].font = BLUE; ps[f'C{r}'].number_format = LEI; ps[f'C{r}'].fill = YEL
    ps[f'D{r}'] = par['poly'][k]['dens']; ps[f'D{r}'].font = BLUE; ps[f'D{r}'].number_format = '0.0'
ps['E6'] = 'Preț: formula din „clasificare produse” col. P. Densitate A120/A150/extrudat: formula din „RETETE PRODUCTIE” col. P.'
ps['E7'] = 'Densitatea A100 și A200 este estimată (17 și 30 kg/mc); influențează doar greutatea și alocarea per kg.'
ps['E6'].font = NOTE; ps['E7'].font = NOTE

# Rășină
sec(12, 'Rășină')
for col, h in zip('ABCD', ['Cod', 'Denumire', 'Preț lei/kg', 'Manoperă lei/kg']):
    ps[f'{col}12'] = h if col != 'A' else 'Rășină'
for col, h in zip('ABCD', ['Cod', 'Denumire', 'Preț lei/kg', 'Manoperă lei/kg']):
    pass
ps['A12'] = 'Rășină'; ps['A12'].font = BOLD
for col, h in zip('BCD', ['Denumire', 'Preț lei/kg', 'Manoperă lei/kg']):
    ps[f'{col}12'] = h; ps[f'{col}12'].font = BOLD
for r, k in ((13, 'NMC'), (14, 'P')):
    ps[f'A{r}'] = k; ps[f'A{r}'].font = BLK
    ps[f'B{r}'] = par['res'][k]['n']; ps[f'B{r}'].font = BLK
    ps[f'C{r}'] = par['res'][k]['p']; ps[f'C{r}'].font = BLUE; ps[f'C{r}'].number_format = '0.0000'; ps[f'C{r}'].fill = YEL
    ps[f'D{r}'] = par['res'][k]['lab']; ps[f'D{r}'].font = BLUE; ps[f'D{r}'].number_format = '0.0000'
ps['E13'] = 'Preț: formula din „clasificare produse” col. S. Manoperă: „cost rasini si adezivi” F18 (NMC) și F19 (P).'
ps['E13'].font = NOTE

sec(16, 'Alte materiale')
inp(17, 'Preț cutie ambalaj (lei/buc)', par['cutie'], LEI, 'Lipsește din machetă: completează. Consumul de cutii/buc vine din „RETETE PRODUCTIE” col. L.', key=True)
inp(18, 'Preț adeziv (lei/kg)', par['adeziv'], LEI, 'Lipsește din machetă: completează. Consumul în grame/buc vine din „RETETE PRODUCTIE” col. J.', key=True)
inp(19, 'Ajustare suplimentară materii prime', par['mpAdj'], PCT, '0% dacă prețurile de mai sus sunt deja cele din 2027.')
inp(20, 'Rășină lichidă în rășină', par['liq'], PCT, '„concluzii mai 2026” A30: 65% din rășină este rășină lichidă.')
inp(21, 'Volum bloc polistiren (mc)', par['blocMc'], '0.00', '„RETETE PRODUCTIE” col. G (mc/bloc).')

sec(23, 'Baza de costuri a anului de referință (lei)')
inp(24, 'Total salarii', pool['sal'], LEI0, '„concluzii mai 2026” K8 (anul 2025). Înlocuiește cu anul 2026 complet când ai datele.', key=True)
inp(25, 'Manoperă producție rășini', pool['labRes'], LEI0, '„concluzii mai 2026” K9.')
inp(26, 'Manoperă producție adezivi', pool['labAd'], LEI0, '„concluzii mai 2026” K10.')
inp(27, 'Costuri indirecte totale (cu salarii)', pool['indTot'], LEI0, '„concluzii mai 2026” K12.', key=True)
inp(28, 'Cota adezivilor din vânzări', pool['adShare'], PCT, '„concluzii mai 2026” L5; partea de indirecte care revine adezivilor.')
inp(29, 'Consum materii prime profile', pool['mp'], LEI0, '„concluzii mai 2026” K4 (valoare de cumpărare). Folosit doar la alocarea pe MP.')
inp(30, 'Vânzări profile', pool['sales'], LEI0, '„concluzii mai 2026” J4. Folosit la alocarea pe valoarea vânzării.', key=True)
inp(31, 'Kilograme vândute (estimat)', pool['kg'], LEI0, 'Estimat: kg/buc din „RETETE PRODUCTIE” col. P × cantități vândute 2025, scalat la vânzările de profile.', key=True)
inp(32, 'Luni în perioadă', pool['months'], '0', 'Pentru amortizarea mijloacelor fixe de pe rândul 39.')

sec(34, 'Ajustări pentru 2027')
sc = par['sc26']
inp(35, 'Creștere manoperă directă', sc['lab'], PCT, 'Reevaluarea 2026 din „REEVALUARE PRET” col. AD: +10%.', key=True)
inp(36, 'Creștere costuri indirecte (fără transport)', sc['ind'], PCT, 'Energie, chirii, amortizare etc.', key=True)
inp(37, 'Pondere transport în indirecte', sc['ts'], PCT, '„REEVALUARE PRET” col. AC: 15% din indirecte.')
inp(38, 'Creștere transport', sc['ti'], PCT, '„REEVALUARE PRET” col. AC: +30%.')
inp(39, 'Amortizare suplimentară mijloace fixe (lei/an)', 0, LEI0, 'Investiții noi care nu sunt deja în costurile indirecte.')

sec(41, 'Alocarea manoperei de fasonare și a costurilor indirecte')
inp(42, 'Baza de alocare: kg / vanzare / mp', 'kg', '@', 'kg = per kg produs finit; vanzare = % din prețul de referință (metoda din „REEVALUARE PRET”); mp = % din materiile prime.', key=True)
dv = DataValidation(type='list', formula1='"kg,vanzare,mp"', allow_blank=False)
ps.add_data_validation(dv); dv.add('C42')

sec(44, 'Calculat (nu modifica)')
calc(45, 'Manoperă fasonare de alocat', '=(C24-C25-C26)*(1+C35)', LEI0)
calc(46, 'Costuri indirecte de alocat', '=((C27-C24)*(1-C28)+C39*C32/12)*((1-C37)*(1+C36)+C37*(1+C38))', LEI0)
calc(47, 'Factor manoperă rășină', '=1+C35', '0.000')
calc(48, 'Manoperă fasonare per kg', '=IF(C31>0,C45/C31,0)', '0.0000', 'lei/kg produs finit')
calc(49, 'Indirecte per kg', '=IF(C31>0,C46/C31,0)', '0.0000', 'lei/kg produs finit')
calc(50, 'Manoperă fasonare din vânzare', '=IF(C30>0,C45/C30,0)', PCT)
calc(51, 'Indirecte din vânzare', '=IF(C30>0,C46/C30,0)', PCT)
calc(52, 'Manoperă fasonare din MP', '=IF(C29>0,C45/C29,0)', PCT)
calc(53, 'Indirecte din MP', '=IF(C29>0,C46/C29,0)', PCT)

sec(55, 'Formarea prețului de vânzare')
pr = par['price']
inp(56, 'Adaos comercial', pr['ac'], PCT, '„REEVALUARE PRET” col. AG: 20% adaos.', key=True)
inp(57, 'Inflație', pr['infl'], PCT, '„REEVALUARE PRET” col. AG: 10%.')
inp(58, 'Taxe Dedeman + retur, revistă', pr['dd'], PCT, '„REEVALUARE PRET” col. AH: 5% taxe + 2% retur și revistă.')
inp(59, 'Taxe Hornbach', pr['hb'], PCT, '„REEVALUARE PRET” col. AU: 15%.')
inp(60, 'Taxe Altex', pr['ax'], PCT, '„REEVALUARE PRET” col. BA: 21%.')

ps['A62'] = 'Legendă: text albastru = valoare de intrare, modificabilă; fond galben = ipoteză principală; fond gri = calculat automat.'
ps['A62'].font = NOTE
ps.freeze_panes = 'A4'

# ---------------- NIR 2027 ----------------
def category(p):
    if p.get('sd'): return p['sd']
    d = (p.get('d') or '').lower(); c = p['c'].upper()
    if c.startswith('NKAR') or 'arcad' in d: return 'ARCADE CUSTOM (comenzi)'
    if c.startswith('NK'): return 'CUSTOM (comenzi)'
    return 'ALTE PRODUSE'

heads = ['Cod', 'Denumire', 'Categorie', 'Tip polistiren', 'Polistiren mc/buc', 'Tip rășină', 'Rășină kg/buc', 'Cutii/buc', 'Adeziv g/buc',
         'Alte materiale lei/buc', 'Preț referință lei/buc', 'MP polistiren', 'MP rășină', 'MP ambalaj, adeziv, altele', 'MP total',
         'Greutate kg/buc', 'Manoperă rășină', 'Manoperă fasonare', 'Costuri indirecte', 'NIR 2027 lei/buc', 'NIR fără rășină',
         'Preț vânzare NNN', 'Listă Dedeman', 'Listă Hornbach', 'Listă Altex', 'Preț Dedeman 2025', 'Diferență vs Dedeman 2025',
         'Cant. vândută 2025', 'Cant. ian–mai 2026']
widths = [14, 40, 22, 11, 10, 8, 9, 8, 8, 9, 10, 10, 10, 10, 10, 9, 10, 10, 10, 11, 10, 10, 10, 10, 10, 10, 10, 10, 10]
for i, (h, w) in enumerate(zip(heads, widths), 1):
    c = ns.cell(1, i, h); c.font = HDR; c.fill = HFILL
    c.alignment = Alignment(wrap_text=True, vertical='center')
    ns.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
ns.row_dimensions[1].height = 42
ns['K1'].comment = Comment('Prețul mediu de vânzare 2025 (sau ian–mai 2026). Folosit la alocarea „vanzare” și la marje. Modificabil.', 'Claude')
ns['T1'].comment = Comment('NIR = MP total + manoperă rășină + manoperă fasonare + costuri indirecte.', 'Claude')

P_POLY_A = PS + '$A$6:$A$10'; P_POLY_C = PS + '$C$6:$C$10'; P_POLY_D = PS + '$D$6:$D$10'
P_RES_A = PS + '$A$13:$A$14'; P_RES_C = PS + '$C$13:$C$14'; P_RES_D = PS + '$D$13:$D$14'
def P(c): return PS + '$C$' + str(c)
DRV = P(42)

r = 2
for p in prods:
    if not p.get('mc') and not p.get('kr'):
        continue
    avg = round(p['v25'] / p['q25'], 2) if p.get('q25') else (round(p['v26'] / p['q26'], 2) if p.get('q26') and p.get('v26') else None)
    vals = [p['c'], p.get('d', ''), category(p), p.get('pt') or 'POLIA120', p.get('mc', 0), p.get('rt', ''), p.get('kr', 0) if p.get('rt') else 0,
            p.get('cb', 0), p.get('gr', 0), 0, avg]
    for i, v in enumerate(vals, 1):
        c = ns.cell(r, i, v); c.font = BLUE if i >= 4 else BLK
    R = str(r)
    f = {
        'L': f'=IFERROR(E{R}*INDEX({P_POLY_C},MATCH(D{R},{P_POLY_A},0)),0)*(1+{P(19)})',
        'M': f'=IF(F{R}="",0,IFERROR(G{R}*INDEX({P_RES_C},MATCH(F{R},{P_RES_A},0)),0))*(1+{P(19)})',
        'N': f'=(H{R}*{P(17)}+I{R}/1000*{P(18)})*(1+{P(19)})+J{R}',
        'O': f'=L{R}+M{R}+N{R}',
        'P': f'=IF(F{R}="",0,G{R})+IFERROR(E{R}*INDEX({P_POLY_D},MATCH(D{R},{P_POLY_A},0)),0)',
        'Q': f'=IF(F{R}="",0,IFERROR(G{R}*INDEX({P_RES_D},MATCH(F{R},{P_RES_A},0)),0))*{P(47)}',
        'R': f'=IF({DRV}="mp",O{R}*{P(52)},IF(AND({DRV}="vanzare",N(K{R})>0),K{R}*{P(50)},P{R}*{P(48)}))',
        'S': f'=IF({DRV}="mp",O{R}*{P(53)},IF(AND({DRV}="vanzare",N(K{R})>0),K{R}*{P(51)},P{R}*{P(49)}))',
        'T': f'=O{R}+Q{R}+R{R}+S{R}',
        'U': f'=(O{R}-M{R})+IF({DRV}="mp",(O{R}-M{R})*({P(52)}+{P(53)}),IF(AND({DRV}="vanzare",N(K{R})>0),K{R}*({P(50)}+{P(51)}),(P{R}-IF(F{R}="",0,G{R}))*({P(48)}+{P(49)})))',
        'V': f'=T{R}*(1+{P(56)})*(1+{P(57)})',
        'W': f'=V{R}/(1-{P(58)})',
        'X': f'=V{R}/(1-{P(59)})',
        'Y': f'=V{R}/(1-{P(60)})',
        'AA': f'=IF(N(Z{R})>0,W{R}/Z{R}-1,"")',
    }
    for col, formula in f.items():
        c = ns[f'{col}{R}']; c.value = formula; c.font = BLK
    ns[f'Z{R}'] = p.get('pDD'); ns[f'Z{R}'].font = BLK
    ns[f'AB{R}'] = p.get('q25'); ns[f'AC{R}'] = p.get('q26')
    ns[f'AB{R}'].font = BLK; ns[f'AC{R}'].font = BLK
    ns[f'T{R}'].font = BOLD
    r += 1
last = r - 1
fmts = {'E': '0.0000', 'G': '0.000', 'H': '0.000', 'I': '0', 'J': LEI, 'K': LEI, 'P': '0.000', 'Z': LEI, 'AA': PCT, 'AB': LEI0, 'AC': LEI0}
for col in 'LMNOQRSTUVWXY': fmts[col] = LEI
for col, fm in fmts.items():
    for rr in range(2, last + 1):
        ns[f'{col}{rr}'].number_format = fm
dvp = DataValidation(type='list', formula1=f'={PS}$A$6:$A$10', allow_blank=True)
dvr = DataValidation(type='list', formula1='"NMC,P"', allow_blank=True)
ns.add_data_validation(dvp); ns.add_data_validation(dvr)
dvp.add(f'D2:D{last}'); dvr.add(f'F2:F{last}')
ns.freeze_panes = 'C2'
ns.auto_filter.ref = f'A1:AC{last}'
ns.sheet_properties.tabColor = 'C5A46D'; ps.sheet_properties.tabColor = 'C5A46D'
wb.active = 0
wb.save(out)
print('rows', last - 1)
