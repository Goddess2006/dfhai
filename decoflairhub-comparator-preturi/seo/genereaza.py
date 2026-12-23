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
CUL = json.load(open(os.path.join(D, 'culori-tapet.json'))) if os.path.exists(os.path.join(D, 'culori-tapet.json')) else {}  # culori_tapet.py
VANZATOR = 'Deco&Flair Hub'
SEL_EXT = os.path.join(ROOT, 'decoflairhub-selectie-exterior', 'selectie', 'selectie-exterior.csv')
SEL_NUME = {'Ancadramente': 'Ancadrament decorativ fereastra %s', 'Cornișe': 'Cornisa decorativa exterior %s',
            'Solbancuri': 'Solbanc decorativ fereastra %s', 'Capace gard': 'Capac stalp gard %s', 'Chei de boltă': 'Cheie de bolta fereastra %s',
            'Capiteluri pilastru': 'Capiteliu pilastru %s', 'Console / decor': 'Consola fereastra %s', 'Colțare / bosaje': 'Coltar exterior %s',
            'Ornamente 3D': 'Accent 3D %s', 'Ornamente': 'Accent 3D %s', 'Coloane': 'Coloana decorativa %s',
            'Coloane / ornamente': 'Coloana decorativa exterior %s', 'Panouri / plăci': 'Panou decorativ fatada %s',
            'XPS 1,2 m (linie DIY)': '%s'}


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
    if c == 'FIERASTRAU 60CM':  # lama are 55 cm
        return 'FIERASTRAU 55CM'
    if acc:
        return c
    if c in CODURI_DF:
        return CODURI_DF[c]
    m = re.match(r'^N([A-Z]+)(\d+)(.*)$', c)
    if m:
        return 'DF' + m.group(1) + m.group(2) + m.group(3)
    m = re.match(r'^RE(MA\d+)(.*)$', c)  # REMA16 -> DFMA16 (fără „RE”)
    if m:
        return 'DF' + m.group(1) + m.group(2)
    m = re.match(r'^(MA\d+)(.*)$', c)  # MA16 (același profil, fără rășină) -> DFMA16S, ca să nu se dubleze
    if m:
        return 'DF' + m.group(1) + 'S' + m.group(2)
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
    'XPS': dict(prod='', tara='', mat='polistiren extrudat (XPS), cu celule închise', matS='polistiren extrudat',
                fapt='polistirenul extrudat absoarbe foarte puțină apă, este rigid și se taie ușor; elementul se vopsește după montaj, în culoarea fațadei'),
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
    'panou_ext': ('Panou decorativ fațadă exterior', 'Panou fațadă', 'm', 'ext', 'ornament_ext', 'profile-decorative-exterior'),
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
           'cornisa_ext', 'brau_ext', 'termosistem', 'coltar_ext', 'gard_coama', 'barna', 'panou_ext')
AFIS = {'Tip Panel ROBERTO CAVALLI': 'Roberto Cavalli panou', 'Dolce&Gabbana TCW': 'Dolce & Gabbana'}


def proza(f):
    t = FAM[f][0].lower()
    for a_, b_ in ((' fereastră exterior', ' pentru fereastră, la exterior'), (' fațadă exterior', ' pentru fațadă'), (' tavan', ' pentru tavan'),
                   (' perete', ' pentru perete'), (' fațadă', ' pentru fațadă'), ('bandă led', 'bandă LED')):
        t = t.replace(a_, b_)
    return t.replace('pentru pentru', 'pentru')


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
    'panou_ext': ['brau_ext', 'cornisa_ext', 'ancadrament', 'coltar_ext'],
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
    if s.startswith('panou'): return 'panou_ext' if 'fatada' in s else 'panou'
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
    if ' xps ' in s or 'extrudat' in s:
        return 'XPS'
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
    nc = lambda z: re.sub(r'[^A-Z0-9]', '', z.upper())
    coduri = {nc(y['c']) for y in out}
    if os.path.exists(SEL_EXT):
        for r in csv.DictReader(open(SEL_EXT, encoding='utf-8-sig')):
            c, fam = r['cod'].strip(), r['familie']
            if nc(c) in coduri or fam not in SEL_NUME:
                continue
            if r['pe_decoflair_ro'] != 'NU':
                if not r['nume_site']:
                    continue
                n = r['nume_site']
                coduri.add(nc(c))
                out.append(dict(c=c, n=n, k=fam, l=slug(n), src='sel', inc=False))
                continue
            if fam.startswith('XPS'):
                n, m = xps_nume(c, r['dedeman_produs'])
            else:
                m = re.match(r'(\d+)\s*x\s*(\d+)\s*mm\s*L\s*=\s*(\d+)', r['dimensiuni_matrita'] or '')
                n = SEL_NUME[fam] % c + (' %sX%sX%s' % m.groups() if m else '')
            coduri.add(nc(c))
            out.append(dict(c=c, n=n, k=fam, l=slug(n), src='sel', inc=not m))
    return out


def xps_nume(c, ded):
    """linia XPS de 1,2 m: numele și dimensiunile din listarea Dedeman (mm); fără listare rămâne de completat"""
    tip = 'Ancadrament decorativ fereastra'
    if ded:
        lo = low(ded)
        tip = 'Solbanc decorativ fereastra' if lo.startswith('solbanc') else 'Cornisa decorativa exterior' if lo.startswith('cornisa') else tip
        m = re.search(r'(\d+)\s*x\s*(\d+)\s*x\s*(\d+)\s*(mm|cm)', lo)
        if m:
            v = [int(z) * (10 if m.group(4) == 'cm' else 1) for z in m.groups()[:3]]
            Lg = max(v)
            v.remove(Lg)
            return '%s XPS %s %sX%sX%s' % (tip, c, v[0], v[1], Lg), True
    return '%s XPS %s, lungime 1200 mm' % (tip, c), False


SET_COLT = re.compile(r'^(.+?)(C90|CFC)$')


def nume_set_colt(cod, mama, fam):
    return 'Set colțuri %s pentru %s %s' % (cod, 'ancadramentul' if fam == 'ancadrament' else 'solbancul', mama)


_MAT = None


def dim_matrita(c):
    """dimensiunile din centralizatorul de matrițe (matrite/sectiuni.json), când numele și fișele nu le au"""
    global _MAT
    if _MAT is None:
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'matrite', 'sectiuni.json')
        _MAT = {k: v for k, v in json.load(open(f)).items() if v.get('w')} if os.path.exists(f) else {}
    k = re.sub(r'^SIDDINGPANEL', 'SIDDING', re.sub(r'\s+', '', str(c or '')).upper())
    e = _MAT.get(k)
    return dict(H=e['w'], A=e['d'], L=float(e.get('L') or 2000)) if e else None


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
        x['dim'] = x['dim'] or dim_matrita(x['c']) or x['dim']
        x['cdf'] = cod_df(x['c'], x['acc'])
        x['av'] = avantaje(nmp)
        x['st'] = stiluri(nmp)
        if x['acc'] and re.search(r'eps', x['c'] + ' ' + x['n'], re.I):
            x['zona'] = 'int'  # ADRo-EPS: doar interior, doar pentru baghetele LX (Dynamic)
        elif x['fam'] == 'termosistem' or x['brand'] == 'ADRo':
            x['zona'] = 'ext'
        elif x['brand'] == 'Domostyl':
            x['zona'] = 'ext'
        else:
            x['zona'] = FAM[x['fam']][3]
        # Domostyl e linie de fațadă: profilele ei sunt pentru exterior chiar dacă numele nu spune
        if x['brand'] == 'Domostyl' and x['fam'] in ('cornisa', 'brau', 'profil'):
            x['fam'] = {'cornisa': 'cornisa_ext', 'brau': 'brau_ext', 'profil': 'brau_ext'}[x['fam']]
    # coduri cu C90 / CFC în coadă = set de colțuri pentru codul-mamă (NA102C90 → ancadramentul NA102, NS111CFC → solbancul NS111)
    pe_cod = {re.sub(r'\s+', '', x['c']).upper(): x['i'] for x in L}
    for x in L:
        m = SET_COLT.match(re.sub(r'\s+', '', x['c']).upper())
        if m:
            x['mama_c'], x['mama'] = m[1], pe_cod.get(m[1])
            x['fam'], x['zona'] = ('ancadrament' if m[2] == 'C90' else 'solbanc'), 'ext'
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
    if b == 'ADRo':  # kitul de montaj exterior: lipire + îmbinare + finisare (exclusiv pentru exterior)
        return [('lipire', g('Adro-Fix4'), 'adeziv de lipire ADRo-Fix'),
                ('îmbinare', g('ADRo-Kit A+B', '3kg'), 'ADRo-Kit A+B pentru îmbinări'),
                ('finisare', g('Adro-Quartz1.5'), 'rășină de finisare ADRo-Quartz, pentru rosturi și suprafață'),
                ('amorsă (opțional)', g('Adro-Prime4'), 'amorsă ADRo-Prime, dacă urmează vopsirea'),
                ('vopsea (opțional)', g('Adro-Optim4'), 'vopsea de fațadă ADRo-Optim')]
    if b == 'XPS':  # ADRo-Fix, ADRo-Kit A+B și ADRo-Quartz se folosesc la toate profilele de fațadă
        return [('lipire', g('Adro-Fix4'), 'adeziv de lipire pentru fațadă ADRo-Fix'),
                ('îmbinare', g('ADRo-Kit A+B', '3kg'), 'ADRo-Kit A+B pentru îmbinări'),
                ('chituire', g('Adro-Quartz1.5'), 'rășină de chituire ADRo-Quartz, pentru rosturi'),
                ('amorsă', g('Adro-Prime4'), 'amorsă ADRo-Prime, înainte de vopsire'),
                ('vopsea', g('Adro-Optim4'), 'vopsea de fațadă ADRo-Optim')]
    if b == 'Domostyl':
        return [('lipire', None, 'adezivul hibrid recomandat de producător (Domostyl Hybrid)'),
                ('amorsă', g('Adro-Prime4'), 'amorsă pentru fațadă ADRo-Prime'),
                ('vopsea', g('Adro-Optim4'), 'vopsea de fațadă pe bază de apă, de exemplu ADRo-Optim')]
    if b == 'Dynamic':  # ADRo-EPS se folosește doar la baghetele LX (Dynamic)
        return [('lipire', g('ADROEPS1.5'), 'adeziv pentru profile din polistiren ADRo-EPS'),
                ('chituire', g('Adro-EpsTub'), 'ADRo-EPS în tub, pentru rosturi și finisare')]
    if f == 'riflaj':
        return [('lipire', None, 'adeziv de montaj pentru panouri, aplicat în benzi verticale')]
    return [('lipire', g('Adefix'), 'adeziv de lipire Adefix'),
            ('îmbinare', g('Adefix+'), 'adeziv de îmbinare Adefix Plus'),
            ('amorsă', g('Adro-Prime1'), 'amorsă ADRo-Prime (dacă suportul o cere)')]


def scule(x, L):
    if x['fam'] in ('tapet', 'mostra', 'riflaj') or x['acc']:
        return []
    r = [gaseste(L, 'FIERASTRAU 60CM') or gaseste(L, 'FIERASTRAU 55CM')]  # codul NMC e „60CM”, lama are 55 cm
    if x['zona'] == 'int' and x['fam'] in ('cornisa', 'cornisa_led', 'plinta', 'plinta_led', 'brau', 'profil', 'profil_led', 'bagheta'):
        r.insert(0, gaseste(L, 'AD MITRE BOX'))
    return [s for s in r if s]


def h_(x):
    d = x['dim']
    return d.get('H') or d.get('d') or 0


def baza(x):
    return re.sub(r'(\s*-?\s*1[.,]25|\s*-\s*\d+\s*cm.*)$', '', x['c']).strip().upper()


def variante(x, L):
    return [y for y in L if y['i'] != x['i'] and not y['acc'] and not y.get('mama_c') and baza(y) == baza(x) and y['fam'] == x['fam']]


def inrudite(x, L):
    """profile din aceeași familie (dimensiuni apropiate, același brand) + familii complementare"""
    if x['acc']:
        return []
    pool = [y for y in L if y['i'] != x['i'] and not y['acc'] and not y.get('mama_c') and baza(y) != baza(x)]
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
        fams, br = None, ('Dynamic',)
    elif 'adro' in s:
        fams, br = None, ('ADRo',)
    elif 'adefix' in s or 'akfix' in s:
        fams, br = None, ('Arstyl', 'Wallstyl', 'Nomastyl')
    else:
        fams, br = None, ('Arstyl', 'Wallstyl', 'Nomastyl')
    r = [y for y in L if not y['acc'] and not y.get('mama_c') and (fams and y['fam'] in fams or br and y['brand'] in br)]
    vaz, out = set(), []
    for y in r:
        if y['fam'] not in vaz:
            vaz.add(y['fam'])
            out.append(y)
    return out[:6]


# ---------------------------------------------------------------- titluri
def adj(gen, m, f):
    return f if gen == 'f' else m


def cul_tapet(x):
    k = CUL.get(x['c']) or CUL.get(re.sub(r'^M(OSTRA)?[-_ ]?', '', x['c'])) or CUL.get(re.sub(r'\D', '', x['c']))
    return k


def culoare(x):
    if x['fam'] in ('tapet', 'mostra'):
        k = cul_tapet(x)
        if not k or not k['c']:
            return ''
        c = k['c'][:2]
        return ' și '.join(c) if len(c) == 2 and c[0].split()[0] != c[1].split()[0] else c[0]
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
            cu = culoare(x)
            h1 = 'Tapet %s %s, %s%s lavabil%s' % (col, C, (cu + ', ') if cu else '', mat, (', ' + ('rolă ' if 'fasi' not in rl else '') + rl) if rl else '')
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
    if x.get('mama_c'):
        P = '⟦%d⟧' % x['mama'] if x.get('mama') is not None else x['mama_c']
        ce = 'ancadramentul' if f == 'ancadrament' else 'solbancul'
        dm = fdim(x['dim'])
        h1 = ', '.join(p for p in (nume_set_colt(C, P, f), 'ADRo', BRAND.get(b, {}).get('matS', ''), dm, culoare(x)) if p)
        lenC = 2 * (max(len(x['c']), len(x['cdf'])) - len(C))
        cand = ['Set colțuri pentru %s %s | Deco&Flair' % (ce, P), 'Set colțuri %s %s | Deco&Flair' % (f, P), 'Set colțuri %s %s' % (f, P)]
        t = next((c for c in cand if len(c) + lenC <= 62), cand[-1])
        meta = ('Set de colțuri %s pentru %s %s ADRo%s: %s se îmbină curat, fără tăieturi la 45°. Vândut de %s.'
                % (C, ce, P, (', ' + dm) if dm else '', 'colțurile ferestrei' if f == 'ancadrament' else 'capetele solbancului', VANZATOR))
        return h1, t, meta, 'set-colturi-%s-⟪%d⟫' % (f, x['i'])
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
            pl, ph, unde = V(x, 'sc', [(4.0, 2.7, 'un perete de accent'), (3.2, 2.6, 'peretele din spatele patului'), (3.6, 2.8, 'peretele de TV'),
                                       (2.6, 2.5, 'un hol'), (5.0, 2.75, 'peretele principal al livingului'), (3.0, 3.0, 'un perete înalt de recepție')])
            fasii_rola = int(l // (ph + r)) or 1
            fasii = math.ceil(pl / w)
            role = math.ceil(fasii / fasii_rola)
            t = V(x, 'ct', ['<p>Rola are {w} m lățime și {l} m lungime{rp}. Pentru {unde} de {pl} m lățime și {ph} m înălțime ai nevoie de {fa} fâșii; dintr-o rolă ies {fr} fâșii{ri}, deci comanzi <strong>{ro}</strong>.</p>',
                            '<p>Exemplu de calcul pentru {unde} ({pl} x {ph} m): la {w} m lățime de rolă îți trebuie {fa} fâșii. O rolă de {l} m dă {fr} fâșii{ri}, așa că necesarul este de <strong>{ro}</strong>.</p>',
                            '<p>Împarte lățimea peretelui la {w} m (lățimea rolei) și afli câte fâșii îți trebuie; împarte lungimea rolei, {l} m, la înălțimea peretelui{rp2} și afli câte fâșii ies dintr-o rolă. Pentru {unde} de {pl} x {ph} m: {fa} fâșii, {fr} pe rolă, adică <strong>{ro}</strong>.</p>'])
            t = t.format(w=nr(w), l=nr(l), rp=(', cu raport de model de %s' % rep) if rep else '', rp2=(' plus raportul de model (%s)' % rep) if rep else '',
                         unde=unde, pl=nr(pl), ph=nr(ph), fa=fasii, fr=fasii_rola, ri=' (am inclus raportul de model)' if r else '',
                         ro='%d %s' % (role, 'role' if role > 1 else 'rolă'))
            return t + V(x, 'cu', ['<p>Pentru o cameră întreagă, adună pereții și scade ușile și ferestrele mari. Calculul exact ți-l facem gratuit.</p>',
                                   '<p>Ne trimiți dimensiunile și îți calculăm gratuit rolele pentru toată camera.</p>',
                                   '<p>Comandă toate rolele odată, din același lot de fabricație, ca nuanța să fie identică.</p>'])
        return ('<p>Panoul se livrează în fâșii numerotate care formează împreună decorul (%s). Măsoară peretele și alege varianta care îl acoperă, '
                'cu 5–10 cm rezervă pe fiecare latură pentru ajustare.</p>') % esc(s)
    if f == 'mostra':
        return '<p>Mostra are 50 x 50 cm: suficient ca să vezi culoarea la lumina zilei și seara, lângă mobilier și pardoseală.</p>'
    if f in ('cornisa', 'cornisa_led', 'plinta', 'plinta_led', 'brau', 'profil', 'profil_led', 'bagheta', 'cornisa_ext', 'brau_ext') and Lm:
        if x['zona'] == 'ext':
            la, lu = V(x, 'sc', [(10, 8), (12, 9), (9, 7), (14, 10), (11, 8), (8, 6)])
            per = 2 * (la + lu)
            buc = math.ceil(per * 1.1 / Lm)
            return V(x, 'ct', ['<p>Exemplu: pentru o casă cu amprenta de {la} x {lu} m, perimetrul fațadei este {per} m. Cu bare de {Lm} m și 10% rezervă pentru tăieturi și colțuri, ai nevoie de <strong>{buc} bucăți</strong> {C}.</p>',
                               '<p>O casă de {la} x {lu} m are {per} m de fațadă pe contur. Adaugă 10% pentru colțuri și împarte la {Lm} m: îți trebuie <strong>{buc} bucăți</strong> {C}.</p>',
                               '<p>Formula pentru fațadă: perimetrul × 1,1 ÷ {Lm} m. La o casă de {la} x {lu} m (perimetru {per} m) rezultă <strong>{buc} bare</strong> {C}.</p>']).format(
                la=la, lu=lu, per=per, Lm=nr(Lm), buc=buc, C=C)
        la, lu, cam = V(x, 'sc', [(3, 3.5, 'un dormitor'), (3.5, 4.2, 'un birou'), (4, 5, 'un living mic'), (4.5, 6, 'o sufragerie'), (3, 4, 'o cameră de copii'), (5, 6.5, 'un living mare'), (2, 4, 'un hol')])
        per = 2 * (la + lu)
        buc = math.ceil(per * 1.1 / Lm)
        t = V(x, 'ct', ['<p>Exemplu: {cam} de {la} x {lu} m are perimetrul de {per} m. Cu bare de {Lm} m și 10% rezervă pentru tăieturile la 45° din colțuri, ai nevoie de <strong>{buc} bucăți</strong> {C}. Formula: perimetrul (m) × 1,1 ÷ {Lm}.</p>',
                        '<p>Să luăm {cam} de {la} x {lu} m: perimetrul este {per} m. Adaugi 10% pentru colțuri și tăieturi și împarți la lungimea barei ({Lm} m): rezultă <strong>{buc} bucăți</strong> {C}.</p>',
                        '<p>Calculul e simplu: perimetrul camerei × 1,1 ÷ {Lm} m. Pentru {cam} de {la} x {lu} m (perimetru {per} m) ies <strong>{buc} bare</strong> {C}.</p>',
                        '<p>Pentru {cam} de {la} x {lu} m comanzi <strong>{buc} bucăți</strong> {C}: {per} m de perimetru, plus 10% rezervă, împărțit la {Lm} m cât are o bară.</p>'])
        t = t.format(cam=cam, la=nr(la), lu=nr(lu), per=nr(per), Lm=nr(Lm), buc=buc, C=C)
        if f.startswith('plinta'):
            t += V(x, 'cu', ['<p>La plinte scade lățimea ușilor din perimetru.</p>', '<p>Plinta se oprește la uși, așa că scazi lățimea lor din perimetru.</p>'])
        return t
    if f == 'ancadrament' and Lm:
        fl, fi = V(x, 'sc', [(1.2, 1.4), (1.0, 1.2), (1.5, 1.5), (0.9, 1.2), (1.8, 1.5), (0.6, 0.6)])
        per = 2 * fi + fl + 4 * (d.get('H') or 100) / 1000
        buc = math.ceil(per * 1.1 / Lm)
        return V(x, 'ct', ['<p>Exemplu: pentru o fereastră de {fl} x {fi} m ancadrată pe trei laturi (sus și pe ambele părți), lungimea necesară, cu tăieturile la 45°, este de aproximativ {per} m. Cu bare de {Lm} m înseamnă <strong>{buc} {u}</strong> pe fereastră. Dacă ancadrezi și partea de jos, adaugă încă o lățime de fereastră sau folosește un solbanc.</p>',
                           '<p>La o fereastră de {fl} x {fi} m, ancadramentul pe sus și pe laturi măsoară cam {per} m, cu tot cu colțurile la 45°. Din bare de {Lm} m ies <strong>{buc} {u}</strong> pe fereastră; partea de jos o rezolvi cu un solbanc.</p>',
                           '<p>Socotește pe fereastră: două înălțimi + o lățime + colțurile. Pentru {fl} x {fi} m rezultă circa {per} m, adică <strong>{buc} {u}</strong> de {Lm} m. Înmulțește cu numărul de ferestre de același fel.</p>']).format(
            fl=nr(fl), fi=nr(fi), per=nr(round(per, 1)), Lm=nr(Lm), buc=buc, u='bucăți' if buc > 1 else 'bucată')
    if f == 'solbanc' and Lm:
        return V(x, 'ct', ['<p>Lungimea unui solbanc = lățimea golului de fereastră + câte 5–10 cm de fiecare parte, ca să depășească ancadramentul. O bară de {Lm} m acoperă o fereastră de până la aproximativ {F} m; la ferestre mai mari se îmbină două bare.</p>',
                           '<p>Un solbanc se comandă pe fereastră: lățimea golului plus 10–20 cm în total. Cu {Lm} m pe bară, {C} acoperă ferestre de până la circa {F} m dintr-o singură bucată.</p>',
                           '<p>Pentru fiecare fereastră îți trebuie o bucată, dacă golul are cel mult {F} m; peste această lățime îmbini două bare de {Lm} m.</p>']).format(Lm=nr(Lm), F=nr(round(Lm - 0.2, 2)), C=C)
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
    return V(x, 'ct', ['<p>Se comandă la bucată. Spune-ne câte ferestre, coloane sau puncte decorative ai în proiect și îți calculăm setul complet, cu adezivi.</p>',
                       '<p>Numărul de bucăți depinde de compoziție: o bucată pe element decorativ. Trimite-ne o schiță sau o fotografie și îți propunem necesarul.</p>',
                       '<p>Se vinde la bucată. Pentru un proiect cu mai multe elemente, îți facem lista completă, cu adezivii și materialele de finisare.</p>'])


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


def _descriere_veche():
    pass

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
    g(G, 'Tip produs', ('Set colțuri ' + ('ancadrament' if f == 'ancadrament' else 'solbanc')) if x.get('mama_c') else FAM[f][0] or re.sub(r'\s+', ' ', x['n']).strip())
    g(G, 'Brand', b if b else (x['col'] and TAPET.get(x['col'], {}).get('prod', '').split(' (')[0]))
    g(G, 'Gamă / colecție', x['col'] or (b if b in ('Arstyl', 'Wallstyl', 'Nomastyl', 'Domostyl') else ''))
    g(G, 'Model', esc('FIERASTRAU 55CM (lamă 55 cm)' if x['c'] == 'FIERASTRAU 60CM' else x['c']))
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
        k = cul_tapet(x)
        if k:
            g(G, 'Nuanțe dominante', ', '.join(k['c']))
            g(G, 'Ton', {'cald': 'cald', 'rece': 'rece', 'neutru': 'neutru'}[k['ton']])
            g(G, 'Contrast motiv', k['contrast'])
            g(G, 'Luminozitate', k['lum'])
            if k['dungi']:
                g(G, 'Model', 'cu dungi verticale')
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
    g(VAN, 'Comercializat de', VANZATOR + ' (distribuitor)')
    ord_ = [G, DIM, MAT, PROP, MON, PAC, VAN]
    A.sort(key=lambda t: ord_.index(t[0]) if t[0] in ord_ else 99)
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


def _intrebari_veche():
    pass

# ---------------------------------------------------------------- variație de text (fiecare produs primește altă combinație de formulări)
def V(x, slot, opts):
    """o formulare din listă, stabilă pentru produs și diferită între produse"""
    return alege(x['c'] + '|' + x['n'] + '|' + slot, opts)


def amesteca(x, slot, lst):
    return sorted(lst, key=lambda z: hashlib.md5((x['c'] + '|' + x['n'] + '|' + slot + '|' + str(z)).encode()).hexdigest())


def un(f):
    return 'o' if FAM[f][2] == 'f' else 'un'


FORMA = [(r'central curve|gentle curve|soft curve|curved', 'o curbă care lasă o umbră fină'), (r'flut', 'caneluri fine'),
         (r'stepped|steps', 'trepte succesive care prind lumina'), (r'bead|pearl', 'un șir de perle în relief'),
         (r'acanth|leaf|leaves|foliage', 'motive vegetale cu frunze'), (r'egg', 'motivul clasic ou-și-săgeată'), (r'dentil', 'denticuli clasici'),
         (r'clean line|straight line|sleek', 'linii drepte, curate'), (r'rounded|round', 'forme rotunjite'), (r'concave', 'un profil concav'),
         (r'convex', 'un profil convex'), (r'groove', 'o canelură care desenează o linie de umbră'), (r'geometric', 'un desen geometric'),
         (r'smooth', 'o suprafață netedă'), (r'shadow', 'un joc discret de umbre'), (r'line detail|lines', 'detalii liniare'),
         (r'wave|ondul', 'o linie ondulată'), (r'rope|twist', 'un motiv răsucit, ca o funie'), (r'cove|coving', 'o formă de gât (cove) clasică')]


def forme(x):
    t = low((x['nmp'] or {}).get('descriere_en', ''))
    out = []
    for rx, ro in FORMA:
        if re.search(rx, t) and ro not in out:
            out.append(ro)
    return out[:3]


HOOK = {
    'int': ['rezolvă o problemă concretă și, în același timp, schimbă atmosfera camerei.',
            'este genul de detaliu care face diferența dintre „gata” și „bine finisat”.',
            'aduce un plus de arhitectură fără lucrări grele și fără mizerie.',
            'transformă un perete obișnuit într-unul care pare proiectat.',
            'se montează într-o zi și se vede în fiecare zi.',
            'adaugă relief și umbră acolo unde camera pare plată.',
            'dă finisajului acea linie curată pe care o observi abia când lipsește.'],
    'ext': ['dă fațadei relief și umbră fără greutatea pietrei.',
            'este detaliul care face o casă să pară construită, nu doar tencuită.',
            'se lipește direct pe fațadă și schimbă felul în care casa se vede de la stradă.',
            'aduce aer arhitectural unei fațade simple, fără schelă grea și fără cofraje.',
            'completează termoizolația cu un element care ține la vreme.',
            'marchează golurile și liniile casei, așa cum o făceau zidarii de odinioară, dar într-o zi de lucru.'],
}
ZONA_LOC = {
    'int': ['living', 'dormitor', 'hol', 'birou', 'sufragerie', 'camera copiilor', 'recepție', 'restaurant', 'hotel', 'showroom'],
    'ext': ['case noi', 'renovări de fațadă', 'vile', 'blocuri reabilitate termic', 'pensiuni', 'clădiri de birouri', 'case de vacanță'],
}
DISTRIB = [
    '{V} este distribuitor {b} și îl livrează împreună cu adezivii și sculele necesare.',
    'Îl găsești la {V}, distribuitor {b}, alături de adezivul și sculele potrivite.',
    'Distribuitorul {V} îți pune la dispoziție produsul împreună cu sistemul complet de montaj.',
    'Comandă-l de la {V}, distribuitor {b}: primești și recomandarea de adeziv, și calculul de cantități.',
    '{V} îl are în ofertă ca distribuitor {b}, împreună cu tot ce îți trebuie pentru montaj.',
]


def distrib(x, slot='ds'):
    b = x['brand']
    bb = b if b and b not in ('XPS',) else 'de profile decorative'
    return V(x, slot, DISTRIB).format(V=VANZATOR, b=bb)


EXTRA_PROB = {
    'cornisa': ['face trecerea dintre culoarea peretelui și albul tavanului fără linie tremurată de pensulă',
                'pune în valoare o lustră sau un tavan înalt',
                'dă camerei un contur finit, ca într-un apartament renovat de designer'],
    'plinta': ['face curățenia mai ușoară, fără praf adunat în colțul pardoselii',
               'înlocuiește plinta subțire de MDF cu un detaliu cu prezență',
               'se poate vopsi în culoarea peretelui pentru un aspect continuu'],
    'brau': ['marchează înălțimea unei lambriuri fără lemn', 'pune în valoare un perete de accent'],
    'profil': ['încheie elegant marginea unui panou, a unui tapet sau a unei plăci', 'ajută la alinierea vizuală a ușilor și ferestrelor'],
    'bagheta': ['transformă un perete gol într-un fundal pentru tablouri', 'se potrivește și pe uși plane, pentru un aspect clasic'],
    'ancadrament': ['corectează vizual ferestrele mici sau așezate inegal', 'dă unei case noi aerul unei clădiri clasice',
                   'protejează muchia golului de fereastră de lovituri și de apă'],
    'solbanc': ['ascunde marginea tablei de pervaz, dacă există', 'dă greutate vizuală bazei ferestrei'],
    'cornisa_ext': ['umbrește ușor partea de sus a fațadei, care altfel pare neterminată', 'dă proporție caselor cu streașină scurtă'],
    'brau_ext': ['ascunde trecerea dintre două tipuri de finisaj', 'marchează nivelul planșeului pe fațadă'],
    'coloana': ['marchează intrarea principală', 'dă proporție unei terase sau unui foișor'],
    'panou_ext': ['adaugă relief pe suprafețe mari de fațadă, fără lucrări de zidărie', 'creează zone de accent între ferestre sau pe soclu',
                  'se lipește direct pe termoizolație'],
    'termosistem': ['protejează soclul de lovituri și de stropi'],
    'panou': ['face dintr-un perete de TV sau de la capul patului un punct de atracție'],
}
PROBLEME['panou_ext'] = ['dă relief unei fațade plate', 'marchează zone de accent pe fațadă', 'aspect de fațadă lucrată, fără greutatea pietrei']
LOC.setdefault('panou_ext', 'suprafețele de fațadă, soclu, zonele dintre ferestre')

AMBIENT_X = {
    'int': ['O cameră cu profile are profunzime: lumina dimineții desenează alte umbre decât lumina de seară, iar pereții nu mai par simple suprafețe vopsite.',
            'Detaliile de relief fac legătura dintre stilul mobilierului și arhitectura camerei; fără ele, chiar și piesele scumpe par așezate pe un fundal neterminat.',
            'Un perete cu profile seamănă cu un costum croit pe măsură: nu atrage atenția prin el însuși, dar totul arată mai bine.'],
    'ext': ['Seara, când lumina vine din lateral, umbrele profilelor dau fațadei volum și o fac să pară mai solidă decât este.',
            'O casă cu detalii de fațadă se recunoaște de la colțul străzii; contururile bine proporționate îi dau o identitate clară.',
            'Profilele de fațadă leagă ferestrele, ușile și streașina într-un desen coerent, ca într-un proiect de arhitectură.'],
}
for z_, l_ in AMBIENT_X.items():
    AMBIENT[z_] = AMBIENT[z_] + l_


def h_prop(x):
    """o frază despre proporții, calculată din dimensiunile produsului"""
    d, f = x['dim'], x['fam']
    H, A, Lg = d.get('H') or 0, d.get('A') or 0, d.get('L') or 0
    C = '⟦%d⟧' % x['i']
    out = []
    if f in ('cornisa', 'cornisa_led') and H:
        if H < 60:
            cam = '2,4–2,6 m'
        elif H < 100:
            cam = '2,5–2,8 m'
        elif H < 140:
            cam = '2,7–3,1 m'
        else:
            cam = '2,8 m sau mai mult'
        out.append(V(x, 'p1', ['Cu %s mm pe verticală%s, %s se potrivește camerelor cu înălțimea de %s.',
                                'La %s mm înălțime%s, %s este proporționat pentru camere de %s.',
                                'Regula practică: cu cât tavanul e mai înalt, cu atât cornișa poate fi mai mare; la %s mm%s, %s se simte bine în camere de %s.'])
                   % (nr(H), (' și %s mm pe tavan' % nr(A)) if A else '', C, cam))
        if A:
            out.append(V(x, 'p2', ['Acoperă o bandă de %s mm pe perete și %s mm pe tavan, deci ascunde fisurile din colț aflate în această zonă.',
                                    'Fisurile de la îmbinarea perete–tavan dispar dacă rămân în banda de %s x %s mm acoperită de profil.'])
                       % (nr(H), nr(A)))
    elif f in ('plinta', 'plinta_led') and H:
        if H <= 60:
            t = 'discretă, potrivită interioarelor minimaliste și ușilor cu toc subțire'
        elif H <= 100:
            t = 'de înălțime standard, care merge în aproape orice cameră'
        else:
            t = 'înaltă, cu aer clasic, potrivită camerelor de peste 2,7 m și ușilor cu ancadrament lat'
        out.append(V(x, 'p1', ['La %s mm, %s este o plintă %s.', 'Înălțimea de %s mm face din %s o plintă %s.']) % (nr(H), C, t))
        if A:
            out.append(V(x, 'p2', ['Grosimea de %s mm %s.', 'Cu %s mm grosime, %s.']) % (
                nr(A), 'acoperă comod rostul de dilatație obișnuit al parchetului' if A >= 12 else 'o face potrivită pardoselilor cu rost mic, cum sunt gresia sau vinilul lipit'))
    elif f in ('ancadrament', 'arcada') and H:
        fe = H * 9 / 1000
        out.append(V(x, 'p1', ['Un ancadrament arată proporționat când lățimea lui este cam o zecime din lățimea ferestrei: la {H} mm, {C} se potrivește ferestrelor de până la aproximativ {F} m.',
                                'Pentru proporții echilibrate, {H} mm de ancadrament merg bine pe ferestre de circa {F} m lățime; {C} nu „sufocă” fereastra.',
                                'Lat de {H} mm, {C} este potrivit pentru ferestre de până la circa {F} m; la ferestre mai mari se aleg profile mai late.'])
                   .format(H=nr(H), C=C, F=nr(round(fe, 1))))
        if A:
            out.append(V(x, 'p2', ['Iese %s mm din planul fațadei, suficient ca să lase o umbră vizibilă.',
                                    'Adâncimea de %s mm dă relief fără să încarce fațada.']) % nr(A))
    elif f == 'solbanc' and (H or A):
        dep = max(H, A)
        out.append(V(x, 'p1', ['Solbancul trebuie să depășească fațada finită cu 30–40 mm, ca apa să picure în afara peretelui; cu %s mm, %s se potrivește termoizolațiilor de până la circa %s mm.',
                                'Cu o adâncime de %s mm, %s acoperă termoizolații de până la aproximativ %s mm și lasă apa să cadă în afara fațadei.'])
                   % (nr(dep), C, nr(max(dep - 40, 30))))
    elif f in ('cornisa_ext', 'brau_ext') and H:
        out.append(V(x, 'p1', ['La %s mm înălțime, %s %s.', 'Cu %s mm pe verticală, %s %s.']) % (
            nr(H), C, 'se citește bine pe case cu parter și etaj' if H >= 150 else 'este potrivit caselor pe un nivel sau ca linie secundară pe fațade mari'))
    elif H and A:
        out.append(V(x, 'p1', ['Secțiunea de %s x %s mm %s.', 'Cu %s x %s mm, %s.']) % (
            nr(H), nr(A), 'dă un relief vizibil de la distanță' if max(H, A) >= 120 else 'creează un relief fin, care se vede de aproape'))
    if Lg >= 900 and f in LINIARE:
        out.append(V(x, 'p3', ['Barele au %s m, deci mai puține îmbinări pe pereții lungi.', 'Lungimea de %s m înseamnă transport ușor și îmbinări puține.',
                                'O bară de %s m se manevrează ușor de o singură persoană.']) % nr(Lg / 1000))
    fo = forme(x)
    if fo:
        out.append(V(x, 'p4', ['Forma are %s.', 'În detaliu, profilul are %s.', 'Designul se bazează pe %s.']) % ', '.join(fo))
    return out


def vecini(x, L):
    """modele apropiate din aceeași familie și gamă, cu altă înălțime"""
    H = h_(x)
    if not H:
        return []
    pool = [y for y in L if y['fam'] == x['fam'] and not y.get('mama_c') and y['brand'] == x['brand'] and baza(y) != baza(x) and h_(y) and h_(y) != H and not y.get('inc')]
    mic = sorted([y for y in pool if h_(y) < H], key=lambda y: (H - h_(y), y['c']))[:1]
    mare = sorted([y for y in pool if h_(y) > H], key=lambda y: (h_(y) - H, y['c']))[:1]
    return mic + mare


def alegere(x, L):
    C = '⟦%d⟧' % x['i']
    p = h_prop(x)
    vc = vecini(x, L)
    for y in vc:
        if h_(y) < h_(x):
            p.append(V(x, 'vm', ['Dacă vrei o linie mai discretă, %s are %s mm.', 'Pentru un efect mai fin, compară cu %s (%s mm).', 'Varianta mai mică din aceeași gamă: %s, %s mm.'])
                     % (a(y, '⟦%d⟧' % y['i']), nr(h_(y))))
        else:
            p.append(V(x, 'vM', ['Pentru mai multă prezență, %s are %s mm.', 'Dacă spațiul cere un profil mai generos, uită-te la %s (%s mm).', 'Un pas mai mare în aceeași gamă: %s, %s mm.'])
                     % (a(y, '⟦%d⟧' % y['i']), nr(h_(y))))
    if not p:
        return ''
    head = V(x, 'ha', ['Cum alegi dimensiunea', 'Este potrivit pentru spațiul tău?', 'Proporții și alegerea modelului', 'Dimensiunea potrivită'])
    return '<h2>%s</h2><p>%s</p>' % (head, ' '.join(p))


H_PROB = ['Ce problemă rezolvă', 'Ce rezolvă %s', 'La ce te ajută', 'Problemele pe care le rezolvă']
H_ATM = {'int': ['Atmosfera pe care o creează', 'Cum arată în cameră', 'Efectul în cameră', 'Stil și atmosferă'],
         'ext': ['Atmosfera pe care o creează', 'Cum arată pe fațadă', 'Efectul pe fațadă', 'Stil și atmosferă']}
H_CANT = ['Câte bucăți îți trebuie', 'Calculul cantității', 'Cât să comanzi', 'Cum calculezi necesarul']
H_MONT = ['Montaj pas cu pas', 'Cum se montează', 'Instrucțiuni de montaj', 'Montajul, pe scurt']
H_REL = ['Profile care se potrivesc', 'Se combină bine cu', 'Completează-l cu', 'Din același proiect']
H_AD = ['Adezivi și scule necesare', 'Ce îți mai trebuie pentru montaj', 'Sistemul de montaj', 'Adezivi și unelte recomandate']
H_FAQ = ['Întrebări frecvente', 'Întrebări și răspunsuri', 'Ce ne întreabă clienții', 'Întrebări despre %s']
H_PS = ['Pe scurt', 'Pe scurt despre %s', 'Datele esențiale', 'Ce trebuie să știi despre %s']
DE_CE_TAP = [
    '{V} îți livrează {C} împreună cu adezivul potrivit pentru vinil greu și îți calculează rolele pe dimensiunile camerei, cu raportul de model inclus.',
    'La {V} primești {C}, adezivul recomandat și calculul de role. Dacă nu ești sigur de nuanță, începe cu o mostră.',
    'Ca distribuitor, {V} îți oferă {C} din același lot de fabricație pentru toată camera, plus adezivul și sfaturi de montaj.',
    '{V} te ajută să alegi: îți trimitem detalii despre {C}, îți calculăm rolele și îți recomandăm profilele care încadrează tapetul.',
]
H_DE_CE = ['De ce de la %s' % VANZATOR, 'Cumpără de la %s' % VANZATOR, 'Ce primești de la %s' % VANZATOR, 'Sistem complet, de la %s' % VANZATOR]
DE_CE = [
    '{V} comercializează {C} ca parte a unui sistem complet: profilul, adezivul de lipire, adezivul de îmbinare, sculele de tăiere și, unde e cazul, amorsa și vopseaua. Îți calculăm cantitățile pe planul tău, ca să nu cumperi de două ori.',
    'La {V} primești {C} împreună cu recomandarea exactă de adeziv și de scule. Ne trimiți dimensiunile camerei sau ale fațadei și îți spunem câte bucăți îți trebuie.',
    'Ca distribuitor, {V} îți oferă {C} și restul sistemului de montaj din aceeași comandă: nu mai cauți separat adezivul potrivit materialului.',
    'Cu {C} de la {V} ai și consiliere: verificăm compatibilitatea cu suportul tău, îți propunem profile din aceeași gamă și calculăm necesarul cu rezervă pentru tăieturi.',
]


def H(x, slot, lst):
    h = V(x, slot, lst)
    return h % ('⟦%d⟧' % x['i']) if '%s' in h else h


def montaj(x, sis, sc):
    f, b, av = x['fam'], x['brand'], x['av']
    pas = []
    if f == 'tapet':
        pas = [V(x, 'm1', ['Pregătește peretele: curat, uscat, neted; pe suporturi absorbante aplică o amorsă.',
                           'Peretele trebuie să fie uscat, plan și fără praf; pe glet proaspăt sau absorbant pune întâi o amorsă.',
                           'Începe cu suportul: repară fisurile, șlefuiește și amorsează dacă peretele absoarbe mult.']),
               V(x, 'm2', ['Taie fâșiile la înălțimea peretelui plus 5 cm, ținând cont de raportul de model.',
                           'Măsoară înălțimea, adaugă 5 cm pentru ajustare și taie fâșiile potrivind raportul de model.',
                           'Pregătește fâșiile: înălțimea peretelui + 5 cm, cu motivul aliniat de la o fâșie la alta.']),
               V(x, 'm3', ['Aplică %s după instrucțiunile de pe ambalaj.', 'Întinde %s uniform, conform indicațiilor producătorului.',
                           'Folosește %s, preparat și aplicat ca pe ambalaj.']) % lk(sis[0]),
               V(x, 'm4', ['Așază fâșiile cap la cap, presează cu o spatulă de tapet și elimină aerul de la centru spre margini.',
                           'Lipește fâșiile cap la cap, fără suprapunere, și netezește cu spatula de la mijloc spre margini.',
                           'Pune fâșiile una lângă alta, cap la cap, și scoate bulele de aer cu spatula de tapet.']),
               V(x, 'm5', ['Taie surplusul de sus și de jos cu un cutter bine ascuțit.', 'La final, taie excesul la plafon și la plintă cu un cutter cu lamă nouă.',
                           'Ajustează marginile la tavan și la plintă cu un cutter ascuțit și o riglă metalică.'])]
        return pas
    pas.append(V(x, 'm1', ['Verifică suportul: curat, uscat, fără praf sau vopsea care se desprinde%s.',
                           'Pregătește suprafața: trebuie să fie uscată, curată și stabilă%s.',
                           'Înainte de lipire, curăță praful și îndepărtează vopseaua care se exfoliază%s.']) % (
        V(x, 'm1c', ['; la exterior, lucrează la temperaturi între 5 și 25 °C și umiditate sub 60%, condițiile indicate pentru ADRo-Fix',
                    '; ADRo-Fix se aplică la 5–25 °C, pe vreme uscată (umiditate sub 60%)',
                    '; alege o zi fără ploaie, cu 5–25 °C, cum cere ADRo-Fix']) if b in ('ADRo', 'XPS') else ''))
    if sc:
        pas.append(V(x, 'm2', ['Măsoară și taie profilul cu %s; la colțuri taie la 45°.', 'Taie la lungime cu %s, iar colțurile la 45°.',
                               'Marchează lungimile și taie cu %s; îmbinările de colț se fac la 45°.']) % ' și '.join(a(s) for s in sc))
    for rol, p, t in sis:
        if rol == 'lipire':
            pas.append(V(x, 'ml', ['Lipește cu %s%s.', 'Aplică %s%s și presează profilul pe poziție.', 'Fixează profilul cu %s%s.']) % (
                lk((rol, p, t)), (', pe toate suprafețele de contact' + (' (perete și tavan, în trei puncte de contact)' if av.get('trei') else '')) if f.startswith('cornisa') else ''))
        elif rol == 'îmbinare':
            pas.append(V(x, 'mi', ['Îmbină barele între ele cu %s, ca rostul să nu se deschidă în timp.', 'Pune %s pe capetele barelor, ca îmbinarea să rămână închisă.',
                                   'La capete, lipește barele între ele cu %s.']) % lk((rol, p, t)))
        elif rol == 'chituire':
            pas.append(V(x, 'mc', ['Chituiește rosturile și colțurile cu %s și netezește.', 'Umple rosturile cu %s și netezește cu o spaclă umedă.',
                                   'Finisează îmbinările cu %s.']) % lk((rol, p, t)))
        elif rol == 'amorsă':
            pas.append(V(x, 'ma', ['Dacă e nevoie, aplică %s.', 'Unde suportul o cere, folosește %s.', 'Pe suporturi absorbante, aplică %s.']) % lk((rol, p, t)))
        elif rol == 'vopsea':
            pas.append(V(x, 'mv', ['Vopsește cu %s.', 'Finisează cu %s, în culoarea dorită.', 'La final, aplică %s.']) % lk((rol, p, t)))
        elif rol == 'alternativă':
            pas.append('Alternativ, poți lipi cu %s.' % lk((rol, p, t)))
    if b in ('Arstyl', 'Wallstyl', 'Nomastyl'):
        pas.append(V(x, 'mp', ['După uscarea adezivului, vopsește cu o vopsea pe bază de apă; profilul vine preamorsat.',
                               'Profilul este preamorsat: după ce adezivul s-a uscat, îl vopsești direct cu vopsea pe bază de apă.',
                               'Lasă adezivul să se usuce, apoi aplică două straturi subțiri de vopsea lavabilă pe bază de apă.']))
    return pas


FAPT_X = {
    'ADRo': ['miezul din polistiren expandat este protejat de un strat de rășină cu nisip cuarțos, care ține la ploaie, soare și îngheț',
             'suprafața minerală, din rășină și cuarț, lasă profilul să reziste afară ani la rând, fără să se umfle sau să crape',
             'e ușor ca polistirenul, dar are la exterior o crustă dură de rășină și nisip cuarțos'],
    'Arstyl': ['poliuretanul dens păstrează muchii clare și nu se lovește ușor; profilul se livrează amorsat',
               'are densitatea și finețea detaliilor unui profil turnat, dar cântărește mult mai puțin; vine amorsat din fabrică'],
    'Wallstyl': ['polimerul dur HDPS nu se teme de lovituri sau de umezeală; suprafața vine amorsată',
                 'materialul HDPS e rigid, rezistent la apă și la șocuri, iar fața profilului e deja amorsată'],
    'Nomastyl': ['polistirenul este foarte ușor, nu absoarbe umezeala și se taie cu un cutter sau un fierăstrău fin',
                 'profilul cântărește foarte puțin, deci se lipește ușor chiar și pe tavan, fără fixări suplimentare'],
}


def culoare_tapet(x):
    k = cul_tapet(x)
    c = k['c']
    cs = ' și '.join(c) if len(c) < 3 else '%s, %s și %s' % tuple(c[:3])
    p = [V(x, 'k1', ['În fotografia produsului predomină nuanțele de %s.', 'Paleta tapetului: %s.', 'Tonurile dominante sunt %s.', 'Culorile care se văd cel mai mult: %s.']) % cs]
    p.append(V(x, 'k2', {
        'cald': ['Tonul general este cald, potrivit camerelor orientate spre nord sau cu lumină puțină, unde aduce căldură.',
                 'Nuanța caldă face camera mai primitoare, mai ales seara, la lumină artificială.',
                 'Fiind un ton cald, merge bine cu lemnul, cu textilele crem și cu lumina galbenă.'],
        'rece': ['Tonul general este rece, potrivit camerelor însorite, orientate spre sud, unde temperează lumina.',
                 'Nuanța rece dă camerei un aer proaspăt și liniștit.',
                 'Un ton rece se potrivește cu metalul, sticla și mobilierul alb sau gri.'],
        'neutru': ['Tonul neutru se potrivește cu aproape orice mobilier, din lemn deschis sau închis.',
                   'Fiind neutru, nu intră în conflict cu culorile mobilierului sau ale textilelor.',
                   'Neutralitatea tonului îl face ușor de combinat cu orice paletă.']}[k['ton']]))
    p.append(V(x, 'k3', {
        'discret': ['Motivul este discret: de la câțiva metri peretele se citește aproape uniform, iar de aproape apare textura.',
                    'Contrastul redus îl face potrivit pentru toți pereții unei camere, nu doar pentru un perete de accent.',
                    'Desenul are contrast mic, deci creează fundal, nu spectacol.'],
        'moderat': ['Motivul are contrast moderat: se vede clar, dar nu domină camera.',
                    'Desenul se citește bine de la distanță, fără să obosească privirea.',
                    'Contrastul mediu îl face potrivit atât pentru un perete de accent, cât și pentru o cameră întreagă de dimensiuni mari.'],
        'puternic': ['Contrastul este puternic, deci tapetul funcționează cel mai bine pe un singur perete de accent.',
                     'Motivul este expresiv și atrage privirea; restul camerei merită păstrat mai simplu.',
                     'Cu un contrast atât de puternic, tapetul devine piesa principală a camerei.']}[k['contrast']]))
    p.append(V(x, 'k4', {
        'luminos': ['Fiind luminos, mărește vizual spațiile mici.', 'Tapetul luminos reflectă bine lumina și face holurile și camerele mici să pară mai mari.'],
        'mediu': ['Luminozitatea medie îl face ușor de așezat lângă mobilier deschis sau închis.', 'Nu este nici foarte deschis, nici foarte închis, deci se adaptează multor camere.'],
        'închis': ['Fiind închis la culoare, dă intimitate și se potrivește camerelor mari sau dormitoarelor.', 'Tonul închis creează o atmosferă intimă, de seară; funcționează cel mai bine cu lumină caldă.']}[k['lum']]))
    if k['dungi']:
        p.append(V(x, 'k5', ['Dungile verticale fac tavanul să pară mai înalt.', 'Liniile verticale alungesc vizual peretele.']))
    p.append(V(x, 'k6', ['Încadrat cu o baghetă sau cu o cornișă albă, tapetul capătă aspect de panou clasic.',
                         'O plintă și o cornișă albe dau tapetului un cadru curat.',
                         'Lângă profile decorative vopsite în nuanța dominantă, efectul devine unitar.']))
    return '<h2>%s</h2><p>%s</p>' % (V(x, 'hk', ['Culoare și motiv', 'Cum arată tapetul', 'Nuanțe și efect în cameră', 'Culori și stil']), ' '.join(p))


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
        gr = e.get('atr: Greutate', '')
        cam = ', '.join(amesteca(x, 'cam', ['living', 'dormitor', 'hol', 'birou', 'sufragerie', 'restaurant', 'hotel', 'showroom', 'cabinet'])[:4])
        out.append('<p><strong>%s</strong> %s</p>' % (esc(h1), V(x, 'to', [
            'face parte din colecția %s: %s. Este un tapet din %s, super-lavabil, potrivit pentru %s.',
            'vine din colecția %s, unde %s. Materialul este %s, iar întreținerea e simplă; îl vezi bine în %s.',
            'este un model din colecția %s (%s), realizat din %s și recomandat pentru %s.',
            'aduce pe perete stilul colecției %s: %s. Suportul este %s, iar locurile potrivite sunt %s.']) % (esc(col), esc(T.get('fapt', '')), esc(mat), cam)))
        prod = T.get('prod')
        txt = [V(x, 'tp1', ['%s este un tapet din colecția %s%s.', 'Colecția: %s%s; codul produsului: %s.'])]
        txt = txt[0] % ((C, esc(col), (' (%s)' % esc(prod)) if prod else '') if txt[0].startswith('%s este') else (esc(col), (' (%s)' % esc(prod)) if prod else '', C))
        if gr:
            txt += ' ' + V(x, 'tp2', ['Are %s, deci se comportă ca un tapet consistent, care ascunde micile denivelări.', 'Greutatea de %s îl face stabil la montaj.']) % esc(gr)
        txt += ' ' + V(x, 'tp3', ['Îl comercializează în România %s, distribuitor, care îl livrează împreună cu adezivul potrivit și te ajută cu calculul rolelor.',
                                  '%s, distribuitor al colecției, îți calculează rolele și îți recomandă adezivul.',
                                  'Comandă-l de la %s, distribuitor: primești și adezivul, și calculul de role.']).replace('%s', VANZATOR, 1)
        out.append('<h2>%s</h2><p>%s</p>' % (H(x, 'hps', H_PS), txt))
    elif x['acc']:
        if x['c'] == 'AD MITRE BOX':
            out.append('<p><strong>Atenție: cutia de tăiere nu conține fierăstrău.</strong> Pentru tăiere ai nevoie și de fierăstrăul pentru HDPS și PU, cu lama de 55 cm.</p>')
        out.append('<p><strong>%s</strong> %s</p>' % (esc(h1), V(x, 'ao', [
            'face parte din sistemele de montaj pe care le recomandăm pentru profilele decorative din oferta %s. Folosește produsul potrivit materialului: adezivii pentru poliuretan și polimer dur nu sunt aceiași cu cei pentru polistiren sau pentru fațadă.' % VANZATOR,
            'este unul dintre produsele de montaj din oferta %s. Alegerea adezivului depinde de materialul profilului și de suport, așa că mai jos găsești lista produselor compatibile.' % VANZATOR,
            'completează sistemul de profile decorative din oferta %s; montajul ține doar dacă adezivul se potrivește materialului profilului.' % VANZATOR])))
        out.append('<h2>%s</h2><p>%s</p>' % (H(x, 'hps', H_PS), V(x, 'ap', [
            '%s este comercializat de %s, distribuitor, ca parte a sistemului de montaj pentru profile decorative.',
            '%s îl găsești la %s, distribuitor de profile decorative, împreună cu produsele cu care se folosește.']) % (C, VANZATOR)))
    else:
        prod, tara = BR.get('prod'), BR.get('tara')
        orig = ''
        if prod and prod != b:
            orig = ' a producătorului %s%s' % (prod, (' (%s)' % tara) if tara else '')
        elif b == 'ADRo':
            orig = ', sistemul de fațadă care include adezivii, rășina de chituire, amorsa și vopseaua'
        fapt = BR.get('fapt', 'detaliile tehnice sunt în tabelul de mai jos')
        if b in FAPT_X:
            fapt = V(x, 'fapt', [fapt] + FAPT_X[b])
        gam = ('gama %s%s' % (b, orig)) if b and b != 'XPS' else 'linia XPS (polistiren extrudat)' if b == 'XPS' else 'oferta noastră'
        idn = V(x, 'id', ['Este %s %s din %s; %s.', 'Face parte din %s și este %s %s: %s.', 'Vorbim despre %s %s din %s; %s.'])
        if idn.startswith('Face'):
            idn = idn % (gam, un(f), proza(f), fapt)
        else:
            idn = idn % (un(f), proza(f), gam, fapt)
        out.append('<p><strong>%s</strong> %s %s</p>' % (esc(h1), V(x, 'h', HOOK.get(x['zona'], HOOK['int'])), idn))
        dims = fdim(x['dim'])
        L_ = x['dim'].get('L')
        s1 = V(x, 'ps1', ['%s este %s %s%s%s.', '%s: %s %s%s%s.', '%s – %s %s%s%s.']) % (
            C, un(f), proza(f), (', ' + dims) if dims else '', (', lungime %s mm' % nr(L_)) if L_ and f not in ('coloana',) else '')
        s2 = V(x, 'ps2', ['Materialul: %s.', 'Este realizat din %s.', 'Material: %s.']) % BR.get('mat', 'conform fișei tehnice')
        s3 = V(x, 'ps3', ['Se montează prin lipire, cu %s.', 'Se lipește cu %s.', 'Pentru montaj folosești %s.']) % (sis[0][2] if sis else 'adezivul recomandat de producător')
        loc = ', '.join(amesteca(x, 'loc', ZONA_LOC.get(x['zona'], ZONA_LOC['int']))[:3])
        s4 = V(x, 'ps4', ['Îl vezi des în: %s.', 'Proiecte tipice: %s.', 'Se folosește frecvent în %s.']) % loc
        out.append('<h2>%s</h2><p>%s</p>' % (H(x, 'hps', H_PS), ' '.join([s1] + amesteca(x, 'ord', [s2, s3, s4]) + [distrib(x)])))
    if f in ('tapet', 'mostra') and cul_tapet(x):
        out.append(culoare_tapet(x))
    va = variante(x, L)
    if va and not x['acc']:
        out.append('<p>%s %s.</p>' % (V(x, 'va', ['Același model este disponibil și ca', 'Îl găsești și în varianta', 'Există și ca']),
                                       ', '.join(a(y, esc(y['_h1'].split(', ', 1)[-1])) for y in va[:4])))
    # 2. probleme rezolvate
    pr = PROBLEME.get(f)
    av = x['av']
    if pr:
        pr = list(pr) + EXTRA_PROB.get(f, [])
        if av.get('ascunde') and f in ('cornisa', 'cornisa_led'):
            pr.append('în spatele profilului există un spațiu gândit de producător pentru cabluri, fisuri și treceri imperfecte')
        if av.get('baie') or (av.get('umid') and x['zona'] == 'int'):
            pr.append('rezistă la umiditate, deci merge și în baie sau bucătărie')
        if av.get('apa'):
            pr.append('forma înclinată conduce apa de ploaie departe de fațadă')
        k = min(len(pr), 3 + int(hashlib.md5((x['c'] + x['n'] + 'k').encode()).hexdigest(), 16) % 2)
        pr = amesteca(x, 'pr', pr)[:k]
        out.append('<h2>%s</h2><ul>%s</ul>' % (H(x, 'hpr', H_PROB), ''.join('<li>%s</li>' % esc(p[0].upper() + p[1:]) for p in pr)))
    # 3. alegerea dimensiunii (calculată din dimensiuni + modele vecine)
    if not x['acc'] and f not in ('tapet', 'mostra'):
        out.append(alegere(x, L))
    # 4. atmosferă
    st = stil_text(x)
    amb = V(x, 'a', AMBIENT.get(x['zona'], AMBIENT['int']))
    if st:
        amb += ' ' + V(x, 'st', ['%s aduce %s.', 'Ce aduce %s: %s.', 'Stilul lui %s: %s.']) % (C, '; '.join(amesteca(x, 'stl', st)[:3]))
    if x['zona'] == 'int' and not x['acc'] and f not in ('tapet', 'mostra'):
        amb += ' ' + V(x, 'v', [
            'Vopsit în aceeași culoare cu tavanul, profilul se topește în arhitectură; vopsit în contrast, devine un accent.',
            'Lasă-l alb pentru un aer luminos sau vopsește-l în tonul peretelui pentru un efect monocrom, foarte actual.',
            'Combinat cu o plintă și un brâu din aceeași gamă, dă camerei unitate, ca într-un proiect de designer.',
            'În tonuri închise (verde, bleumarin, antracit) profilul devine parte din culoarea peretelui și accentuează doar umbra.',
            'Pe un perete cu tapet, încadrează motivul și îi dă un capăt clar.'])
    if x['zona'] == 'ext':
        amb += ' ' + V(x, 'v', [
            'Culoarea naturală gri-nisipiu se poate păstra sau se poate vopsi în tonul fațadei.' if b == 'ADRo' else 'Se vopsește în culoarea fațadei sau în contrast, pentru a sublinia conturul.',
            'Un contur mai închis decât fațada dă casei aer clasic; în același ton, efectul este discret și modern.',
            'Alb pe fațadă colorată sau ton pe ton: ambele variante funcționează, în funcție de stilul casei.',
            'Pe fațadele moderne, profilele simple vopsite ton pe ton creează doar linii de umbră, fără ornament în plus.'])
    out.append('<h2>%s</h2><p>%s</p>' % (V(x, 'hat', H_ATM.get(x['zona'], H_ATM['int'])), amb))
    # 5. specificații (grupate ca pe eMAG)
    out.append(specificatii(x['_atr']))
    # 6. cantități
    if not x['acc']:
        out.append('<h2>%s</h2>' % V(x, 'hc', H_CANT) + cantitati(x))
    # 7. montaj
    if sis or sc:
        out.append('<h2>%s</h2><ol>%s</ol>' % (V(x, 'hm', H_MONT), ''.join('<li>%s</li>' % p for p in montaj(x, sis, sc))))
    # 8. se potrivește cu
    if rel:
        li = []
        for y, why in rel:
            if why == 'aceeași familie' and f in ('tapet', 'mostra'):
                r = V(y, 'r' + x['c'], ['aceeași colecție, altă nuanță', 'din aceeași colecție', 'alt model din colecția %s' % (x['col'] or '')])
            elif why == 'aceeași familie':
                r = V(y, 'r' + x['c'], ['aceeași gamă, dimensiune apropiată', 'din aceeași gamă, alt profil', 'alternativă din aceeași gamă']) if y['brand'] == x['brand'] else 'aceeași colecție'
            else:
                r = FAM[why][0].lower() if FAM[why][0] else why
            li.append('<li>%s – %s</li>' % (a(y), r))
        li = [li[0]] + amesteca(x, 'rel', li[1:]) if li else li
        out.append('<h2>%s</h2><ul>%s</ul>' % (V(x, 'hr', H_REL if f not in ('tapet', 'mostra') else ['Se potrivește cu', 'Din aceeași colecție și profile asortate', 'Completează-l cu', 'Alte modele și finisaje']), ''.join(li)))
    ns = ['<li>%s – %s</li>' % (a(p), rol) for rol, p, t in sis if p] + ['<li>%s – sculă de tăiere</li>' % a(s_) for s_ in sc]
    if ns:
        out.append('<h2>%s</h2><ul>%s</ul>' % (V(x, 'had', H_AD), ''.join(ns)))
    if x['acc']:
        prof = adezive_pentru(x, L)
        if prof:
            out.append('<h2>Cu ce produse se folosește</h2><ul>%s</ul>' % ''.join('<li>%s</li>' % a(y) for y in prof))
    # 9. de ce de la noi
    Cx = C if not (b and BR.get('prod') and BR['prod'] != b) else '%s (%s, %s)' % (C, b, BR['prod'])
    out.append('<h2>%s</h2><p>%s</p>' % (V(x, 'hd', H_DE_CE), V(x, 'dc', DE_CE if f not in ('tapet', 'mostra') else DE_CE_TAP).format(V=VANZATOR, C=Cx)))
    # 10. FAQ
    faq = intrebari(x, sis)
    out.append('<h2>%s</h2>' % H(x, 'hf', H_FAQ) + ''.join('<h3>%s</h3><p>%s</p>' % (q, r) for q, r in faq))
    return ''.join(out), faq, kw


def intrebari(x, sis):
    f, b, C = x['fam'], x['brand'], '⟦%d⟧' % x['i']
    BR = BRAND.get(b or '', {})
    q = []
    Q = lambda slot, lst: V(x, slot, lst) % C
    if f in ('tapet', 'mostra'):
        q.append((Q('q1', ['Cu ce adeziv se lipește tapetul %s?', 'Ce adeziv folosesc pentru %s?', 'Cu ce se montează tapetul %s?']),
                  V(x, 'a1', ['Recomandăm adezivul pentru tapet vinil greu Wallfix Super Heavy, disponibil în ambalaje de 2,5, 5 și 10 kg.',
                              'Wallfix Super Heavy, adezivul pentru tapet vinil greu; îl găsești în ambalaje de 2,5, 5 și 10 kg.'])))
        q.append((Q('q2', ['Se poate spăla tapetul %s?', 'Cum se curăță %s?', 'Este lavabil tapetul %s?']),
                  V(x, 'a2', ['Da, este super-lavabil: se curăță cu o perie moale, apă și detergent delicat.',
                              'Se curăță ușor, cu apă, o perie moale și un detergent delicat; este super-lavabil.'])))
        q.append((Q('q3', ['Cine produce tapetul %s?', 'Din ce colecție face parte %s?', 'Ce colecție este %s?']),
                  'Tapetul face parte din colecția %s%s. %s este distribuitor și îl comercializează în România.' % (
                      esc(x['col'] or ''), (' – ' + TAPET.get(x['col'] or '', {}).get('prod')) if TAPET.get(x['col'] or '', {}).get('prod') else '', VANZATOR)))
        if f == 'tapet':
            q.append((Q('q4', ['Câte role de %s îmi trebuie?', 'Cum calculez câte role de %s comand?']),
                      V(x, 'a4', ['Depinde de perimetrul camerei, înălțime și raportul de model. Ne trimiți dimensiunile și îți facem calculul gratuit.',
                                  'Măsoară lățimea pereților și înălțimea; noi adăugăm raportul de model și îți spunem numărul exact de role.'])))
        return amesteca(x, 'qo', q[:2]) + q[2:]
    if x['acc']:
        q.append((Q('q1', ['Pentru ce profile se folosește %s?', 'Cu ce profile este compatibil %s?']),
                  'Vezi lista „Cu ce produse se folosește” de mai sus; dacă ai dubii, scrie-ne codul profilului și îți confirmăm compatibilitatea.'))
        q.append((Q('q2', ['Cine vinde %s?', 'De unde cumpăr %s?']), '%s, distribuitor, comercializează produsul împreună cu profilele decorative compatibile.' % VANZATOR))
        return q
    lip = sis[0][2] if sis else 'adezivul recomandat de producător'
    q.append((Q('q1', ['Cu ce adeziv se montează %s?', 'Ce adeziv folosesc pentru %s?', 'Cum se lipește %s?']),
              V(x, 'a1', ['Se lipește cu %s%s.', 'Adezivul recomandat este %s%s.', 'Folosește %s%s.']) % (lip, V(x, 'a1b', ['; îmbinările dintre bare se fac cu ', '; capetele barelor se lipesc cu ', ', iar pentru îmbinări ']) + sis[1][2] if len(sis) > 1 and sis[1][0] == 'îmbinare' else '')))
    d = x['dim']
    if d.get('H'):
        q.append((Q('qd', ['Ce dimensiuni are %s?', 'Cât de mare este %s?', 'Care sunt dimensiunile lui %s?']),
                  '%s%s%s.' % ('Înălțime %s mm' % nr(d['H']), (', lățime/adâncime %s mm' % nr(d['A'])) if d.get('A') else '',
                               (', lungime %s mm' % nr(d['L'])) if d.get('L') else '')))
    if x['zona'] == 'int':
        q.append((Q('q2', ['Se poate vopsi %s?', 'Pot vopsi %s în altă culoare?', 'Cum se vopsește %s?']),
                  'Da. Profilul vine preamorsat din fabrică; se vopsește cu vopsea pe bază de apă, după uscarea adezivului.'
                  if b in ('Arstyl', 'Wallstyl', 'Nomastyl') else 'Da, cu vopsea pe bază de apă.'))
        if x['av'].get('umid') or b in ('Arstyl', 'Wallstyl'):
            q.append((Q('q3', ['Pot monta %s în baie sau bucătărie?', 'Rezistă %s la umiditate?']),
                      'Da. Producătorul îl declară rezistent la umiditate, deci se poate folosi și în spații umede.'))
    else:
        if b == 'ADRo':
            q.append((Q('q3', ['Rezistă %s la ploaie și îngheț?', 'Cum se comportă %s la intemperii?', 'Este %s potrivit pentru exterior?']),
                      V(x, 'a3', ['Da. Polistirenul expandat este acoperit cu rășină și nisip cuarțos, rezistent la umiditate, UV și cicluri de îngheț-dezgheț.',
                                  'Da. Stratul exterior de rășină cu cuarț protejează miezul de EPS de apă, de razele UV și de îngheț.',
                                  'Da, este gândit pentru fațadă: crusta de rășină și nisip cuarțos ține la ploaie, soare și ger.'])))
            q.append((Q('q4', ['Pot lipi %s direct pe polistirenul termoizolației?', 'Pe ce suport se lipește %s?']),
                      V(x, 'a4', ['Se lipește cu ADRo-Fix pe tencuială, beton, BCA, cărămidă sau termoizolație finisată; pentru elemente mari se poate adăuga fixare mecanică.',
                                  'Pe orice suport mineral stabil: tencuială, beton, BCA, cărămidă sau sistem termoizolant finisat. Adezivul este ADRo-Fix; elementele grele primesc și dibluri.',
                                  'ADRo-Fix prinde pe tencuială, beton, BCA, cărămidă și pe termoizolația cu masă de șpaclu; la piesele mari se adaugă fixare mecanică.'])))
        elif b == 'XPS':
            q.append((Q('q3', ['Trebuie vopsit %s?', 'Se poate lăsa %s nevopsit?']),
                      'Da, polistirenul extrudat se protejează cu vopsea de fațadă după montaj; pe suporturi absorbante aplică întâi o amorsă.'))
            q.append((Q('q4', ['De ce are %s doar 1,2 m?', 'Ce lungime are o bară %s?']),
                      'Linia XPS are bare de 1,2 m, ușor de transportat cu mașina și de montat fără ajutor.'))
        elif b == 'Domostyl':
            q.append((Q('q3', ['Rezistă %s la exterior?', 'Este %s potrivit pentru fațadă?']),
                      'Da. Gama Domostyl este concepută de Noël & Marquet pentru fațade: rezistă la umiditate și la variațiile vremii și se vopsește în culoarea fațadei.'))
    if d.get('L') and f not in ('coloana',) and b != 'XPS':
        q.append((Q('qL', ['Ce lungime are o bară %s?', 'Cât de lungă este o bucată de %s?']), V(x, 'aL', ['%s mm. La comandă adaugă 10%% rezervă pentru tăieturi.', 'O bucată are %s mm; calculează cu 10%% în plus pentru colțuri.', '%s mm pe bară. Rezerva recomandată la comandă: 10%%.']) % nr(d['L'])))
    q.append((Q('qp', ['Cine produce %s și cine îl vinde?', 'Cine este producătorul lui %s?', 'De unde provine %s?']), V(x, 'ap', ['%s%s. În România îl comercializează %s, distribuitor, care oferă și adezivii, sculele și consilierea pentru montaj.',
                '%s%s. Îl vinde %s, ca distribuitor, împreună cu sistemul de montaj.', '%s%s. Distribuitorul de la care îl poți cumpăra este %s.']) % (
        ('Este produs de %s%s, gama %s' % (BR['prod'], (' (%s)' % BR['tara']) if BR.get('tara') else '', b)) if BR.get('prod') and BR['prod'] != b else
        ('Face parte din gama %s' % b if b and b != 'XPS' else 'Face parte din linia de profile din polistiren extrudat' if b == 'XPS' else 'Producătorul este indicat pe fișa tehnică'), '', VANZATOR)))
    return [q[0]] + amesteca(x, 'qo', q[1:-1]) + [q[-1]]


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


def descriere_set(x, L):
    """Set de colțuri (C90 / CFC): accesoriu al codului-mamă, nu profil liniar."""
    C = '⟦%d⟧' % x['i']
    mama = L[x['mama']] if x.get('mama') is not None else None
    M = a(mama, mama['c'] and '⟦%d⟧' % mama['i']) if mama else x['mama_c']
    anc = x['fam'] == 'ancadrament'
    ce, unde = ('ancadramentul', 'colțurile ferestrei') if anc else ('solbancul', 'capetele solbancului (stânga și dreapta)')
    dm = fdim(x['dim'])
    d = ('<p><strong>%s</strong> completează %s %s: piesele sunt turnate în același profil, așa că %s se închid curat, fără tăieturi la 45° '
         'și fără chit la îmbinare.</p>' % (esc(x['_h1']), ce, M, unde))
    d += '<h2>Ce conține setul</h2><ul>'
    d += ('<li>colțuri la 90° pentru %s %s%s;</li>' % (ce, M, (', ' + dm) if dm else '')) if anc else ('<li>capete stânga + dreapta pentru %s %s%s;</li>' % (ce, M, (', ' + dm) if dm else ''))
    d += '<li>același material ca profilul: polistiren expandat (EPS) acoperit cu rășină și nisip cuarțos, gri nisipiu, vopsibil cu vopsea de fațadă.</li></ul>'
    d += ('<h2>Cum se montează</h2><p>Se lipește cu ADRo-Fix, ca și %s; îmbinarea cu barele se face cu ADRo-Kit A+B, iar finisarea cu ADRo-Quartz. '
          'Se comandă un set pentru fiecare %s.</p>' % (ce, 'fereastră (sau ușă) încadrată' if anc else 'solbanc'))
    faq = [('Pentru ce produs este %s?' % C, 'Pentru %s %s, din gama ADRo.' % (ce, x['mama_c'])),
           ('Câte seturi îmi trebuie?', 'Un set pentru fiecare %s.' % ('fereastră încadrată' if anc else 'solbanc'))]
    return d, faq, ['set colturi ' + ('ancadrament' if anc else 'solbanc'), ('ancadrament ' if anc else 'solbanc ') + x['mama_c'].lower()]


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
        if x.get('mama_c'):
            d, faq, kw = descriere_set(x, L)
            rel = [(L[x['mama']], '')] if x.get('mama') is not None else []
            x['_atr'] = [t for t in x['_atr'] if t[1] not in ('Flexibil', 'Lungime', 'Secțiune (aprox.)', 'Acoperire per bucată', 'Lățime / adâncime', 'Înălțime')]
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
