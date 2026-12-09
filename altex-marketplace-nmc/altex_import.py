# -*- coding: utf-8 -*-
"""Completează șablonul oficial Altex (Plinte, izolatii si accesorii parchet) cu cele 24 de produse NMC.
Rulare: python3 altex_import.py
Intrare: sablon-altex/*.xlsm (descărcat din contul de vânzător Altex, 08.12.2026),
         continut.py + tools/sursa-nmcromania.json (aceleași date ca Listare-Altex-NMC.xlsx).
Ieșire:  altex-import/NMC-Altex-plinte_izolatii_si_accesorii_parchet.xlsm, gata de încărcat.
Structura șablonului nu se modifică: aceleași foi, coloane, validări și macro. Se scriu doar rândurile 6+."""
import glob, json, os, html, urllib.parse
import openpyxl
from continut import P

ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
TPL = glob.glob('sablon-altex/*.xlsm')[0]
OUT = 'altex-import/NMC-Altex-plinte_izolatii_si_accesorii_parchet.xlsm'
SRC = {d['model']: d for d in json.load(open('tools/sursa-nmcromania.json', encoding='utf8'))}

SET = 'Plinte, izolatii si accesorii parchet'
CAT = 'Bricolaj, Sanitare, Mobila  >> Bricolaj >> Plinte, izolatii si accesorii parchet'  # exact ca în foaia Valori (2 spații)
SEP = '|'                      # separatorul folosit de macro-ul șablonului pentru câmpurile multiselect
TVA = 21
LIVRARE = '3'                  # zile; ajustați după logistica reală
PRODUCATOR = 'NMC sa (Noël & Marquet)'
ADRESA_PRODUCATOR = 'Gert-Noël-Strasse, 4731 Eynatten, Belgia'
SIGURANTA = ('Produs decorativ pentru interior. Se montează prin lipire, cu adezivul recomandat de producător. '
             'Tăierea se face cu unelte manuale; purtați ochelari de protecție. A nu se expune la flacără deschisă. '
             'A se păstra în ambalaj, ferit de umezeală și de lovituri, până la montaj.')

CANAL = {'IL10', 'FL1', 'FD2', 'WD2', 'Z13', 'Z13Flex', 'FL1Flex', 'WD2FLEX'}
TIP = {'plinte': 'Plinta', 'coltare': 'Coltar'}
PLINTE_FLEX = {'FL1Flex', 'IL10'}  # plinte din alte rubrici (flexibile, LED)
GROS_COLTAR = 18               # secțiunea brâului Z10 pe care se montează colțarele

def attr(d, key):
    for a, v in d['attr']:
        if a.endswith(key): return v
    return ''

def material(cod, d):
    m = (attr(d, 'Material / Suport') or attr(d, 'Material')).lower()
    if 'poliuretan' in m or cod.startswith('Z') or 'flex' in cod.lower(): return 'Poliuretan'
    if m == 'polistiren': return 'Polistiren'
    return 'Polimer'

def grosime_interval(mm):
    if mm <= 10: return 'Sub 10 mm'
    if mm <= 15: return '11 - 15 mm'
    if mm <= 20: return '16 - 20 mm'
    if mm <= 30: return '21 - 30 mm'
    return 'Peste 31 mm'

def url(u): return urllib.parse.quote(html.unescape(u), safe=':/%')

def full_description(cod):
    return open(f'descrieri/{cod}.html', encoding='utf8').read().strip()

wb = openpyxl.load_workbook(TPL, keep_vba=True)
ws = wb['Creare produse']
col = {ws.cell(2, c).value: c for c in range(1, ws.max_column + 1) if ws.cell(2, c).value}
assert len(col) == 56, len(col)
valori = wb['Valori']
allowed = {}
for c in range(2, valori.max_column + 1):
    vals = [valori.cell(r, c).value for r in range(5, valori.max_row + 1)]
    allowed[valori.cell(2, c).value] = {v for v in vals if v is not None}

rows = []
for i, p in enumerate(P):
    cod = p['cod']; d = SRC[cod]
    coltar = p['rub'] == 'coltare'
    L = int(attr(d, 'Lungime (mm)')); W = int(attr(d, 'Lățime (mm)') or attr(d, 'Grosime (mm)') or 0)
    H = int(attr(d, 'Înălțime (mm)') or 0)
    if coltar: gros, lat, lung = GROS_COLTAR, W, L
    else: gros, lat, lung = W, H, L
    price = float(d['price'])
    imgs = [url(o['url']) for o in d['orig']][:10]
    tip = TIP.get(p['rub'], 'Profil')
    if cod in PLINTE_FLEX: tip = 'Plinta'
    v = {
        'product/categories': CAT,
        'product/ean_codes': str(d['ean']),
        'product/name': p['titlu'],
        'product/description': full_description(cod),
        'product/brand': 'NMC',
        'product/plinte_canal_clablu': 'Da' if cod in CANAL else 'Nu',
        'product/culoare_global': 'Alb',
        'product/plinte_grosime_int': grosime_interval(gros),
        'product/grosime_global': f'{gros} mm',
        'product/latime_global': f'{lat} mm',
        'product/lungime_global': f'{lung} mm',
        'product/material_multiselect_global': material(cod, d),
        'product/numar_bucati_set_global': '4' if coltar else '1',
        'product/plinte_tip_montare': 'Adeziv',
        'product/plinte_tip_produs': tip,
        'product/adresa_postala_producator_gpsr': ADRESA_PRODUCATOR,
        'product/nume_producator_gpsr': PRODUCATOR,
        'product/informatii_de_siguranta_gpsr': SIGURANTA,
        'product/description_wide': 'Nu',
        'product/garantie_conformitate_global': '24 luni',
        'image/main': imgs[0],
        **{f'image/{k}': u for k, u in enumerate(imgs[1:])},
        'offer/price': price,
        'offer/vat': TVA,
        'offer/min_selling_price': price,
        'offer/recommended_price': price,
        'offer/seller_product_code': f'NMC-{cod.upper()}',
        'stock/stock': int(float(d['stock'] or 0)),
        'offer/delivery_interval': LIVRARE,
        'offer/seller_product_url': 'https://www.nmcromania.ro/' + d['slug'],
    }
    r = 6 + i
    ws.cell(r, 1).value = SET
    for k, val in v.items():
        c = ws.cell(r, col[k]); c.value = val
        if k == 'product/ean_codes': c.number_format = '@'
    rows.append((r, cod, v))

# validare: toate valorile din câmpurile cu listă trebuie să existe în foaia Valori
errors = []
for r, cod, v in rows:
    for k, val in v.items():
        label = ws.cell(4, col[k]).value
        kind = ws.cell(5, col[k]).value
        if kind in ('Select', 'Multiselect') and label in allowed:
            for part in str(val).split(SEP):
                if part not in allowed[label]: errors.append((cod, label, part))
    for c in range(1, ws.max_column + 1):
        if ws.cell(3, c).value == 'Obligatoriu' and ws.cell(r, c).value in (None, ''):
            errors.append((cod, ws.cell(4, c).value, 'GOL'))
    if len(v['product/ean_codes']) != 13: errors.append((cod, 'EAN', v['product/ean_codes']))
assert not errors, errors

# Scriere: se pornește de la arhiva șablonului și se înlocuiesc DOAR rândurile 6+ din sheet1.xml.
# Restul fișierelor (Valori, stiluri, macro, validări) rămân identice, byte cu byte.
import re, zipfile
from xml.sax.saxutils import escape
from openpyxl.utils import get_column_letter

def cell_xml(ref, val, style):
    s = f' s="{style}"' if style else ''
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return f'<c r="{ref}"{s}><v>{val}</v></c>'
    return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{escape(str(val))}</t></is></c>'

zin = zipfile.ZipFile(TPL)
sheet = zin.read('xl/worksheets/sheet1.xml').decode('utf8')
for r, cod, v in rows:
    m = re.search(rf'<row r="{r}"[^>]*>(.*?)</row>', sheet, re.S)
    styles = dict(re.findall(r'<c r="([A-Z]+)\d+"(?: s="(\d+)")?', m.group(1)))
    cells = {1: SET, **{col[k]: val for k, val in v.items()}}
    body = ''.join(cell_xml(f'{get_column_letter(c)}{r}', cells[c] if c in cells else None, styles.get(get_column_letter(c)))
                   if c in cells else f'<c r="{get_column_letter(c)}{r}" s="{styles[get_column_letter(c)]}"/>'
                   for c in sorted(set(cells) | {openpyxl.utils.column_index_from_string(L) for L, st in styles.items() if st}))
    open_tag = re.match(r'<row r="\d+"[^>]*>', m.group(0)).group(0)
    sheet = sheet[:m.start()] + open_tag + body + '</row>' + sheet[m.end():]

os.makedirs('altex-import', exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = sheet.encode('utf8') if item.filename == 'xl/worksheets/sheet1.xml' else zin.read(item.filename)
        zout.writestr(item, data)

# control: fișierul rezultat se redeschide și se compară cu valorile scrise
chk = openpyxl.load_workbook(OUT, keep_vba=True)['Creare produse']
for r, cod, v in rows:
    for k, val in v.items():
        got = chk.cell(r, col[k]).value
        assert str(got) == str(val), (cod, k, got, val)
print(f'{len(rows)} produse scrise în {OUT}; validări OK (liste, câmpuri obligatorii, EAN, recitire)')
