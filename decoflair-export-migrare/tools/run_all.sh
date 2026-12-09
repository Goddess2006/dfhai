#!/usr/bin/env bash
# Reface tot exportul decoflair.ro de la zero (Claude Code sau Codex).
#   bash decoflair-export-migrare/tools/run_all.sh [cache-dir]
# Cache-ul (pagini HTML descărcate, ~150 MB gzip) NU se comite; implicit /tmp/decoflair-export-cache.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$(dirname "$HERE")"
C="${1:-/tmp/decoflair-export-cache}"
mkdir -p "$C"/{p,c,j,i,b}

# 1. sitemap-urile (lista oficială de produse, categorii, blog, pagini, producători)
python3 - "$C" <<'PY'
import re, sys, urllib.request
C = sys.argv[1]
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 catalog-export'}), timeout=60).read().decode()
idx = get('https://decoflair.ro/sitemap.xml')
lists = {'product': [], 'category': [], 'information': [], 'brand': [], 'journal': []}
for sm in re.findall(r'<loc><!\[CDATA\[(.*?)\]\]></loc>', idx):
    t = re.search(r'sitemap-([a-z]+)', sm).group(1)
    lists.setdefault(t, []).extend(re.findall(r'<url><loc><!\[CDATA\[(.*?)\]\]></loc>', get(sm)))
for t, u in lists.items():
    open(f'{C}/{t}_urls.txt', 'w').write('\n'.join(dict.fromkeys(u)))
    print(t, len(u))
open(f'{C}/cat_fetch.txt', 'w').write('\n'.join(u + '?limit=2000' for u in lists['category']))
PY

# 2. descărcare pagini (6 fire, reia doar ce lipsește)
python3 "$HERE/fetch.py" "$C/cat_fetch.txt" "$C/c"
python3 "$HERE/fetch.py" "$C/product_urls.txt" "$C/p"
python3 "$HERE/fetch.py" "$C/journal_urls.txt" "$C/j"
python3 "$HERE/fetch.py" "$C/information_urls.txt" "$C/i" || true
python3 "$HERE/fetch.py" "$C/brand_urls.txt" "$C/b"

# 3. articole de blog care nu sunt în sitemap (luate din listările de blog)
python3 - "$C" <<'PY'
import sys, gzip, glob, re
C = sys.argv[1]
known = set(open(f'{C}/journal_urls.txt').read().split())
extra = set()
for f in glob.glob(f'{C}/j/*.gz'):
    for u in re.findall(r'class="name"><a href="(https://decoflair\.ro/blog/[^"?#]+)"', gzip.open(f).read().decode('utf-8', 'replace')):
        if u not in known:
            extra.add(u)
open(f'{C}/journal_extra_urls.txt', 'w').write('\n'.join(sorted(extra)))
print('articole extra', len(extra))
PY
python3 "$HERE/fetch.py" "$C/journal_extra_urls.txt" "$C/j"

# 4. produse care apar în categorii dar nu în sitemap: build le listează în missing_urls.txt
python3 "$HERE/build_export.py" --cache "$C" --out "$OUT" > /dev/null
if [ -s "$C/missing_urls.txt" ]; then
  python3 "$HERE/fetch.py" "$C/missing_urls.txt" "$C/p"
  cat "$C/missing_urls.txt" >> "$C/product_urls.txt"
fi

# 5. export final + blog cu imagini + Excel
python3 "$HERE/build_export.py" --cache "$C" --out "$OUT"
python3 "$HERE/export_blog.py" --out "$OUT"
python3 "$HERE/build_xlsx.py" --out "$OUT"
