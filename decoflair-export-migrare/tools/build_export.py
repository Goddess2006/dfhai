#!/usr/bin/env python3
"""Construiește exportul complet decoflair.ro (produse, categorii, blog, pagini) din paginile
descărcate cu tools/fetch.py. Rulare: vezi README.md din folderul proiectului.

  python3 tools/build_export.py --cache <dir-cache> --out <folder-proiect>

Cache-ul are subfolderele p/ (produse), c/ (categorii), j/ (blog), i/ (pagini informații), b/ (producători),
plus fișierele cu liste de URL-uri (product_urls.txt etc.). Fișierele din cache sunt <md5(url)>.html.gz.
"""
import argparse, csv, gzip, hashlib, html as htmlmod, json, os, re, sys, collections, datetime
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup

BASE = 'https://decoflair.ro'
PROMO_CATS = {'noutati', 'pret-special-discount'}  # categorii „de campanie”, nu de produs


def key(u):
    return hashlib.md5(u.encode()).hexdigest()


def load(cache, sub, url):
    p = os.path.join(cache, sub, key(url) + '.html.gz')
    if not os.path.exists(p):
        return None
    return gzip.open(p).read().decode('utf-8', 'replace')


def txt(e):
    return re.sub(r'\s+', ' ', e.get_text(' ', strip=True)).strip() if e is not None else ''


def num_ro(s):
    """'1.234,56 Lei' -> 1234.56"""
    if not s:
        return None
    m = re.search(r'-?[\d.]+,\d+|-?\d+', s.replace('\xa0', ' '))
    if not m:
        return None
    v = m.group(0).replace('.', '').replace(',', '.')
    try:
        return float(v)
    except ValueError:
        return None


def original_image(u):
    """URL din image/cache/... -> calea originală din image/catalog/... (cum e în OpenCart)."""
    if not u:
        return ''
    o = re.sub(r'/image/cache/', '/image/', u)
    o = re.sub(r'-\d+x\d+[a-z]?(\.[A-Za-z0-9]+)$', r'\1', o)
    return o


def image_path(u):
    """Calea relativă la folderul image/ (ex. catalog/produse/x.jpg), decodată."""
    o = original_image(u)
    p = urlparse(o).path
    p = unquote(p)
    return p[len('/image/'):] if p.startswith('/image/') else p.lstrip('/')


def slug_of(u):
    return unquote(urlparse(u).path).strip('/')


def meta(s, name=None, prop=None):
    m = s.find('meta', attrs={'name': name}) if name else s.find('meta', attrs={'property': prop})
    return (m.get('content') or '').strip() if m else ''


def ldjson(s):
    out = []
    for sc in s.find_all('script', type='application/ld+json'):
        try:
            out.append(json.loads(sc.string or ''))
        except Exception:
            pass
    return out


def html_classes(s):
    h = s.find('html')
    return h.get('class', []) if h else []


def inner_html(e):
    return ''.join(str(c) for c in e.contents).strip() if e is not None else ''


def clean_html(h):
    """Scoate atributele de tip data-start/data-end (resturi copy-paste din ChatGPT) și spațiile inutile."""
    h = re.sub(r'\sdata-(?:start|end|is-last-node|is-only-node|pm-slice)="[^"]*"', '', h)
    return h.strip()


# ---------------------------------------------------------------- categorii
def parse_category(url, h):
    s = BeautifulSoup(h, 'lxml')
    cls = html_classes(s)
    cid = next((c.split('-', 1)[1] for c in cls if re.fullmatch(r'category-\d+', c)), '')
    crumbs = []
    for d in ldjson(s):
        if isinstance(d, dict) and d.get('@type') == 'BreadcrumbList':
            for it in d['itemListElement']:
                crumbs.append((it['item']['name'].strip(), it['item']['@id']))
    crumbs = crumbs[1:]  # fără home
    canon = s.find('link', rel='canonical')
    canon = canon['href'] if canon else url.split('?')[0]
    h1 = txt(s.select_one('#content h1, h1.title, .page-title'))
    if not crumbs or crumbs[-1][1].rstrip('/') != canon.rstrip('/'):
        crumbs.append((h1, canon))  # categoria curentă lipsește din breadcrumb-ul JSON-LD
    desc = s.select_one('.category-description')
    img = s.select_one('.category-image img')
    prods = []
    for a in s.select('.main-products .product-thumb .name a'):
        u = a['href'].split('?')[0]
        if u not in prods:
            prods.append(u)
    total = txt(s.select_one('.pagination-results'))
    return {
        'category_id': cid,
        'name': h1,
        'h1': h1,
        'url_requested': url,
        'url': canon,
        'slug': slug_of(canon),
        'path_names': [c[0] for c in crumbs],
        'path_urls': [c[1] for c in crumbs],
        'meta_title': txt(s.title),
        'meta_description': meta(s, 'description'),
        'meta_keywords': meta(s, 'keywords'),
        'description_html': clean_html(inner_html(desc)),
        'image': original_image(img.get('src')) if img else '',
        'product_urls': prods,
        'pagination': total,
    }


# ---------------------------------------------------------------- produse
def parse_product(url, h):
    s = BeautifulSoup(h, 'lxml')
    p = s.select_one('#product')
    if p is None:
        return None
    d = {'url_sitemap': url}
    canon = s.find('link', rel='canonical')
    d['url'] = canon['href'] if canon else url
    d['slug'] = slug_of(d['url'])
    pid = s.select_one('#product-id') or s.select_one('input[name=product_id]')
    d['product_id'] = int(pid['value']) if pid else None
    d['name'] = txt(p.select_one('.page-title'))
    d['meta_title'] = txt(s.title)
    d['meta_description'] = meta(s, 'description')
    d['meta_keywords'] = meta(s, 'keywords')
    d['og_title'] = meta(s, prop='og:title')
    # statistici
    st = {}
    for li in p.select('.product-stats li'):
        c = [x for x in li.get('class', []) if x.startswith('product-')][0]
        b = li.find('b')
        val = txt(li.find('span') or li.find('a')) or txt(li).replace(txt(b), '', 1).strip()
        st[c] = (val, li)
    d['model'] = st.get('product-model', ('',))[0]
    d['ean'] = st.get('product-isbn', ('',))[0]  # pe site, câmpul ISBN e afișat ca „EAN”
    for k in ('product-sku', 'product-upc', 'product-ean', 'product-jan', 'product-mpn', 'product-location'):
        if k in st:
            d[k.replace('product-', 'extra_')] = st[k][0]
    d['weight'] = st.get('product-weight', ('',))[0]
    man = p.select_one('.product-stats li.product-manufacturer a')
    d['manufacturer'] = txt(man)
    d['manufacturer_url'] = man['href'] if man else ''
    stock = st.get('product-stock')
    d['stock_text'] = stock[0] if stock else ''
    d['in_stock'] = bool(stock and 'in-stock' in stock[1].get('class', []))
    q = re.match(r'(\d+)\s+in\s+stoc', d['stock_text'], re.I)
    d['stock_qty'] = int(q.group(1)) if q else None
    # prețuri
    pg = p.select_one('.product-price-group')
    new = pg.select_one('.product-price-new') if pg else None
    old = pg.select_one('.product-price-old') if pg else None
    if new is not None:
        d['price'] = num_ro(txt(old))
        d['price_special'] = num_ro(txt(new))
    else:
        d['price'] = num_ro(txt(pg.select_one('.product-price'))) if pg else None
        d['price_special'] = None
    d['price_ex_vat'] = num_ro(txt(pg.select_one('.product-tax'))) if pg else None
    d['currency'] = 'RON'
    d['discounts'] = [txt(li) for li in p.select('.product-discount li, .product-discounts li')]
    d['minimum_text'] = txt(s.select_one('.product-info .minimum'))
    mq = p.select_one('#product-quantity')
    d['minimum_qty'] = int(mq.get('data-minimum') or 1) if mq else 1
    # opțiuni (dacă există)
    opts = []
    for g in p.select('.product-options .form-group, .product-option'):
        lab = txt(g.select_one('label'))
        vals = [txt(o) for o in g.select('option, .radio label, .checkbox label') if txt(o) and 'Selecta' not in txt(o)]
        if lab:
            opts.append({'name': lab, 'values': vals})
    d['options'] = opts
    # rating
    rv = txt(p.select_one('.review-links a'))
    d['reviews_count'] = int(re.match(r'\d+', rv).group(0)) if re.match(r'\d+', rv) else 0
    d['rating'] = len(p.select('.rating-page .fa-star:not(.fa-star-o)'))
    # imagini (galeria principală)
    imgs = []
    for im in s.select('.product-left .product-image .main-image img, .product-left .product-image img'):
        u = im.get('data-largeimg') or im.get('data-src') or im.get('src') or ''
        if not u or u.startswith('data:'):
            continue
        o = original_image(u)
        if o not in [x['url_original'] for x in imgs]:
            imgs.append({'url_original': o, 'path': image_path(u), 'url_site': u,
                         'alt': im.get('alt', ''), 'title': im.get('title', '')})
    if not imgs:
        og = meta(s, prop='og:image')
        if og:
            imgs.append({'url_original': original_image(og), 'path': image_path(og), 'url_site': og, 'alt': '', 'title': ''})
    d['images'] = imgs
    # descriere + specificații
    # atenție: există și un .product-extra-description în popup-ul „Ai nevoie de informații?”; descrierea reală e tab-ul
    desc = s.select_one('.product-extra-description.tab-pane .block-content') or s.select_one('#tab-description')
    for junk in desc.select('[class*=product-blocks], script, style') if desc is not None else []:
        junk.decompose()
    d['description_html'] = clean_html(inner_html(desc))
    d['description_text'] = txt(desc)
    attrs = []
    tab = s.select_one('#tab-specification table')
    if tab is not None:
        group = ''
        for part in tab.find_all(['thead', 'tbody'], recursive=False):
            if part.name == 'thead':
                group = txt(part)
            else:
                for tr in part.find_all('tr'):
                    tds = tr.find_all('td')
                    if len(tds) >= 2:
                        attrs.append({'group': group, 'name': txt(tds[0]), 'value': txt(tds[1])})
    d['attributes'] = attrs
    d['tags'] = [txt(a) for a in s.select('.tags a')]
    # breadcrumb (calea de mapare principală)
    crumbs = []
    for j in ldjson(s):
        if isinstance(j, dict) and j.get('@type') == 'BreadcrumbList':
            crumbs = [(it['item']['name'].strip(), it['item']['@id']) for it in j['itemListElement']][1:-1]
    d['breadcrumb_names'] = [c[0] for c in crumbs]
    d['breadcrumb_urls'] = [c[1] for c in crumbs]
    # legături: produse asemănătoare / cumpărate împreună (modul Journal 868 = relațiile din OpenCart)
    rel = collections.OrderedDict()
    for mod in s.select('.module-products-868'):
        tabs = [txt(a) for a in mod.select('.nav-tabs a')]
        panes = mod.select('.tab-pane') or [mod]
        for i, pane in enumerate(panes):
            label = tabs[i] if i < len(tabs) else 'Produse asemanatoare'
            for a in pane.select('.product-thumb .name a'):
                rel.setdefault(label, [])
                u = a['href'].split('?')[0]
                if u not in rel[label]:
                    rel[label].append(u)
    d['related'] = dict(rel)
    return d


# ---------------------------------------------------------------- blog
def parse_post(url, h):
    s = BeautifulSoup(h, 'lxml')
    cls = html_classes(s)
    if 'route-journal3-blog-post' not in cls:
        return None
    pid = next((c.split('-', 2)[2] for c in cls if re.fullmatch(r'blog-post-\d+', c)), '')
    canon = s.find('link', rel='canonical')
    canon = canon['href'] if canon else url
    ld = next((j for j in ldjson(s) if isinstance(j, dict) and j.get('@type') == 'BlogPosting'), {})
    content = s.select_one('.post-content')
    img = s.select_one('.post-image img')
    body_imgs = []
    for im in content.select('img') if content else []:
        u = im.get('data-src') or im.get('src') or ''
        if u and not u.startswith('data:'):
            body_imgs.append({'url_site': u, 'url_original': original_image(u) if '/image/cache/' in u else u,
                              'alt': im.get('alt', '')})
    links = []
    for a in content.select('a[href]') if content else []:
        links.append({'text': txt(a), 'href': a['href']})
    return {
        'post_id': pid,
        'title': txt(s.select_one('#content h1, h1')).replace('RSS Feed', '').strip(),
        'url': canon,
        'slug': slug_of(canon).split('/')[-1].strip(),
        'meta_title': txt(s.title),
        'meta_description': meta(s, 'description'),
        'meta_keywords': meta(s, 'keywords'),
        'og_image': meta(s, prop='og:image'),
        'date_published': ld.get('datePublished', ''),
        'date_modified': ld.get('dateModified', ''),
        'author': txt(s.select_one('.post-details .p-author')),
        'views': num_ro(txt(s.select_one('.post-details .p-view'))),
        'comments': num_ro(txt(s.select_one('.post-details .p-comment'))),
        'categories': [{'name': txt(a), 'url': a['href']} for a in s.select('.post-details .p-category a')],
        'tags': [txt(a) for a in s.select('.tags a')],
        'main_image': {'url_site': img.get('src'), 'url_original': original_image(img.get('src')),
                       'alt': img.get('alt', '')} if img else None,
        'content_html': clean_html(inner_html(content)),
        'content_text': txt(content),
        'content_images': body_imgs,
        'content_links': links,
    }


def parse_blog_category(url, h):
    s = BeautifulSoup(h, 'lxml')
    canon = s.find('link', rel='canonical')
    canon = canon['href'] if canon else url
    posts = []
    for a in s.select('.main-posts .post-thumb .name a'):
        u = a['href'].split('?')[0]
        if u not in posts:
            posts.append(u)
    return {'name': txt(s.select_one('#content h1, h1')).replace('RSS Feed', '').strip(), 'url': canon,
            'slug': slug_of(canon), 'meta_title': txt(s.title), 'meta_description': meta(s, 'description'),
            'description_html': clean_html(inner_html(s.select_one('.category-description'))), 'post_urls': posts}


def parse_information(url, h):
    s = BeautifulSoup(h, 'lxml')
    cls = html_classes(s)
    iid = next((c.split('-', 1)[1] for c in cls if re.fullmatch(r'information-\d+', c)), '')
    c = s.select_one('#information-information .information-description, #content .information-description') or s.select_one('#content')
    for junk in c.select('.module, script, style') if c else []:
        junk.decompose()
    return {'information_id': iid, 'title': txt(s.select_one('#content h1, h1')), 'url': url, 'slug': slug_of(url),
            'meta_title': txt(s.title), 'meta_description': meta(s, 'description'),
            'content_html': clean_html(inner_html(c)), 'content_text': txt(c)}


def parse_brand(url, h):
    s = BeautifulSoup(h, 'lxml')
    prods = []
    for a in s.select('.main-products .product-thumb .name a'):
        u = a['href'].split('?')[0]
        if u not in prods:
            prods.append(u)
    return {'name': txt(s.select_one('#content h1, h1')), 'url': url, 'slug': slug_of(url),
            'meta_title': txt(s.title), 'meta_description': meta(s, 'description'), 'product_urls': prods}


# ---------------------------------------------------------------- utilitare export
def ascii_slug(s):
    tr = str.maketrans({'ă': 'a', 'â': 'a', 'î': 'i', 'ș': 's', 'ş': 's', 'ț': 't', 'ţ': 't', 'Ă': 'a', 'Â': 'a',
                        'Î': 'i', 'Ș': 's', 'Ş': 's', 'Ț': 't', 'Ţ': 't', 'ø': '', 'Ø': '', '×': 'x'})
    s = s.translate(tr).lower()
    s = re.sub(r'[^a-z0-9/]+', '-', s)
    return re.sub(r'-+', '-', s).strip('-')


def split_code(model):
    m = re.match(r'^\s*([A-Za-z]+)[\s\-]?(\d+)(.*)$', model or '')
    if not m and re.fullmatch(r'\s*[A-Za-z]{1,4}\s*', model or ''):  # coduri doar din litere (ex. Nomastyl A, GK)
        return model.strip().upper(), '', ''
    if not m:
        return '', '', (model or '').strip()
    return m.group(1).upper(), m.group(2), m.group(3).strip()


def ean_ok(e):
    if not re.fullmatch(r'\d{8}|\d{12,14}', e or ''):
        return False
    d = [int(c) for c in e]
    chk = d.pop()
    s = sum(v * (3 if i % 2 == 0 else 1) for i, v in enumerate(reversed(d)))
    return (10 - s % 10) % 10 == chk


def write_csv(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: ('' if r.get(k) is None else r.get(k)) for k in cols})


def write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


def norm_url(u):
    return unquote(u.split('?')[0].split('#')[0]).rstrip('/')


CHECKS = {
    # cod: (descriere, greutate, gravitate)  gravitate: B = blocant, M = de curățat, I = informativ
    'PRET_ZERO': ('Preț 0 (apare „Solicită ofertă”)', 25, 'B'),
    'MOSTRA': ('Produs „Mostră” (decide dacă migrează ca produs separat sau ca variantă)', 0, 'I'),
    'FARA_IMAGINE': ('Nicio imagine de produs', 30, 'B'),
    'FARA_DESCRIERE': ('Fără descriere (sub 30 de caractere)', 20, 'M'),
    'DESCRIERE_SCURTA': ('Descriere scurtă (sub 250 de caractere)', 8, 'M'),
    'DESCRIERE_DUPLICAT': ('Descriere identică cu a altor produse', 4, 'I'),
    'NUME_E_COD': ('Numele produsului e doar codul / prea scurt', 15, 'M'),
    'NUME_INCONSISTENT_COD': ('Numele sau slug-ul conține alt cod decât codul produsului', 15, 'M'),
    'COD_NESTANDARD': ('Cod lipsă, doar cifre sau cu spații (ex. „NA117 1.25”, „Super Heavy”) – de verificat la recodificare', 2, 'I'),
    'COD_DUPLICAT': ('Cod produs (model) folosit la mai multe produse – pe platforma nouă SKU-ul trebuie să fie unic', 20, 'B'),
    'NUME_DUPLICAT': ('Nume identic cu al altui produs', 10, 'M'),
    'FARA_EAN': ('Fără EAN', 3, 'I'),
    'EAN_INVALID': ('EAN cu cifră de control greșită', 6, 'M'),
    'EAN_DUPLICAT': ('EAN folosit la mai multe produse', 12, 'M'),
    'FARA_ATRIBUTE': ('Fără specificații (atribute)', 8, 'M'),
    'FARA_PRODUCATOR': ('Fără producător', 3, 'I'),
    'O_SINGURA_IMAGINE': ('O singură imagine', 2, 'I'),
    'FARA_META_DESCRIERE': ('Fără meta description', 4, 'I'),
    'META_TITLE_DUPLICAT': ('Meta title identic cu al altui produs', 4, 'I'),
    'SLUG_NON_ASCII': ('URL cu diacritice / caractere speciale', 6, 'M'),
    'FARA_CATEGORIE': ('Nu apare în nicio categorie de produs', 15, 'M'),
    'LEGATURI_RUPTE': ('Legături spre produse care nu mai sunt publice', 4, 'I'),
    'STOC_INDISPONIBIL': ('Fără stoc afișat', 2, 'I'),
    'HTML_INLINE_STYLE': ('Descriere cu stiluri inline / fonturi copiate', 3, 'I'),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cache', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    C, O = a.cache, a.out
    gen = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')

    def urls(name):
        p = os.path.join(C, name)
        return [u.strip() for u in open(p, encoding='utf-8') if u.strip()] if os.path.exists(p) else []

    # ---- categorii
    cats = []
    for u in urls('category_urls.txt'):
        h = load(C, 'c', u + '?limit=2000')
        if h:
            cats.append(parse_category(u, h))
    # dedupe după category_id (unele URL-uri din sitemap redirecționează spre aceeași categorie)
    uniq_c, alias = {}, collections.defaultdict(list)
    for c in cats:
        if c['category_id'] in uniq_c:
            alias[c['category_id']].append(c['url_requested'])
        else:
            uniq_c[c['category_id']] = c
    cats = list(uniq_c.values())
    for c in cats:
        c['aliases'] = [x for x in alias[c['category_id']] if norm_url(x) != norm_url(c['url'])]
        if norm_url(c['url_requested']) != norm_url(c['url']):
            c['aliases'].append(c['url_requested'])
    cat_by_url = {norm_url(c['url']): c for c in cats}
    for c in cats:
        for x in c['aliases']:
            cat_by_url.setdefault(norm_url(x), c)
    # nume scurte: cum apar în breadcrumb-urile produselor (H1-ul categoriei e adesea un titlu lung de SEO)
    short = {}
    for u in urls('product_urls.txt'):
        h = load(C, 'p', u)
        if h is None:
            continue
        for m in re.finditer(r'"@id":"([^"]+)","name":"([^"]*)"', h):
            short.setdefault(norm_url(m.group(1).replace('\\/', '/')), json.loads('"' + m.group(2) + '"').strip())
    for c in cats:
        c['path_names'] = [short.get(norm_url(pu), pn) for pn, pu in zip(c['path_names'], c['path_urls'])]
        c['name'] = c['path_names'][-1] if c['path_names'] else c['h1']
    for c in cats:
        full = c['path_names'] or [c['name']]
        c['full_path'] = ' > '.join(full)
        c['depth'] = len(full)
        c['parent_url'] = c['path_urls'][-2] if len(c['path_urls']) >= 2 else ''
        pc = cat_by_url.get(norm_url(c['parent_url'])) if c['parent_url'] else None
        c['parent_id'] = pc['category_id'] if pc else ''
        c['root'] = full[0]
        c['is_promo'] = c['slug'].split('/')[-1] in PROMO_CATS

    # ---- produse
    sitemap_urls = urls('product_urls.txt')
    disc = list(dict.fromkeys(sitemap_urls + [u for c in cats for u in c['product_urls']]))
    prods, missing = [], []
    for u in disc:
        h = load(C, 'p', u)
        if h is None:
            missing.append(u)
            continue
        d = parse_product(u, h)
        if d and d['product_id']:
            d['in_sitemap'] = u in sitemap_urls
            prods.append(d)
    # deduplicare după product_id
    seen, uniq = set(), []
    for d in prods:
        if d['product_id'] not in seen:
            seen.add(d['product_id'])
            uniq.append(d)
    prods = uniq
    by_url = {}
    for d in prods:
        by_url[norm_url(d['url'])] = d
        by_url[norm_url(d['url_sitemap'])] = d
    by_id = {d['product_id']: d for d in prods}
    if missing:
        with open(os.path.join(C, 'missing_urls.txt'), 'w') as f:
            f.write('\n'.join(missing))

    # apartenența la categorii
    for d in prods:
        d['cats'] = []
    for c in cats:
        for u in c['product_urls']:
            d = by_url.get(norm_url(u))
            if d and c not in d['cats']:
                d['cats'].append(c)
    brands = []
    for u in urls('brand_urls.txt'):
        h = load(C, 'b', u)
        if h:
            b = parse_brand(u, h)
            brands.append(b)
            b['product_ids'] = [by_url[norm_url(x)]['product_id'] for x in b['product_urls'] if norm_url(x) in by_url]

    for d in prods:
        bc = d['breadcrumb_urls']
        prim = cat_by_url.get(norm_url(bc[-1])) if bc else None
        if prim is None or prim['is_promo']:
            real = [c for c in d['cats'] if not c['is_promo']]
            prim = max(real, key=lambda c: c['depth']) if real else (prim or None)
        d['primary_cat'] = prim
        d['root_cat'] = prim['root'] if prim else 'Fara categorie'
        d['cat_path'] = prim['full_path'] if prim else 'Fara categorie'
        aplic = ' '.join(x['value'] for x in d['attributes'] if 'aplicab' in x['name'].lower()).lower()
        roots = {c['root'].lower() for c in d['cats']} | {d['root_cat'].lower()}
        d['is_exterior'] = ('exterior' in aplic) or any('exterior' in r for r in roots)
        d['prefix'], d['code_no'], d['code_suffix'] = split_code(d['model'])
        # legături
        d['rel_ids'], d['broken'] = {}, []
        for lab, lst in d['related'].items():
            ids = []
            for u in lst:
                t = by_url.get(norm_url(u))
                if t:
                    ids.append(t['product_id'])
                else:
                    d['broken'].append(u)
            d['rel_ids'][lab] = ids

    # ---- verificări de curățenie
    cnt_model = collections.Counter(d['model'].strip().upper() for d in prods if d['model'].strip())
    cnt_name = collections.Counter(d['name'].strip().lower() for d in prods)
    cnt_ean = collections.Counter(d['ean'] for d in prods if d['ean'])
    cnt_mt = collections.Counter(d['meta_title'].strip().lower() for d in prods if d['meta_title'])
    cnt_desc = collections.Counter(hashlib.md5(d['description_text'].encode()).hexdigest()
                                   for d in prods if len(d['description_text']) >= 30)
    for d in prods:
        f = []
        if not d['price']:
            f.append('PRET_ZERO')
        if re.match(r'mostr', d['name'].strip().lower()):
            f.append('MOSTRA')
        if not d['images'] or any('no_image' in i['url_original'] or 'placeholder' in i['url_original'] for i in d['images']):
            f.append('FARA_IMAGINE')
        elif len(d['images']) == 1:
            f.append('O_SINGURA_IMAGINE')
        L = len(d['description_text'])
        if L < 30:
            f.append('FARA_DESCRIERE')
        elif L < 250:
            f.append('DESCRIERE_SCURTA')
        if L >= 30 and cnt_desc[hashlib.md5(d['description_text'].encode()).hexdigest()] > 1:
            f.append('DESCRIERE_DUPLICAT')
        n = d['name'].strip()
        if len(n) < 15 or n.upper() == d['model'].strip().upper() or ' ' not in n:
            f.append('NUME_E_COD')
        if d['prefix'] and d['code_no']:
            own = d['prefix'] + d['code_no']
            codes = set(re.findall(r'(?<![A-Z0-9])(' + re.escape(d['prefix']) + r')[\s\-]?(\d{2,6})(?!\d)', n.upper()))
            scodes = set(re.findall(r'(?<![a-z0-9])(' + re.escape(d['prefix'].lower()) + r')-?(\d{2,6})(?!\d)', d['slug'].lower()))
            if any(a_ + b_ != own for a_, b_ in codes) or any(a_.upper() + b_ != own for a_, b_ in scodes):
                f.append('NUME_INCONSISTENT_COD')
        if not d['model'].strip() or re.search(r'\s', d['model'].strip()) or re.fullmatch(r'\d+', d['model'].strip()):
            f.append('COD_NESTANDARD')
        if d['model'].strip() and cnt_model[d['model'].strip().upper()] > 1:
            f.append('COD_DUPLICAT')
        if cnt_name[n.lower()] > 1:
            f.append('NUME_DUPLICAT')
        if not d['ean']:
            f.append('FARA_EAN')
        else:
            if not ean_ok(d['ean']):
                f.append('EAN_INVALID')
            if cnt_ean[d['ean']] > 1:
                f.append('EAN_DUPLICAT')
        if not d['attributes']:
            f.append('FARA_ATRIBUTE')
        if not d['manufacturer']:
            f.append('FARA_PRODUCATOR')
        if not d['meta_description']:
            f.append('FARA_META_DESCRIERE')
        if d['meta_title'] and cnt_mt[d['meta_title'].strip().lower()] > 1:
            f.append('META_TITLE_DUPLICAT')
        if re.search(r'[^a-z0-9\-/]', d['slug']):
            f.append('SLUG_NON_ASCII')
        if not [c for c in d['cats'] if not c['is_promo']] and not d['breadcrumb_urls']:
            f.append('FARA_CATEGORIE')
        if d['broken']:
            f.append('LEGATURI_RUPTE')
        if not d['in_stock']:
            f.append('STOC_INDISPONIBIL')
        if re.search(r'style="[^"]*font-family|<font', d['description_html']):
            f.append('HTML_INLINE_STYLE')
        d['flags'] = f
        d['quality'] = max(0, 100 - sum(CHECKS[x][1] for x in f))
        sev = {CHECKS[x][2] for x in f}
        if ('PRET_ZERO' in f and 'FARA_IMAGINE' in f) or ('FARA_IMAGINE' in f and 'FARA_DESCRIERE' in f):
            rec = 'NU IMPORTA (verifica)'
        elif 'B' in sev or 'M' in sev:
            rec = 'CURATA INAINTE DE IMPORT'
        else:
            rec = 'OK'
        d['recommendation'] = rec
    # dintre duplicatele de cod, cel mai slab devine candidat de eliminare
    groups = collections.defaultdict(list)
    for d in prods:
        if 'COD_DUPLICAT' in d['flags']:
            groups[d['model'].strip().upper()].append(d)
    for g in groups.values():
        g.sort(key=lambda x: (-x['quality'], -len(x['images']), x['product_id']))
        for x in g[1:]:  # duplicat real doar dacă și numele e identic; altfel e nevoie de cod unic (variantă, mostră etc.)
            if x['name'].strip().lower() == g[0]['name'].strip().lower():
                x['recommendation'] = 'NU IMPORTA (duplicat; pastreaza ID ' + str(g[0]['product_id']) + ')'

    # ---- ordonare pe categorii
    prods.sort(key=lambda d: (d['root_cat'], d['cat_path'], d['prefix'], int(d['code_no'] or 0), d['model'], d['product_id']))

    # ---- coloane de atribute (format lat)
    attr_names = []
    for d in prods:
        for x in d['attributes']:
            if x['name'] and x['name'] not in attr_names:
                attr_names.append(x['name'])

    def rel_str(d, lab, field):
        return ' | '.join(str(by_id[i][field]) for i in d['rel_ids'].get(lab, []))

    rows = []
    for d in prods:
        prim = d['primary_cat']
        r = {
            'categorie_radacina': d['root_cat'],
            'categorie_cale': d['cat_path'],
            'categorie_id': prim['category_id'] if prim else '',
            'categorie_url': prim['url'] if prim else '',
            'toate_categoriile': ' | '.join(c['full_path'] for c in d['cats']),
            'toate_categoriile_id': ' | '.join(c['category_id'] for c in d['cats']),
            'breadcrumb': ' > '.join(d['breadcrumb_names']),
            'product_id': d['product_id'],
            'cod_produs': d['model'],
            'prefix_cod': d['prefix'],
            'numar_cod': d['code_no'],
            'sufix_cod': d['code_suffix'],
            'este_exterior': 'DA' if d['is_exterior'] else 'NU',
            'cod_nou': '',
            'nume': d['name'],
            'producator': d['manufacturer'],
            'ean': d['ean'],
            'pret_cu_tva': d['price'],
            'pret_special_cu_tva': d['price_special'],
            'pret_fara_tva': d['price_ex_vat'],
            'moneda': 'RON',
            'stoc_text': d['stock_text'],
            'in_stoc': 'DA' if d['in_stock'] else 'NU',
            'stoc_cantitate': d['stock_qty'],
            'greutate': d['weight'],
            'cantitate_minima': d['minimum_qty'],
            'nr_imagini': len(d['images']),
            'imagine_principala': d['images'][0]['url_original'] if d['images'] else '',
            'imagini': ' | '.join(i['url_original'] for i in d['images']),
            'imagini_cale_opencart': ' | '.join(i['path'] for i in d['images']),
            'descriere_text': d['description_text'],
            'descriere_html': d['description_html'],
            'nr_atribute': len(d['attributes']),
            'atribute_json': json.dumps(d['attributes'], ensure_ascii=False),
            'taguri': ', '.join(d['tags']),
            'produse_asemanatoare_id': rel_str(d, 'Produse asemanatoare', 'product_id'),
            'produse_asemanatoare_cod': rel_str(d, 'Produse asemanatoare', 'model'),
            'cumparate_impreuna_id': rel_str(d, 'Cumparate impreuna', 'product_id'),
            'cumparate_impreuna_cod': rel_str(d, 'Cumparate impreuna', 'model'),
            'legaturi_rupte': ' | '.join(d['broken']),
            'slug': d['slug'],
            'url_vechi': d['url'],
            'url_nou': '',
            'slug_propus': ascii_slug(d['slug']),
            'meta_title': d['meta_title'],
            'meta_description': d['meta_description'],
            'meta_keywords': d['meta_keywords'],
            'nr_recenzii': d['reviews_count'],
            'rating': d['rating'],
            'in_sitemap': 'DA' if d['in_sitemap'] else 'NU',
            'scor_calitate': d['quality'],
            'probleme': ', '.join(d['flags']),
            'recomandare': d['recommendation'],
            'decizie_finala': '',
        }
        amap = {}
        for x in d['attributes']:
            amap.setdefault(x['name'], x['value'])
        for n_ in attr_names:
            r['atr: ' + n_] = amap.get(n_, '')
        rows.append(r)
    base_cols = list(rows[0].keys())[:-len(attr_names)] if attr_names else list(rows[0].keys())
    all_cols = base_cols + ['atr: ' + n_ for n_ in attr_names]
    P = os.path.join(O, 'produse')
    write_csv(os.path.join(P, 'produse-complet.csv'), rows, all_cols)
    # câte un CSV pe categorie (după categoria principală)
    bycat = collections.OrderedDict()
    for r in rows:
        bycat.setdefault(r['categorie_cale'], []).append(r)
    for path_, rs in bycat.items():
        used = [c for c in all_cols if not c.startswith('atr: ') or any(x.get(c) for x in rs)]
        write_csv(os.path.join(P, 'pe-categorii', ascii_slug(path_.replace(' > ', '--')) + '.csv'), rs, used)
    # tabele normalizate (pentru import în orice platformă)
    write_csv(os.path.join(P, 'produse-atribute.csv'),
              [{'product_id': d['product_id'], 'cod_produs': d['model'], 'grup': x['group'], 'atribut': x['name'],
                'valoare': x['value'], 'ordine': i + 1} for d in prods for i, x in enumerate(d['attributes'])],
              ['product_id', 'cod_produs', 'grup', 'atribut', 'valoare', 'ordine'])
    write_csv(os.path.join(P, 'produse-imagini.csv'),
              [{'product_id': d['product_id'], 'cod_produs': d['model'], 'pozitie': i + 1, 'principala': 'DA' if i == 0 else 'NU',
                'url_original': x['url_original'], 'cale_opencart': x['path'], 'url_afisat_pe_site': x['url_site'],
                'alt': x['alt']} for d in prods for i, x in enumerate(d['images'])],
              ['product_id', 'cod_produs', 'pozitie', 'principala', 'url_original', 'cale_opencart', 'url_afisat_pe_site', 'alt'])
    write_csv(os.path.join(P, 'produse-legaturi.csv'),
              [{'product_id': d['product_id'], 'cod_produs': d['model'], 'tip_legatura': lab,
                'produs_legat_id': by_id[i]['product_id'], 'produs_legat_cod': by_id[i]['model'],
                'produs_legat_nume': by_id[i]['name'], 'ordine': k + 1}
               for d in prods for lab, ids in d['rel_ids'].items() for k, i in enumerate(ids)]
              + [{'product_id': d['product_id'], 'cod_produs': d['model'], 'tip_legatura': 'LEGATURA RUPTA',
                  'produs_legat_nume': u} for d in prods for u in d['broken']],
              ['product_id', 'cod_produs', 'tip_legatura', 'produs_legat_id', 'produs_legat_cod', 'produs_legat_nume', 'ordine'])
    write_csv(os.path.join(P, 'produse-categorii.csv'),
              [{'product_id': d['product_id'], 'cod_produs': d['model'], 'category_id': c['category_id'],
                'categorie_cale': c['full_path'], 'principala': 'DA' if c is d['primary_cat'] else 'NU',
                'promo': 'DA' if c['is_promo'] else 'NU'} for d in prods for c in d['cats']],
              ['product_id', 'cod_produs', 'category_id', 'categorie_cale', 'principala', 'promo'])

    # ---- feed-uri
    feed = {'generat': gen, 'sursa': BASE, 'nr_produse': len(prods), 'categorii': []}
    for path_, rs in bycat.items():
        ids = [r['product_id'] for r in rs]
        c0 = by_id[ids[0]]['primary_cat']
        feed['categorii'].append({
            'categorie_cale': path_, 'category_id': c0['category_id'] if c0 else '', 'url': c0['url'] if c0 else '',
            'nr_produse': len(ids),
            'produse': [prod_feed(by_id[i], by_id) for i in ids]})
    write_json(os.path.join(P, 'feed-complet.json'), feed)
    write_feed_xml(os.path.join(P, 'feed-complet.xml'), feed)
    write_google_feed(os.path.join(P, 'feed-google-merchant.xml'), prods)

    # ---- categorii
    K = os.path.join(O, 'categorii')
    crow = [{'category_id': c['category_id'], 'nume': c['name'], 'cale': c['full_path'], 'nivel': c['depth'],
             'parent_id': c['parent_id'], 'radacina': c['root'], 'promo': 'DA' if c['is_promo'] else 'NU',
             'nr_produse_listate': len(c['product_urls']),
             'nr_produse_principala': sum(1 for d in prods if d['primary_cat'] is c),
             'slug': c['slug'], 'url_vechi': c['url'], 'url_alias': ' | '.join(c['aliases']), 'titlu_h1': c['h1'], 'url_nou': '', 'meta_title': c['meta_title'],
             'meta_description': c['meta_description'], 'meta_keywords': c['meta_keywords'], 'imagine': c['image'],
             'descriere_html': c['description_html']} for c in sorted(cats, key=lambda c: c['full_path'])]
    write_csv(os.path.join(K, 'categorii.csv'), crow, list(crow[0].keys()))
    write_json(os.path.join(K, 'categorii.json'), crow)
    write_json(os.path.join(O, 'producatori', 'producatori.json'),
               [{k: b[k] for k in ('name', 'url', 'slug', 'meta_title', 'meta_description', 'product_ids')} for b in brands])

    # ---- exterior: recodificare
    E_ = [d for d in prods if d['is_exterior']]
    write_csv(os.path.join(O, 'exterior-recodificare', 'exterior-recodificare.csv'),
              [{'categorie_cale': d['cat_path'], 'product_id': d['product_id'], 'cod_vechi': d['model'],
                'prefix_vechi': d['prefix'], 'numar': d['code_no'], 'sufix': d['code_suffix'], 'prefix_nou': '',
                'cod_nou': '', 'nume': d['name'], 'ean': d['ean'], 'url_vechi': d['url'], 'recomandare': d['recommendation']}
               for d in E_],
              ['categorie_cale', 'product_id', 'cod_vechi', 'prefix_vechi', 'numar', 'sufix', 'prefix_nou', 'cod_nou',
               'nume', 'ean', 'url_vechi', 'recomandare'])
    pref = collections.OrderedDict()
    for d in E_:
        k = d['prefix'] or '(fara prefix)'
        pref.setdefault(k, {'prefix_vechi': k, 'nr_produse': 0, 'categorii': set(), 'exemplu': d['model']})
        pref[k]['nr_produse'] += 1
        pref[k]['categorii'].add(d['cat_path'])
    write_csv(os.path.join(O, 'exterior-recodificare', 'prefixe-exterior.csv'),
              [dict(v, categorii=' | '.join(sorted(v['categorii'])), prefix_nou='') for v in sorted(pref.values(), key=lambda v: v['prefix_vechi'])],
              ['prefix_vechi', 'prefix_nou', 'nr_produse', 'exemplu', 'categorii'])

    # ---- curățenie
    write_csv(os.path.join(O, 'curatenie', 'curatenie-produse.csv'),
              [{k: r[k] for k in ('categorie_cale', 'product_id', 'cod_produs', 'nume', 'pret_cu_tva', 'in_stoc', 'nr_imagini',
                                  'nr_atribute', 'scor_calitate', 'probleme', 'recomandare', 'decizie_finala', 'url_vechi')}
               for r in sorted(rows, key=lambda r: (r['scor_calitate'], r['categorie_cale']))],
              ['categorie_cale', 'product_id', 'cod_produs', 'nume', 'pret_cu_tva', 'in_stoc', 'nr_imagini', 'nr_atribute',
               'scor_calitate', 'probleme', 'recomandare', 'decizie_finala', 'url_vechi'])
    write_cleanup_report(os.path.join(O, 'curatenie', 'RAPORT-CURATENIE.md'), prods, cats, bycat, gen, missing)

    # ---- blog
    blog_posts, blog_cats = {}, []
    for u in urls('journal_urls.txt') + urls('journal_extra_urls.txt'):
        h = load(C, 'j', u)
        if not h:
            continue
        p = parse_post(u, h)
        if p:
            blog_posts.setdefault(norm_url(p['url']), p)
        else:
            blog_cats.append(parse_blog_category(u, h))
    # linkuri din conținut -> produse / categorii
    for p in blog_posts.values():
        for l in p['content_links']:
            t = by_url.get(norm_url(l['href']))
            c = cat_by_url.get(norm_url(l['href']))
            if t is None and c is None:  # linkuri de tip /profile-decorative-exterior/xxx
                tail = norm_url(l['href']).split('/')[-1]
                t = by_url.get(BASE + '/' + tail)
                c = cat_by_url.get(BASE + '/' + tail)
            l['tip'] = 'produs' if t else 'categorie' if c else ('blog' if '/blog/' in l['href'] else
                                                                    'intern' if 'decoflair.ro' in l['href'] or l['href'].startswith('/') else 'extern')
            l['product_id'] = t['product_id'] if t else ''
            l['cod_produs'] = t['model'] if t else ''
            l['category_id'] = c['category_id'] if c else ''
    write_json(os.path.join(O, 'blog', '_posts.tmp.json'), list(blog_posts.values()))
    write_json(os.path.join(O, 'blog', 'blog-categorii.json'), blog_cats)

    # ---- pagini de informații
    infos = []
    for u in urls('information_urls.txt'):
        h = load(C, 'i', u)
        if h:
            infos.append(parse_information(u, h))
    write_json(os.path.join(O, 'pagini-informatii', 'pagini.json'), infos)

    # ---- hartă de redirect (url vechi -> url nou, de completat)
    red = [{'tip': 'produs', 'id': d['product_id'], 'cod': d['model'], 'url_vechi': d['url'], 'cale_veche': '/' + d['slug'],
            'slug_propus': ascii_slug(d['slug']), 'url_nou': '', 'recomandare': d['recommendation']} for d in prods]
    red += [{'tip': 'categorie', 'id': c['category_id'], 'cod': '', 'url_vechi': c['url'], 'cale_veche': '/' + c['slug'],
             'slug_propus': ascii_slug(c['slug']), 'url_nou': ''} for c in cats]
    red += [{'tip': 'categorie (alias)', 'id': c['category_id'], 'cod': '', 'url_vechi': x, 'cale_veche': '/' + slug_of(x),
             'slug_propus': ascii_slug(c['slug']), 'url_nou': ''} for c in cats for x in c['aliases']]
    red += [{'tip': 'categorie (cale lunga)', 'id': c['category_id'], 'cod': '', 'url_vechi': BASE + '/' + '/'.join(slug_of(u) for u in c['path_urls']),
             'cale_veche': '/' + '/'.join(slug_of(u) for u in c['path_urls']), 'slug_propus': ascii_slug(c['slug']), 'url_nou': ''}
            for c in cats if len(c['path_urls']) > 1]
    red += [{'tip': 'blog', 'id': p['post_id'], 'cod': '', 'url_vechi': p['url'], 'cale_veche': '/' + slug_of(p['url']),
             'slug_propus': 'blog/' + p['slug'], 'url_nou': ''} for p in blog_posts.values()]
    red += [{'tip': 'blog-categorie', 'id': '', 'cod': '', 'url_vechi': c['url'], 'cale_veche': '/' + c['slug'],
             'slug_propus': c['slug'], 'url_nou': ''} for c in blog_cats]
    red += [{'tip': 'pagina', 'id': i['information_id'], 'cod': '', 'url_vechi': i['url'], 'cale_veche': '/' + i['slug'],
             'slug_propus': ascii_slug(i['slug']), 'url_nou': ''} for i in infos]
    red += [{'tip': 'producator', 'id': '', 'cod': '', 'url_vechi': b['url'], 'cale_veche': '/' + b['slug'],
             'slug_propus': ascii_slug(b['slug']), 'url_nou': ''} for b in brands]
    write_csv(os.path.join(O, 'mapare-url', 'redirect-301.csv'), red,
              ['tip', 'id', 'cod', 'url_vechi', 'cale_veche', 'slug_propus', 'url_nou', 'recomandare'])

    write_json(os.path.join(O, 'meta.json'), {
        'generat': gen, 'sursa': BASE, 'produse': len(prods), 'produse_din_sitemap': len(sitemap_urls),
        'produse_lipsa_din_cache': len(missing), 'categorii': len(cats), 'articole_blog': len(blog_posts),
        'categorii_blog': len(blog_cats), 'pagini_informatii': len(infos), 'producatori': len(brands),
        'produse_exterior': len(E_), 'coloane_atribute': len(attr_names),
        'recomandari': dict(collections.Counter(d['recommendation'].split(' (')[0] for d in prods))})
    print(json.dumps(json.load(open(os.path.join(O, 'meta.json'))), ensure_ascii=False, indent=1))


def prod_feed(d, by_id):
    prim = d['primary_cat']
    return collections.OrderedDict([
        ('product_id', d['product_id']), ('cod_produs', d['model']), ('cod_nou', ''),
        ('prefix_cod', d['prefix']), ('numar_cod', d['code_no']), ('sufix_cod', d['code_suffix']),
        ('este_exterior', d['is_exterior']), ('nume', d['name']), ('producator', d['manufacturer']), ('ean', d['ean']),
        ('pret_cu_tva', d['price']), ('pret_special_cu_tva', d['price_special']), ('pret_fara_tva', d['price_ex_vat']),
        ('moneda', 'RON'), ('stoc', {'text': d['stock_text'], 'in_stoc': d['in_stock'], 'cantitate': d['stock_qty']}),
        ('greutate', d['weight']), ('cantitate_minima', d['minimum_qty']),
        ('categorie_principala', {'category_id': prim['category_id'] if prim else '', 'cale': d['cat_path']}),
        ('categorii', [{'category_id': c['category_id'], 'cale': c['full_path'], 'promo': c['is_promo']} for c in d['cats']]),
        ('breadcrumb', d['breadcrumb_names']),
        ('imagini', [{'pozitie': i + 1, 'url': x['url_original'], 'cale_opencart': x['path'], 'alt': x['alt']}
                     for i, x in enumerate(d['images'])]),
        ('descriere_html', d['description_html']), ('descriere_text', d['description_text']),
        ('atribute', d['attributes']), ('taguri', d['tags']), ('optiuni', d['options']), ('discounturi', d['discounts']),
        ('legaturi', {lab: [{'product_id': i, 'cod_produs': by_id[i]['model']} for i in ids] for lab, ids in d['rel_ids'].items()}),
        ('legaturi_rupte', d['broken']),
        ('seo', {'slug': d['slug'], 'meta_title': d['meta_title'], 'meta_description': d['meta_description'],
                 'meta_keywords': d['meta_keywords']}),
        ('mapare', {'url_vechi': d['url'], 'slug_propus': ascii_slug(d['slug']), 'url_nou': ''}),
        ('recenzii', {'numar': d['reviews_count'], 'rating': d['rating']}),
        ('curatenie', {'scor': d['quality'], 'probleme': d['flags'], 'recomandare': d['recommendation']}),
    ])


def _x(parent, tag, val=None, **attrs):
    import xml.etree.ElementTree as ET
    e = ET.SubElement(parent, tag, {k: str(v) for k, v in attrs.items() if v is not None})
    if val is not None:
        e.text = str(val)
    return e


def write_feed_xml(path, feed):
    import xml.etree.ElementTree as ET
    root = ET.Element('catalog', {'sursa': feed['sursa'], 'generat': feed['generat'], 'nr_produse': str(feed['nr_produse'])})
    for cg in feed['categorii']:
        ce = _x(root, 'categorie', cale=cg['categorie_cale'], category_id=cg['category_id'], url=cg['url'], nr_produse=cg['nr_produse'])
        for p in cg['produse']:
            pe = _x(ce, 'produs', product_id=p['product_id'])
            for k in ('cod_produs', 'cod_nou', 'prefix_cod', 'numar_cod', 'sufix_cod', 'nume', 'producator', 'ean',
                      'pret_cu_tva', 'pret_special_cu_tva', 'pret_fara_tva', 'moneda', 'greutate', 'cantitate_minima'):
                _x(pe, k, '' if p[k] is None else p[k])
            _x(pe, 'este_exterior', 'DA' if p['este_exterior'] else 'NU')
            _x(pe, 'stoc', p['stoc']['text'], in_stoc='DA' if p['stoc']['in_stoc'] else 'NU', cantitate=p['stoc']['cantitate'])
            cs = _x(pe, 'categorii')
            for c in p['categorii']:
                _x(cs, 'categorie', c['cale'], category_id=c['category_id'],
                   principala='DA' if c['category_id'] == p['categorie_principala']['category_id'] else 'NU',
                   promo='DA' if c['promo'] else 'NU')
            _x(pe, 'breadcrumb', ' > '.join(p['breadcrumb']))
            im = _x(pe, 'imagini')
            for i in p['imagini']:
                _x(im, 'imagine', i['url'], pozitie=i['pozitie'], cale_opencart=i['cale_opencart'])
            _x(pe, 'descriere_html', p['descriere_html'])
            at = _x(pe, 'atribute')
            for a in p['atribute']:
                _x(at, 'atribut', a['value'], grup=a['group'], nume=a['name'])
            _x(pe, 'taguri', ', '.join(p['taguri']))
            lg = _x(pe, 'legaturi')
            for lab, lst in p['legaturi'].items():
                for x in lst:
                    _x(lg, 'legatura', x['cod_produs'], tip=lab, product_id=x['product_id'])
            for u in p['legaturi_rupte']:
                _x(lg, 'legatura', u, tip='LEGATURA RUPTA')
            se = _x(pe, 'seo')
            for k, v in p['seo'].items():
                _x(se, k, v)
            _x(pe, 'mapare', url_vechi=p['mapare']['url_vechi'], slug_propus=p['mapare']['slug_propus'], url_nou='')
            _x(pe, 'curatenie', p['curatenie']['recomandare'], scor=p['curatenie']['scor'], probleme=','.join(p['curatenie']['probleme']))
    ET.indent(root)
    ET.ElementTree(root).write(path, encoding='utf-8', xml_declaration=True)


def write_google_feed(path, prods):
    import xml.etree.ElementTree as ET
    G = 'http://base.google.com/ns/1.0'
    ET.register_namespace('g', G)
    rss = ET.Element('rss', {'version': '2.0'})
    ch = ET.SubElement(rss, 'channel')
    _x(ch, 'title', 'DecoFlair - export produse')
    _x(ch, 'link', BASE)
    _x(ch, 'description', 'Export complet pentru migrare (format Google Merchant)')
    for d in prods:
        it = ET.SubElement(ch, 'item')
        g = lambda t, v: _x(it, '{%s}%s' % (G, t), v)
        g('id', d['product_id'])
        g('mpn', d['model'])
        g('title', d['name'])
        g('description', d['description_text'][:5000])
        g('link', d['url'])
        if d['images']:
            g('image_link', d['images'][0]['url_original'])
            for x in d['images'][1:11]:
                g('additional_image_link', x['url_original'])
        g('availability', 'in_stock' if d['in_stock'] else 'out_of_stock')
        if d['price']:
            g('price', '%.2f RON' % d['price'])
        if d['price_special']:
            g('sale_price', '%.2f RON' % d['price_special'])
        if d['ean']:
            g('gtin', d['ean'])
        if d['manufacturer']:
            g('brand', d['manufacturer'])
        g('product_type', d['cat_path'])
        g('condition', 'new')
        g('custom_label_0', 'exterior' if d['is_exterior'] else 'interior')
        g('custom_label_1', d['prefix'])
    ET.indent(rss)
    ET.ElementTree(rss).write(path, encoding='utf-8', xml_declaration=True)


def write_cleanup_report(path, prods, cats, bycat, gen, missing):
    n = len(prods)
    fc = collections.Counter(x for d in prods for x in d['flags'])
    rc = collections.Counter(d['recommendation'].split(' (')[0] for d in prods)
    L = ['# Raport curățenie catalog decoflair.ro', '', f'Generat: {gen}. Produse analizate: **{n}** (paginile publice ale site-ului).', '',
         '## Recomandări', '', '| Recomandare | Produse |', '|---|---:|']
    L += [f'| {k} | {v} |' for k, v in rc.most_common()]
    L += ['', 'Regula: „NU IMPORTA” = preț 0 + fără imagine, fără imagine + fără descriere, sau duplicat real (același cod și același nume; rămâne varianta cu scorul cel mai bun). '
          'Codurile duplicate cu nume diferite (mostră vs. rolă, diametre diferite, arcadă vs. ancadrament din același profil) rămân „de curățat”: au nevoie de cod unic. '
          '„CURATA INAINTE DE IMPORT” = are cel puțin o problemă blocantă sau de curățat (vezi tabelul). Coloana `decizie_finala` din CSV e pentru decizia ta.', '',
          '## Probleme găsite', '', '| Cod | Problemă | Gravitate | Produse |', '|---|---|---|---:|']
    gname = {'B': 'blocantă', 'M': 'de curățat', 'I': 'informativă'}
    L += [f'| `{k}` | {CHECKS[k][0]} | {gname[CHECKS[k][2]]} | {v} |' for k, v in sorted(fc.items(), key=lambda kv: (CHECKS[kv[0]][2], -kv[1]))]
    L += ['', '## Pe categorii', '', '| Categorie | Produse | OK | De curățat | Nu importa | Scor mediu |', '|---|---:|---:|---:|---:|---:|']
    for path_, rs in bycat.items():
        ds = [d for d in prods if d['cat_path'] == path_]
        c = collections.Counter(d['recommendation'].split(' (')[0] for d in ds)
        L.append(f"| {path_} | {len(ds)} | {c['OK']} | {c['CURATA INAINTE DE IMPORT']} | {c['NU IMPORTA']} | {sum(d['quality'] for d in ds) / len(ds):.0f} |")
    dup = collections.defaultdict(list)
    for d in prods:
        if 'COD_DUPLICAT' in d['flags']:
            dup[d['model'].strip().upper()].append(d)
    if dup:
        L += ['', '## Coduri duplicate', '', '| Cod | Produse (ID – nume) |', '|---|---|']
        for k, v in sorted(dup.items()):
            L.append(f"| {k} | " + '<br>'.join(f"{d['product_id']} – {d['name']}" for d in v) + ' |')
    inc = [d for d in prods if 'NUME_INCONSISTENT_COD' in d['flags']]
    if inc:
        L += ['', '## Nume / URL cu alt cod decât codul produsului', '', '| ID | Cod | Nume | Slug |', '|---|---|---|---|']
        L += [f"| {d['product_id']} | {d['model']} | {d['name']} | {d['slug']} |" for d in inc]
    ni = [d for d in prods if d['recommendation'].startswith('NU IMPORTA')]
    if ni:
        L += ['', '## Candidați „NU IMPORTA”', '', '| ID | Cod | Nume | Motiv |', '|---|---|---|---|']
        L += [f"| {d['product_id']} | {d['model']} | {d['name']} | {d['recommendation']}: {', '.join(d['flags'])} |" for d in ni]
    empty = [c for c in cats if not c['product_urls']]
    if empty:
        L += ['', '## Categorii fără produse listate', ''] + [f"- {c['full_path']} ({c['url']})" for c in empty]
    if missing:
        L += ['', f'## Pagini de produs nedescărcate ({len(missing)})', ''] + [f'- {u}' for u in missing]
    L += ['', '## Limite', '',
          '- Exportul vede doar ce e public pe site. Produsele dezactivate în admin, prețurile de achiziție, stocurile reale din gestiune, '
          'opțiunile ascunse și clienții/comenzile nu apar aici. Pentru ele e nevoie de un export din admin OpenCart (sau din baza de date).',
          '- „Legături” = modulul Journal „Produse asemănătoare / Cumpărate împreună” de pe pagina produsului (relațiile OpenCart). '
          'Tab-urile automate „Din aceeași categorie / Același producător” nu sunt exportate, fiind generate automat.']
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


if __name__ == '__main__':
    main()
