#!/usr/bin/env python3
"""Secțiuni tehnice (contur) pentru decupajele șabloanelor de profil.

Citește profile.json (puncte trasate pe fotografii), îndreaptă fiecare decupaj
astfel încât muchia șablonului să fie verticală, apoi scrie:
  out/svg/NN-cod.svg   desen contur cu cote estimative
  out/dxf/NN-cod.dxf   același contur în mm (DXF R12, pentru CAD/CNC)
  out/planse.html      planșa cu toate secțiunile (+ decupajul din poză)
Rulare: python3 sabloane-sectiuni-profile/build.py
"""
import base64, io, json, math, os, re, unicodedata
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
cfg = json.load(open(os.path.join(D, 'profile.json'), encoding='utf-8'))
W_MM = cfg['latime_placa_mm']
OUT = os.path.join(D, 'out')
for sub in ('svg', 'dxf'):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'[^a-z0-9]+', '-', s)
    return s.strip('-')


def normalize(p, mm_px):
    """Rotește punctele: muchia (primul→ultimul punct) verticală, de sus în jos,
    decupajul spre dreapta. Rezultat în mm, originea în capătul de sus al muchiei."""
    (x0, y0), (x1, y1) = p[0][:2], p[-1][:2]
    a = math.atan2(x1 - x0, y1 - y0)          # unghiul muchiei față de verticală
    c, s = math.cos(a), math.sin(a)
    pts = []
    for q in p:
        dx, dy = q[0] - x0, q[1] - y0
        X = dx * c - dy * s
        Y = dx * s + dy * c
        pts.append([X * mm_px, Y * mm_px, (q[2] if len(q) > 2 else 0)])
    if sum(q[0] for q in pts) < 0:            # decupajul era spre stânga: oglindire
        for q in pts:
            q[0] = -q[0]
    return pts, math.degrees(a)


def bezier_segments(pts):
    """Segmente cubice: Catmull-Rom în punctele de curbă, tangentă pe segment la colțuri."""
    n = len(pts)
    P = [(q[0], q[1]) for q in pts]

    def tangent(i, toward):
        if pts[i][2]:
            a = P[max(i - 1, 0)]
            b = P[min(i + 1, n - 1)]
            return ((b[0] - a[0]) / 2, (b[1] - a[1]) / 2)
        o = P[toward]
        return (o[0] - P[i][0], o[1] - P[i][1]) if toward > i else (P[i][0] - o[0], P[i][1] - o[1])

    segs = []
    for i in range(n - 1):
        a, b = P[i], P[i + 1]
        if not pts[i][2] and not pts[i + 1][2]:
            segs.append(('L', a, b))
            continue
        ta = tangent(i, i + 1)
        tb = tangent(i + 1, i)
        c1 = (a[0] + ta[0] / 3, a[1] + ta[1] / 3)
        c2 = (b[0] - tb[0] / 3, b[1] - tb[1] / 3)
        segs.append(('C', a, c1, c2, b))
    return segs


def sample(segs, k=12):
    out = [segs[0][1]]
    for sg in segs:
        if sg[0] == 'L':
            out.append(sg[2])
        else:
            _, a, c1, c2, b = sg
            for j in range(1, k + 1):
                t = j / k
                u = 1 - t
                out.append((u**3 * a[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t**3 * b[0],
                            u**3 * a[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t**3 * b[1]))
    return out


def fmt(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def svg_drawing(pr, pts, segs, poly, standalone=True):
    xs = [q[0] for q in poly]; ys = [q[1] for q in poly]
    minx, maxx, miny, maxy = min(xs + [0]), max(xs), min(ys + [0]), max(ys)
    H = maxy - miny                    # înălțimea totală a profilului (pe direcția muchiei)
    Hc = pts[-1][1]                    # lungimea muchiei între capetele decupajului
    Dmax = maxx                        # adâncimea maximă față de muchie
    pad = max(maxx - minx, maxy - miny) * 0.16 + 12
    vx, vy = minx - pad * 1.2, miny - pad * 0.7
    vw, vh = (maxx - minx) + pad * 2.2, (maxy - miny) + pad * 1.6
    sw = max(vw, vh) / 300             # grosime linie proporțională
    fs = max(vw, vh) / 26
    d = f'M{fmt(segs[0][1][0])},{fmt(segs[0][1][1])}'
    for sg in segs:
        if sg[0] == 'L':
            d += f' L{fmt(sg[2][0])},{fmt(sg[2][1])}'
        else:
            d += f' C{fmt(sg[2][0])},{fmt(sg[2][1])} {fmt(sg[3][0])},{fmt(sg[3][1])} {fmt(sg[4][0])},{fmt(sg[4][1])}'
    a = ''
    # muchia șablonului (linie de referință)
    a += f'<line x1="0" y1="0" x2="0" y2="{fmt(Hc)}" stroke="#000" stroke-width="{fmt(sw*0.6)}" stroke-dasharray="{fmt(sw*6)} {fmt(sw*3)} {fmt(sw)} {fmt(sw*3)}"/>'
    # cotă verticală H (în stânga)
    cx = minx - pad * 0.7
    a += f'<g stroke="#000" stroke-width="{fmt(sw*0.45)}" fill="none">'
    xt = [q[0] for q in poly if abs(q[1] - miny) < 1e-6][0]
    xb = [q[0] for q in poly if abs(q[1] - maxy) < 1e-6][0]
    a += f'<line x1="{fmt(min(xt, 0) - pad*0.12)}" y1="{fmt(miny)}" x2="{fmt(cx - pad*0.15)}" y2="{fmt(miny)}"/>'
    a += f'<line x1="{fmt(min(xb, 0) - pad*0.12)}" y1="{fmt(maxy)}" x2="{fmt(cx - pad*0.15)}" y2="{fmt(maxy)}"/>'
    a += f'<line x1="{fmt(cx)}" y1="{fmt(miny)}" x2="{fmt(cx)}" y2="{fmt(maxy)}" marker-start="url(#ar)" marker-end="url(#ar)"/></g>'
    ym = (miny + maxy) / 2
    a += (f'<text x="{fmt(cx - fs*0.35)}" y="{fmt(ym)}" font-size="{fmt(fs)}" text-anchor="middle" '
          f'transform="rotate(-90 {fmt(cx - fs*0.35)} {fmt(ym)})">≈ {round(H)}</text>')
    # cotă orizontală D (dedesubt)
    cy = maxy + pad * 0.55
    a += f'<g stroke="#000" stroke-width="{fmt(sw*0.45)}" fill="none">'
    a += f'<line x1="0" y1="{fmt(Hc + pad*0.12)}" x2="0" y2="{fmt(cy + pad*0.12)}"/>'
    jy = [q for q in poly if abs(q[0] - Dmax) < 1e-6][0][1]
    a += f'<line x1="{fmt(Dmax)}" y1="{fmt(jy + pad*0.12)}" x2="{fmt(Dmax)}" y2="{fmt(cy + pad*0.12)}"/>'
    a += f'<line x1="0" y1="{fmt(cy)}" x2="{fmt(Dmax)}" y2="{fmt(cy)}" marker-start="url(#ar)" marker-end="url(#ar)"/></g>'
    a += f'<text x="{fmt(Dmax/2)}" y="{fmt(cy - fs*0.35)}" font-size="{fmt(fs)}" text-anchor="middle">≈ {round(Dmax)}</text>'
    defs = (f'<defs><marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="{fmt(6)}" markerHeight="{fmt(6)}" '
            f'orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M0,2 L10,5 L0,8 z" fill="#000"/></marker></defs>')
    body = (defs + a + f'<path d="{d} Z" fill="none" stroke="#000" stroke-width="{fmt(sw*1.6)}" '
            f'stroke-linejoin="round" stroke-linecap="round"/>')
    vb = f'{fmt(vx)} {fmt(vy)} {fmt(vw)} {fmt(vh)}'
    if standalone:
        title = f'<text x="{fmt(vx + vw/2)}" y="{fmt(vy + fs*1.3)}" font-size="{fmt(fs*1.1)}" text-anchor="middle" font-weight="bold">{pr["id"]} · {pr["cod"]}</text>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{fmt(vx)} {fmt(vy - fs*2)} {fmt(vw)} {fmt(vh + fs*2)}" '
                f'width="{fmt(vw*2)}" height="{fmt((vh+fs*2)*2)}" font-family="DejaVu Sans, Arial, sans-serif">'
                f'<rect x="{fmt(vx)}" y="{fmt(vy - fs*2)}" width="{fmt(vw)}" height="{fmt(vh + fs*2)}" fill="#fff"/>'
                + title.replace(f'y="{fmt(vy + fs*1.3)}"', f'y="{fmt(vy - fs*0.6)}"') + body + '</svg>'), H, Dmax
    return f'<svg viewBox="{vb}" font-family="DejaVu Sans, Arial, sans-serif">{body}</svg>', H, Dmax


def dxf(poly):
    L = ['0', 'SECTION', '2', 'HEADER', '9', '$INSUNITS', '70', '4', '0', 'ENDSEC',
         '0', 'SECTION', '2', 'ENTITIES',
         '0', 'POLYLINE', '8', 'PROFIL', '66', '1', '10', '0', '20', '0', '30', '0', '70', '1']
    for x, y in poly[:-1] if poly[0] == poly[-1] else poly:
        L += ['0', 'VERTEX', '8', 'PROFIL', '10', f'{x:.3f}', '20', f'{-y:.3f}']
    L += ['0', 'SEQEND', '8', 'PROFIL']
    H = poly[-2][1] if poly[0] == poly[-1] else poly[-1][1]
    L += ['0', 'LINE', '8', 'MUCHIE', '10', '0', '20', '0', '11', '0', '21', f'{-H:.3f}']
    L += ['0', 'ENDSEC', '0', 'EOF']
    return '\n'.join(L) + '\n'


def crop_b64(foto, p):
    im = Image.open(os.path.join(D, 'surse', foto)).convert('RGB')
    xs = [q[0] for q in p]; ys = [q[1] for q in p]
    m = 25
    box = (max(min(xs) - m, 0), max(min(ys) - m, 0), min(max(xs) + m, im.width), min(max(ys) + m, im.height))
    c = im.crop(box)
    c.thumbnail((420, 420))
    b = io.BytesIO(); c.save(b, 'JPEG', quality=82)
    return base64.b64encode(b.getvalue()).decode()


cards = []
rows = []
for pr in cfg['profile']:
    mm_px = W_MM / cfg['foto'][pr['foto']]['latime_placa_px']
    pts, ang = normalize(pr['p'], mm_px)
    segs = bezier_segments(pts)
    poly = sample(segs)
    name = f'{pr["id"]}-{slug(pr["cod"])}'
    svg, H, Dm = svg_drawing(pr, pts, segs, poly, True)
    open(os.path.join(OUT, 'svg', name + '.svg'), 'w', encoding='utf-8').write(svg)
    open(os.path.join(OUT, 'dxf', name + '.dxf'), 'w', encoding='ascii').write(dxf(poly + [poly[0]]))
    inner, _, _ = svg_drawing(pr, pts, segs, poly, False)
    rows.append((pr['id'], pr['cod'], cfg['foto'][pr['foto']]['placa'], pr['foto'], round(H), round(Dm)))
    cards.append(f'''<section class="card">
<header><b>{pr["id"]}</b> <span class="cod">{pr["cod"]}</span><span class="pl">placa {cfg["foto"][pr["foto"]]["placa"]} · {pr["foto"]}</span></header>
<div class="draw">{inner}</div>
<footer><img src="data:image/jpeg;base64,{crop_b64(pr["foto"], pr["p"])}" alt="decupaj în fotografie"><p>{pr["nota"]}<br><span class="dim">înălțime ≈ {round(H)} mm · adâncime ≈ {round(Dm)} mm</span></p></footer>
</section>''')

TH = '<tr><th>Nr.</th><th>Cod / decupaj</th><th>Placa</th><th>Poza</th><th>Înălțime ≈ mm</th><th>Adâncime ≈ mm</th></tr>'
def _t(rs):
    return '<table>' + TH + ''.join(f'<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td><td>{r[5]}</td></tr>' for r in rs) + '</table>'
half = (len(rows) + 1) // 2
tabel = '<div class="tabs">' + _t(rows[:half]) + _t(rows[half:]) + '</div>'
html = f'''<!DOCTYPE html>
<html lang="ro"><head><meta charset="utf-8"><title>Secțiuni șabloane profile</title>
<style>
@page {{ size: A4 landscape; margin: 9mm; }}
* {{ box-sizing: border-box; }}
body {{ font-family: "DejaVu Sans", Arial, sans-serif; color:#111; margin:0; }}
.intro {{ page-break-after: always; padding: 4mm 2mm; }}
h1 {{ font-size: 20pt; margin: 0 0 3mm; }}
.intro p, .intro li {{ font-size: 10pt; line-height: 1.45; max-width: 250mm; }}
table {{ border-collapse: collapse; font-size: 8.5pt; }}
.tabs {{ display:flex; gap:8mm; align-items:flex-start; margin-top:3mm; }}
td, th {{ border: 0.3mm solid #999; padding: 1mm 3mm; text-align: left; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 4mm; }}
.card {{ border: 0.3mm solid #000; height: 186mm; display: flex; flex-direction: column; page-break-inside: avoid; }}
.card:nth-child(3n) {{ page-break-after: always; }}
.card header {{ border-bottom: 0.3mm solid #000; padding: 2mm 3mm; font-size: 11pt; display:flex; gap:3mm; align-items: baseline; }}
.card header .pl {{ margin-left:auto; font-size: 8pt; color:#444; }}
.draw {{ flex: 1; min-height: 0; padding: 2mm; display:flex; }}
.draw svg {{ width: 100%; height: 100%; }}
.card footer {{ border-top: 0.3mm solid #000; display: flex; gap: 2mm; padding: 2mm; height: 38mm; font-size: 7.5pt; line-height: 1.35; }}
.card footer img {{ height: 100%; max-width: 40mm; object-fit: contain; border: 0.2mm solid #999; }}
.card footer p {{ margin: 0; }}
.dim {{ font-weight: bold; }}
@media screen {{ body {{ padding: 16px; background:#eee; }} .card {{ background:#fff; height: 640px; }} .intro {{ background:#fff; padding:16px; margin-bottom:16px; }} }}
</style></head><body>
<div class="intro">
<h1>Secțiuni tehnice: decupajele șabloanelor de profil</h1>
<p>{len(rows)} decupaje, desenate în contur după fotografiile din 09.12.2026. Pentru fiecare decupaj: conturul secțiunii (linie plină) și muchia plăcii-șablon (linie-punct). Toate desenele sunt rotite la fel: muchia plăcii pe verticală, în stânga, iar profilul spre dreapta.</p>
<ul>
<li><b>Cotele sunt estimative.</b> Scara a fost dedusă presupunând o lățime a plăcii de {W_MM} mm. Dacă placa are altă lățime, se schimbă <code>latime_placa_mm</code> în <code>profile.json</code> și toate cotele se refac proporțional.</li>
<li>Contururile sunt trasate pe poze făcute din mână, ușor în perspectivă, și cu mai multe plăci suprapuse. Pot exista abateri de câțiva milimetri. Pentru tăiere, măsurați fiecare decupaj pe șablon sau faceți o poză perpendiculară, cu o ruletă lângă.</li>
<li>Unde pe placă sunt scrise mai multe coduri (de ex. NKCT 1207 / 1208), nu se vede cărui decupaj îi aparține fiecare cod. Decupajele fără cod scris poartă numărul plăcii.</li>
<li>Nu au fost desenate: decupajul mic din dreapta jos al plăcii 238, care nu se distinge de plăcile din spate, și plăcile din spatele teancurilor. Poza 07 este aceeași placă 238 ca poza 08, fotografiată de mai departe.</li>
</ul>
{tabel}
</div>
<div class="grid">
{"".join(cards)}
</div>
</body></html>'''
open(os.path.join(OUT, 'planse.html'), 'w', encoding='utf-8').write(html)
print(f'{len(rows)} profile → out/svg, out/dxf, out/planse.html')
for r in rows:
    print(' ', r)
