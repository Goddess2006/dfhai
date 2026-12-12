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
shutil.copy(Path(__file__).parent / 'aplicatie-comuna' / 'index.html', OUT / 'index.html')
print('seo', len(folosite), 'fișe,', sum(1 for it in items if it['si'] is not None), 'produse cu descriere;', 'items', len(items), 'ext', len(e['items']), 'int', len(i['items']), 'ded', len(ded), 'imagini', len(chei))
