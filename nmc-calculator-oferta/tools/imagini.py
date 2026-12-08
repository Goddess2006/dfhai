"""Miniaturile produselor (160x160 JPEG, fundal alb) pentru ofertă, din imaginea principală de pe magazinul online.
Rulare după tools/scrape.py:  python3 tools/imagini.py nmc   și   python3 tools/imagini.py decoflair
Citește URL-urile „img” din data/catalog*.json și scrie data/imagini-nmc.json / data/imagini-decoflair.json (cheie = adresa produsului)."""
import json, os, io, sys, base64, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
site = sys.argv[1] if len(sys.argv) > 1 else 'nmc'
cat_f, out_f = ('catalog.json', 'imagini-nmc.json') if site == 'nmc' else ('catalog-decoflair.json', 'imagini-decoflair.json')
cat = json.load(open(os.path.join(ROOT, 'data', cat_f)))
old = {}
try: old = json.load(open(os.path.join(ROOT, 'data', out_f)))
except Exception: pass
def thumb(p):
    if not p.get('img'): return p['l'], old.get(p['l'])
    url = urllib.parse.quote(p['img'], safe=':/%')
    for t in range(4):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
            im = Image.open(io.BytesIO(d)); im = im.convert('RGBA') if im.mode in ('P', 'LA', 'RGBA') else im.convert('RGB')
            bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3] if im.mode == 'RGBA' else None)
            bg.thumbnail((160, 160), Image.LANCZOS)
            sq = Image.new('RGB', (160, 160), (255, 255, 255)); sq.paste(bg, ((160 - bg.width) // 2, (160 - bg.height) // 2))
            b = io.BytesIO(); sq.save(b, 'JPEG', quality=72, optimize=True)
            return p['l'], base64.b64encode(b.getvalue()).decode()
        except Exception:
            time.sleep(2 + 3 * t)
    return p['l'], old.get(p['l'])
with ThreadPoolExecutor(6) as ex: res = {k: v for k, v in ex.map(thumb, cat) if v}
json.dump(res, open(os.path.join(ROOT, 'data', out_f), 'w'), separators=(',', ':'))
print(len(res), '/', len(cat), 'imagini ->', out_f)
