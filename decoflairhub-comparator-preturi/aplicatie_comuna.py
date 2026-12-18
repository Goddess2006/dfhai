"""Aplicația comună decoflairhub (exterior + interior, listare + comparator), versiune publică.

Unește data.json din aplicațiile de exterior și interior și scoate datele interne:
vânzări, categorii de marjă, avertismente de preț partener, note private-label/lanțuri.
Utilizare: python3 aplicatie_comuna.py <dir_exterior> <dir_interior> <dir_iesire>
"""
import json, re, shutil, sys
from pathlib import Path

EXT, INT, OUT = map(Path, sys.argv[1:4])
OFF = len(list((EXT / 'img').glob('p*.json')))  # pachetele de imagini ale interiorului vin după cele ale exteriorului
INTERN = re.compile(r'buc|v[aâ]nz|cerere|private-label|lan[țt]|brico|marj|cost|partener|prefix ad', re.I)


def curat_motiv(m):
    parti = [p.strip() for p in (m or '').split(';')]
    return '; '.join(p for p in parti if p and not INTERN.search(p))


def curat_item(it, zona):
    it['zona'] = zona
    it['fam'] = ('Exterior · ' if zona == 'ext' else 'Interior · ') + it['fam']
    it['vanz'] = 0
    it['pl'] = 0
    it['marja'] = ''
    it['motiv'] = curat_motiv(it.get('motiv'))
    it['conf'] = [c for c in it.get('conf', []) if c.startswith('Pe Dedeman')]
    c = it.get('cmp')
    if c:
        c['fam'] = zona + ':' + c['fam']
        c.pop('marja_ok', None)
        c['rec'] = re.sub(r'\s*Atenție: ținta e sub prețul[^.]*\([^)]*\)\.?', '', c.get('rec', '')).strip()
        c['rec'] = re.sub(r'\s*Atenție:[^.]*partener[^.]*\.', '', c['rec']).strip()
    return it


e = json.load(open(EXT / 'data.json'))
i = json.load(open(INT / 'data.json'))
assert not ({x['k'] for x in e['items']} & {x['k'] for x in i['items']})

for it in i['items']:
    if it.get('pk') is not None:
        it['pk'] += OFF
for v in i['ext'].values():
    if v.get('pk') is not None:
        v['pk'] += OFF

FN_EXT = {'anc': 'Ancadramente', 'cor': 'Cornișe', 'sol': 'Solbancuri', 'col': 'Colțare'}
fn = {'ext:' + k: 'Ext · ' + v for k, v in FN_EXT.items()}
fn.update({'int:' + k: 'Int · ' + v for k, v in i['fn'].items()})

ded = [dict(x, fam='ext:' + x['fam']) for x in e['dedeman']] + [dict(x, fam='int:' + x['fam']) for x in i['dedeman']]
curbe = {'ext:' + k: v for k, v in e['curbe'].items()}
curbe.update({'int:' + k: v for k, v in i['curbe'].items()})

items = [curat_item(x, 'ext') for x in e['items']] + [curat_item(x, 'int') for x in i['items']]
# coduri cu C90 / CFC în coadă = set de colțuri pentru codul-mamă (NA102C90 → ancadramentul NA102, NS111CFC → solbancul NS111)
for it in items:
    for v in it['var']:
        m = re.match(r'^(.+?)(C90|CFC)$', re.sub(r'\s+', '', v['cod']).upper())
        if m:
            dim = re.search(r'(\d+)X(\d+)X(\d+)\s*$', v['nume'].upper())
            v['nume'] = 'Set colțuri %s pentru %s %s' % (v['cod'], 'ancadramentul' if m[2] == 'C90' else 'solbancul', m[1]) + (
                ', %s x %s x %s mm' % dim.groups() if dim else '')
data = {'generat': e['generat'], 'prefix': e['prefix'], 'fn': fn, 'coduri': i['coduri'], 'ext': i['ext'],
        'dedeman': ded, 'curbe': curbe, 'kituri': e['kituri'], 'items': items}

# descrierile SEO (seo/genereaza.py): legătura variantă -> fișă SEO după slug, apoi după cod
SEO = json.load(open(Path(__file__).parent / 'seo' / 'seo.json'))
pe_slug = {r['l']: r['i'] for r in SEO}
pe_cod = {}
for r in SEO:
    pe_cod.setdefault(r['c'], r['i'])
folosite = set()
for it in items:
    for v in it['var']:
        si = pe_slug.get(v.get('slug')) if v.get('slug') in pe_slug else pe_cod.get(v['cod'])
        if si is not None:
            v['si'] = si
            folosite.add(si)
    it['si'] = next((v['si'] for v in it['var'] if 'si' in v), pe_cod.get(it['cod']))
    if it['si'] is not None:
        folosite.add(it['si'])
for j in list(folosite):  # și produsele spre care trimit legăturile
    folosite |= set(SEO[j]["rel"] + SEO[j]["ad"] + SEO[j]["sc"])
seo = [r if r['i'] in folosite else None for r in SEO]

# catalogul de coduri pentru funcția „Vânzări”: cod normalizat -> [categorie, nume, preț site cu TVA, url]
# (doar date publice de pe decoflair.ro și din descrieri; vânzările se încarcă separat, în browser)
FAMCAT = {'cornisa': 'Interior · Cornișe', 'cornisa_led': 'Interior · Scafe și LED', 'profil_led': 'Interior · Scafe și LED',
          'plinta': 'Interior · Plinte', 'plinta_led': 'Interior · Plinte', 'brau': 'Interior · Brâuri', 'profil': 'Interior · Profile decorative',
          'bagheta': 'Interior · Baghete și chenare', 'set_coltar': 'Interior · Baghete și chenare', 'rozeta': 'Interior · Rozete',
          'panou': 'Interior · Panouri și ornamente 3D', 'riflaj': 'Interior · Panouri și ornamente 3D', 'accent': 'Interior · Panouri și ornamente 3D',
          'barna': 'Interior · Profile decorative', 'kit': 'Interior · Profile decorative',
          'ancadrament': 'Exterior · Ancadramente', 'arcada': 'Exterior · Ancadramente', 'solbanc': 'Exterior · Solbancuri',
          'cornisa_ext': 'Exterior · Cornișe', 'brau_ext': 'Exterior · Brâuri', 'termosistem': 'Exterior · Termosistem',
          'coltar_ext': 'Exterior · Colțare', 'cheie': 'Exterior · Chei de boltă și console', 'consola': 'Exterior · Chei de boltă și console',
          'coloana': 'Exterior · Coloane, pilaștri și ornamente', 'capitel': 'Exterior · Coloane, pilaștri și ornamente',
          'baza': 'Exterior · Coloane, pilaștri și ornamente', 'pilastru': 'Exterior · Coloane, pilaștri și ornamente',
          'panou_ext': 'Exterior · Coloane, pilaștri și ornamente', 'gard': 'Exterior · Capace gard', 'gard_coama': 'Exterior · Capace gard',
          'tapet': 'Tapet', 'mostra': 'Tapet', 'adeziv': 'Adezivi, finisaje și scule', 'scula': 'Adezivi, finisaje și scule'}
nc = lambda c: re.sub(r'\s+', ' ', str(c or '').upper().strip().rstrip('.')).strip()
cat = {}
for r in SEO:
    cat.setdefault(nc(r['c']), [FAMCAT.get(r['fam'], 'Altele'), re.sub(r'\s+', ' ', r['n']).strip(), None, ''])
import csv
EXPORT = Path(__file__).resolve().parent.parent / 'decoflair-export-migrare' / 'produse' / 'produse-complet.csv'
if EXPORT.exists():
    for r in csv.DictReader(open(EXPORT, encoding='utf-8-sig')):
        k = nc(r['cod_produs'])
        p = float(r['pret_special_cu_tva'] or 0) or float(r['pret_cu_tva'] or 0) or None
        x = cat.setdefault(k, [None, r['nume'].strip(), None, ''])
        if not x[0]:
            cp = r['categorie_cale'].lower()
            x[0] = 'Tapet' if cp.startswith('tapet') or 'tapet' in cp else 'Adezivi, finisaje și scule' if 'adez' in cp else (
                ('Exterior · ' if 'exterior' in cp else 'Interior · ') + r['categorie_cale'].split('>')[-1].strip()) if '>' in cp else 'Altele'
        x[2] = x[2] or (round(p, 2) if p else None)
for it in items:  # prețul și numele din listare au prioritate
    for v in it['var'] or [{'cod': it['cod'], 'nume': it['nume'], 'pret': it['pret']}]:
        x = cat.setdefault(nc(v['cod']), [None, v['nume'], None, ''])
        x[0] = x[0] or ('Exterior · ' + it['fam'].split(' · ')[-1] if it['zona'] == 'ext' else 'Interior · ' + it['fam'].split(' · ')[-1])
        x[2] = v.get('pret') or x[2]
        x[3] = v.get('slug', '') or x[3]
data['cat'] = cat
# centralizatorul de matrițe (matrite/sectiuni.json, din matrite/importa.py): dimensiunile și desenul secțiunii intră acolo
# unde produsul nu are dimensiuni sau poze; codurile din centralizator care lipsesc din aplicație intră ca poziții noi.
# Prețul lor vine din grila pe dimensiuni (vederea Niveluri), ca la orice produs nou fără preț.
MAT = Path(__file__).resolve().parent / 'matrite' / 'sectiuni.json'
PKM = len(list((EXT / 'img').glob('p*.json'))) + len(list((INT / 'img').glob('p*.json')))
mat_pack, mat_log = {}, {'dim': [], 'img': [], 'nou': []}
if MAT.exists():
    mat = json.load(open(MAT))
    mk = lambda c: re.sub(r'^SIDDINGPANEL', 'SIDDING', re.sub(r'\s+', '', str(c or '')).upper())
    fnum = lambda x: str(int(x)) if float(x).is_integer() else str(x).replace('.', ',')

    def mat_of(it):
        for c in [it['cod']] + [v['cod'] for v in it['var']]:
            for k in (mk(c), mk(re.sub(r'(?i)[-\s]*\d+\s*cm.*$', '', c))):
                if k in mat:
                    return k, mat[k]
        return None, None

    def mat_img(k, me, it):
        f = 'MATRITE/' + re.sub(r'[^A-Z0-9_-]', '_', k) + '.png'
        mat_pack[f] = me['img']
        it['img'] = [{'f': f, 't': 'sectiune'}]
        it['pk'] = PKM

    seen = set()
    for it in items:
        if it['zona'] != 'ext':
            continue
        k, me = mat_of(it)
        if not me:
            continue
        seen.add(k)
        if not it.get('dim') and me.get('w'):
            it['dim'] = f"{fnum(me['w'])} x {fnum(me['d'])} mm L = {me.get('L') or 2000} mm"
            it['mat'] = 1
            mat_log['dim'].append(it['cod'])
        if not it.get('img') and me.get('img'):
            mat_img(k, me, it)
            mat_log['img'].append(it['cod'])
    FAMP = [(r'^(NA|REMA)\d', 'Exterior · Ancadramente', 'Ancadrament decorativ fereastră'), (r'^(NS|REFA)\d', 'Exterior · Solbancuri', 'Solbanc decorativ'),
            (r'^NC\d', 'Exterior · Cornișe', 'Cornișă decorativă exterior'), (r'^NP\d', 'Exterior · Panouri / plăci', 'Panou decorativ exterior'),
            (r'^ST\d', 'Exterior · Capace gard', 'Capac gard'), (r'^NCO\d', 'Exterior · Coloane', 'Coloană decorativă')]
    known = {mk(c) for it in items for c in [it['cod']] + [v['cod'] for v in it['var']]}
    for k, me in mat.items():
        fam = next(((f, n) for rx, f, n in FAMP if re.match(rx, k)), None)
        if k in known or k in seen or not fam or me.get('alias_din') or not (me.get('w') or me.get('img')):
            continue  # codurile lanțurilor (H*, BD*) și aliasurile nu intră
        dimt = f"{fnum(me['w'])} x {fnum(me['d'])} mm L = {me.get('L') or 2000} mm" if me.get('w') else ''
        nm = f"{fam[1]} {me['cod']}" + (f" {fnum(me['w'])}X{fnum(me['d'])}X{me.get('L') or 2000}" if me.get('w') else '')
        it = {'k': me['cod'], 'cod': me['cod'], 'nume': nm, 'fam': fam[0], 'zona': 'ext', 'niv': 'C', 'img': [], 'pk': None, 'dim': dimt,
              'pret': None, 'vanz': 0, 'pl': 0, 'marja': '', 'motiv': 'Cod nou din centralizatorul de matrițe' + (f" (matrița {me['matrita']})" if me.get('matrita') else ''),
              'conf': [], 'kit': [], 'cmp': None, 'si': None, 'ved': '', 'mat': 1, 'nou_mat': 1,
              'var': [{'cod': me['cod'], 'nume': nm, 'pret': None, 'pspec': None, 'atr': [], 'cat': '', 'desc': '', 'md': '', 'mt': '', 'ean': '', 'gr': '',
                       'img': '', 'imp': [], 'si': None, 'sim': [], 'slug': '', 'stoc': '', 'url': ''}]}
        if me.get('img'):
            mat_img(k, me, it)
        items.append(it)
        cat.setdefault(nc(me['cod']), [fam[0], nm, None, ''])
        mat_log['nou'].append(me['cod'])
# pozele preluate de pe sursele de date (decoflair.ro / nmcromania.ro) pentru produsele fără nicio imagine: poze-surse/, din poze_surse.py
PS = Path(__file__).resolve().parent / 'poze-surse'
if (PS / 'surse.csv').exists():
    import base64, csv
    by, ps_log = {}, []
    for r in csv.DictReader(open(PS / 'surse.csv')):
        by.setdefault(r['cod'], []).append(r['fisier'])
    for it in items:
        if it.get('img') or it['cod'] not in by:
            continue
        im = []
        for fis in by[it['cod']]:
            fp = PS / fis
            if not fp.exists():
                continue
            f = 'SURSE/' + fis
            mat_pack[f] = 'data:image/jpeg;base64,' + base64.b64encode(fp.read_bytes()).decode()
            im.append({'f': f, 't': 'sectiune' if 'sectiune' in fis else 'produs' if not im else 'aplicare'})
        if im:
            it['img'], it['pk'] = im, PKM
            ps_log.append(it['cod'])
    print('poze din surse (decoflair.ro / nmcromania.ro):', ', '.join(ps_log) or '—')
# grila de prețuri fixată (praguri, prețuri pe nivel, colecția specială, best seller / vedetă), scoasă din versiunea cu vânzări;
# fără volume. Stă în date-interne/ (ignorat de git), ca prețurile și statusurile să fie aceleași și fără vânzări încărcate.
GRILA = Path(__file__).resolve().parent / 'date-interne' / 'niveluri-grila.json'
if GRILA.exists():
    data['grila'] = json.load(open(GRILA))
s = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
for w in ('"marja_ok"', 'partener', 'cerere dovedita', 'private-label', 'Brico Depot', 'costul'):
    assert w not in s, w
assert all(x['vanz'] == 0 and x['marja'] == '' for x in items)

OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'img').mkdir(exist_ok=True)
(OUT / 'data.json').write_text(s)
(OUT / 'seo.json').write_text(json.dumps(seo, ensure_ascii=False, separators=(',', ':')))
chei = set()
for src, off in ((EXT, 0), (INT, OFF)):
    for p in sorted((src / 'img').glob('p*.json')):
        n = int(p.stem[1:]) + off
        o = json.load(open(p))
        dup = chei & set(o)
        assert not dup, list(dup)[:5]
        chei |= set(o)
        shutil.copy(p, OUT / 'img' / f'p{n}.json')
if mat_pack:  # pachetul cu desenele secțiunilor din centralizator, după pachetele exteriorului și interiorului
    (OUT / 'img' / f'p{PKM}.json').write_text(json.dumps(mat_pack, separators=(',', ':')))
    print(f"matrițe: {len(mat_log['dim'])} dimensiuni, {len(mat_log['img'])} secțiuni adăugate; poziții noi: {', '.join(mat_log['nou']) or '—'}")
shutil.copy(Path(__file__).parent / 'aplicatie-comuna' / 'index.html', OUT / 'index.html')
shutil.copy(Path(__file__).parent / 'aplicatie-comuna' / 'decizie.js', OUT / 'decizie.js')  # foaia de decizie; datele ei vin din decizie-listare/genereaza.py
print('seo', len(folosite), 'fișe,', sum(1 for it in items if it['si'] is not None), 'produse cu descriere;', 'items', len(items), 'ext', len(e['items']), 'int', len(i['items']), 'ded', len(ded), 'imagini', len(chei))
