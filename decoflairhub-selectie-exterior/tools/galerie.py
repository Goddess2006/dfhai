#!/usr/bin/env python3
"""Galerie HTML pentru revizuirea selecției: selectie/galerie.html (A, accesorii și B), cu poze, secțiuni și date."""
import csv, html, os, collections

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-exterior.csv'), encoding='utf-8-sig')))
M = collections.defaultdict(list)
mp = os.path.join(H, 'imagini', 'imagini.csv')
if os.path.exists(mp):
    for x in csv.DictReader(open(mp, encoding='utf-8-sig')):
        M[x['folder']].append(x)
e = html.escape
TIERS = [('A', 'A · Crème de la crème — lansare'), ('ACC', 'Accesorii de montaj ADRo'), ('B', 'B · Completare gamă')]
out = ['<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
       '<title>decoflairhub · selecție exterior</title><style>',
       'body{font:14px/1.45 system-ui,sans-serif;margin:0;background:#f6f4ef;color:#222}header{padding:24px 32px;background:#1f1f1f;color:#f1e7cf}',
       'h1{margin:0;font-weight:500}h2{margin:32px 32px 4px;font-weight:500;border-bottom:1px solid #c9b47c;padding-bottom:6px}',
       'h3{margin:18px 32px 8px;font-size:15px;color:#8a6d1d;text-transform:uppercase;letter-spacing:.05em}',
       '.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:14px;padding:0 32px}',
       '.c{background:#fff;border:1px solid #e2ddd0;border-radius:6px;padding:12px}.c.no{border-color:#d33}',
       '.cod{font-size:18px;font-weight:600}.n{color:#555;font-size:13px;min-height:2.6em}',
       '.th{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.th a{position:relative}.th img{height:84px;width:84px;object-fit:contain;background:#fafafa;border:1px solid #eee}',
       '.th .s img{border:2px solid #c9b47c}.th span{position:absolute;left:2px;bottom:2px;font-size:10px;background:#c9b47c;color:#fff;padding:0 3px}',
       '.k{display:flex;gap:12px;flex-wrap:wrap;font-size:12px;color:#444}.k b{color:#000}.w{color:#c22;font-size:12px}',
       'nav{padding:10px 32px;background:#fff;border-bottom:1px solid #ddd;position:sticky;top:0}nav a{margin-right:14px}</style></head><body>',
       '<header><h1>decoflairhub · selecție exterior</h1><div>Poze și secțiuni de pe decoflair.ro, nmcromania.ro și din centralizatorul de matrițe. '
       'Chenar auriu = secțiune; chenar roșu = cod fără nicio imagine. Generat cu tools/galerie.py</div></header><nav>']
out += [f'<a href="#{t}">{e(lbl)} ({sum(1 for r in R if r["nivel"].split(" ")[0] == t)})</a>' for t, lbl in TIERS]
out.append('</nav>')
for t, lbl in TIERS:
    rs = [r for r in R if r['nivel'].split(' ')[0] == t]
    out.append(f'<h2 id="{t}">{e(lbl)} — {len(rs)} coduri</h2>')
    fams = collections.OrderedDict()
    for r in rs:
        fams.setdefault(r['familie'], []).append(r)
    for fam, xs in fams.items():
        out.append(f'<h3>{e(fam)} ({len(xs)})</h3><div class="grid">')
        for r in xs:
            ims = M.get(r['folder_imagini'].replace('imagini/', ''), [])
            ims = sorted(ims, key=lambda x: ({'produs': 0, 'sectiune': 1, 'aplicare': 2}[x['tip']], x['fisier']))
            th = ''.join(f'<a class="{"s" if x["tip"] == "sectiune" else ""}" href="../imagini/{e(x["fisier"])}" target="_blank">'
                         f'<img loading="lazy" src="../imagini/{e(x["fisier"])}" alt="{e(x["tip"])}">'
                         f'{"<span>secțiune</span>" if x["tip"] == "sectiune" else ""}</a>' for x in ims[:8])
            warn = []
            if not ims:
                warn.append('fără nicio imagine')
            elif r['are_sectiune'] == 'NU' and t != 'ACC':
                warn.append('fără secțiune')
            if r['pe_decoflair_ro'] == 'NU':
                warn.append('nu are pagină pe decoflair.ro')
            out.append(f'<div class="c{" no" if not ims else ""}"><div class="cod">{e(r["cod"])}</div>'
                       f'<div class="n">{e(r["nume_site"] or r["dimensiuni_matrita"] or "")}</div><div class="th">{th}</div>'
                       f'<div class="k"><span>Vânzări 2 ani: <b>{e(r["vanzari_2ani_cod_nmc"])}</b></span>'
                       f'<span>Preț site: <b>{e(r["pret_site_cu_tva"] or "—")}</b></span>'
                       f'<span>Marjă: <b>{e(r["marja_categorie"] or "—")}</b></span>'
                       + (f'<span>Dedeman: <b>{e(r["dedeman_pret"])}</b></span>' if r['dedeman_pret'] else '') +
                       f'</div><div class="w">{e(" · ".join(warn))}</div></div>')
        out.append('</div>')
out.append('</body></html>')
open(os.path.join(H, 'selectie', 'galerie.html'), 'w', encoding='utf-8').write('\n'.join(out))
print('galerie.html', sum(1 for r in R if r['nivel'].split(' ')[0] in ('A', 'B', 'ACC')), 'coduri')
