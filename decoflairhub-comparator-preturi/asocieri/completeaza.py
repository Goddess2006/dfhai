"""Completează foaia Asocieri din Asocieri-DFH.xlsx (șablonul Codex) cu asocierile din aplicație:
cross-selling (completează, montaj, varianta mai amplă) și colecțiile pe familii de formă.

  node asocieri/extrage.js <INTERN.html> rec.json
  python3 asocieri/completeaza.py Asocieri-DFH.xlsx rec.json Asocieri-DFH-completat.xlsx \
      [--interior data.json noel-and-marquet-product-descriptions-en.csv asocieri-interior.json]

Regulile din Ghid: modelul se ia doar din Catalog (după referința NMC, apoi după codul ERP), tipul din TipuriDFH,
mesaj doar unde clientul trebuie atenționat, rândul invers doar unde recomandarea funcționează și invers,
fără dubluri (de la, recomandă, tip). Ce lipsește din Catalog merge în foaia „De verificat”, nu se înlocuiește cu un cod asemănător.
Rândurile existente (exemplele) rămân neatinse; completarea începe după ultimul rând completat."""
import sys, json, copy, os
import openpyxl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

src, recf, out = sys.argv[1:4]
INT = sys.argv[sys.argv.index('--interior') + 1:sys.argv.index('--interior') + 4] if '--interior' in sys.argv else None
wb = openpyxl.load_workbook(src)
R = json.load(open(recf))
CAT = [r for r in wb['Catalog'].iter_rows(min_row=7, values_only=True) if r[1]]
BYREF = {r[6]: r[1] for r in CAT}
MODELE = {r[1] for r in CAT}
FIER = 'NM-3049481'  # fierăstrăul pentru HDPS și PU, lama de 55 cm (înlocuiește FIERASTRAU 60CM)
model = lambda x: (FIER if x['cod'] == 'FIERASTRAU 60CM' and FIER in MODELE else None) or BYREF.get(x['cod']) or (x['df'] if x['df'] in MODELE else None)

TIPURI_NOI = [('Unealtă de montaj', 'Unealtă pentru tăierea sau montajul profilelor. Precizează la ce operație folosește.'),
              ('Variantă mai amplă', 'Același stil, profil puțin mai lat și mai bogat, pentru o fațadă mai bogată.'),
              ('Aceeași colecție', 'Piese din aceeași colecție decoflairhub (aceeași familie de formă a secțiunii), care se potrivesc vizual.'),
              ('Produs similar', 'Alternativă cu stil și utilizare apropiate, sau același design în altă dimensiune.'),
              ('Aceeași familie', 'Același design în mărimi diferite (și variantele FLEX, finisate sau negre ale lor): clientul alege mărimea potrivită camerei și păstrează stilul.'),
              ('Variantă flexibilă', 'Varianta flexibilă a profilului, pentru pereți curbați; se folosește împreună cu profilul rigid.')]
MONTAJ = {  # rol: (tip, motiv, mesaj dacă lipsește)
    'fix': ('Material de montaj', 'Adeziv de lipire a profilului pe fațadă. Se aplică pe suport curat, uscat și portant.',
            'Pentru montaj ai nevoie și de adezivul de lipire ADRO-FIX. Produsele se pot cumpăra și separat.'),
    'kit': ('Material de montaj', 'Adeziv de îmbinare A+B pentru capetele și colțurile barelor. Componentele A și B se amestecă înainte de aplicare.',
            'Pentru îmbinarea barelor ai nevoie și de ADRo-Kit A+B. Produsele se pot cumpăra și separat.'),
    'quartz': ('Material de montaj', 'Rășină ADRO-QUARTZ pentru chituirea rosturilor și finisarea suprafeței, după lipire.',
               'Pentru rosturi și finisare ai nevoie și de ADRO-QUARTZ. Produsele se pot cumpăra și separat.'),
    'prime': ('Material de montaj', 'Amorsă pe suport, înainte de lipire sau de vopsire.', ''),
    'mitre': ('Unealtă de montaj', 'Cutie de tăiere pentru îmbinările la 45° de la colțuri. Atenție: cutia nu conține fierăstrău.', 'Cutia de tăiere nu conține fierăstrău: ai nevoie și de fierăstrăul HDPS de 55 cm (NM-3049481).'),
    'saw': ('Unealtă de montaj', 'Fierăstrău pentru HDPS și PU, lama de 55 cm, pentru tăierea curată a profilelor.', ''),
}
def rol_acc(x):
    c = (x['cod'] + ' ' + x['nume']).upper()
    for r, k in (('fix', 'FIX'), ('kit', 'KIT'), ('quartz', 'QUARTZ'), ('prime', 'PRIME'), ('mitre', 'MITRE'), ('saw', 'FIERASTRAU')):
        if k in c:
            return r
BARE = {'anc', 'sol', 'cor', 'brau', 'soclu', 'led'}
FAMN = {'S': 'S / ogee', 'C': 'scoție', 'R': 'rotund', 'T': 'linii / trepte'}

def motiv_set(a, x, m):
    m = m or ''
    if m.startswith('peste fereastră'):
        rest = m.split('·', 1)[1].strip() if '·' in m else ''
        return f'Cornișă peste fereastra cu {a["df"]}' + (f'; elemente comune pe secțiune: {rest}.' if rest and rest != 'după dimensiuni' else '; dimensiunile se potrivesc.')
    if m == 'la centru, sus':
        return f'Cheie de boltă la centru, deasupra ancadramentului {a["df"]}.'
    if m == 'după dimensiuni':
        return 'Dimensiunile se potrivesc; secțiunea nu are desen, verifică forma.'
    if m == 'cea mai apropiată ca mărime':
        return None  # fără potrivire verificată: nu intră
    if all(p.strip() in FAMN.values() for p in m.split(',')):
        return f'Aceleași elemente pe secțiune ({m}); dimensiunile se potrivesc.'
    if not m:
        return f'{x["tip"]} recomandat(ă) pentru {a["df"]}.'
    return f'{m[0].upper() + m[1:]}, în același ansamblu cu {a["df"]}.'

rows, lipsa, seen = [], [], set()
wa0 = wb['Asocieri']
for i in range(7, 1507):  # rândurile existente (exemplele) nu se dublează
    if wa0.cell(i, 2).value:
        seen.add((wa0.cell(i, 2).value, wa0.cell(i, 3).value, wa0.cell(i, 4).value))
def add(a, x, tip, motiv, mesaj=''):
    if not motiv:
        return
    ma, mx = model(a), model(x)
    key = (ma or a['df'], mx or x['df'], tip)
    if key in seen or a['k'] == x['k']:
        return
    seen.add(key)
    r = [ma or a['df'], mx or x['df'], tip, motiv, mesaj]
    if ma and mx:
        rows.append(r)
    else:
        lipsa.append(r + ['; '.join(f'{z["df"]} ({z["cod"]}) lipsește din Catalog' for z, mm in ((a, ma), (x, mx)) if not mm)])

for a in R['rec']:
    if a['t'] != 'acc':
        for x in a['set']:
            add(a, x, 'Potrivire estetică', motiv_set(a, x, x['m']))
    for x in a['mon']:
        r = rol_acc(x)
        if r and rol_acc(a) in ('mitre', 'saw') and r not in ('mitre', 'saw'):
            continue  # uneltele nu recomandă adezivi
        if r:
            t, mo, ms = MONTAJ[r]
            if r == 'kit' and a['t'] not in BARE:
                mo = 'Adeziv de îmbinare A+B pentru îmbinări și piesele grele. Componentele A și B se amestecă înainte de aplicare.'
            add(a, x, t, mo, ms if a['t'] != 'acc' else '')
    if a['up']:
        add(a, a['up'], 'Variantă mai amplă', f'Același stil, puțin mai lat ({a["up"]["dim"]}), pentru o fațadă mai bogată.')
for g in R['fam']:
    if g['id'] not in FAMN:
        continue
    for a in g['L']:
        for x in g['L']:
            if a['t'] != x['t'] and {a['t'], x['t']} <= {'anc', 'sol', 'cor'}:
                add(a, x, 'Aceeași colecție', f'{g["n"]}: aceeași formă a secțiunii ({FAMN[g["id"]]}), piesele se potrivesc vizual.')

rows_int = []
if INT:
    import interior
    ri, li, info, fam = interior.randuri(wb, INT[0], INT[1])
    for r in ri:
        k = r[:3]
        if k not in seen:
            seen.add(k); rows.append(list(r)); rows_int.append(r)
    lipsa += [list(r) for r in li]
    json.dump({'r': [{'de': a, 'rec': b, 'tip': t, 'motiv': mo, 'mesaj': ms} for a, b, t, mo, ms in ri],  # și cele care erau deja în foaie (exemplele)
               'fam': fam,
               'cat': {m: {'n': v[0], 'z': v[1], 'c': v[2], 'ref': v[3]} for m, v in info.items()},
               'lipsa': [{'de': r[0], 'rec': r[1], 'tip': r[2], 'motiv': r[3], 'nota': r[5]} for r in li]},
              open(INT[2], 'w'), ensure_ascii=False)
# Catalog: fierăstrăul vechi trimite la NM-3049481; fierăstrăul NOMASTYL iese din portofoliu; AD MITRE BOX fără fierăstrău
wc = wb['Catalog']
NOTE = {'NM-3003766': ' – IESE DIN PORTOFOLIU, înlocuit de NM-3049481 (Fierăstrău pentru HDPS și PU, 55 cm)',
        'AD MITRE BOX': ' – nu conține fierăstrău (se folosește cu NM-3049481)'}
for i in range(7, wc.max_row + 1):
    m = wc.cell(i, 2).value
    if m in NOTE and NOTE[m] not in str(wc.cell(i, 4).value):
        wc.cell(i, 4).value = f'{wc.cell(i, 4).value}{NOTE[m]}'
for i in range(7, wc.max_row + 1):
    if wc.cell(i, 2).value == 'FIERASTRAU 60CM' and 'NM-3049481' not in str(wc.cell(i, 4).value):
        wc.cell(i, 4).value = f'{wc.cell(i, 4).value} – înlocuit în asocieri de NM-3049481 (Fierăstrău pentru HDPS și PU, 55 cm)'
# Tipuri noi, la finalul tabelului TipuriDFH
wt = wb['Tipuri']; tb = wt.tables['TipuriDFH']; last = int(tb.ref.split(':')[1][1:])
have = {wt.cell(i, 2).value for i in range(7, last + 1)}
for n, d in TIPURI_NOI:
    if n in have:
        continue
    last += 1
    for col, v in ((2, n), (3, d)):
        c = wt.cell(last, col, v); s = wt.cell(last - 1, col); c._style = copy.copy(s._style)
tb.ref = f'B6:C{last}'

# Asocieri: după ultimul rând completat
wa = wb['Asocieri']
start = max(i for i in range(7, 1507) if any(wa.cell(i, c).value not in (None, '') for c in range(2, 7))) + 1
END0 = int(wa.tables['AsocieriDFH'].ref.split(':')[1][1:])
END = max(END0, start + len(rows) - 1 + 200)  # tabelul se lungește dacă e nevoie, cu 200 de rânduri libere
if END > END0:
    for i in range(END0 + 1, END + 1):
        for c in range(1, 8):
            wa.cell(i, c)._style = copy.copy(wa.cell(END0, c)._style)
    F = '=IF(COUNTA(B{r}:F{r})=0,"",IF(OR(B{r}="",C{r}="",D{r}=""),"Lipsește o alegere",IF(B{r}=C{r},"Același produs",IF(OR(COUNTIF(Catalog!$B$7:$B$388,B{r})=0,COUNTIF(Catalog!$B$7:$B$388,C{r})=0),"Verifică modelul",IF(COUNTIF(TipuriDFH[Tip de asociere],D{r})<>1,"Verifică tipul",IF(COUNTIFS($B$7:$B$E,B{r},$C$7:$C$E,C{r},$D$7:$D$E,D{r})>1,"Dublură","OK"))))))'
    assert wa.cell(7, 7).value == F.replace('{r}', '7').replace('$E', '$' + str(END0)), 'formula de verificare s-a schimbat în șablon'
    for i in range(7, END + 1):
        wa.cell(i, 7).value = F.replace('{r}', str(i)).replace('$E', '$' + str(END))
    wa.tables['AsocieriDFH'].ref = f'B6:G{END}'
    for dv in wa.data_validations.dataValidation:
        sq = str(dv.sqref)
        for col in 'BCD':
            if sq == f'{col}7:{col}{END0}':
                dv.sqref = openpyxl.worksheet.cell_range.MultiCellRange(f'{col}7:{col}{END}')
for i, r in enumerate(rows):
    for j, v in enumerate(r):
        wa.cell(start + i, 2 + j, v or None)

# De verificat: modelele care lipsesc din Catalog
if 'De verificat' in wb.sheetnames:
    del wb['De verificat']
wv = wb.create_sheet('De verificat')
wv['B2'] = 'Asocieri cu modele care lipsesc din Catalog (ERP)'; wv['B2'].font = copy.copy(wa['B2'].font)
wv['B4'] = 'Produsele noi din seria 300 (selectate din lanțuri) nu sunt încă în ERP. După ce sunt adăugate în Catalog, mută rândurile în Asocieri.'
H = ['De la produsul', 'Recomandă', 'Tip de asociere', 'De ce se potrivesc?', 'Mesaj dacă lipsește produsul recomandat', 'De verificat']
for j, h in enumerate(H):
    c = wv.cell(6, 2 + j, h); c._style = copy.copy(wa.cell(6, 2 + j)._style)
for i, r in enumerate(lipsa):
    for j, v in enumerate(r):
        wv.cell(7 + i, 2 + j, v or None)
for col, w in zip('BCDEFG', (18, 18, 22, 60, 50, 40)):
    wv.column_dimensions[col].width = w
wb.save(out)
from collections import Counter
print(f'Asocieri: {len(rows)} rânduri noi (de la rândul {start}), din care interior {len(rows_int)}; De verificat: {len(lipsa)}')
print(Counter(r[2] for r in rows))
