"""Conținut SEO / GEO / AIO pentru fiecare produs Deco&Flair Hub (catalogul decoflair.ro + produsele NMC), folosit de aplicația comună de listare.

Ieșire:
  seo/seo.json             tot conținutul, cu marcaje (⟦i⟧ cod, ⟪i⟫ cod în slug, {B} adresa magazinului)
  seo/descrieri-seo.csv    export gata de import, coduri fără prefix
  aplicatie_comuna.py ia seo.json și îl pune lângă aplicația comună de listare

Surse: catalog-decoflair.json + catalog.json (calculator), exportul decoflair.ro (atribute),
noel-marquet.net (produse-noel-marquet.json: dimensiuni, avantaje, aplicare), Semrush (cuvinte-cheie.json),
codurile DF din propunerea de listare. Textele sunt construite din fapte verificabile; nu inventăm consumuri,
termene sau certificări pe care producătorul nu le declară.
Rulare: python3 nmc-calculator-oferta/seo/genereaza.py
"""
import csv, gzip, hashlib, html, json, math, os, re, unicodedata

D = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(D, '..', '..'))  # depozitul
CALC = os.path.join(ROOT, 'nmc-calculator-oferta')
EXPORT = os.path.join(ROOT, 'decoflair-export-migrare', 'produse', 'produse-complet.csv')
NM = os.path.join(ROOT, 'noel-marquet')
LISTARE = os.path.join(ROOT, 'decoflairhub-comparator-preturi', 'propunere-listare', 'listare-decoflairhub.csv')
KW = json.load(open(os.path.join(D, 'cuvinte-cheie.json')))
VANZATOR = 'Deco&Flair Hub'
SEL_EXT = os.path.join(ROOT, 'decoflairhub-selectie-exterior', 'selectie', 'selectie-exterior.csv')
SEL_NUME = {'Ancadramente': 'Ancadrament decorativ fereastra %s', 'Cornișe': 'Cornisa decorativa exterior %s',
            'Solbancuri': 'Solbanc decorativ fereastra %s', 'Capace gard': 'Capac stalp gard %s', 'Chei de boltă': 'Cheie de bolta fereastra %s',
            'Capiteluri pilastru': 'Capiteliu pilastru %s', 'Console / decor': 'Consola fereastra %s', 'Colțare / bosaje': 'Coltar exterior %s',
            'Ornamente 3D': 'Accent 3D %s', 'Ornamente': 'Accent 3D %s', 'Coloane': 'Coloana decorativa %s'}


# ---------------------------------------------------------------- utilitare
def ascii_(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '') if not unicodedata.combining(c))


def slug(s):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', ascii_(s).lower())).strip('-')


def low(s):
    return ascii_(s).lower()


def alege(cheie, variante):
    """aceeași variantă la fiecare rulare, variante diferite între produse"""
    return variante[int(hashlib.md5(cheie.encode()).hexdigest(), 16) % len(variante)]


def nr(x):
    """1.25 -> 1,25 ; 2.0 -> 2"""
    s = ('%.2f' % x).rstrip('0').rstrip('.')
    return s.replace('.', ',')


def esc(s):
    return html.escape(s, quote=False)


def normcod(s):
    s = ascii_(s).upper().replace('+', ' PLUS')
    return re.sub(r'[^A-Z0-9]', '', s)


# ---------------------------------------------------------------- date
DF = json.load(open(os.path.join(CALC, 'data', 'catalog-decoflair.json')))
NMC = json.load(open(os.path.join(CALC, 'data', 'catalog.json')))
EXP = list(csv.DictReader(open(EXPORT, encoding='utf-8-sig')))
EXP_NUME = {low(x['nume']).strip(): x for x in EXP}
EXP_COD = {}
for x in EXP:
    EXP_COD.setdefault(x['cod_produs'], x)
NMP = {p['url']: p for p in json.load(open(os.path.join(NM, 'produse-noel-marquet.json')))}
NM_COD = {}
for r in csv.DictReader(open(os.path.join(NM, 'potriviri.csv'), encoding='utf-8-sig')):
    if r['pagina'] in NMP:
        NM_COD.setdefault(r['cod'], NMP[r['pagina']])
CODURI_DF = {}
if os.path.exists(LISTARE):
    for r in csv.DictReader(open(LISTARE, encoding='utf-8-sig')):
        if r['cod_vechi'] and r['cod_nou']:
            CODURI_DF[r['cod_vechi']] = r['cod_nou']


def cod_df(c, acc):
    if acc:
        return c
    if c in CODURI_DF:
        return CODURI_DF[c]
    m = re.match(r'^N([A-Z]+)(\d+)(.*)$', c)
    if m:
        return 'DF' + m.group(1) + m.group(2) + m.group(3)
    m = re.match(r'^A\s*(\d+)(.*)$', c)
    if m:
        return 'DF3D' + m.group(1) + m.group(2)
    m = re.match(r'^([A-Za-z0-9]+)(\s+\d+(?:\.\d+)?)?$', c.strip())
    if m:
        return 'DF' + m.group(1).upper() + (m.group(2) or '')
    return 'DF' + re.sub(r'^-+|-+$', '', re.sub(r'[^A-Z0-9.]+', '-', c.upper()))


# ---------------------------------------------------------------- fapte pe branduri (verificate pe noel-marquet.net / fișe ADRo)
BRAND = {
    'Arstyl': dict(prod='Noël & Marquet', tara='Belgia', mat='poliuretan de înaltă densitate', matS='poliuretan',
                   fapt='materialul rezistă la impact și la umiditate, iar profilul vine preamorsat, gata de vopsit'),
    'Wallstyl': dict(prod='Noël & Marquet', tara='Belgia', mat='polimer dur HDPS (polistiren de înaltă densitate)', matS='polimer dur HDPS',
                     fapt='materialul rezistă la lovituri și la apă, iar profilul vine preamorsat, gata de vopsit'),
    'Nomastyl': dict(prod='Noël & Marquet', tara='Belgia', mat='polistiren ușor', matS='polistiren',
                     fapt='materialul este foarte ușor și rezistă la umiditate, iar profilul vine preamorsat'),
    'Domostyl': dict(prod='Noël & Marquet', tara='Belgia', mat='poliuretan pentru exterior, cu strat de armare alb, neted', matS='poliuretan exterior',
                     fapt='gama este gândită pentru fațade: ușoară, rezistentă la umiditate și la variațiile vremii, vopsibilă'),
    'ADRo': dict(prod='ADRo', tara='', mat='polistiren expandat (EPS) acoperit cu rășină și nisip cuarțos', matS='EPS cu rășină și cuarț',
                 fapt='stratul de rășină cu nisip cuarțos îl face rezistent la umiditate, UV și cicluri de îngheț-dezgheț'),
    'Dynamic': dict(prod='Dynamic', tara='', mat='polistiren', matS='polistiren', fapt='materialul este ușor, se taie și se montează simplu'),
}
TAPET = {
    'Thema': dict(prod='', fapt='colecția Thema reinterpretează motivele clasice într-o cheie contemporană'),
    'Roberto Cavalli': dict(prod='', fapt='colecție de tapet digital cu motive animalier, geometric și pop'),
    'Tip Panel ROBERTO CAVALLI': dict(prod='', fapt='panou de tapet digital, livrat în fâșii care formează un singur decor mare'),
    'Chromatic': dict(prod='Emiliana Parati (Italia)', fapt='vinil compact pe suport vlies, extralavabil'),
    'Carrara Best': dict(prod='Emiliana Parati (Italia), colecția Decori & Decori', fapt='efect de marmură de Carrara'),
    'Carrara': dict(prod='Emiliana Parati (Italia), colecția Decori & Decori', fapt='efect de marmură de Carrara'),
    "Tesori D'Oriente": dict(prod='Made in Italy', fapt='motive inspirate din arta țesutului de covoare orientale'),
    'Dolce&Gabbana TCW': dict(prod='', fapt='motive preluate din universul casei de modă Dolce & Gabbana'),
    'Gianfranco Ferré': dict(prod='', fapt='colecție semnată Gianfranco Ferré'),
}

# ---------------------------------------------------------------- familii de produs
# eticheta lungă (H1), scurtă (titlu SEO), gen (f/m), zonă, cuvinte-cheie, pagina-hub
FAM = {
    'cornisa': ('Cornișă decorativă tavan', 'Cornișă tavan', 'f', 'int', 'cornisa_int', 'cornise-decorative-tavan'),
    'cornisa_led': ('Cornișă tavan pentru bandă LED', 'Cornișă LED tavan', 'f', 'int', 'led', 'profile-banda-led'),
    'plinta': ('Plintă decorativă perete', 'Plintă decorativă', 'f', 'int', 'plinta', 'plinte-decorative'),
    'plinta_led': ('Plintă decorativă pentru bandă LED', 'Plintă LED', 'f', 'int', 'led', 'profile-banda-led'),
    'brau': ('Brâu decorativ perete', 'Brâu decorativ perete', 'm', 'int', 'bagheta', 'brauri-decorative-interior'),
    'profil': ('Profil decorativ perete', 'Profil decorativ', 'm', 'int', 'profil', 'profile-decorative-interior'),
    'profil_led': ('Profil decorativ pentru bandă LED', 'Profil LED', 'm', 'int', 'led', 'profile-banda-led'),
    'bagheta': ('Baghetă decorativă perete', 'Baghetă decorativă', 'f', 'int', 'bagheta', 'baghete-decorative'),
    'set_coltar': ('Set colțare decorative', 'Set colțare', 'm', 'int', 'bagheta', 'chenare-decorative-perete'),
    'rozeta': ('Rozetă decorativă tavan', 'Rozetă tavan', 'f', 'int', 'rozeta', 'rozete-decorative'),
    'panou': ('Panou decorativ 3D perete', 'Panou decorativ 3D', 'm', 'int', 'panou', 'panouri-decorative-3d'),
    'riflaj': ('Panou riflaj acustic perete', 'Riflaj acustic', 'm', 'int', 'panou', 'riflaje-acustice'),
    'accent': ('Ornament decorativ 3D perete', 'Ornament 3D perete', 'm', 'int', 'profil', 'ornamente-3d'),
    'barna': ('Bârnă decorativă imitație lemn', 'Bârnă decorativă', 'f', 'int', 'profil', 'profile-decorative-interior'),
    'kit': ('Kit amenajare interioară', 'Kit amenajare', 'm', 'int', 'profil', 'kituri-amenajare'),
    'ancadrament': ('Ancadrament decorativ fereastră exterior', 'Ancadrament fereastră', 'm', 'ext', 'ancadrament', 'ancadramente-exterior'),
    'solbanc': ('Solbanc decorativ fereastră exterior', 'Solbanc exterior', 'm', 'ext', 'solbanc', 'solbancuri-exterior'),
    'cornisa_ext': ('Cornișă decorativă fațadă exterior', 'Cornișă exterior', 'f', 'ext', 'cornisa_ext', 'cornise-exterior'),
    'brau_ext': ('Brâu decorativ fațadă exterior', 'Brâu fațadă', 'm', 'ext', 'brau_ext', 'brauri-decorative-exterior'),
    'termosistem': ('Termosistem decorativ fațadă', 'Termosistem fațadă', 'm', 'ext', 'termosistem', 'termosistem-decorativ'),
    'coltar_ext': ('Colțar decorativ fațadă exterior', 'Colțar fațadă', 'm', 'ext', 'ornament_ext', 'coltare-exterior'),
    'cheie': ('Cheie de boltă fereastră', 'Cheie de boltă', 'f', 'ext', 'ornament_ext', 'chei-de-bolta'),
    'consola': ('Consolă decorativă fereastră', 'Consolă fereastră', 'f', 'ext', 'ornament_ext', 'chei-de-bolta'),
    'arcada': ('Arcadă decorativă fereastră', 'Arcadă fereastră', 'f', 'ext', 'ancadrament', 'ancadramente-exterior'),
    'coloana': ('Coloană decorativă exterior', 'Coloană decorativă', 'f', 'ext', 'ornament_ext', 'coloane-decorative'),
    'capitel': ('Capitel decorativ', 'Capitel decorativ', 'm', 'ext', 'ornament_ext', 'capiteluri'),
    'baza': ('Bază coloană decorativă', 'Bază coloană', 'f', 'ext', 'ornament_ext', 'coloane-decorative'),
    'pilastru': ('Pilastru decorativ', 'Pilastru decorativ', 'm', 'ext', 'ornament_ext', 'pilastri-decorativi'),
    'gard': ('Capac stâlp gard', 'Capac stâlp gard', 'm', 'ext', 'gard', 'capace-gard'),
    'gard_coama': ('Capac de gard (coamă)', 'Capac de gard', 'm', 'ext', 'gard', 'capace-gard'),
    'tapet': ('Tapet', 'Tapet', 'm', 'tap', 'tapet', 'tapet'),
    'mostra': ('Mostră tapet', 'Mostră tapet', 'f', 'tap', 'tapet', 'tapet'),
    'adeziv': ('', '', 'm', 'acc', 'adeziv', 'adezivi-si-accesorii'),
    'scula': ('', '', 'f', 'acc', 'scule', 'adezivi-si-accesorii'),
}
LINIARE = ('cornisa', 'cornisa_led', 'plinta', 'plinta_led', 'brau', 'profil', 'profil_led', 'bagheta', 'ancadrament', 'solbanc',
           'cornisa_ext', 'brau_ext', 'termosistem', 'coltar_ext', 'gard_coama', 'barna')
AFIS = {'Tip Panel ROBERTO CAVALLI': 'Roberto Cavalli panou', 'Dolce&Gabbana TCW': 'Dolce & Gabbana'}


def proza(f):
    t = FAM[f][0].lower()
    for a_, b_ in ((' fereastră exterior', ' pentru fereastră, la exterior'), (' fațadă exterior', ' pentru fațadă'), (' tavan', ' pentru tavan'),
                   (' perete', ' pentru perete'), (' fațadă', ' pentru fațadă'), ('bandă led', 'bandă LED')):
        t = t.replace(a_, b_)
    return t


# ce se cumpără împreună (familii complementare, în ordinea relevanței)
COMPL = {
    'cornisa': ['plinta', 'brau', 'rozeta', 'cornisa_led'], 'cornisa_led': ['cornisa', 'plinta_led', 'plinta'],
    'plinta': ['cornisa', 'brau', 'plinta_led'], 'plinta_led': ['cornisa_led', 'plinta', 'profil_led'],
    'brau': ['cornisa', 'plinta', 'bagheta', 'set_coltar'], 'profil': ['cornisa', 'plinta', 'brau', 'panou'],
    'profil_led': ['cornisa_led', 'plinta_led'], 'bagheta': ['set_coltar', 'cornisa', 'plinta', 'brau'],
    'set_coltar': ['bagheta', 'brau', 'profil'], 'rozeta': ['cornisa', 'brau', 'cornisa_led'],
    'panou': ['plinta', 'profil', 'cornisa_led', 'riflaj'], 'riflaj': ['plinta_led', 'profil_led', 'panou'],
    'accent': ['panou', 'bagheta', 'profil'], 'barna': ['cornisa', 'panou'], 'kit': ['plinta', 'cornisa', 'profil'],
    'ancadrament': ['solbanc', 'cheie', 'brau_ext', 'cornisa_ext'], 'solbanc': ['ancadrament', 'consola', 'cheie'],
    'cornisa_ext': ['brau_ext', 'ancadrament', 'termosistem', 'coltar_ext'], 'brau_ext': ['cornisa_ext', 'ancadrament', 'solbanc'],
    'termosistem': ['coltar_ext', 'brau_ext', 'cornisa_ext'], 'coltar_ext': ['termosistem', 'brau_ext', 'cornisa_ext'],
    'cheie': ['ancadrament', 'arcada', 'solbanc'], 'consola': ['solbanc', 'ancadrament'], 'arcada': ['cheie', 'ancadrament'],
    'coloana': ['capitel', 'baza', 'pilastru'], 'capitel': ['coloana', 'pilastru', 'baza'], 'baza': ['coloana', 'capitel'],
    'pilastru': ['capitel', 'baza', 'cornisa_ext'], 'gard': ['gard_coama', 'gard'], 'gard_coama': ['gard'],
    'tapet': ['tapet', 'mostra', 'plinta', 'cornisa'], 'mostra': ['tapet'],
}


def familie(n, k, c):
    s = low(n)
    led = 'led' in s or k in ('Profil banda led',) or c.upper().startswith(('IL', 'FT2'))
    if s.startswith('mostra'): return 'mostra'
    if s.startswith('tapet'): return 'tapet'
    if re.match(r'(adeziv|rasina|amorsa|vopsea|adro-kit)', s): return 'adeziv'
    if re.match(r'(cutie|fierastrau)', s): return 'scula'
    if s.startswith('set coltar'): return 'set_coltar'
    if 'riflaj' in s: return 'riflaj'
    if s.startswith('panou'): return 'panou'
    if s.startswith('accent'): return 'accent'
    if s.startswith('rozeta'): return 'rozeta'
    if s.startswith('capac'): return 'gard_coama' if re.search(r'x\s*2000|capac de gard', s) else 'gard'
    if s.startswith('termosistem'): return 'termosistem'
    if s.startswith(('coltar', 'colțar')): return 'coltar_ext'
    if s.startswith('capitel'): return 'capitel'
    if s.startswith('baza'): return 'baza'
    if s.startswith('coloana'): return 'coloana'
    if s.startswith('pilastru'): return 'pilastru'
    if s.startswith('cheie'): return 'cheie'
    if s.startswith('consola'): return 'consola'
    if s.startswith('arcada'): return 'arcada'
    if s.startswith('barna'): return 'barna'
    if s.startswith('linea') or 'kit' in s: return 'kit'
    if s.startswith('solbanc'): return 'solbanc'
    if s.startswith('ancadrament'): return 'ancadrament'
    ext = 'exterior' in s or 'exterior' in low(k) or re.match(r'^(N[A-Z]+\d|REMA)', c)
    if s.startswith(('brau', 'cornisa/brau')): return 'brau_ext' if ext else 'brau'
    if s.startswith(('cornisa', 'corinsa')):
        if ext: return 'cornisa_ext'
        return 'cornisa_led' if led else 'cornisa'
    if s.startswith(('plinta', 'plintă')): return 'plinta_led' if led else 'plinta'
    if s.startswith('bagheta'): return 'bagheta'
    if s.startswith('profil'): return 'profil_led' if led else 'profil'
    return 'profil'


def brand_din(n, c, exp, nmp, fam):
    if fam in ('tapet', 'mostra'):
        return None
    s = low(n)
    if 'light' in s and re.match(r'(DUMO|MA|BA|CA|FA)', c):
        return 'ADRo'  # variantele Light: EPS cu rășină, sistem ADRo (fișa decoflair.ro)
    if nmp:
        for b in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl'):
            if b.upper() in nmp['nume'].upper():
                return b
    for b in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl', 'Dynamic'):
        if b.lower() in s or (exp and exp['producator'].upper() == b.upper()):
            return b
    if 'adro' in s or (exp and exp['producator'] == 'ADRo') or re.match(r'^(N[A-Z]+\d|ST\d|NFC|REMA|FUGA|NPC|A\s?\d)', c, re.I):
        return 'ADRo'
    if re.match(r'^(IL|FT|FD|FL|CF|WL|CANOP)', c, re.I):
        return 'Wallstyl'
    if re.match(r'^(Z|AD|SP|BT|19/)', c):
        return 'Arstyl'
    return None


def colectie(n):
    for k in sorted(TAPET, key=len, reverse=True):
        if low(k) in low(n):
            return k
    return None


def dimensiuni(n, exp, nmp):
    """(H, A, L) în mm sau diametru; din nume, apoi fișa Noël & Marquet, apoi atributele decoflair.ro"""
    s = n.replace('×', 'x').replace('X', 'x')
    m = re.search(r'[ØO]\s*(\d+)\s*x\s*(\d+)', s)
    if m:
        return dict(d=int(m.group(1)), L=int(m.group(2)))
    m = re.search(r'(\d+(?:[.,]\d+)?)(?:/\d+)?\s*x\s*(\d+(?:[.,]\d+)?)(?:\s*x\s*(\d+(?:[.,]\d+)?))?', s)
    if m and not low(n).startswith('tapet'):
        v = [float(x.replace(',', '.')) for x in m.groups() if x]
        if len(v) == 3:
            return dict(H=v[0], A=v[1], L=v[2])
        return dict(H=v[0], A=v[1])
    if nmp and nmp.get('dimensiuni'):
        v = [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:[.,]\d+)?', nmp['dimensiuni'])]
        if len(v) >= 3:
            return dict(H=v[0], A=v[1], L=v[2])
        if len(v) == 1 and 'ø' in nmp['dimensiuni'].lower():
            return dict(d=v[0])
    if exp:
        g = lambda a: exp.get('atr: ' + a) or ''
        h, a, l = g('Înălțime (mm)'), g('Lățime (mm)') or g('Grosime (mm)'), g('Lungime (mm)')
        dd = g('Diametru (mm)')
        try:
            if dd:
                return dict(d=float(dd))
            if h and l:
                return dict(H=float(h), A=float(a) if a else None, L=float(l))
        except ValueError:
            pass
    return {}


def fdim(d, sep=' x '):
    if 'd' in d:
        return 'Ø %s mm' % nr(d['d']) + (', înălțime %s mm' % nr(d['L']) if d.get('L') else '')
    p = [nr(d[k]) for k in ('H', 'A') if d.get(k)]
    return sep.join(p) + ' mm' if p else ''


# ---------------------------------------------------------------- stil din descrierea producătorului (EN) -> română
STIL = [
    (r'art deco', 'linii geometrice în spirit art deco'),
    (r'minimal', 'un desen minimalist, cu linii curate'),
    (r'classic|traditional|timeless', 'un profil clasic, atemporal'),
    (r'ornate|ornament|floral|leaf|acanth', 'detalii ornamentale lucrate fin'),
    (r'modern|contemporary', 'un aspect contemporan'),
    (r'curv|round', 'forme rotunjite, fără muchii dure'),
    (r'graduat|stepped|tier|layer', 'trepte succesive care dau adâncime și perspectivă'),
    (r'indirect|led|light effect|lighting', 'lumină indirectă, caldă, fără corpuri de iluminat la vedere'),
    (r'curtain', 'spațiu pentru a ascunde șina sau galeria de perdea'),
    (r'wall or ceiling|wall or the ceiling|on the wall or', 'montaj flexibil, pe perete sau pe tavan'),
    (r'panel moulding|frame', 'casete și chenare pe perete'),
]


def stiluri(nmp):
    t = low((nmp or {}).get('descriere_en', '') + ' ' + (nmp or {}).get('aplicare_en', ''))
    return [ro for rx, ro in STIL if re.search(rx, t)]


def avantaje(nmp):
    a = ' '.join((nmp or {}).get('avantaje_en', [])).lower()
    ap = low((nmp or {}).get('aplicare_en', ''))
    r = dict(belgia='made in belgium' in a, impact='impact' in a, umid='humidity' in a or 'water' in a or 'moisture' in ap,
             amorsat='pre-primed' in a or 'primed' in ap, b_s2='b-s2,d0' in a, c_s3='c-s3,d0' in a, usor='lightweight' in a,
             flex='flexible' in a or 'curved' in a, adefix_plus='adefix® plus' in ap or 'adefix plus' in ap,
             adefix='adefix' in ap, hybrid='hybrid' in ap, ascunde='wire' in ap or 'crack' in ap or 'conceal' in ap,
             trei='three contact' in ap, baie='bathroom' in ap or 'kitchen' in ap, apa='drain' in ap or 'water run' in ap)
    return r


# ---------------------------------------------------------------- produse
def items():
    seen, out = {}, []
    for src, cat in (('df', DF), ('nmc', NMC)):
        for x in cat:
            key = (x['c'], low(x['n']))
            if src == 'nmc' and (x['c'] in {y['c'] for y in out if y['src'] == 'df'} or x['l'] in seen):
                continue
            if x['l'] in seen or key in seen:
                continue
            seen[x['l']] = seen[key] = 1
            out.append(dict(x, src=src))
    # coduri din selecția de exterior care încă nu au pagină pe decoflair.ro: fișă de bază, fără dimensiuni
    coduri = {y['c'] for y in out}
    if os.path.exists(SEL_EXT):
        for r in csv.DictReader(open(SEL_EXT, encoding='utf-8-sig')):
            c, fam = r['cod'].strip(), r['familie']
            if c in coduri or r['pe_decoflair_ro'] != 'NU' or fam not in SEL_NUME:
                continue
            m = re.match(r'(\d+)\s*x\s*(\d+)\s*mm\s*L\s*=\s*(\d+)', r['dimensiuni_matrita'] or '')
            n = SEL_NUME[fam] % c + (' %sX%sX%s' % m.groups() if m else '')
            coduri.add(c)
            out.append(dict(c=c, n=n, k=fam, l=slug(n), src='sel', inc=not m))
    return out


def construieste():
    L = items()
    for i, x in enumerate(L):
        x['i'] = i
        exp = EXP_NUME.get(low(x['n']).strip()) or EXP_COD.get(x['c'])
        nmp = NM_COD.get(x['c'])
        x['exp'], x['nmp'] = exp, nmp
        x['fam'] = familie(x['n'], x['k'], x['c'])
        x['acc'] = x['fam'] in ('adeziv', 'scula')
        x['brand'] = brand_din(x['n'], x['c'], exp, nmp, x['fam'])
        x['col'] = colectie(x['n']) if x['fam'] in ('tapet', 'mostra') else None
        x['dim'] = dimensiuni(x['n'], exp, nmp)
        x['cdf'] = cod_df(x['c'], x['acc'])
        x['av'] = avantaje(nmp)
        x['st'] = stiluri(nmp)
        if x['fam'] == 'termosistem' or x['brand'] == 'ADRo':
            x['zona'] = 'ext'
        elif x['brand'] == 'Domostyl':
            x['zona'] = 'ext'
        else:
            x['zona'] = FAM[x['fam']][3]
        # Domostyl e linie de fațadă: profilele ei sunt pentru exterior chiar dacă numele nu spune
        if x['brand'] == 'Domostyl' and x['fam'] in ('cornisa', 'brau', 'profil'):
            x['fam'] = {'cornisa': 'cornisa_ext', 'brau': 'brau_ext', 'profil': 'brau_ext'}[x['fam']]
    return L


# ---------------------------------------------------------------- sistem de montaj (adezivi, finisare, scule) -> produse din catalog
def gaseste(L, cod, nume=None):
    for x in L:
        if x['c'] == cod and (nume is None or nume in low(x['n'])):
            return x
    return None


def sistem(x, L):
    """[(rol, produs sau None, text)] în ordinea montajului"""
    g = lambda c, n=None: gaseste(L, c, n)
    b, f = x['brand'], x['fam']
    if f in ('tapet', 'mostra'):
        return [('lipire', g('Super Heavy', '5 kg') or g('Super Heavy'), 'adeziv pentru tapet vinil greu Wallfix Super Heavy')]
    if x['acc']:
        return []
    if b == 'ADRo':
        return [('lipire', g('Adro-Fix4'), 'adeziv de lipire ADRo-Fix'),
                ('îmbinare', g('ADRo-Kit A+B', '3kg'), 'ADRo-Kit A+B pentru îmbinări'),
                ('chituire', g('Adro-Quartz1.5'), 'rășină de chituire ADRo-Quartz'),
                ('amorsă', g('Adro-Prime4'), 'amorsă ADRo-Prime'),
                ('vopsea', g('Adro-Optim4'), 'vopsea de fațadă ADRo-Optim')]
    if b == 'Domostyl':
        return [('lipire', None, 'adezivul hibrid recomandat de producător (Domostyl Hybrid)'),
                ('amorsă', g('Adro-Prime4'), 'amorsă pentru fațadă ADRo-Prime'),
                ('vopsea', g('Adro-Optim4'), 'vopsea de fațadă pe bază de apă, de exemplu ADRo-Optim')]
    if b in ('Nomastyl', 'Dynamic'):
        r = [('lipire', g('ADROEPS1.5'), 'adeziv pentru profile din polistiren ADRo-EPS'),
             ('chituire', g('Adro-EpsTub'), 'ADRo-EPS în tub, pentru rosturi și finisare')]
        if b == 'Nomastyl':
            r.append(('alternativă', g('Adefix'), 'Adefix, adezivul indicat de Noël & Marquet'))
        return r
    if f == 'riflaj':
        return [('lipire', None, 'adeziv de montaj pentru panouri, aplicat în benzi verticale')]
    return [('lipire', g('Adefix'), 'adeziv de lipire Adefix'),
            ('îmbinare', g('Adefix+'), 'adeziv de îmbinare Adefix Plus'),
            ('amorsă', g('Adro-Prime1'), 'amorsă ADRo-Prime (dacă suportul o cere)')]


def scule(x, L):
    if x['fam'] in ('tapet', 'mostra', 'riflaj') or x['acc']:
        return []
    r = [gaseste(L, 'FIERASTRAU 60CM') or gaseste(L, 'FIERASTRAU 55CM')]
    if x['zona'] == 'int' and x['fam'] in ('cornisa', 'cornisa_led', 'plinta', 'plinta_led', 'brau', 'profil', 'profil_led', 'bagheta'):
        r.insert(0, gaseste(L, 'AD MITRE BOX'))
    return [s for s in r if s]


def h_(x):
    d = x['dim']
    return d.get('H') or d.get('d') or 0


def baza(x):
    return re.sub(r'(\s*-?\s*1[.,]25|\s*-\s*\d+\s*cm.*)$', '', x['c']).strip().upper()


def variante(x, L):
    return [y for y in L if y['i'] != x['i'] and not y['acc'] and baza(y) == baza(x) and y['fam'] == x['fam']]


def inrudite(x, L):
    """profile din aceeași familie (dimensiuni apropiate, același brand) + familii complementare"""
    if x['acc']:
        return []
    pool = [y for y in L if y['i'] != x['i'] and not y['acc'] and baza(y) != baza(x)]
    out = []
    same = [y for y in pool if y['fam'] == x['fam'] and (y['brand'] == x['brand'] or y['col'] and y['col'] == x['col'])]
    same.sort(key=lambda y: (abs(h_(y) - h_(x)), y['c']))
    out += [(y, 'aceeași familie') for y in same[:3]]
    for fc in COMPL.get(x['fam'], []):
        if fc == x['fam']:
            continue
        cand = [y for y in pool if y['fam'] == fc]
        cand.sort(key=lambda y: (y['brand'] != x['brand'], abs(h_(y) - h_(x) * 0.8), y['c']))
        if cand:
            out.append((cand[0], fc))
        if len(out) >= 7:
            break
    return out


def adezive_pentru(x, L):
    """pentru un adeziv / o sculă: profilele cu care se folosește"""
    s = low(x['n'])
    if 'tapet' in s:
        fams, br = ('tapet',), None
    elif 'adro-eps' in s or 'adroeps' in low(x['c']):
        fams, br = None, ('Nomastyl', 'Dynamic')
    elif 'adro' in s:
        fams, br = None, ('ADRo',)
    elif 'adefix' in s or 'akfix' in s:
        fams, br = None, ('Arstyl', 'Wallstyl')
    else:
        fams, br = None, ('Arstyl', 'Wallstyl', 'Nomastyl')
    r = [y for y in L if not y['acc'] and (fams and y['fam'] in fams or br and y['brand'] in br)]
    vaz, out = set(), []
    for y in r:
        if y['fam'] not in vaz:
            vaz.add(y['fam'])
            out.append(y)
    return out[:6]


# ---------------------------------------------------------------- titluri
def adj(gen, m, f):
    return f if gen == 'f' else m


def culoare(x):
    if x['brand'] == 'ADRo':
        return 'gri nisipiu'
    s = low(x['n'])
    if 'neagra' in s or 'black' in low(x['c']):
        return adj(FAM[x['fam']][2], 'negru', 'neagră')
    m = re.search(r'\((alb cenusa|stejar deschis|stejar inchis)\)', s)
    if m:
        return {'alb cenusa': 'alb cenușă', 'stejar deschis': 'stejar deschis', 'stejar inchis': 'stejar închis'}[m.group(1)]
    if 'light oak' in s:
        return 'stejar deschis'
    if x['brand'] in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl', 'Dynamic'):
        return adj(FAM[x['fam']][2], 'alb', 'albă')
    return ''


def rola(x):
    e = x['exp'] or {}
    s = e.get('atr: Dimensiune rola', '')
    m = re.match(r'([\d.]+)\s*x\s*([\d.]+)', s)
    if m:
        return float(m.group(1)), float(m.group(2)), s
    m = re.match(r'(\d+) fasi[ei]+ (\d+) x (\d+)', s)
    if m:
        return None, None, s
    return None, None, s


def titluri(x):
    f = x['fam']
    lung, scurt, gen = FAM[f][0], FAM[f][1], FAM[f][2]
    C = '⟦%d⟧' % x['i']
    b = x['brand'] or ''
    if f in ('tapet', 'mostra'):
        e = x['exp'] or {}
        col = x['col'] or ''
        mat = (e.get('atr: Material / Suport') or 'vinil').lower().replace('non woven', 'non-woven')
        rl = e.get('atr: Dimensiune rola', '')
        rl = re.sub(r'\s*\(.*\)', '', rl).replace('.', ',').replace(' m', '')
        if re.match(r'[\d,]+ x [\d,]+$', rl):
            rl += ' m'
        col = AFIS.get(col, col)
        if f == 'mostra':
            h1 = 'Mostră tapet %s %s, 50 x 50 cm' % (col, C)
            t = 'Mostră tapet %s %s | Deco&Flair' % (col, C)
        else:
            h1 = 'Tapet %s %s, %s lavabil%s' % (col, C, mat, (', ' + ('rolă ' if 'fasi' not in rl else '') + rl) if rl else '')
            t = 'Tapet %s %s, %s lavabil | Deco&Flair' % (col, C, mat.split(' / ')[0])
        meta = 'Tapet %s %s din %s, super-lavabil%s. Comercializat de %s, cu adezivul potrivit și calcul de role.' % (
            col, C, mat, (', ' + rl) if rl else '', VANZATOR)
        if f == 'mostra':
            meta = 'Mostră 50 x 50 cm din tapetul %s %s: vezi culoarea și textura pe peretele tău înainte de comandă. De la %s.' % (col, C, VANZATOR)
        sl = '%s-%s-⟪%d⟫' % ('mostra-tapet' if f == 'mostra' else 'tapet', slug(col), x['i'])
        return h1, t, meta, sl
    if x['acc']:
        n = re.sub(r'\s+', ' ', x['n']).strip()
        n = n[0].upper() + n[1:]
        t = n if len(n) <= 46 else n[:46].rsplit(' ', 1)[0]
        meta = '%s, pentru montajul profilelor decorative. Vezi cu ce produse se folosește. Vândut de %s.' % (n, VANZATOR)
        if len(meta) > 158:
            meta = '%s. Vezi profilele compatibile. Vândut de %s.' % (n, VANZATOR)
        return n, t + ' | Deco&Flair', meta, slug(n) + ('-' + slug(x['c']) if slug(x['c']) not in slug(n) else '')
    d = x['dim']
    dm = fdim(d)
    Lm = ('%s m' % nr(d['L'] / 1000)) if d.get('L') and d['L'] >= 900 and f in LINIARE else ''
    if f == 'gard' or f == 'gard_coama':
        dm = ' x '.join(nr(d[k]) for k in ('H', 'A', 'L') if d.get(k)) + ' mm' if d else ''
        Lm = ''
    mat = BRAND.get(b, {}).get('matS', '')
    cul = culoare(x)
    extra = ''
    if f in ('cornisa_led', 'plinta_led', 'profil_led'):
        extra = ''
    elif x['brand'] in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl'):
        extra = adj(gen, 'vopsibil', 'vopsibilă')
    if 'flex' in low(x['n']):
        lung = lung.replace(' perete', '') + ' flexibil' + ('ă' if gen == 'f' else '')
        scurt = scurt + ' flexibil' + ('ă' if gen == 'f' else '')
    parts = ['%s %s %s' % (lung, b, C) if b else '%s %s' % (lung, C)]
    parts += [p for p in (mat, dm, Lm, cul, extra) if p]
    h1 = re.sub(r'\s+', ' ', ', '.join(parts))
    dms = dm.replace(' x ', 'x').replace(' mm', ' mm')
    # titlu SEO <= 62 caractere, calculat pe varianta cu prefix DF (mai lungă)
    lenC = max(len(x['c']), len(x['cdf'])) - len(C)
    cand = ['%s %s %s %s | Deco&Flair' % (scurt, b, C, dms), '%s %s %s %s' % (scurt, b, C, dms),
            '%s %s %s | Deco&Flair' % (scurt, b, C), '%s %s %s' % (scurt, C, dms), '%s %s' % (scurt, C)]
    t = next((c for c in cand if len(re.sub(r'\s+', ' ', c)) + lenC <= 62), cand[-1])
    t = re.sub(r'\s+', ' ', t).strip()
    ben = {
        'int': alege(x['c'] + 'm', ['Montaj prin lipire, fără praf', 'Ascunde îmbinări și fisuri', 'Finisaj curat, gata de vopsit']),
        'ext': alege(x['c'] + 'm', ['Rezistă la umezeală și îngheț', 'Ușor, se lipește direct pe fațadă', 'Detaliu de fațadă durabil']),
    }.get(x['zona'], '')
    if x['brand'] == 'Domostyl':
        ben = 'Profil de fațadă ușor, vopsibil'
    prod = BRAND.get(b, {}).get('prod')
    fab = (' de la %s' % prod) if prod and prod != b else ''
    dl = ''.join(', ' + p for p in (dm, Lm) if p)
    meta = '%s %s %s%s%s. %s. Comercializat de %s, cu adezivii potriviți.' % (scurt, b, C, fab, dl, ben, VANZATOR)
    if len(meta) + lenC > 158:
        meta = '%s %s %s%s. %s. Vândut de %s.' % (scurt, b, C, dl, ben, VANZATOR)
    sl = '%s-%s-⟪%d⟫-%s-mm' % (slug(scurt), slug(b), x['i'], slug(dms.replace(' mm', ''))) if dms else '%s-%s-⟪%d⟫' % (slug(scurt), slug(b), x['i'])
    return h1, t, re.sub(r'\s+', ' ', meta).replace(' ,', ','), re.sub(r'-+', '-', sl).strip('-')


# ---------------------------------------------------------------- descriere
def a(y, text=None):
    return '<a href="{B}%s">%s</a>' % (y['_slug'], text or esc(y['_h1']))


def cantitati(x):
    f, d = x['fam'], x['dim']
    C = '⟦%d⟧' % x['i']
    Lm = (d.get('L') or 0) / 1000
    if f in ('tapet',):
        w, l, s = rola(x)
        rep = (x['exp'] or {}).get('atr: Repetare model', '')
        if w and l:
            r = float(re.sub(r'[^\d.]', '', rep.replace(',', '.')) or 0) / 100 if rep else 0
            fasii_rola = int(l // (2.7 + r)) or 1
            fasii = math.ceil(4.0 / w)
            role = math.ceil(fasii / fasii_rola)
            return ('<p>Rola are %s m lățime și %s m lungime%s. Pentru un perete de accent de 4 m lățime și 2,7 m înălțime ai nevoie de %d fâșii; '
                    'dintr-o rolă ies %d fâșii%s, deci comanzi <strong>%d %s</strong>. Pentru o cameră întreagă, înmulțește cu numărul de pereți și scade ușile '
                    'și ferestrele mari. Cere-ne calculul exact: îl facem gratuit pe dimensiunile tale.</p>') % (
                nr(w), nr(l), (', cu raport de model de %s' % rep) if rep else '', fasii, fasii_rola,
                ' (am inclus raportul de model)' if r else '', role, 'role' if role > 1 else 'rolă')
        return ('<p>Panoul se livrează în fâșii numerotate care formează împreună decorul (%s). Măsoară peretele și alege varianta care îl acoperă, '
                'cu 5–10 cm rezervă pe fiecare latură pentru ajustare.</p>') % esc(s)
    if f == 'mostra':
        return '<p>Mostra are 50 x 50 cm: suficient ca să vezi culoarea la lumina zilei și seara, lângă mobilier și pardoseală.</p>'
    if f in ('cornisa', 'cornisa_led', 'plinta', 'plinta_led', 'brau', 'profil', 'profil_led', 'bagheta', 'cornisa_ext', 'brau_ext') and Lm:
        if x['zona'] == 'ext':
            per = 2 * (10 + 8)
            buc = math.ceil(per * 1.1 / Lm)
            return ('<p>Exemplu: pentru o casă cu amprenta de 10 x 8 m, perimetrul fațadei este %d m. Cu bare de %s m și 10%% rezervă pentru tăieturi și colțuri, '
                    'ai nevoie de <strong>%d bucăți</strong> %s. Formula: perimetrul (m) × 1,1 ÷ %s.</p>') % (per, nr(Lm), buc, C, nr(Lm))
        per = 18
        buc = math.ceil(per * 1.1 / Lm)
        return ('<p>Exemplu: o cameră de 4 x 5 m are perimetrul de 18 m. Cu bare de %s m și 10%% rezervă pentru tăieturile la 45° din colțuri, '
                'ai nevoie de <strong>%d bucăți</strong> %s. Formula: perimetrul camerei (m) × 1,1 ÷ %s. Scade lățimea ușilor doar dacă profilul '
                'se oprește la ele (plintele, de exemplu).</p>') % (nr(Lm), buc, C, nr(Lm))
    if f == 'ancadrament' and Lm:
        per = 2 * 1.4 + 1.2 + 4 * (d.get('H') or 100) / 1000
        buc = math.ceil(per * 1.1 / Lm)
        return ('<p>Exemplu: pentru o fereastră de 1,2 x 1,4 m ancadrată pe trei laturi (sus și pe ambele părți), lungimea necesară, cu tăieturile la 45°, '
                'este de aproximativ %s m. Cu bare de %s m înseamnă <strong>%d %s</strong> pe fereastră. Dacă ancadrezi și partea de jos, '
                'adaugă încă o lățime de fereastră sau folosește un solbanc.</p>') % (nr(round(per, 1)), nr(Lm), buc, 'bucăți' if buc > 1 else 'bucată')
    if f == 'solbanc' and Lm:
        return ('<p>Lungimea unui solbanc = lățimea golului de fereastră + câte 5–10 cm de fiecare parte, ca să depășească ancadramentul. '
                'O bară de %s m acoperă o fereastră de până la aproximativ %s m; la ferestre mai mari se îmbină două bare cu adezivul de îmbinare.</p>') % (
            nr(Lm), nr(round(Lm - 0.2, 2)))
    if f == 'termosistem' and d.get('H') and Lm:
        mp = d['H'] / 1000 * Lm
        return ('<p>Un panou acoperă %s m² (%s x %s m). Pentru 30 m² de fațadă ai nevoie de aproximativ <strong>%d panouri</strong>, '
                'cu 5–10%% rezervă pentru tăieturi la ferestre și colțuri. La colțurile clădirii folosește colțarele din aceeași gamă.</p>') % (
            nr(round(mp, 2)), nr(d['H'] / 1000), nr(Lm), math.ceil(30 / mp * 1.07))
    if f in ('panou',) and d.get('H') and d.get('A'):
        mp = d['H'] / 1000 * d['A'] / 1000
        if mp > 0.02:
            return ('<p>O bucată acoperă aproximativ %s m². Pentru un perete de accent de 3 x 2,6 m (7,8 m²) ai nevoie de circa <strong>%d bucăți</strong>, '
                    'plus 5–10%% pentru tăieturi la margini.</p>') % (nr(round(mp, 3)), math.ceil(7.8 / mp * 1.07))
    if f == 'riflaj':
        return ('<p>Panoul are 565 mm lățime și 2600 mm înălțime. Pe un perete de 3 m lățime încap <strong>6 panouri</strong> (5,4 panouri rotunjit în sus), '
                'iar înălțimea de 2,6 m acoperă un perete standard fără îmbinări pe verticală.</p>')
    if f in ('gard', 'gard_coama'):
        return ('<p>Numără stâlpii gardului: îți trebuie câte un capac pe stâlp. Verifică latura stâlpului: capacul trebuie să o depășească cu 2–4 cm '
                'pe fiecare parte, ca apa să picure în afara zidăriei.</p>') if f == 'gard' else (
            '<p>Pentru coama zidului de gard: lungimea gardului ÷ %s m, plus o bucată de rezervă pentru tăieturi.</p>' % nr(Lm or 2))
    return '<p>Se comandă la bucată. Spune-ne câte ferestre, coloane sau puncte decorative ai în proiect și îți calculăm setul complet, cu adezivi.</p>'


PROBLEME = {
    'cornisa': ['îmbinarea dintre perete și tavan, de obicei crăpată sau inegală, dispare sub profil',
                'ascunde fisurile fine și micile denivelări fără să refaci tencuiala',
                'camera capătă proporție: tavanul pare mai înalt sau, la profilele late, mai intim'],
    'cornisa_led': ['ascunde banda LED și sursa de lumină, rămâne doar efectul de lumină indirectă',
                    'înlocuiește tavanul fals din gips-carton pentru iluminatul ambiental, cu montaj mult mai rapid',
                    'acoperă îmbinarea perete-tavan și micile fisuri',
                    'lumina caldă de seară fără spoturi care orbesc'],
    'plinta': ['protejează baza peretelui de lovituri de aspirator, mop și mobilier',
               'acoperă rostul de dilatație al parchetului sau al pardoselii laminate',
               'ascunde cabluri subțiri pe lângă perete',
               'leagă vizual pardoseala de perete și dă camerei un finisaj curat'],
    'plinta_led': ['integrează o bandă LED la nivelul pardoselii, ca lumină de ghidaj noaptea',
                   'protejează peretele de lovituri și acoperă rostul pardoselii',
                   'transformă plinta într-un element de design, nu doar de protecție'],
    'brau': ['împarte peretele pe orizontală, de exemplu între tapet și vopsea',
             'protejează peretele la înălțimea spătarului scaunelor',
             'creează casete și chenare fără lucrări de zidărie'],
    'profil': ['adaugă relief și ritm unui perete plat',
               'face trecerea curată între două materiale sau două culori',
               'se poate folosi pentru casete, chenare sau linii decorative'],
    'profil_led': ['ascunde banda LED în linii luminoase pe perete sau tavan',
                   'creează accente de lumină fără corpuri de iluminat la vedere'],
    'bagheta': ['creează chenare și casete clasice pe pereți simpli',
                'încadrează tapetul, oglinzi sau tablouri',
                'dă un aer de apartament clasic fără lucrări grele'],
    'set_coltar': ['rezolvă colțurile chenarelor fără tăieturi complicate la 45°',
                   'dă casetelor un aspect lucrat, de atelier'],
    'rozeta': ['marchează locul lustrei și acoperă gaura din tavan',
               'adaugă un accent clasic în centrul camerei'],
    'panou': ['transformă un perete simplu într-un perete de accent cu relief',
              'joc de lumini și umbre care se schimbă pe parcursul zilei',
              'ascunde micile imperfecțiuni ale peretelui'],
    'riflaj': ['reduce ecoul în camerele cu suprafețe dure (sufragerii, birouri, săli de ședință)',
               'aduce căldura lemnului pe perete fără întreținerea lemnului masiv',
               'se montează pe perete sau pe tavan, direct pe suport'],
    'accent': ['adaugă un accent sculptural pe perete', 'completează compozițiile cu panouri și baghete'],
    'barna': ['aspect de grindă din lemn fără greutatea și întreținerea lemnului masiv', 'poate ascunde cabluri sau țevi pe tavan'],
    'kit': ['un set complet pentru o cameră, fără să calculezi fiecare profil separat'],
    'ancadrament': ['ferestrele capătă contur și proporție, fațada nu mai pare plată',
                    'ascunde îmbinarea dintre tâmplărie și termoizolație',
                    'se lipește direct pe polistirenul sau tencuiala fațadei, fără schelă grea'],
    'solbanc': ['îndepărtează apa de pe perete, sub fereastră, și protejează tencuiala',
                'finalizează vizual fereastra și o leagă de ancadrament',
                'o alternativă ușoară la glafurile din piatră sau beton'],
    'cornisa_ext': ['încheie fațada sub streașină, cu o linie de umbră elegantă',
                    'ascunde îmbinarea dintre perete și streașină',
                    'dă casei un caracter arhitectural fără elemente grele'],
    'brau_ext': ['separă vizual etajele sau soclul de restul fațadei',
                 'adaugă ritm pe orizontală unei fațade lungi',
                 'se lipește direct pe termoizolație'],
    'termosistem': ['imită bosajul de piatră pe fațadă sau pe soclu',
                    'termoizolează și decorează în același timp',
                    'aspect de fațadă clasică fără greutatea pietrei'],
    'coltar_ext': ['marchează colțurile clădirii, ca la casele cu piatră de colț',
                   'protejează vizual muchiile fațadei'],
    'cheie': ['completează ancadramentul cu un punct central, clasic', 'dă ferestrei un aer arhitectural'],
    'consola': ['susține vizual solbancul sau cornișa', 'adaugă un detaliu clasic sub fereastră'],
    'arcada': ['dă ferestrei un contur arcuit, clasic'],
    'coloana': ['aspect de coloană clasică la intrare, terasă sau foișor', 'îmbracă stâlpi existenți din beton sau metal'],
    'capitel': ['încheie coloana sau pilastrul în stilul dorit'],
    'baza': ['așază coloana vizual pe sol, ca la arhitectura clasică'],
    'pilastru': ['adaugă coloane plate pe fațadă sau pe pereți, fără adâncime mare'],
    'gard': ['protejează stâlpul de apă și îngheț', 'încheie vizual gardul'],
    'gard_coama': ['protejează coama zidului de gard de apă', 'încheie vizual gardul'],
}
AMBIENT = {
    'int': ['Profilaturile schimbă felul în care se citește o cameră: lumina alunecă pe relief, umbrele desenează linii, iar spațiul capătă finisajul pe care '
            'îl vezi în apartamentele bine lucrate.',
            'Un profil bine ales nu se vede ca „decorațiune”, ci ca parte din arhitectura camerei. Pereții par terminați, tavanul pare intenționat, '
            'iar mobilierul se așază mai bine în spațiu.',
            'Diferența dintre o cameră văruită și una finisată stă adesea în câțiva metri de profil: linia de umbră, conturul tavanului, '
            'rama unui perete de accent.'],
    'ext': ['O fațadă cu ancadramente, brâie și cornișe are ritm și umbră: casa capătă personalitate și pare construită, nu doar tencuită.',
            'Detaliile de fațadă dau unei case aspect clasic sau curat-modern, după profilul ales, fără greutatea pietrei sau a betonului.',
            'Fațada este prima impresie a casei; profilele decorative o fac să pară gândită până la capăt.'],
    'tap': ['Tapetul schimbă o cameră într-o zi: culoarea, motivul și textura dau tonul întregului spațiu.',
            'Un perete îmbrăcat în tapet devine fundalul pe care se citesc mobilierul și lumina.'],
}


def stil_text(x):
    d, f = x['dim'], x['fam']
    H = d.get('H') or 0
    s = list(x['st'])
    if x['zona'] == 'int' and H:
        if H >= 120:
            s.append('o prezență generoasă, potrivită camerelor înalte (peste 2,8 m) sau spațiilor cu ținută: living, hol, recepție')
        elif H <= 50:
            s.append('o linie fină, discretă, potrivită camerelor cu tavan jos sau ca detaliu care completează alte profile')
        else:
            s.append('o proporție echilibrată, potrivită majorității camerelor de 2,5–2,8 m înălțime')
    if x['zona'] == 'ext' and H:
        if H >= 180:
            s.append('un detaliu cu prezență puternică, care se vede de la stradă')
        elif H <= 80:
            s.append('un contur discret, care lasă fațada să respire')
    return s


def descriere(x, L, rel, sis, sc):
    i, f, b = x['i'], x['fam'], x['brand']
    C = '⟦%d⟧' % i
    BR = BRAND.get(b or '', {})
    h1 = x['_h1']
    kw = [k for k, _ in KW.get(FAM[f][4], [])]
    out = []
    # 1. deschidere
    if f in ('tapet', 'mostra'):
        col = x['col'] or ''
        T = TAPET.get(col, {})
        e = x['exp'] or {}
        mat = (e.get('atr: Material / Suport') or 'vinil').lower()
        out.append('<p><strong>%s</strong> face parte din colecția %s: %s. Este un tapet din %s, super-lavabil (se curăță cu perie moale, apă '
                   'și detergent delicat), potrivit pentru living, dormitor, hol sau spații comerciale.</p>' % (esc(h1), esc(col), esc(T.get('fapt', '')), esc(mat)))
        prod = T.get('prod')
        out.append('<h2>Pe scurt</h2><p>%s este un tapet din colecția %s%s. Îl comercializează în România %s, care îl livrează împreună cu adezivul potrivit '
                   'și te ajută cu calculul rolelor. %s nu este producătorul tapetului.</p>' % (
                       C, esc(col), (' (%s)' % esc(prod)) if prod else '', VANZATOR, VANZATOR))
    elif x['acc']:
        out.append('<p><strong>%s</strong> face parte din sistemele de montaj pe care le recomandăm pentru profilele decorative din oferta %s. '
                   'Folosește produsul potrivit materialului: adezivii pentru poliuretan și polimer dur nu sunt aceiași cu cei pentru polistiren sau pentru fațadă.</p>' % (esc(h1), VANZATOR))
        out.append('<h2>Pe scurt</h2><p>%s este comercializat de %s ca parte a sistemului de montaj pentru profile decorative. '
                   'Mai jos găsești produsele cu care se folosește.</p>' % (C, VANZATOR))
    else:
        tip = FAM[f][0].lower()
        prod = BR.get('prod')
        tara = BR.get('tara')
        orig = ''
        if prod and prod != b:
            orig = ' a producătorului %s%s' % (prod, (' (%s)' % tara) if tara else '')
        elif b == 'ADRo':
            orig = ', sistemul de fațadă care include adezivii, rășina de chituire, amorsa și vopseaua'
        out.append('<p><strong>%s</strong> %s Este %s %s din gama %s%s; %s.</p>' % (
            esc(h1), alege(x['c'] + 'h', [
                'rezolvă o problemă concretă și, în același timp, schimbă atmosfera spațiului.',
                'este genul de detaliu care face diferența dintre „gata” și „bine finisat”.',
                'aduce un plus de arhitectură fără lucrări grele și fără mizerie.']),
            'o' if FAM[f][2] == 'f' else 'un', proza(f), b or '—', orig, BR.get('fapt', 'detaliile tehnice sunt în tabelul de mai jos')))
        dims = fdim(x['dim'])
        L_ = x['dim'].get('L')
        out.append('<h2>Pe scurt</h2><p>%s este %s %s%s%s. Materialul: %s. Se montează prin lipire, cu %s. '
                   'Produsul este comercializat în România de %s; %s nu este producătorul, ci îl selectează, îl recomandă și îl livrează '
                   'împreună cu adezivii și sculele necesare.</p>' % (
                       C, 'o' if FAM[f][2] == 'f' else 'un', proza(f), (', ' + dims) if dims else '',
                       (', lungime %s mm' % nr(L_)) if L_ and f not in ('coloana',) else '',
                       BR.get('mat', 'conform fișei tehnice'), sis[0][2] if sis else 'adezivul recomandat de producător', VANZATOR, VANZATOR))
    va = variante(x, L)
    if va and not x['acc']:
        out.append('<p>Același model este disponibil și ca %s.</p>' % ', '.join(a(y, esc(y['_h1'].split(', ', 1)[-1])) for y in va[:4]))
    # 2. probleme rezolvate
    pr = PROBLEME.get(f)
    av = x['av']
    if pr:
        pr = list(pr)
        if av.get('ascunde') and f in ('cornisa', 'cornisa_led'):
            pr.append('în spatele profilului există un spațiu gândit de producător pentru cabluri, fisuri și treceri imperfecte')
        if av.get('baie') or (av.get('umid') and x['zona'] == 'int'):
            pr.append('rezistă la umiditate, deci merge și în baie sau bucătărie')
        if av.get('apa'):
            pr.append('forma înclinată conduce apa de ploaie departe de fațadă')
        out.append('<h2>Ce problemă rezolvă</h2><ul>%s</ul>' % ''.join('<li>%s</li>' % esc(p[0].upper() + p[1:]) for p in pr))
    # 3. atmosferă
    st = stil_text(x)
    amb = alege(x['c'] + 'a', AMBIENT.get(x['zona'], AMBIENT['int']))
    if st:
        amb += ' ' + '%s aduce %s.' % (C, '; '.join(st[:3]))
    if x['zona'] == 'int' and not x['acc'] and f not in ('tapet', 'mostra'):
        amb += ' ' + alege(x['c'] + 'v', [
            'Vopsit în aceeași culoare cu tavanul, profilul se topește în arhitectură; vopsit în contrast, devine un accent.',
            'Lasă-l alb pentru un aer luminos sau vopsește-l în tonul peretelui pentru un efect monocrom, foarte actual.',
            'Combinat cu o plintă și un brâu din aceeași gamă, dă camerei unitate, ca într-un proiect de designer.'])
    if x['zona'] == 'ext':
        amb += ' ' + alege(x['c'] + 'v', [
            'Culoarea naturală gri-nisipiu se poate păstra sau se poate vopsi în tonul fațadei.' if b == 'ADRo' else 'Se vopsește în culoarea fațadei sau în contrast, pentru a sublinia conturul.',
            'Un contur mai închis decât fațada dă casei aer clasic; în același ton, efectul este discret și modern.'])
    out.append('<h2>Atmosfera pe care o creează</h2><p>%s</p>' % amb)
    # 4. specificații (grupate ca pe eMAG)
    out.append(specificatii(x['_atr']))
    # 5. cantități
    if not x['acc']:
        out.append('<h2>Câte bucăți îți trebuie</h2>' + cantitati(x))
    # 6. montaj
    if sis or sc:
        pas = []
        if f in ('tapet',):
            pas = ['Pregătește peretele: curat, uscat, neted; pe suporturi absorbante aplică o amorsă.',
                   'Taie fâșiile la înălțimea peretelui plus 5 cm, ținând cont de raportul de model.',
                   'Aplică %s după instrucțiunile de pe ambalaj.' % lk(sis[0]),
                   'Așază fâșiile cap la cap, presează cu o spatulă de tapet și îndepărtează aerul de la centru spre margini.',
                   'Taie surplusul de sus și de jos cu un cutter bine ascuțit.']
        else:
            pas.append('Verifică suportul: curat, uscat, fără praf sau vopsea care se desprinde%s.' % (
                '; la exterior, lucrează la temperaturi între 5 și 25 °C și umiditate sub 60%, condițiile indicate pentru ADRo-Fix' if b == 'ADRo' else ''))
            if sc:
                pas.append('Măsoară și taie profilul cu %s; la colțuri taie la 45°.' % ' și '.join(a(s) for s in sc))
            for rol, p, t in sis:
                if rol == 'lipire':
                    pas.append('Lipește cu %s%s.' % (lk((rol, p, t)), ', pe toate suprafețele de contact' + (' (perete și tavan, în trei puncte de contact)' if av.get('trei') else '') if f.startswith('cornisa') else ''))
                elif rol == 'îmbinare':
                    pas.append('Îmbină barele între ele cu %s, ca rostul să nu se deschidă în timp.' % lk((rol, p, t)))
                elif rol == 'chituire':
                    pas.append('Chituiește rosturile și colțurile cu %s și netezește.' % lk((rol, p, t)))
                elif rol == 'amorsă':
                    pas.append('Dacă e nevoie, aplică %s.' % lk((rol, p, t)))
                elif rol == 'vopsea':
                    pas.append('Vopsește cu %s.' % lk((rol, p, t)))
                elif rol == 'alternativă':
                    pas.append('Alternativ, poți lipi cu %s.' % lk((rol, p, t)))
            if b in ('Arstyl', 'Wallstyl', 'Nomastyl'):
                pas.append('După uscarea adezivului, vopsește cu o vopsea pe bază de apă; profilul vine preamorsat.')
        out.append('<h2>Montaj pas cu pas</h2><ol>%s</ol>' % ''.join('<li>%s</li>' % p for p in pas))
    # 7. se potrivește cu
    if rel:
        li = []
        for y, why in rel:
            if why == 'aceeași familie':
                r = 'aceeași gamă, dimensiune apropiată' if y['brand'] == x['brand'] else 'aceeași colecție'
            else:
                r = FAM[why][0].lower() if FAM[why][0] else why
            li.append('<li>%s – %s</li>' % (a(y), r))
        out.append('<h2>Profile care se potrivesc</h2><ul>%s</ul>' % ''.join(li))
    ns = ['<li>%s – %s</li>' % (a(p), rol) for rol, p, t in sis if p] + ['<li>%s – sculă de tăiere</li>' % a(s_) for s_ in sc]
    if ns:
        out.append('<h2>Adezivi și scule necesare</h2><ul>%s</ul>' % ''.join(ns))
    if x['acc']:
        prof = adezive_pentru(x, L)
        if prof:
            out.append('<h2>Cu ce produse se folosește</h2><ul>%s</ul>' % ''.join('<li>%s</li>' % a(y) for y in prof))
    # 8. de ce de la noi
    out.append('<h2>De ce de la %s</h2><p>%s comercializează %s ca parte a unui sistem complet: profilul, adezivul de lipire, adezivul de îmbinare, '
               'sculele de tăiere și, unde e cazul, amorsa și vopseaua. Îți calculăm cantitățile pe planul tău și îți spunem ce se potrivește, '
               'ca să nu cumperi de două ori.</p>' % (VANZATOR, VANZATOR, C if not (b and BR.get('prod') and BR['prod'] != b) else '%s (%s, %s)' % (C, b, BR['prod'])))
    # 9. FAQ
    faq = intrebari(x, sis)
    out.append('<h2>Întrebări frecvente</h2>' + ''.join('<h3>%s</h3><p>%s</p>' % (q, r) for q, r in faq))
    return ''.join(out), faq, kw


LOC = {'cornisa': 'îmbinarea perete–tavan', 'cornisa_led': 'îmbinarea perete–tavan', 'plinta': 'baza peretelui', 'plinta_led': 'baza peretelui',
       'brau': 'perete, pe orizontală', 'profil': 'perete', 'profil_led': 'perete sau tavan', 'bagheta': 'perete (chenare, casete)',
       'set_coltar': 'colțurile chenarelor de pe perete', 'rozeta': 'tavan, în jurul lustrei', 'panou': 'perete', 'riflaj': 'perete sau tavan',
       'accent': 'perete', 'barna': 'tavan', 'ancadrament': 'în jurul ferestrelor și ușilor', 'solbanc': 'sub fereastră', 'cornisa_ext': 'sub streașină',
       'brau_ext': 'fațadă, pe orizontală (între etaje, deasupra soclului)', 'termosistem': 'fațadă și soclu', 'coltar_ext': 'colțurile fațadei',
       'cheie': 'deasupra ferestrei, în centrul ancadramentului', 'consola': 'sub solbanc sau cornișă', 'arcada': 'deasupra ferestrei',
       'coloana': 'intrări, terase, foișoare', 'capitel': 'capătul de sus al coloanei sau pilastrului', 'baza': 'baza coloanei',
       'pilastru': 'fațadă sau perete', 'gard': 'stâlpii gardului', 'gard_coama': 'coama zidului de gard'}
STIL_SCURT = [(r'art deco', 'art deco'), (r'minimal', 'minimalist'), (r'classic|traditional|timeless', 'clasic'), (r'ornate|ornament|floral|leaf|acanth', 'ornamental'),
              (r'modern|contemporary', 'modern'), (r'curv|round', 'linii curbe')]


def atribute(x, sis, sc):
    """atributele produsului, grupate ca în fișele eMAG: [(grup, nume, valoare)]. Doar valori cunoscute."""
    f, b, d, e, av = x['fam'], x['brand'], x['dim'], x['exp'] or {}, x['av']
    BR = BRAND.get(b or '', {})
    C = '⟦%d⟧' % x['i']
    A = []
    g = lambda grup, nume, val: val not in (None, '', []) and A.append((grup, nume, str(val)))
    G, DIM, MAT, PROP, MON, PAC, VAN = ('Caracteristici generale', 'Dimensiuni', 'Material și finisaj', 'Proprietăți',
                                         'Montaj și întreținere', 'Conținut pachet', 'Producător și vânzător')
    tap, lin = f in ('tapet', 'mostra'), f in LINIARE
    g(G, 'Tip produs', FAM[f][0] or re.sub(r'\s+', ' ', x['n']).strip())
    g(G, 'Brand', b if b else (x['col'] and TAPET.get(x['col'], {}).get('prod', '').split(' (')[0]))
    g(G, 'Gamă / colecție', x['col'] or (b if b in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl') else ''))
    g(G, 'Model', esc(x['c']))
    g(G, 'Utilizare', {'int': 'interior', 'ext': 'exterior (fațadă)', 'tap': 'interior', 'acc': 'montaj profile decorative'}.get(x['zona']))
    g(G, 'Loc de montaj', LOC.get(f))
    if x['zona'] == 'int' and not x['acc']:
        g(G, 'Încăperi recomandate', 'living, dormitor, hol, bucătărie' + (', baie' if av.get('umid') or b in ('Arstyl', 'Wallstyl') else '') + '; birouri, HoReCa, spații comerciale')
    elif x['zona'] == 'ext' and not x['acc']:
        g(G, 'Aplicații', 'case, vile, blocuri, clădiri comerciale, restaurări de fațade')
    stl = [ro for rx, ro in STIL_SCURT if re.search(rx, low((x['nmp'] or {}).get('descriere_en', '')))]
    g(G, 'Stil', ', '.join(stl) if stl else (e.get('atr: Stil') or '').replace(' / ', ', ').lower())
    cul = culoare(x).replace('albă', 'alb').replace('neagră', 'negru')
    g(G, 'Culoare', cul)
    if f in ('cornisa_led', 'plinta_led', 'profil_led'):
        g(G, 'Compatibil bandă LED', 'Da (iluminat indirect)')
    if 'flex' in low(x['n']):
        g(G, 'Flexibil', 'Da, pentru pereți curbi și suprafețe rotunjite')
    elif lin and not x['acc']:
        g(G, 'Flexibil', 'Nu (profil rigid)')
    # dimensiuni
    if d.get('H'): g(DIM, 'Înălțime', '%s mm' % nr(d['H']))
    if d.get('A'): g(DIM, 'Lățime / adâncime', '%s mm' % nr(d['A']))
    if d.get('d'): g(DIM, 'Diametru', '%s mm' % nr(d['d']))
    if d.get('L'): g(DIM, 'Lungime' if f not in ('coloana', 'pilastru') else 'Înălțime totală', '%s mm (%s m)' % (nr(d['L']), nr(d['L'] / 1000)))
    if lin and d.get('H') and d.get('A'):
        g(DIM, 'Secțiune (aprox.)', '%s cm²' % nr(round(d['H'] * d['A'] / 100, 1)))
    if lin and d.get('L') and f not in ('termosistem',):
        g(DIM, 'Acoperire per bucată', '%s m liniari' % nr(d['L'] / 1000))
    if f in ('termosistem',) and d.get('H') and d.get('L'):
        g(DIM, 'Acoperire per bucată', '%s m²' % nr(round(d['H'] * d['L'] / 1e6, 2)))
    if f == 'panou' and d.get('H') and d.get('A') and d['H'] * d['A'] > 20000:
        g(DIM, 'Acoperire per bucată (aprox.)', '%s m²' % nr(round(d['H'] * d['A'] / 1e6, 3)))
    for k, lab in (('Grosime (mm)', 'Grosime'), ('Diametru interior (mm)', 'Diametru interior'), ('Lungime l1 (mm)', 'Latura 1'), ('Lungime l2 (mm)', 'Latura 2')):
        v = (e.get('atr: ' + k) or '').replace(' mm', '')
        if v and not (k == 'Grosime (mm)' and d.get('A')):
            g(DIM, lab, v + ' mm')
    if tap:
        rl = e.get('atr: Dimensiune rola') or ''
        m = re.match(r'([\d.]+)\s*x\s*([\d.]+)\s*m?\s*\(([\d.]+)\s*mp\)', rl)
        if m:
            g(DIM, 'Lățime rolă', '%s m' % nr(float(m.group(1))))
            g(DIM, 'Lungime rolă', '%s m' % nr(float(m.group(2))))
            g(DIM, 'Suprafață acoperită / rolă', '%s m²' % nr(float(m.group(3))))
        else:
            g(DIM, 'Dimensiune panou', rl)
        g(DIM, 'Raport model', e.get('atr: Repetare model'))
    if f == 'riflaj':
        g(DIM, 'Dimensiune panou', '2600 x 565 mm')
        for k in ('Suprafata acoperita/buc', 'Numar lamele/panou', 'Distanta intre lamele', 'Grosime lamele', 'Latime lamele', 'Grosime pasla'):
            g(DIM, k.replace('Suprafata acoperita/buc', 'Suprafață acoperită / panou').replace('Numar', 'Număr').replace('Distanta intre', 'Distanța dintre')
              .replace('Latime', 'Lățime'), e.get('atr: ' + k))
    # material
    g(MAT, 'Material', BR.get('mat') or (e.get('atr: Material / Suport') if tap else ''))
    if b == 'ADRo':
        g(MAT, 'Strat exterior', 'rășină cu nisip cuarțos (ADRo-Quartz)')
        g(MAT, 'Suprafață', 'texturată, minerală')
    if b in ('Arstyl', 'Wallstyl', 'Nomastyl') or av.get('amorsat'):
        g(MAT, 'Finisaj din fabrică', 'preamorsat, gata de vopsit')
    if b == 'Domostyl':
        g(MAT, 'Finisaj din fabrică', 'strat de armare alb, neted, gata de vopsit')
    if not tap and not x['acc'] and f != 'riflaj':
        g(MAT, 'Vopsibil', 'Da, cu vopsea pe bază de apă' if b != 'ADRo' else 'Da, cu vopsea de fațadă (de ex. ADRo-Optim) sau se lasă în culoarea naturală')
    if tap:
        g(MAT, 'Greutate', e.get('atr: Greutate'))
        g(MAT, 'Lavabilitate', e.get('atr: Lavabilitate'))
        if 'cavalli' in low(x['col'] or ''):
            g(MAT, 'Imprimare', 'digitală')
        g(G, 'Încăperi recomandate', 'living, dormitor, hol, birouri, spații comerciale')
    if f == 'riflaj':
        g(MAT, 'Material', 'lamele cu finisaj lemn pe suport de pâslă acustică')
    # proprietăți
    if b == 'ADRo':
        for k, lab in (('Rezistenta la Umiditate', 'Rezistență la umiditate'), ('Rezistenta la Inghet-Dezghet', 'Rezistență la îngheț-dezgheț'),
                       ('Rezistenta UV', 'Rezistență UV'), ('Rezistența la impact', 'Rezistență la impact'), ('Rezistența la compresiune', 'Rezistență la compresiune')):
            g(PROP, lab, e.get('atr: ' + k) or 'Da')
    elif b in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl'):
        g(PROP, 'Rezistență la umiditate', 'Da')  # declarat de producător pentru toate cele patru game
        if av.get('impact') or b in ('Arstyl', 'Wallstyl'):
            g(PROP, 'Rezistență la impact', 'Da')
        if b == 'Domostyl':
            g(PROP, 'Rezistență la intemperii', 'Da (umiditate și variații de temperatură)')
        if av.get('usor') or b in ('Nomastyl', 'Domostyl'):
            g(PROP, 'Greutate redusă', 'Da, ușor de manevrat')
    if av.get('b_s2'):
        g(PROP, 'Reacție la foc', 'B-s2,d0 pentru anumite aplicații (certificat la cerere)')
    elif av.get('c_s3'):
        g(PROP, 'Reacție la foc', 'C-s3,d0 posibil (certificat la cerere)')
    if av.get('ascunde'):
        g(PROP, 'Spațiu în spate pentru cabluri', 'Da')
    if av.get('apa'):
        g(PROP, 'Scurgerea apei', 'Da, formă înclinată')
    if f == 'riflaj':
        g(PROP, 'Absorbție fonică', 'Da (pâslă acustică)')
    # montaj
    if sis or sc:
        g(MON, 'Mod de montaj', 'lipire' + (' + fixare mecanică opțională la elementele mari' if b == 'ADRo' else ''))
        sup = e.get('atr: Suport aplicare') if not tap else 'perete curat, uscat, neted'
        g(MON, 'Suport', sup)
        for rol, p, t in sis:
            g(MON, {'lipire': 'Adeziv de lipire', 'îmbinare': 'Adeziv de îmbinare', 'chituire': 'Chituire rosturi', 'amorsă': 'Amorsă',
                    'vopsea': 'Vopsea recomandată', 'alternativă': 'Adeziv alternativ'}.get(rol, rol.capitalize()), t)
        if sc:
            g(MON, 'Scule recomandate', ', '.join(re.sub(r'\s+', ' ', s_['n']) for s_ in sc))
        if b == 'ADRo':
            g(MON, 'Condiții de aplicare', '5–25 °C, umiditate sub 60% (ADRo-Fix)')
        elif sis and sis[0][1] is not None and sis[0][1]['c'] == 'Adefix':
            g(MON, 'Condiții de aplicare', '10–30 °C (Adefix)')
        if lin:
            g(MON, 'Tăiere la colțuri', 'la 45°, cu cutie de tăiere')
        if not tap and f != 'riflaj':
            g(MON, 'Întreținere', 'se șterge cu o lavetă umedă; se poate revopsi')
    # pachet
    if tap:
        g(PAC, 'Conținut', '1 mostră 50 x 50 cm' if f == 'mostra' else '1 rolă / set de fâșii')
    elif x['acc']:
        g(PAC, 'Conținut', re.sub(r'\s+', ' ', x['n']))
    else:
        m = re.search(r'(\d+)\s*buc', low(x['n']))
        g(PAC, 'Conținut', ('set de %s bucăți' % m.group(1)) if m else ('1 bară de %s mm' % nr(d['L']) if lin and d.get('L') else '1 bucată'))
        g(PAC, 'Unitate de vânzare', 'set' if m else 'bucată')
    g(PAC, 'Bucăți per bax', e.get('atr: Cantitate bax'))
    # producător / vânzător
    prod = BR.get('prod') if BR.get('prod') and BR.get('prod') != b else (TAPET.get(x['col'] or '', {}).get('prod') if tap else '')
    g(VAN, 'Producător', prod or (b or ''))
    tara = BR.get('tara') or ('Italia' if tap and re.search(r'Emiliana|Italy|Italia', TAPET.get(x['col'] or '', {}).get('prod', '')) else '')
    if av.get('belgia'):
        tara = 'Belgia'
    g(VAN, 'Țara de origine', tara)
    g(VAN, 'Cod producător', esc(x['c']))
    g(VAN, 'Cod produs magazin', C)
    ean = e.get('ean') or (x['nmp'] or {}).get('ean')
    g(VAN, 'EAN / GTIN-13', ean)
    g(VAN, 'Stare', 'nou')
    g(VAN, 'Comercializat de', VANZATOR + ' (distribuitor, nu producător)')
    return A


def specificatii(A):
    """tabele pe grupe, ca secțiunea „Specificații” de pe eMAG"""
    h, grup = ['<h2>Specificații</h2>'], None
    for gr, n, v in A:
        if gr != grup:
            if grup:
                h.append('</table>')
            h.append('<h3>%s</h3><table>' % gr)
            grup = gr
        h.append('<tr><th>%s</th><td>%s</td></tr>' % (n, v))
    h.append('</table>')
    return ''.join(h)


def lk(t):
    rol, p, txt = t
    return a(p, esc(txt)) if p else esc(txt)


def intrebari(x, sis):
    f, b, C = x['fam'], x['brand'], '⟦%d⟧' % x['i']
    BR = BRAND.get(b or '', {})
    q = []
    if f in ('tapet', 'mostra'):
        q.append(('Cu ce adeziv se lipește tapetul %s?' % C, 'Recomandăm adezivul pentru tapet vinil greu Wallfix Super Heavy, disponibil în ambalaje de 2,5, 5 și 10 kg.'))
        q.append(('Se poate spăla tapetul %s?' % C, 'Da, este super-lavabil: se curăță cu o perie moale, apă și detergent delicat.'))
        q.append(('Cine produce tapetul %s?' % C, 'Tapetul face parte din colecția %s%s. %s îl comercializează în România; nu este o marcă proprie.' % (
            esc(x['col'] or ''), (' – ' + TAPET.get(x['col'] or '', {}).get('prod')) if TAPET.get(x['col'] or '', {}).get('prod') else '', VANZATOR)))
        if f == 'tapet':
            q.append(('Câte role de %s îmi trebuie?' % C, 'Depinde de perimetrul camerei, înălțime și raportul de model. Ne trimiți dimensiunile și îți facem calculul gratuit.'))
        return q
    if x['acc']:
        q.append(('Pentru ce profile se folosește %s?' % C, 'Vezi lista „Cu ce produse se folosește” de mai sus; dacă ai dubii, scrie-ne codul profilului și îți confirmăm compatibilitatea.'))
        q.append(('Cine vinde %s?' % C, '%s comercializează produsul împreună cu profilele decorative compatibile.' % VANZATOR))
        return q
    lip = sis[0][2] if sis else 'adezivul recomandat de producător'
    q.append(('Cu ce adeziv se montează %s?' % C, 'Se lipește cu %s%s.' % (lip, '; îmbinările dintre bare se fac cu ' + sis[1][2] if len(sis) > 1 and sis[1][0] == 'îmbinare' else '')))
    if x['zona'] == 'int':
        q.append(('Se poate vopsi %s?' % C, 'Da. Profilul vine preamorsat din fabrică; se vopsește cu vopsea pe bază de apă, după uscarea adezivului.'
                  if b in ('Arstyl', 'Wallstyl', 'Nomastyl') else 'Da, cu vopsea pe bază de apă.'))
        if x['av'].get('umid') or b in ('Arstyl', 'Wallstyl'):
            q.append(('Pot monta %s în baie sau bucătărie?' % C, 'Da. Producătorul îl declară rezistent la umiditate, deci se poate folosi și în spații umede.'))
    else:
        if b == 'ADRo':
            q.append(('Rezistă %s la ploaie și îngheț?' % C, 'Da. Polistirenul expandat este acoperit cu rășină și nisip cuarțos, rezistent la umiditate, UV și cicluri de îngheț-dezgheț.'))
            q.append(('Pot lipi %s direct pe polistirenul termoizolației?' % C, 'Da, se lipește cu ADRo-Fix pe tencuială, beton, BCA, cărămidă sau termoizolație finisată; pentru elemente mari se poate adăuga fixare mecanică.'))
        elif b == 'Domostyl':
            q.append(('Rezistă %s la exterior?' % C, 'Da. Gama Domostyl este concepută de Noël & Marquet pentru fațade: rezistă la umiditate și la variațiile vremii și se vopsește în culoarea fațadei.'))
    if x['dim'].get('L') and f not in ('coloana',):
        q.append(('Ce lungime are o bară %s?' % C, '%s mm. La comandă adaugă 10%% rezervă pentru tăieturi.' % nr(x['dim']['L'])))
    q.append(('Cine produce %s și cine îl vinde?' % C, '%s%s. În România îl comercializează %s, care oferă și adezivii, sculele și consilierea pentru montaj.' % (
        ('Este produs de %s%s, gama %s' % (BR['prod'], (' (%s)' % BR['tara']) if BR.get('tara') else '', b)) if BR.get('prod') and BR['prod'] != b else
        ('Face parte din gama %s' % b if b else 'Producătorul este indicat pe fișa tehnică'), '', VANZATOR)))
    return q


def ldx(x):
    """câmpurile schema.org Product care au proprietate proprie (nu additionalProperty)"""
    A = {n: v for _, n, v in x['_atr']}
    r = {}
    for k, n in (('color', 'Culoare'), ('material', 'Material'), ('countryOfOrigin', 'Țara de origine'), ('pattern', 'Stil')):
        if A.get(n):
            r[k] = A[n]
    d = x['dim']
    for k, n in (('height', 'H'), ('depth', 'A'), ('width', 'L')):
        if d.get(n):
            r[k] = d[n]
    if d.get('d'):
        r['width'] = d['d']
    return r


def jsonld(x, faq, L_=()):
    ld = [{'@context': 'https://schema.org', '@type': 'Product', 'name': x['_h1'], 'sku': '⟦%d⟧' % x['i'], 'mpn': x['c'],
           'description': x['_meta'], 'url': '{B}' + x['_slug']}]
    if x['brand'] or x['col']:
        ld[0]['brand'] = {'@type': 'Brand', 'name': x['brand'] or x['col']}
    p = x['exp'] or {}
    if p.get('ean'):
        ld[0]['gtin13'] = p['ean']
    elif x['nmp'] and x['nmp'].get('ean'):
        ld[0]['gtin13'] = x['nmp']['ean']
    if x['brand'] in BRAND and BRAND[x['brand']]['prod'] != x['brand']:
        ld[0]['manufacturer'] = {'@type': 'Organization', 'name': BRAND[x['brand']]['prod']}
    X = ldx(x)
    for k in ('color', 'material', 'countryOfOrigin', 'pattern'):
        if X.get(k):
            ld[0][k] = X[k]
    for k in ('height', 'depth', 'width'):
        if X.get(k):
            ld[0][k] = {'@type': 'QuantitativeValue', 'value': X[k], 'unitCode': 'MMT'}
    ld[0]['itemCondition'] = 'https://schema.org/NewCondition'
    ld[0]['category'] = FAM[x['fam']][0] or 'Adezivi și accesorii'
    ld[0]['isRelatedTo'] = [{'@type': 'Product', 'name': y['_h1'], 'url': '{B}' + y['_slug']} for y, _ in inrudite(x, L_)[:6]]
    ld[0]['additionalProperty'] = [{'@type': 'PropertyValue', 'name': n, 'value': re.sub('<[^>]+>', '', v)} for _, n, v in x['_atr']]
    ld[0]['offers'] = {'@type': 'Offer', 'priceCurrency': 'RON', 'price': '{P}', 'availability': 'https://schema.org/InStock',
                       'seller': {'@type': 'Organization', 'name': VANZATOR}}
    if faq:
        ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': re.sub('<[^>]+>', '', q), 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', r)}} for q, r in faq]})
    hub = FAM[x['fam']][5]
    ld.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Acasă', 'item': '{B}'},
        {'@type': 'ListItem', 'position': 2, 'name': {'int': 'Profile decorative interior', 'ext': 'Profile decorative exterior', 'tap': 'Tapet', 'acc': 'Adezivi și accesorii'}[x['zona'] if x['zona'] in ('int', 'ext', 'tap', 'acc') else 'int'], 'item': '{B}' + hub},
        {'@type': 'ListItem', 'position': 3, 'name': x['_h1'], 'item': '{B}' + x['_slug']}]})
    return ld


def text_plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def exemple(R, rez, coduri=('Z11', 'FD3', 'NA108', 'FA10', '28811', 'IL2')):
    """exemple.md: câteva fișe complete, ușor de citit la revizie"""
    out = ['# Exemple de fișe SEO (cu prefix DF)\n', 'Generat de `genereaza.py`. Toate produsele: `seo.json`, `descrieri-seo.csv` și vizualizarea „Descrieri SEO” din aplicația comună.\n']
    for c in coduri:
        r = next((r for r in R if r['c'] == c), None)
        if not r:
            continue
        t = rez(r['d'])
        t = re.sub(r'<h2>(.*?)</h2>', r'\n\n### \1\n\n', t)
        t = re.sub(r'<h3>(.*?)</h3>', r'\n\n**\1**\n\n', t)
        t = re.sub(r'<li>', r'\n- ', t)
        t = re.sub(r'<tr><th>(.*?)</th><td>(.*?)</td></tr>', r'\n| \1 | \2 |', t).replace('<table>', '\n\n| Caracteristică | Valoare |\n|---|---|')
        t = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<a href="([^"]+)">(.*?)</a>', r'[\2](\1)', t)))
        out.append('\n---\n\n## %s\n\n- **Titlu SEO:** %s (%d caractere)\n- **Meta:** %s (%d caractere)\n- **Slug:** %s\n- **Cuvinte-cheie:** %s\n- **Cuvinte în descriere:** %d\n\n%s\n' % (
            rez(r['h1']), rez(r['t']), len(rez(r['t'])), rez(r['m']), len(rez(r['m'])), rez(r['s']), ', '.join(r['kw']), r['w'], t.strip()))
    open(os.path.join(D, 'exemple.md'), 'w').write('\n'.join(out))


def main():
    L = construieste()
    for x in L:
        x['_h1'], x['_title'], x['_meta'], x['_slug'] = titluri(x)
    rez = []
    for x in L:
        sis = sistem(x, L)
        sc = scule(x, L)
        rel = inrudite(x, L)
        x['_atr'] = atribute(x, sis, sc)
        d, faq, kw = descriere(x, L, rel, sis, sc)
        rez.append(dict(i=x['i'], l=x['l'], src=x['src'], inc=bool(x.get('inc')), c=x['c'], cd=x['cdf'], acc=x['acc'], n=x['n'], k=x['k'], fam=x['fam'], z=x['zona'],
                        b=x['brand'] or x['col'] or '', h1=x['_h1'], t=x['_title'], m=x['_meta'], s=x['_slug'],
                        hub=FAM[x['fam']][5], kw=kw[:5], d=d, faq=faq, atr=x['_atr'], ldx=ldx(x),
                        rel=[y['i'] for y, _ in rel], ad=[p['i'] for _, p, _ in sis if p], sc=[s['i'] for s in sc],
                        w=len(text_plain(d).split())))
    LD = {x['i']: jsonld(x, r['faq'], L) for x, r in zip(L, rez)}
    json.dump(rez, open(os.path.join(D, 'seo.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    cod = {r['i']: r for r in rez}

    def rezolva(s, df, base='https://decoflair.ro/', pret=''):
        s = re.sub(r'⟦(\d+)⟧', lambda m: cod[int(m.group(1))]['cd' if df else 'c'], s)
        s = re.sub(r'⟪(\d+)⟫', lambda m: slug(cod[int(m.group(1))]['cd' if df else 'c']), s)
        return s.replace('{B}', base).replace('{P}', pret)

    for df, fn in ((False, 'descrieri-seo.csv'),):  # varianta cu prefix DF se exportă din aplicația comună
        with open(os.path.join(D, fn), 'w', encoding='utf-8-sig', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['cod', 'cod_producator', 'brand', 'familie', 'zona', 'nume_produs_h1', 'titlu_seo', 'meta_descriere', 'slug', 'url_sugerat',
                        'cuvinte_cheie', 'atribute', 'descriere_html', 'faq', 'json_ld', 'profile_recomandate', 'adezivi_recomandati', 'scule_recomandate', 'nr_cuvinte'])
            for r in rez:
                R = lambda s: rezolva(s, df)
                w.writerow([r['cd'] if df else r['c'], r['c'], r['b'], r['fam'], r['z'], R(r['h1']), R(r['t']), R(r['m']), R(r['s']),
                            'https://decoflair.ro/' + R(r['s']), ', '.join(r['kw']), R('; '.join('%s: %s' % (n, re.sub('<[^>]+>', '', v)) for _, n, v in r['atr'])), R(r['d']),
                            R(' | '.join('%s – %s' % (q, re.sub('<[^>]+>', '', a_)) for q, a_ in r['faq'])),
                            R(json.dumps(LD[r['i']], ensure_ascii=False)),
                            ', '.join(cod[j]['cd' if df else 'c'] for j in r['rel']), ', '.join(cod[j]['c'] for j in r['ad']),
                            ', '.join(cod[j]['c'] for j in r['sc']), r['w']])
    exemple(rez, lambda t: rezolva(t, True))
    ws = sorted(r['w'] for r in rez if not r['acc'])
    print(len(rez), 'produse; cuvinte median', ws[len(ws) // 2], 'min', ws[0], 'max', ws[-1],
          '; seo.json', os.path.getsize(os.path.join(D, 'seo.json')) // 1024, 'KB')


if __name__ == '__main__':
    main()
