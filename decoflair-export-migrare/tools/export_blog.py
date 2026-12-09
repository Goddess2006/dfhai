#!/usr/bin/env python3
"""Exportă articolele de blog (din blog/_posts.tmp.json, generat de build_export.py) cu tot cu imagini.

  python3 tools/export_blog.py --out <folder-proiect>

Rezultat în <out>/blog/:
  articole/<slug>/articol.json   - toate câmpurile (titlu, SEO, date, autor, categorii, etichete, conținut)
  articole/<slug>/continut.html  - conținutul cu imaginile rescrise spre images/ (local)
  articole/<slug>/images/...     - imaginea principală + imaginile din text (fișierele originale)
  articole.json / articole.csv   - toate articolele într-un singur fișier
  legaturi-blog.csv              - linkurile din articole, mapate la product_id / category_id
"""
import argparse, csv, json, os, re, time, urllib.parse, urllib.request
from urllib.parse import urlparse, unquote

UA = {'User-Agent': 'Mozilla/5.0 catalog-export'}


def download(urls, dest):
    """Încearcă pe rând URL-urile (original, apoi varianta din cache); întoarce URL-ul descărcat sau ''."""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return 'cache'
    for u in urls:
        if not u:
            continue
        for i in range(3):
            try:
                r = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers=UA), timeout=60)
                data = r.read()
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                open(dest, 'wb').write(data)
                return u
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                time.sleep(2 * (i + 1))
            except Exception:
                time.sleep(2 * (i + 1))
    return ''


def fname(u):
    return re.sub(r'[^A-Za-z0-9._-]+', '-', unquote(os.path.basename(urlparse(u).path)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    B = os.path.join(a.out, 'blog')
    posts = json.load(open(os.path.join(B, '_posts.tmp.json'), encoding='utf-8'))
    posts.sort(key=lambda p: p['date_published'] or '', reverse=True)
    links, failed = [], []
    for p in posts:
        D = os.path.join(B, 'articole', p['slug'])
        os.makedirs(os.path.join(D, 'images'), exist_ok=True)
        imgs = []
        if p['main_image']:
            imgs.append(('principala', p['main_image']))
        imgs += [('continut', x) for x in p['content_images']]
        html = p['content_html']
        local = []
        for rol, x in imgs:
            fn = fname(x['url_original'])
            got = download([x['url_original'], x['url_site']], os.path.join(D, 'images', fn))
            if not got:
                failed.append(x['url_original'])
            x['fisier_local'] = 'images/' + fn if got else ''
            local.append({'rol': rol, 'fisier': x['fisier_local'], 'url_original': x['url_original'], 'alt': x.get('alt', '')})
            if rol == 'continut' and got:
                html = html.replace(x['url_site'], 'images/' + fn)
        p['imagini'] = local
        p['content_html_local'] = html
        json.dump(p, open(os.path.join(D, 'articol.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        page = ('<!DOCTYPE html>\n<html lang="ro"><head><meta charset="utf-8">\n'
                f'<title>{p["meta_title"]}</title>\n<meta name="description" content="{p["meta_description"]}">\n'
                f'<link rel="canonical" href="{p["url"]}">\n</head><body>\n<article>\n<h1>{p["title"]}</h1>\n'
                + (f'<img src="{local[0]["fisier"]}" alt="{p["title"]}">\n' if local and local[0]['rol'] == 'principala' else '')
                + html + '\n</article>\n</body></html>\n')
        open(os.path.join(D, 'continut.html'), 'w', encoding='utf-8').write(page)
        for l in p['content_links']:
            links.append({'articol_slug': p['slug'], 'post_id': p['post_id'], 'text_link': l['text'], 'href': l['href'],
                          'tip': l.get('tip', ''), 'product_id': l.get('product_id', ''), 'cod_produs': l.get('cod_produs', ''),
                          'category_id': l.get('category_id', '')})
    json.dump(posts, open(os.path.join(B, 'articole.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    cols = ['post_id', 'slug', 'title', 'url', 'date_published', 'date_modified', 'author', 'categorii', 'tags', 'views',
            'meta_title', 'meta_description', 'meta_keywords', 'imagine_principala', 'nr_imagini', 'folder', 'content_text', 'content_html']
    with open(os.path.join(B, 'articole.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in posts:
            w.writerow({'post_id': p['post_id'], 'slug': p['slug'], 'title': p['title'], 'url': p['url'],
                        'date_published': p['date_published'], 'date_modified': p['date_modified'], 'author': p['author'],
                        'categorii': ' | '.join(c['name'] for c in p['categories']), 'tags': ', '.join(p['tags']),
                        'views': p['views'], 'meta_title': p['meta_title'], 'meta_description': p['meta_description'],
                        'meta_keywords': p['meta_keywords'],
                        'imagine_principala': p['main_image']['url_original'] if p['main_image'] else '',
                        'nr_imagini': len(p['imagini']), 'folder': 'articole/' + p['slug'],
                        'content_text': p['content_text'], 'content_html': p['content_html']})
    with open(os.path.join(B, 'legaturi-blog.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(links[0].keys()) if links else ['articol_slug'])
        w.writeheader()
        w.writerows(links)
    os.remove(os.path.join(B, '_posts.tmp.json'))
    print(len(posts), 'articole;', sum(len(p['imagini']) for p in posts), 'imagini;', len(failed), 'eșuate')
    for u in failed:
        print('  FAIL', u)


if __name__ == '__main__':
    main()
