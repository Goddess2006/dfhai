"""Culorile dominante și contrastul fiecărui tapet, citite din poza principală de pe decoflair.ro.
Uz: python3 culori_tapet.py DIR_CU_POZE  (DIR conține COD.s.png, miniaturi de 160 px) -> culori-tapet.json"""
import colorsys, glob, json, os, sys
from PIL import Image, ImageStat

D = os.path.dirname(os.path.abspath(__file__))


def nume(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    h *= 360
    if s < 0.13 or (l > 0.9 and s < 0.3):
        if 25 <= h <= 70 and s >= 0.06 and l > 0.55:
            return 'crem' if l > 0.8 else 'bej'
        if l > 0.88: return 'alb'
        if l > 0.72: return 'gri deschis'
        if l > 0.45: return 'gri'
        if l > 0.22: return 'gri închis'
        return 'negru'
    dsc = ' deschis' if l > 0.72 else ' închis' if l < 0.3 else ''
    if h < 15 or h >= 345: n = 'roșu'
    elif h < 40: n = 'maro' if l < 0.5 else 'bej' if s < 0.35 else 'portocaliu'; dsc = '' if n == 'bej' else dsc
    elif h < 65: n = 'oliv' if l < 0.4 else 'auriu' if s > 0.35 else 'bej'; dsc = '' if n in ('bej', 'oliv') else dsc
    elif h < 165: n = 'verde'
    elif h < 200: n = 'turcoaz'
    elif h < 255: n = 'albastru'
    elif h < 290: n = 'violet'
    else: n = 'roz' if l > 0.55 else 'mov'
    return n + dsc


def analiza(f):
    im = Image.open(f).convert('RGB')
    q = im.quantize(colors=5, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:15]
    cnt = sorted(q.getcolors(), reverse=True)
    tot = sum(c for c, _ in cnt)
    cul = []
    for c, k in cnt:
        n = nume(*pal[k * 3:k * 3 + 3])
        if n not in [z[0] for z in cul]:
            cul.append((n, round(c / tot, 2)))
    gri = im.convert('L')
    sd = ImageStat.Stat(gri).stddev[0]
    w, h = gri.size
    px = gri.load()
    col = [sum(px[x, y] for y in range(h)) / h for x in range(w)]
    row = [sum(px[x, y] for x in range(w)) / w for y in range(h)]
    var = lambda v: sum((a - sum(v) / len(v)) ** 2 for a in v) / len(v)
    dungi = var(col) > 4 * var(row) + 30
    r, g, b = ImageStat.Stat(im).mean
    h_, l_, s_ = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    ton = 'cald' if (r - b) > 8 else 'rece' if (b - r) > 6 else 'neutru'
    return dict(c=[n for n, p in cul if p >= 0.08][:3], contrast='discret' if sd < 18 else 'moderat' if sd < 40 else 'puternic',
                dungi=dungi, ton=ton, lum='luminos' if l_ > 0.7 else 'închis' if l_ < 0.35 else 'mediu')


if __name__ == '__main__':
    out = {}
    for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.s.png'))):
        out[os.path.basename(f)[:-6]] = analiza(f)
    json.dump(out, open(os.path.join(D, 'culori-tapet.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'tapete')
