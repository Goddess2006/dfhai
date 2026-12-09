#!/usr/bin/env python3
"""Descarcă imaginile ORIGINALE de produs (fără redimensionarea din cache-ul OpenCart), păstrând calea OpenCart.
  python3 tools/download_product_images.py --out <folder-proiect> --dest <folder-imagini> [--doar-import]
Imaginile NU se comit în git (sunt câteva GB). --doar-import sare peste produsele marcate „NU IMPORTA”.
Rezultat: <dest>/catalog/produse/... + <dest>/_raport.csv (ce s-a descărcat, din original sau din cache).
"""
import argparse, csv, os, sys, time, urllib.parse, urllib.request, concurrent.futures as cf

UA = {'User-Agent': 'Mozilla/5.0 catalog-export'}


def get(u, dest):
    for i in range(3):
        try:
            d = urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=':/?=&%'), headers=UA), timeout=90).read()
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, 'wb').write(d)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return False
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--dest', required=True)
    ap.add_argument('--doar-import', action='store_true')
    a = ap.parse_args()
    P = os.path.join(a.out, 'produse')
    skip = set()
    if a.doar_import:
        for r in csv.DictReader(open(os.path.join(P, 'produse-complet.csv'), encoding='utf-8-sig')):
            if r['recomandare'].startswith('NU IMPORTA'):
                skip.add(r['product_id'])
    rows = [r for r in csv.DictReader(open(os.path.join(P, 'produse-imagini.csv'), encoding='utf-8-sig')) if r['product_id'] not in skip]
    todo = {}
    for r in rows:
        todo.setdefault(r['cale_opencart'], r)

    def one(item):
        path, r = item
        dest = os.path.join(a.dest, path)
        if os.path.exists(dest) and os.path.getsize(dest):
            return path, 'exista'
        if get(r['url_original'], dest):
            return path, 'original'
        if get(r['url_afisat_pe_site'], dest):
            return path, 'cache (original lipsă)'
        return path, 'ESUAT'

    with cf.ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, todo.items()))
    os.makedirs(a.dest, exist_ok=True)
    with open(os.path.join(a.dest, '_raport.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['cale_opencart', 'stare'])
        w.writerows(res)
    from collections import Counter
    print(Counter(s for _, s in res))


if __name__ == '__main__':
    main()
