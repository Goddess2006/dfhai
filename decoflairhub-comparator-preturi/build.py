#!/usr/bin/env python3
"""Comparatorul de preț decoflairhub vs Dedeman, pentru selecția noastră (exterior + interior).

Pentru fiecare profil listat (DA în listarea implicită): prețul decoflair.ro, produsul cel mai asemănător de la Dedeman
cu prețul lui, diferența pe metru liniar, verdictul și prețul la care trebuie coborât.
Ieșiri:
  comparator-preturi.xlsx   o foaie pe gamă (exterior și interior separat) + Rezumat
  html/index.html           aceeași comparație cu poze, de deschis în browser (publicată ca artefact Claude)
Rulare: python3 build.py   (după tools/comparator.py și tools/aplicatie_listare.py din cele două proiecte)
"""
import base64, csv, hashlib, html, io, json, os, re, urllib.request
from PIL import Image
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

H = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(H)
CACHE = os.environ.get('IMG_CACHE', '/tmp/decoflairhub-img-cache')
PREFIX = 'DF'
SURSE = {
    'Exterior': {'dir': 'decoflairhub-selectie-exterior', 'listare': 'listare-exterior.csv', 'cod_col': 'cod_baza',
                 'fam': {'anc': 'Ancadramente', 'cor': 'Cornișe', 'sol': 'Solbancuri', 'col': 'Colțare'}},
    'Interior': {'dir': 'decoflairhub-selectie-interior', 'listare': 'listare-interior.csv', 'cod_col': 'cod_vechi',
                 'fam': {'cor': 'Cornișe', 'sca': 'Scafe și LED', 'pli': 'Plinte', 'bra': 'Brâuri'}},
}
CULORI = {'fără echivalent': 'DCE6F2', 'competitiv': 'D8EBD9', 'ușor peste': 'FBE9C6', 'scump': 'F6D0CC', 'la Dedeman': 'E3E3E3', 'fără preț': 'EFEFEF'}


def fetch(u):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(p):
        return open(p, 'rb').read() or None
    try:
        d = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read()
    except Exception:
        d = b''
    open(p, 'wb').write(d)
    return d or None


def thumb(src, px=180, crop=False):
    try:
        im = Image.open(src if not isinstance(src, bytes) else io.BytesIO(src))
        im.load()
    except Exception:
        return ''
    if im.mode != 'RGB':
        bg = Image.new('RGB', im.size, (255, 255, 255))
        im = im.convert('RGBA')
        bg.paste(im, mask=im.split()[-1])
        im = bg
    if crop:
        bb = im.convert('L').point(lambda v: 255 if v < 240 else 0).getbbox()
        if bb:
            pad = max(6, int(0.04 * max(im.size)))
            im = im.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.size[0], bb[2] + pad), min(im.size[1], bb[3] + pad)))
    im.thumbnail((px, px))
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=72, optimize=True)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def lei(v):
    return '' if v in (None, '') else f'{v:,.2f}'.replace(',', ' ').replace('.', ',')


def actiune(o, p, zona):
    v, t = o['verdict'], o.get('tinta')
    if v == 'la Dedeman':
        return f"Același cod e la Dedeman cu {lei(o['same']['pret'])} lei: nu-l lista separat (doar în kit)."
    if v == 'fără preț':
        return o['rec']
    if v == 'competitiv':
        return 'Păstrează prețul.'
    if v == 'fără echivalent':
        return o['rec']
    if t and p and t < p:
        w = ''
        if o.get('marja_ok') is False:
            w = (' Atenție: sub prețul de listă NMC pentru parteneri.' if zona == 'Interior' else ' Atenție: marja ar scădea sub 2× costul.')
        return f"De micșorat de la {lei(p)} la {lei(t)} lei ({round((t / p - 1) * 100)}%).{w}"
    return o['rec']


def main():
    rows, imgs = [], {}
    for zona, S in SURSE.items():
        P = os.path.join(ROOT, S['dir'])
        C = json.load(open(os.path.join(P, 'date', 'comparator.json')))
        L = list(csv.DictReader(open(os.path.join(P, 'selectie', S['listare']), encoding='utf-8-sig')))
        listate = {r[S['cod_col']] for r in L if r['listez'] == 'DA'}
        nume, nou = {}, {}
        for r in L:
            c = r[S['cod_col']]
            nume.setdefault(c, r['nume_nou'])
            nou.setdefault(c, r.get('cod_baza_nou') or r['cod_nou'])
        M = list(csv.DictReader(open(os.path.join(P, 'imagini', 'imagini.csv'), encoding='utf-8-sig')))
        mine = {}
        for m in M:  # pentru comparație: desenul secțiunii, altfel poza de produs
            k = m['cod']
            if k not in mine or (m['tip'] == 'sectiune' and mine[k]['tip'] != 'sectiune'):
                mine[k] = m
        dimg = {}
        if zona == 'Interior':
            for i, x in enumerate(json.load(open(os.path.join(P, 'date', 'dedeman-interior-20261210.json')))):
                dimg[f'ded{i}'] = x.get('img', '')
        for o in C['produse']:
            if o['cod'] not in listate:
                continue
            a = (o['alt'] or [None])[0]
            tw = next((x for x in o['alt'] if x['cod'] == o['twin']), None) if o.get('twin') else None
            b = tw or a
            p = o['pret']
            dn = None
            if b:
                dn = next((x for x in C['dedeman'] if x['sec'] == b['sec'] and x['cod'] == b['cod']), None) or b
            r = {'zona': zona, 'gama': S['fam'][o['fam']], 'cod': o['cod'], 'cod_nou': nou.get(o['cod'], ''), 'produs': re.sub(r'\s+', ' ', nume.get(o['cod'], '')),
                 'dim': f"{o['W']:g} × {o['D']:g} mm" if o.get('W') else '', 'L': o['L'], 'pret': p, 'ml': o['ml'],
                 'ded_nume': (dn or {}).get('nume') or (b['cod'] if b else ''), 'ded_cod': b['cod'] if b else '', 'ded_pret': b['pret'] if b else None,
                 'ded_ml': b['ml'] if b else None, 'ded_L': b['L'] if b else None, 'ded_dim': f"{b['W']:g} × {b['D']:g} mm" if b and b.get('W') else '',
                 'asem': b['scor'] if b else None, 'ded_url': (dn or {}).get('url', ''),
                 'dif': round(o['ml'] / b['ml'] - 1, 2) if b and o['ml'] else None, 'piata_ml': o['piata_ml'],
                 'same': o['same']['pret'] if o.get('same') else None, 'verdict': o['verdict'], 'tinta': o.get('tinta'),
                 'actiune': actiune(o, p, zona), 'alte': ' | '.join(f"{x['cod']}: {lei(x['pret'])} lei ({lei(x['ml'])} lei/ml)" for x in o['alt'][1:3])}
            rows.append(r)
            k = (zona, o['cod'])
            if o['cod'] in mine:
                imgs[k] = thumb(os.path.join(P, 'imagini', mine[o['cod']]['fisier']), crop=mine[o['cod']]['tip'] == 'sectiune')
            if b:
                if zona == 'Exterior' and b['sec'] in mine:
                    imgs[(zona, 'D', b['sec'])] = thumb(os.path.join(P, 'imagini', mine[b['sec']]['fisier']), crop=mine[b['sec']]['tip'] == 'sectiune')
                elif dimg.get(b['sec']):
                    d = fetch(dimg[b['sec']])
                    imgs[(zona, 'D', b['sec'])] = thumb(d) if d else ''
                r['ded_img'] = (zona, 'D', b['sec'])
    order = {'scump': 0, 'ușor peste': 1, 'la Dedeman': 2, 'competitiv': 3, 'fără echivalent': 4, 'fără preț': 5}
    rows.sort(key=lambda r: (r['zona'] != 'Exterior', list(SURSE[r['zona']]['fam'].values()).index(r['gama']), order[r['verdict']], r['cod']))

    # ---------------- Excel ----------------
    wb = Workbook()
    ws = wb.active
    ws.title = 'Rezumat'
    ws.append(['Comparator de preț decoflairhub vs Dedeman — selecția noastră (profilele listate)'])
    ws['A1'].font = Font(bold=True, size=14)
    ws.append(['Generat 10.12.2026. Prețuri cu TVA. lei/ml = prețul barei împărțit la lungimea ei. Dedeman: prețurile de pe dedeman.ro din 10.12.2026.'])
    ws.append([])
    ws.append(['Zonă', 'Gamă', 'Profile', 'competitiv', 'ușor peste', 'scump', 'fără echivalent', 'la Dedeman', 'fără preț', 'De micșorat'])
    for c in ws[4]:
        c.font = Font(bold=True)
    for zona, S in SURSE.items():
        for g in S['fam'].values():
            rr = [r for r in rows if r['zona'] == zona and r['gama'] == g]
            if rr:
                ws.append([zona, g, len(rr)] + [sum(1 for r in rr if r['verdict'] == v) for v in ('competitiv', 'ușor peste', 'scump', 'fără echivalent', 'la Dedeman', 'fără preț')]
                          + [sum(1 for r in rr if r['tinta'] and r['pret'] and r['tinta'] < r['pret'])])
    ws.append([])
    ws.append(['Cum se citește: „ușor peste” = până la +30% față de piață / +25% față de cel mai asemănător; „scump” = peste atât. '
               'Prețul țintă = cel mult +5% peste profilul Dedeman aproape identic, sau +20% peste piață dacă Dedeman nu are ceva apropiat.'])
    ws.column_dimensions['A'].width = 12
    ws.column_dimensions['B'].width = 22
    cols = [('Cod', 'cod', 10), ('Cod nou', 'cod_nou', 12), ('Produs decoflair', 'produs', 46), ('Secțiune', 'dim', 14),
            ('Preț decoflair (lei/bară)', 'pret', 12), ('Decoflair lei/ml', 'ml', 10),
            ('Produs similar Dedeman', 'ded_nume', 46), ('Secțiune Dedeman', 'ded_dim', 14), ('Preț Dedeman (lei/bară)', 'ded_pret', 12),
            ('Dedeman lei/ml', 'ded_ml', 10), ('Asemănare', 'asem', 9), ('Diferență lei/ml', 'dif', 10), ('Piață lei/ml (estimat)', 'piata_ml', 10),
            ('Același cod la Dedeman (lei)', 'same', 12), ('Verdict', 'verdict', 12), ('Preț țintă (lei/bară)', 'tinta', 12),
            ('Ce facem', 'actiune', 50), ('Alte produse Dedeman asemănătoare', 'alte', 50), ('Link Dedeman', 'ded_url', 30)]
    for zona, S in SURSE.items():
        for g in S['fam'].values():
            rr = [r for r in rows if r['zona'] == zona and r['gama'] == g]
            if not rr:
                continue
            w = wb.create_sheet((('EXT ' if zona == 'Exterior' else 'INT ') + g)[:31])
            w.append([c[0] for c in cols])
            for c in w[1]:
                c.font = Font(bold=True)
                c.fill = PatternFill('solid', fgColor='EFE4CF')
                c.alignment = Alignment(wrap_text=True, vertical='top')
            for r in rr:
                w.append([r[c[1]] if r[c[1]] not in (None,) else '' for c in cols])
                rowi = w.max_row
                for j, c in enumerate(cols, 1):
                    cell = w.cell(rowi, j)
                    if c[1] in ('pret', 'ml', 'ded_pret', 'ded_ml', 'piata_ml', 'same', 'tinta'):
                        cell.number_format = '#,##0.00'
                    if c[1] in ('asem', 'dif'):
                        cell.number_format = '0%' if c[1] == 'asem' else '+0%;-0%;0%'
                    if c[1] == 'ded_url' and r['ded_url']:
                        cell.hyperlink = r['ded_url']
                        cell.value = 'deschide'
                        cell.font = Font(color='1F5FAD', underline='single')
                fill = PatternFill('solid', fgColor=CULORI[r['verdict']])
                for j in (15, 16, 17):
                    w.cell(rowi, j).fill = fill
            for j, c in enumerate(cols, 1):
                w.column_dimensions[get_column_letter(j)].width = c[2]
            w.freeze_panes = 'D2'
            w.auto_filter.ref = w.dimensions
    wb.save(os.path.join(H, 'comparator-preturi.xlsx'))

    # ---------------- HTML ----------------
    E = html.escape
    tabs = [(z, g) for z, S in SURSE.items() for g in S['fam'].values() if any(r['zona'] == z and r['gama'] == g for r in rows)]
    def card(r):
        mi = imgs.get((r['zona'], r['cod']), '')
        di = imgs.get(r.get('ded_img'), '') if r.get('ded_img') else ''
        dif = '' if r['dif'] is None else f"{'+' if r['dif'] > 0 else ''}{round(r['dif'] * 100)}%"
        return f"""<article class="c v-{'fe' if r['verdict'] == 'fără echivalent' else r['verdict'].split(' ')[0]}" data-v="{E(r['verdict'])}" data-q="{E((r['cod'] + ' ' + r['cod_nou'] + ' ' + r['produs'] + ' ' + r['ded_nume']).lower())}">
<header><b>{E(r['cod'])}</b><span class="nou">{E(r['cod_nou'])}</span><span class="vd">{E(r['verdict'])}</span></header>
<div class="pp"><figure><div class="im">{f'<img src="{mi}" alt="{E(r["cod"])}">' if mi else ''}</div><figcaption><span class="lb">decoflair</span><span class="pr">{lei(r['pret']) or '—'} <small>lei</small></span><span class="ml">{lei(r['ml'])} lei/ml · {E(r['dim'])}</span></figcaption></figure>
<div class="vs">vs<br><b>{dif}</b></div>
<figure><div class="im">{f'<img src="{di}" alt="{E(r["ded_cod"])}">' if di else ''}</div><figcaption><span class="lb">Dedeman{f' · asemănare {round(r["asem"] * 100)}%' if r['asem'] else ''}</span><span class="pr">{lei(r['ded_pret']) or '—'} <small>lei</small></span><span class="ml">{lei(r['ded_ml'])} lei/ml · {E(r['ded_dim'])}</span></figcaption></figure></div>
<p class="nm">{E(r['produs'])}</p><p class="dn">{f'<a href="{E(r["ded_url"])}" target="_blank" rel="noopener">{E(r["ded_nume"])}</a>' if r['ded_url'] else E(r['ded_nume'])}</p>
<p class="ac">{E(r['actiune'])}</p>{f'<p class="al">Alte variante: {E(r["alte"])}</p>' if r['alte'] else ''}</article>"""
    sec = []
    for i, (z, g) in enumerate(tabs):
        rr = [r for r in rows if r['zona'] == z and r['gama'] == g]
        cnt = {v: sum(1 for r in rr if r['verdict'] == v) for v in ('competitiv', 'ușor peste', 'scump', 'fără echivalent', 'la Dedeman', 'fără preț')}
        sm = ' · '.join(f'{n} {v}' for v, n in cnt.items() if n)
        sec.append(f'<section id="t{i}" {"hidden" if i else ""}><p class="sm">{len(rr)} profile listate: {E(sm)}</p><div class="g">' + ''.join(card(r) for r in rr) + '</div></section>')
    nav = ''.join(f'<button data-t="t{i}" aria-pressed="{str(i == 0).lower()}"><small>{E(z)}</small>{E(g)}</button>' for i, (z, g) in enumerate(tabs))
    page = f"""<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Comparator de preț decoflairhub vs Dedeman</title>
<style>
:root{{--bg:#faf8f4;--ink:#1d1a16;--mute:#6b645a;--line:#e3ddd2;--card:#fff;--ok:#2f7d4f;--mid:#a86b12;--bad:#b3362b;--acc:#8a6a2f}}
*{{box-sizing:border-box}}body{{margin:0;font:15px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink)}}
header.top{{padding:20px 20px 8px;max-width:1400px;margin:auto}}h1{{font-size:24px;margin:0 0 4px}}.top p{{margin:0;color:var(--mute);max-width:80ch}}
nav{{position:sticky;top:0;z-index:2;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 20px;display:flex;gap:6px;flex-wrap:wrap;max-width:1400px;margin:auto}}
nav button{{font:inherit;border:1px solid var(--line);background:var(--card);border-radius:8px;padding:6px 12px;cursor:pointer;display:grid;text-align:left;min-height:44px}}
nav button small{{color:var(--mute);font-size:11px;text-transform:uppercase;letter-spacing:.05em}}nav button[aria-pressed=true]{{background:var(--ink);color:#fff;border-color:var(--ink)}}nav button[aria-pressed=true] small{{color:#ddd}}
.tools{{display:flex;gap:8px;flex-wrap:wrap;align-items:center;max-width:1400px;margin:12px auto 0;padding:0 20px}}
.tools input[type=search]{{font:inherit;padding:8px 10px;border:1px solid var(--line);border-radius:8px;min-width:240px;min-height:44px}}.tools label{{display:flex;gap:6px;align-items:center;min-height:44px}}
main{{max-width:1400px;margin:auto;padding:8px 20px 40px}}.sm{{color:var(--mute)}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(360px,1fr));gap:14px}}
.c{{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--line);border-radius:10px;padding:12px;display:grid;gap:8px}}
.v-competitiv{{border-left-color:var(--ok)}}.v-fe{{border-left-color:#5b7fa8}}.v-fe .vd{{background:#dce6f2;color:#2c4a6b}}.v-ușor{{border-left-color:var(--mid)}}.v-scump{{border-left-color:var(--bad)}}
.c header{{display:flex;gap:8px;align-items:baseline}}.c header b{{font-size:18px}}.nou{{color:var(--mute);font-size:13px}}
.vd{{margin-left:auto;font-weight:600;font-size:13px;padding:2px 8px;border-radius:999px;background:#eee}}
.v-competitiv .vd{{background:#d8ebd9;color:#1d5434}}.v-ușor .vd{{background:#fbe9c6;color:#7a4c08}}.v-scump .vd{{background:#f6d0cc;color:#86241b}}
.pp{{display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:start}}figure{{margin:0;display:grid;gap:4px}}
.im{{aspect-ratio:4/3;background:#f3f0ea;border-radius:6px;display:grid;place-items:center;overflow:hidden}}.im img{{max-width:100%;max-height:100%;object-fit:contain;background:#fff}}
figcaption{{display:grid}}.lb{{font-size:12px;color:var(--mute)}}.pr{{font-size:22px;font-weight:700;font-variant-numeric:tabular-nums}}.pr small{{font-size:13px;font-weight:400}}.ml{{font-size:12px;color:var(--mute)}}
.vs{{align-self:center;text-align:center;color:var(--mute);font-size:12px}}.vs b{{font-size:16px;color:var(--ink)}}
.nm,.dn,.al{{margin:0;font-size:13px;color:var(--mute)}}.dn a{{color:#1f5fad}}.ac{{margin:0;font-weight:600}}.v-scump .ac{{color:var(--bad)}}.v-ușor .ac{{color:var(--mid)}}
@media (max-width:420px){{.g{{grid-template-columns:1fr}}.pr{{font-size:19px}}}}
</style></head><body>
<header class="top"><h1>Comparator de preț: decoflairhub vs Dedeman</h1>
<p>Profilele din selecția noastră, fiecare lângă cel mai asemănător produs de la Dedeman (formă, dimensiuni, material). Prețuri cu TVA, pe bară și pe metru liniar, din 10.12.2026. „Ce facem” spune dacă păstrăm prețul sau la cât îl coborâm.</p></header>
<nav>{nav}</nav>
<div class="tools"><input id="q" type="search" placeholder="Caută cod sau produs" aria-label="Caută cod sau produs"><label><input type="checkbox" id="only"> doar cele de micșorat (ușor peste, scump)</label></div>
<main>{''.join(sec)}</main>
<script>
const nav=document.querySelector('nav'),q=document.getElementById('q'),only=document.getElementById('only');
nav.addEventListener('click',e=>{{const b=e.target.closest('button');if(!b)return;nav.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));document.querySelectorAll('main section').forEach(s=>s.hidden=s.id!==b.dataset.t)}});
function f(){{const t=q.value.trim().toLowerCase();document.querySelectorAll('.c').forEach(c=>{{c.hidden=(t&&!c.dataset.q.includes(t))||(only.checked&&!['ușor peste','scump'].includes(c.dataset.v))}})}}
q.addEventListener('input',f);only.addEventListener('change',f);
</script></body></html>"""
    os.makedirs(os.path.join(H, 'html'), exist_ok=True)
    open(os.path.join(H, 'html', 'index.html'), 'w').write(page)
    import collections
    print(len(rows), 'profile;', collections.Counter((r['zona'], r['verdict']) for r in rows), 'html', round(len(page) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()
