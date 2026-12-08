# -*- coding: utf-8 -*-
"""Generează pachetul de listare Altex Marketplace pentru 24 de produse NMC.
Rulare: python3 build.py
Intrări: continut.py (texte), tools/sursa-nmcromania.json (date nmcromania.ro, 08.12.2026),
         tools/cache/ (imagini originale; se descarcă din nou dacă lipsesc).
Ieșiri:  Listare-Altex-NMC.xlsx, descrieri/<SKU>.html, imagini/<SKU>/, previzualizare.html"""
import json, os, re, io, html, itertools, urllib.request, urllib.parse
from PIL import Image
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from continut import P, RUBRICI, RUBRICA_REZERVA

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
DATA = 'tools/sursa-nmcromania.json'
SRC = {d['model']: d for d in json.load(open(DATA, encoding='utf8'))}
DATA_EXTRAS = '08.12.2026'
TVA = 21
LIVRARE_ZILE = 3          # termen de expediere propus; ajustați după logistica reală
GARANTIE = 24             # luni, garanția legală de conformitate

def num(x): return float(str(x).replace(',', ''))
def attr(d, *keys):
    for a, v in d['attr']:
        for k in keys:
            if a.endswith(k): return v
    return ''

MATERIAL = {}
for p in P:
    d = SRC[p['cod']]
    m = attr(d, 'Material / Suport', 'Material')
    m = {'Polimer-dur': 'Polimer dur (HDPS)', 'Polimer dur grafitat': 'Polimer dur grafitat (HDPS)',
         'Polimer-dur (HDPS)': 'Polimer dur (HDPS)', 'Polistiren': 'Polistiren extrudat'}.get(m, m)
    if not m:
        m = 'Poliuretan' if p['cod'].startswith('Z') or 'Flex' in p['cod'] or 'FLEX' in p['cod'] else 'Polimer dur (HDPS)'
    MATERIAL[p['cod']] = m

GAMA = {'WALLSTYL®': 'Wallstyl', 'ARSTYL®': 'Arstyl', 'NOMASTYL®': 'Nomastyl'}

def dims(d):
    L = attr(d, 'Lungime (mm)'); W = attr(d, 'Lățime (mm)') or attr(d, 'Grosime (mm)'); H = attr(d, 'Înălțime (mm)')
    return L, W, H

def specs(p, d):
    L, W, H = dims(d)
    set4 = p['rub'] == 'coltare'
    rows = [
        ('Cod produs', p['cod'] if p['cod'] != 'WD2FLEX' else 'WD2 Flex'),
        ('Brand', 'NMC (Noël & Marquet), Belgia'),
        ('Gamă', GAMA.get(d['line'], d['line'])),
        ('Tip produs', p['tip']),
        ('Material', MATERIAL[p['cod']]),
        ('Culoare', 'Alb mat'),
        ('Finisaj', 'Preamorsat din fabrică, gata de vopsit'),
    ]
    if set4:
        rows += [('Dimensiuni colțar', f'{L} x {W} mm'), ('Conținut', '4 colțare (set)'), ('Compatibil cu', 'Brâu Arstyl Z10 (38 x 18 mm)')]
    else:
        rows += [('Înălțime (pe perete)', f'{H} mm'), ('Lățime / grosime (proiecție)', f'{W} mm'), ('Lungime bară', f'{L} mm (2 m)'),
                 ('Unitate de vânzare', '1 bară')]
    rows += [
        ('Aplicare', 'Interior'),
        ('Rezistență', 'Umiditate, șocuri' + ('' if set4 else ', UV')),
        ('Montaj', 'Lipire cu Adefix; îmbinări cu Adefix Plus; chituire cu Adefix'),
        ('Vopsire', 'Vopsea pe bază de apă (acrilică), fără solvenți'),
        ('Cod EAN', d['ean']),
    ]
    return rows

def body_full(p, d):
    lis = ''.join(f'<li><strong>{html.escape(a)}:</strong> {html.escape(v)}</li>' for a, v in specs(p, d))
    return p['body'].strip() + f'\n<h3>Specificații tehnice</h3>\n<ul>{lis}</ul>'

def meta_title(p):
    t = re.sub(r',\s*(vopsibil[ăa]?|alb[ăa]?)$', '', p['titlu'])
    t = re.sub(r'\s*NMC\s*', ' NMC ', t)
    return (t[:57].rsplit(' ', 1)[0] + '…') if len(t) > 60 else t
def meta_desc(p):
    s = p['scurt']
    return s if len(s) <= 158 else s[:155].rsplit(' ', 1)[0] + '…'

# ---------------------------------------------------------------- imagini
def fetch(url, dest):
    u = urllib.parse.quote(html.unescape(url), safe=':/%')
    b = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
    open(dest, 'wb').write(b)

def images(p, d):
    out = []; os.makedirs(f'imagini/{p["cod"]}', exist_ok=True)
    for i, o in enumerate(d['orig']):
        f = o['file']
        if not os.path.exists(f): fetch(o['url'], f)
        im = Image.open(f)
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[3]); im = bg
        else: im = im.convert('RGB')
        if i == 0:   # imaginea principală: pătrat 1500 px, fundal alb, produsul centrat
            S = 1500; im.thumbnail((S, S), Image.LANCZOS)
            if im.size[0] < S and im.size[1] < S:
                k = S / max(im.size); im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
            can = Image.new('RGB', (S, S), 'white'); can.paste(im, ((S - im.size[0]) // 2, (S - im.size[1]) // 2)); im = can
        else:
            im.thumbnail((2000, 2000), Image.LANCZOS)
            if max(im.size) < 1000:
                k = 1000 / max(im.size); im = im.resize((round(im.size[0] * k), round(im.size[1] * k)), Image.LANCZOS)
        dest = f'imagini/{p["cod"]}/NMC-{p["cod"]}-{i + 1}.jpg'
        im.save(dest, 'JPEG', quality=88, optimize=True, progressive=True)
        out.append({'fisier': dest, 'px': f'{im.size[0]}x{im.size[1]}', 'sursa': o['url'], 'sursa_px': '%dx%d' % tuple(o['size'])})
    return out

# ---------------------------------------------------------------- unicitate
def shingles(t, n=5):
    w = re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', t).lower())
    return {' '.join(w[i:i + n]) for i in range(len(w) - n + 1)}
def jac(a, b): return len(a & b) / max(1, len(a | b))

# ---------------------------------------------------------------- build
rows = []
for p in P:
    d = SRC[p['cod']]
    L, W, H = dims(d)
    imgs = images(p, d)
    os.makedirs('descrieri', exist_ok=True)
    full = body_full(p, d)
    open(f'descrieri/{p["cod"]}.html', 'w', encoding='utf8').write(full + '\n')
    price = num(d['price'])
    set4 = p['rub'] == 'coltare'
    colet = (f'{int(L) + 20} x {int(W) + 20} x {int(H) + 20} mm (estimare; de măsurat)' if not set4
             else 'de măsurat (cutie set 4 colțare)')
    rows.append({
        'SKU vânzător': f'NMC-{p["cod"].upper().replace(" ", "")}',
        'Cod producător (MPN)': p['cod'] if p['cod'] != 'WD2FLEX' else 'WD2 Flex',
        'EAN': d['ean'],
        'Rubrica Altex propusă': RUBRICI[p['rub']],
        'Rubrica de rezervă': RUBRICA_REZERVA,
        'Titlu produs': p['titlu'],
        'Brand': 'NMC',
        'Producător': 'Noël & Marquet (NMC), Belgia',
        'Gamă / colecție': GAMA.get(d['line'], d['line']),
        'Tip produs': p['tip'],
        'Descriere scurtă': p['scurt'],
        'Descriere completă (HTML)': full,
        'Material': MATERIAL[p['cod']],
        'Culoare': 'Alb',
        'Finisaj': 'Preamorsat, vopsibil',
        'Înălțime (mm)': int(H) if H else '',
        'Lățime / grosime (mm)': int(W) if W else '',
        'Lungime (mm)': int(L) if L else '',
        'Unitate de vânzare': 'set 4 buc.' if set4 else 'bucată (bară 2 m)',
        'Bucăți în ofertă': 4 if set4 else 1,
        'Utilizare': 'Interior: rezidențial, birouri, HoReCa',
        'Montaj': 'Lipire: Adefix; îmbinare: Adefix Plus; chituire: Adefix',
        'Vopsire': 'Vopsea pe bază de apă, fără solvenți',
        'Conținut pachet': ('4 colțare decorative' if set4 else '1 bară de 2 m') + '; adezivul nu este inclus',
        'Garanție (luni)': GARANTIE,
        'Preț vânzare cu TVA (lei)': price,
        'Preț fără TVA (lei)': num(d['notax']),
        'Cotă TVA (%)': TVA,
        'Preț recomandat nmcromania.ro (lei)': price,
        'Stoc NMC la extragere': int(num(d['stock'])) if d['stock'] else '',
        'Termen expediere (zile lucrătoare)': LIVRARE_ZILE,
        'Stare': 'Nou',
        'Greutate colet (kg)': 'DE COMPLETAT',
        'Dimensiuni colet': colet,
        'Imagine principală': imgs[0]['fisier'],
        **{f'Imagine {i + 2}': imgs[i + 1]['fisier'] if i + 1 < len(imgs) else '' for i in range(5)},
        'URL imagine principală (sursă)': imgs[0]['sursa'],
        'Cuvinte cheie': ', '.join(p['kw']),
        'Meta title': meta_title(p),
        'Meta description': meta_desc(p),
        'Pagina sursă nmcromania.ro': 'https://www.nmcromania.ro/' + d['slug'],
        '_imgs': imgs, '_p': p, '_d': d,
    })

# unicitate: între descrieri și față de textul de pe nmcromania.ro
sh = {r['SKU vânzător']: shingles(r['_p']['body']) for r in rows}
maxpair = max(((jac(sh[a], sh[b]), a, b) for a, b in itertools.combinations(sh, 2)))
for r in rows:
    r['Suprapunere max. cu alt produs (%)'] = round(100 * max(jac(sh[r['SKU vânzător']], sh[o]) for o in sh if o != r['SKU vânzător']), 1)
    r['Suprapunere cu textul nmcromania.ro (%)'] = round(100 * jac(sh[r['SKU vânzător']], shingles(r['_d']['desc'])), 1)
    r['Cuvinte descriere'] = len(re.findall(r'\w+', re.sub(r'<[^>]+>', ' ', r['Descriere completă (HTML)'])))
    r['Caractere titlu'] = len(r['Titlu produs'])

# ---------------------------------------------------------------- XLSX
HEAD = PatternFill('solid', fgColor='1F4D3A'); HF = Font(bold=True, color='FFFFFF')
TODO = PatternFill('solid', fgColor='FFF2CC'); thin = Side(style='thin', color='CCCCCC')
def sheet(ws, cols, data, widths=None):
    ws.append(cols)
    for c in ws[1]: c.fill = HEAD; c.font = HF; c.alignment = Alignment(wrap_text=True, vertical='center')
    for r in data:
        ws.append([r.get(c, '') for c in cols])
    for i, c in enumerate(cols, 1):
        w = (widths or {}).get(c, min(60, max(12, len(c) + 2)))
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top'); c.border = Border(bottom=thin)
            if c.value == 'DE COMPLETAT' or (isinstance(c.value, str) and 'de măsurat' in c.value): c.fill = TODO
            if cols[c.column - 1] == 'EAN': c.number_format = '@'; c.value = str(c.value)
    ws.freeze_panes = 'C2'; ws.auto_filter.ref = ws.dimensions
    ws.row_dimensions[1].height = 32

wb = Workbook()
ws = wb.active; ws.title = 'Instrucțiuni'
info = [
    ['PACHET DE LISTARE ALTEX MARKETPLACE: 24 de produse NMC (profile decorative de interior)'],
    [f'Date extrase de pe nmcromania.ro la {DATA_EXTRAS}: titlu, cod, EAN, dimensiuni, material, preț cu/fără TVA, stoc, imagini.'],
    [''],
    ['FOI'],
    ['Listare produse: o linie pe produs, cu toate câmpurile de catalog (rubrică, titlu, descrieri, atribute, imagini, SEO).'],
    ['Oferte: SKU, EAN, preț, stoc, termen expediere și garanție (de încărcat după aprobarea produselor).'],
    ['Rubrici: maparea rubricilor propuse și produsele din fiecare.'],
    ['Imagini: fișierele pregătite pentru încărcare, cu rezoluția și sursa fiecăreia.'],
    ['Control calitate: lungimea titlurilor, numărul de cuvinte și unicitatea descrierilor.'],
    [''],
    ['PAȘI'],
    ['1. În contul de vânzător Altex, descarcă șablonul de import pentru rubrica aleasă (profile decorative / finisaje interioare).'],
    ['2. Copiază coloanele din „Listare produse” în coloanele cu același sens din șablon. EAN-ul se lipește ca TEXT (13 cifre), nu ca număr.'],
    ['3. Dacă rubrica propusă nu există exact, alege cea mai apropiată sau „Rubrica de rezervă” ori cere managerului de cont Altex să o creeze.'],
    ['4. Descrierea completă e HTML simplu (h2, h3, p, ul, li, strong, em). Dacă șablonul nu acceptă HTML, folosește textul din previzualizare.html.'],
    ['5. Imaginile sunt în folderul imagini/<COD>/. Prima imagine e pătrată, 1500 x 1500 px, cu fundal alb. Încarcă-le în ordine.'],
    ['6. Completează celulele marcate cu galben: greutatea și dimensiunile reale ale coletului (bară de 2 m = colet lung, verifică tariful curierului).'],
    ['7. Prețul inițial = prețul de pe nmcromania.ro. Ajustează-l după comisionul Altex și costul de transport înainte de publicare.'],
    ['8. Stocul NMC e informativ; în ofertă pune stocul pe care îl poți livra efectiv.'],
    [''],
    ['ATENȚIE'],
    ['Taxonomia Altex Marketplace nu e publică: rubricile sunt propuneri și trebuie confirmate în portal.'],
    ['Brand: „NMC”, cu producătorul Noël & Marquet. Dacă Altex are deja brandul sub alt nume (ex. „NMC” / „Noel Marquet”), alege-l din listă.'],
    ['WD2 Flex avea stoc 1 la extragere; Z13 Flex avea stoc 24. Verifică disponibilitatea înainte de activare.'],
    ['Z101 și Z103 se vând ca set de 4 colțare; barele Z10 se vând separat.'],
    ['Z101: nmcromania.ro și un alt magazin indică 200 x 200 mm, dar desenul tehnic (imaginea 2) arată cota 232 mm. Confirmă la NMC înainte de publicare.'],
]
for r in info: ws.append(r)
ws.column_dimensions['A'].width = 150
for r in (1, 4, 11, 21): ws.cell(r, 1).font = Font(bold=True, size=12 if r > 1 else 14, color='1F4D3A')

cols = [c for c in rows[0] if not c.startswith('_') and c not in ('Suprapunere max. cu alt produs (%)', 'Suprapunere cu textul nmcromania.ro (%)', 'Cuvinte descriere', 'Caractere titlu')]
W = {'Titlu produs': 55, 'Descriere scurtă': 50, 'Descriere completă (HTML)': 80, 'Rubrica Altex propusă': 45, 'Rubrica de rezervă': 35,
     'Cuvinte cheie': 45, 'Meta description': 45, 'Meta title': 40, 'EAN': 16, 'SKU vânzător': 16, 'Pagina sursă nmcromania.ro': 45,
     'URL imagine principală (sursă)': 45, 'Dimensiuni colet': 30}
sheet(wb.create_sheet('Listare produse'), cols, rows, W)
for row in wb['Listare produse'].iter_rows(min_row=2): wb['Listare produse'].row_dimensions[row[0].row].height = 90

oc = ['SKU vânzător', 'EAN', 'Cod producător (MPN)', 'Titlu produs', 'Stare', 'Preț vânzare cu TVA (lei)', 'Preț fără TVA (lei)', 'Cotă TVA (%)',
      'Stoc NMC la extragere', 'Termen expediere (zile lucrătoare)', 'Garanție (luni)', 'Unitate de vânzare', 'Greutate colet (kg)', 'Dimensiuni colet']
sheet(wb.create_sheet('Oferte'), oc, rows, {'Titlu produs': 55, 'Dimensiuni colet': 34, 'EAN': 16})

rb = []
for k, v in RUBRICI.items():
    rb.append({'Subrubrica propusă': v, 'Produse': ', '.join(r['Cod producător (MPN)'] for r in rows if r['_p']['rub'] == k),
               'Număr produse': sum(r['_p']['rub'] == k for r in rows), 'Rubrica de rezervă': RUBRICA_REZERVA})
sheet(wb.create_sheet('Rubrici'), ['Subrubrica propusă', 'Număr produse', 'Produse', 'Rubrica de rezervă'], rb,
      {'Subrubrica propusă': 80, 'Produse': 60, 'Rubrica de rezervă': 60})

im = [{'SKU vânzător': r['SKU vânzător'], 'Ordine': i + 1, 'Fișier': x['fisier'], 'Rezoluție': x['px'], 'Rol': 'Principală (fundal alb)' if i == 0 else 'Secundară / ambient',
       'Sursă': x['sursa'], 'Rezoluție sursă': x['sursa_px']} for r in rows for i, x in enumerate(r['_imgs'])]
sheet(wb.create_sheet('Imagini'), ['SKU vânzător', 'Ordine', 'Fișier', 'Rezoluție', 'Rol', 'Rezoluție sursă', 'Sursă'], im, {'Fișier': 40, 'Sursă': 80})

qc = ['SKU vânzător', 'Titlu produs', 'Caractere titlu', 'Cuvinte descriere', 'Suprapunere max. cu alt produs (%)', 'Suprapunere cu textul nmcromania.ro (%)', 'Meta title', 'Meta description']
sheet(wb.create_sheet('Control calitate'), qc, rows, {'Titlu produs': 60, 'Meta title': 45, 'Meta description': 60})
wb.save('Listare-Altex-NMC.xlsx')

# ---------------------------------------------------------------- previzualizare
cards = []
for r in rows:
    p = r['_p']
    gal = ''.join(f'<img src="{x["fisier"]}" alt="{html.escape(p["titlu"])} imagine {i + 1}" loading="lazy">' for i, x in enumerate(r['_imgs']))
    cards.append(f'''<article id="{r['SKU vânzător']}">
<div class="gal">{gal}</div>
<p class="path">{html.escape(r['Rubrica Altex propusă'])}</p>
<h1>{html.escape(p['titlu'])}</h1>
<p class="meta">SKU {r['SKU vânzător']} · EAN {r['EAN']} · {r['Preț vânzare cu TVA (lei)']:.2f} lei cu TVA · stoc NMC {r['Stoc NMC la extragere']} · {r['Cuvinte descriere']} cuvinte · suprapunere max. {r['Suprapunere max. cu alt produs (%)']}%</p>
<p class="short">{html.escape(p['scurt'])}</p>
<div class="desc">{r['Descriere completă (HTML)']}</div>
<p class="seo"><b>Meta title:</b> {html.escape(r['Meta title'])}<br><b>Meta description:</b> {html.escape(r['Meta description'])}<br><b>Cuvinte cheie:</b> {html.escape(r['Cuvinte cheie'])}</p>
</article>''')
toc = ''.join(f'<a href="#{r["SKU vânzător"]}">{r["Cod producător (MPN)"]}</a>' for r in rows)
open('previzualizare.html', 'w', encoding='utf8').write(f'''<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Previzualizare listare Altex: NMC</title>
<style>body{{font:16px/1.55 system-ui,sans-serif;margin:0;background:#f4f4f2;color:#222}}nav{{position:sticky;top:0;background:#1f4d3a;padding:10px;display:flex;flex-wrap:wrap;gap:6px;z-index:2}}
nav a{{color:#fff;text-decoration:none;font-size:13px;padding:3px 8px;border:1px solid #ffffff55;border-radius:4px}}main{{max-width:960px;margin:auto;padding:16px}}
article{{background:#fff;margin:18px 0;padding:22px;border-radius:8px;box-shadow:0 1px 3px #0002}}.gal{{display:flex;gap:8px;overflow-x:auto}}.gal img{{height:180px;border:1px solid #eee;border-radius:4px}}
.path{{font-size:12px;color:#777;margin:12px 0 0}}h1{{font-size:22px;margin:4px 0}}.meta{{font-size:13px;color:#1f4d3a}}.short{{font-weight:600}}.seo{{font-size:13px;background:#f6f8f6;padding:10px;border-radius:6px}}
.desc h2{{font-size:19px}}.desc h3{{font-size:16px;margin-bottom:4px}}</style></head><body><nav>{toc}</nav><main>
<p>Pachet de listare Altex Marketplace: {len(rows)} produse NMC. Date nmcromania.ro, {DATA_EXTRAS}. Cea mai mare suprapunere între două descrieri: {maxpair[0] * 100:.1f}% ({maxpair[1]} / {maxpair[2]}).</p>
{''.join(cards)}</main></body></html>''')
print(f'{len(rows)} produse · {len(im)} imagini · suprapunere max {maxpair[0]*100:.1f}% {maxpair[1:]}')
for r in rows: print(r['SKU vânzător'], r['Caractere titlu'], r['Cuvinte descriere'], r['Suprapunere max. cu alt produs (%)'], r['Suprapunere cu textul nmcromania.ro (%)'], r['Material'], r['Înălțime (mm)'], r['Lățime / grosime (mm)'])
