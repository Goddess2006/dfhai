#!/usr/bin/env python3
"""Imaginile de produs de pe noel-marquet.net (site-ul producătorului NMC) și potrivirea cu codurile noastre.

  python3 noel-marquet/nm.py scrape     -> noel-marquet/produse-noel-marquet.json (cod, EAN, SAP, galerie, desen tehnic)
  python3 noel-marquet/nm.py potriviri  -> noel-marquet/potriviri.csv (catalogul decoflair.ro + calculatorul, pe EAN apoi pe cod)

Potrivirea (functia potrivire): întâi EAN-ul (din exportul decoflair.ro, coloana ean = EAN-ul belgian 5412938…),
apoi codul normalizat (Z11 = „Z11 ARSTYL®”, Z1360FLEX = „Z1360 FLEX ARSTYL®”, A2. = „A2 NOMASTYL®”), plus câteva
echivalențe de denumire (IL7 -> IL7 MEMORY, NE1 -> NE1 PURE, AD MITRE BOX -> AD Boîte à onglets).
Ce nu e produs Noël & Marquet (Domostyl NA1xx de exterior, ADRo, LX, tapet) nu se potrivește și își păstrează pozele.
Modulul e importat de calculator (nmc-calculator-oferta/tools/imagini_nm.py) și de selecțiile decoflairhub.
"""
import csv, html, io, json, os, re, sys, time, unicodedata, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
SITE = 'https://noel-marquet.net'
UA = {'User-Agent': 'Mozilla/5.0 (compatible; DecoFlair catalog sync)'}
CACHE = os.environ.get('NM_CACHE', '/tmp/noel-marquet-cache')
PROD = os.path.join(H, 'produse-noel-marquet.json')


def get(u, binary=False):
    for t in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
            return d if binary else d.decode('utf-8', 'replace')
        except Exception:
            time.sleep(2 + 3 * t)
    return None


def fetch(u):
    """descarcă (cu cache pe disc) o imagine noel-marquet.net"""
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest() + os.path.splitext(u.split('?')[0])[1][:6])
    if os.path.exists(f):
        return open(f, 'rb').read()
    d = get(u, True)
    if d:
        open(f, 'wb').write(d)
    return d


def marime(u, m='1600x1600'):
    """URL-ul redimensionat de server (originalele au până la 17 MB): /assets/<id>/<m>/<fișier>"""
    return re.sub(r'(/assets/[0-9a-f-]{36})/', r'\1/' + m + '/', u, 1)


def parse(u):
    h = get(u)
    if not h:
        return None
    t = re.search(r'<h1[^>]*>\s*<strong>(.*?)</strong>\s*(?:<div>(.*?)</div>)?', h, re.S)
    name = html.unescape(re.sub(r'<[^>]+>', '', t.group(1))).strip() if t else ''
    det = {html.unescape(a).strip(): re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', b))).strip()
           for a, b in re.findall(r'details__categorie p-lead">\s*<strong>(.*?)</strong>\s*</p>\s*<p class="details__content text-2">(.*?)</p>', h, re.S)}
    m = re.search(r'product-gallery(.*?)(?:class="details|<footer)', h, re.S)
    gal = []
    for g in re.findall(r'data-standard="(/assets/[^"]+)"', m.group(1) if m else ''):
        if g not in gal:
            gal.append(g)
    if not gal:  # o singură poză: fără miniaturi, doar copertă
        for g in re.findall(r'href="(/assets/[0-9a-f-]{36}/[^"]+\.(?:jpe?g|png|webp))"', m.group(1) if m else ''):
            if g not in gal:
                gal.append(g)
    sv = re.search(r'technical-drawing">\s*<img src="(/assets/[^"]+)"', h)
    return {'url': u, 'nume': name, 'tip': html.unescape(t.group(2)).strip() if t and t.group(2) else '',
            'ean': det.get('Code EAN', ''), 'sap': det.get('SAP', ''), 'dimensiuni': det.get('Dimensions', ''),
            # poza principală la 800x800 (packshot pe fundal alb), apoi pozele de aplicare; originalul fără /800x800/
            'imagini': [SITE + re.sub(r'/800x800/', '/', g) for g in gal],
            'desen': SITE + sv.group(1) if sv else ''}


def text_en(p):
    """descrierea de design (engleză) și tipul produsului, de pe pagina /en/ — folosite la descrierile SEO"""
    h = get(p['url'].replace('/fr/catalog/', '/en/catalog/')) or ''
    t = [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x))).strip()
         for x in re.findall(r'<div class="[^"]*(?:rte|description|product-detail__text)[^"]*">(.*?)</div>', h, re.S)]
    t = [x for x in t if len(x) > 80]
    tip = re.search(r'<h1[^>]*>\s*<strong>.*?</strong>\s*<div>(.*?)</div>', h, re.S)
    sec = {}
    for k in ('Advantage', 'Application'):
        m = re.search(r'id="collapse' + k + r'"[^>]*>(.*?)</div>\s*</div>', h, re.S)
        if m:
            if k == 'Advantage':  # o listă: un avantaj pe rând
                sec[k] = [html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', li))).strip()
                          for li in re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S)] or \
                         [x.strip() for x in html.unescape(re.sub(r'<[^>]+>', '\n', m.group(1))).split('\n') if x.strip()]
            else:
                sec[k] = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', m.group(1)))).strip()
    return (t[0] if t else ''), (html.unescape(tip.group(1)).strip() if tip else ''), sec.get('Advantage', []), sec.get('Application', '')


def scrape():
    idx = get(SITE + '/sitemap-catalog.xml')
    urls = set()
    for sm in re.findall(r'<loc>([^<]*sitemap-product[^<]*)</loc>', idx):
        urls |= {u for u in re.findall(r'<loc>([^<]+)</loc>', get(sm)) if '/fr/catalog/' in u}
    with ThreadPoolExecutor(4) as ex:
        res = [r for r in ex.map(parse, sorted(urls)) if r]
        for p, (d, t, a, ap) in zip(res, ex.map(text_en, res)):
            p['descriere_en'], p['tip_en'], p['avantaje_en'], p['aplicare_en'] = d, t, a, ap
    json.dump(res, open(PROD, 'w'), ensure_ascii=False, indent=1)
    print(len(res), 'produse ->', PROD)


def norm(s):
    s = unicodedata.normalize('NFD', (s or '').upper())
    s = ''.join(c for c in s if not unicodedata.combining(c)).replace('+', ' PLUS')
    return re.sub(r'[^A-Z0-9]', '', s)


def cod_nm(nume):
    return norm(re.sub(r'\s*(ARSTYL|WALLSTYL|NOMASTYL|DOMOSTYL)\s*®?', ' ', nume.upper()))


ALIAS = {'IL7': 'IL7MEMORY', 'IL9': 'IL9MEMORY', 'NE1': 'NE1PURE', 'NE2': 'NE2PURE', 'NE3': 'NE3PURE', 'NE4': 'NE4PURE',
         'ADMITREBOX': 'ADBOITEAONGLETS', 'PYRAMID3D': 'PYRAMID', 'FIERASTRAU55CM': 'SCIEHDPSPU55CM',
         'MITREBOXVARIO': 'BOITEAONGLETSVARIO', 'MB1': 'BOITEAONGLETSMB1'}
_P = None


def produse():
    global _P
    if _P is None:
        P = json.load(open(PROD))
        _P = ({cod_nm(p['nume']): p for p in P}, {p['ean']: p for p in P if p['ean']})
    return _P


def potrivire(cod, ean=''):
    """-> (produs noel-marquet sau None, 'ean' | 'cod' | '')"""
    C, E = produse()
    k = norm(cod)
    k = ALIAS.get(k, k)
    pc = C.get(k) if k else None
    pe = next((E[e] for e in re.split(r'[\s,;|]+', ean or '') if e in E), None)
    if pe and pc:  # amândouă: la conflict câștigă codul exact (ex. FL6 are în export EAN-ul lui FL2)
        return pc, 'cod+ean' if pe is pc else 'cod'
    return (pe, 'ean') if pe else ((pc, 'cod') if pc else (None, ''))


_EAN = None


def ean_decoflair(cod):
    """EAN-ul din exportul decoflair.ro pentru un cod de produs (gol dacă nu există)"""
    global _EAN
    if _EAN is None:
        _EAN = {}
        f = os.path.join(ROOT, 'decoflair-export-migrare', 'produse', 'produse-complet.csv')
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            if r['ean'].startswith('5412938'):
                _EAN.setdefault(norm(r['cod_produs']), r['ean'])
    return _EAN.get(norm(cod), '')


def desen_png(u, px=1200):
    """desenul tehnic (SVG) -> PNG cu fundal alb, randat în Chromium"""
    svg = fetch(u)
    if not svg:
        return None
    from playwright.sync_api import sync_playwright
    import base64
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={'width': px, 'height': px})
        pg.set_content('<html><body style="margin:0;background:#fff"><img id=i style="max-width:%dpx;max-height:%dpx" src="data:image/svg+xml;base64,%s"></body></html>'
                       % (px, px, base64.b64encode(svg).decode()))
        pg.wait_for_timeout(200)
        png = pg.locator('#i').screenshot()
        b.close()
    return png


def completeaza_en():
    """doar textele în engleză, peste produse-noel-marquet.json existent"""
    P = json.load(open(PROD))
    with ThreadPoolExecutor(4) as ex:
        for p, (d, t, a, ap) in zip(P, ex.map(text_en, P)):
            p['descriere_en'], p['tip_en'], p['avantaje_en'], p['aplicare_en'] = d, t, a, ap
    json.dump(P, open(PROD, 'w'), ensure_ascii=False, indent=1)
    print(sum(1 for p in P if p['avantaje_en']), 'cu avantaje din', len(P))


def raport():
    rows = []
    for f, sursa in (('nmc-calculator-oferta/data/catalog-decoflair.json', 'decoflair.ro'), ('nmc-calculator-oferta/data/catalog.json', 'nmcromania.ro')):
        for c in json.load(open(os.path.join(ROOT, f))):
            if c['k'] == 'Tapet' or c['k'] == 'Mostre tapet':
                continue
            p, cum = potrivire(c['c'], ean_decoflair(c['c']))
            rows.append({'catalog': sursa, 'cod': c['c'], 'nume': c['n'], 'categorie': c['k'], 'potrivire': cum,
                         'produs_noel_marquet': p['nume'] if p else '', 'ean_noel_marquet': p['ean'] if p else '',
                         'pagina': p['url'] if p else '', 'nr_imagini': len(p['imagini']) if p else 0})
    with open(os.path.join(H, 'potriviri.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    import collections
    print(collections.Counter((r['catalog'], r['potrivire'] or '-') for r in rows))


if __name__ == '__main__':
    {'scrape': scrape, 'potriviri': raport, 'en': completeaza_en}[sys.argv[1]]()
