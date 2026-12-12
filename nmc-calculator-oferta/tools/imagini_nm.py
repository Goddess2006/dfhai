"""Miniaturile din calculator înlocuite cu poza principală de pe noel-marquet.net (site-ul producătorului).
Rulare (după tools/imagini.py):  python3 tools/imagini_nm.py   apoi   python3 build.py
Potrivirea: ../noel-marquet/nm.py (EAN-ul din exportul decoflair.ro, apoi codul). Produsele fără corespondent
pe noel-marquet.net (Domostyl de exterior NA/NC/NS…, ADRo, LX, tapet) își păstrează miniatura de pe magazin."""
import json, os, io, sys, base64
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, '..', 'noel-marquet'))
import nm  # noqa: E402


def thumb(u):
    d = nm.fetch(nm.marime(u, '800x800'))
    if not d:
        return None
    im = Image.open(io.BytesIO(d)); im = im.convert('RGBA') if im.mode in ('P', 'LA', 'RGBA') else im.convert('RGB')
    bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3] if im.mode == 'RGBA' else None)
    bb = Image.eval(bg.convert('L'), lambda v: 255 if v < 250 else 0).getbbox()  # taie marginile albe
    if bb:
        bg = bg.crop(bb)
    bg.thumbnail((152, 152), Image.LANCZOS)
    sq = Image.new('RGB', (160, 160), (255, 255, 255)); sq.paste(bg, ((160 - bg.width) // 2, (160 - bg.height) // 2))
    b = io.BytesIO(); sq.save(b, 'JPEG', quality=72, optimize=True)
    return base64.b64encode(b.getvalue()).decode()


for cat_f, out_f in (('catalog.json', 'imagini-nmc.json'), ('catalog-decoflair.json', 'imagini-decoflair.json')):
    cat = json.load(open(os.path.join(ROOT, 'data', cat_f)))
    out = json.load(open(os.path.join(ROOT, 'data', out_f)))
    jobs = []
    for p in cat:
        m, _ = nm.potrivire(p['c'], nm.ean_decoflair(p['c']))
        if m and m['imagini']:
            jobs.append((p['l'], m['imagini'][0]))
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(lambda j: (j[0], thumb(j[1])), jobs))
    n = 0
    for k, v in res:
        if v:
            out[k] = v; n += 1
    json.dump(out, open(os.path.join(ROOT, 'data', out_f), 'w'), separators=(',', ':'))
    print(out_f, n, 'din', len(cat), 'produse cu poza noel-marquet.net')
