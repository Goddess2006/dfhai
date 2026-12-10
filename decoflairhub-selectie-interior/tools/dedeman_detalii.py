#!/usr/bin/env python3
"""Detaliile produselor de interior găsite pe dedeman.ro: brand, material, dimensiuni, poză.

Intrare: rezultatul căutării (tools/dedeman_cautare.js), un JSON cu {name, price, q, href, img}. Paginile de produs se citesc simplu (HTTP), câte una, cu pauză între ele.
Ieșire:  date/dedeman-interior-20261210.json
Rulare:  python3 tools/dedeman_detalii.py <dedeman.json>
"""
import html, json, os, re, sys, time, urllib.request, hashlib

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.environ.get('DED_CACHE', '/tmp/dedeman-cache')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36',
      'Accept-Language': 'ro-RO'}
TIP = [('scafa', r'scaf|iluminat|led'), ('rozeta', r'rozet'), ('panou', r'panou|riflaj|lamel'), ('plinta', r'plint'),
       ('cornisa', r'corni[sș]'), ('brau', r'br[aâ]u|bagheta|profil decorativ|chenar'), ('coltar', r'col[tț]ar')]
EXCL = r'exterior|gresie|portelanat|cada|mobilier|antistrop|mocheta|blat|faian|tapet|vopsea|adeziv|spuma|silicon|aluminiu|inox|pentru gresie|treapta|cablu|sursa de alimentare|lampa|corp de iluminat|perdea|galerie|sina'


def get(u):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.md5(u.encode()).hexdigest())
    if os.path.exists(p):
        return open(p, encoding='utf-8', errors='replace').read()
    for i in range(3):
        try:
            s = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read().decode('utf-8', 'replace')
            open(p, 'w', encoding='utf-8').write(s)
            time.sleep(1.0)
            return s
        except Exception:
            time.sleep(3 * (i + 1))
    return ''


def nr(s):
    m = re.search(r'\d+(?:[.,]\d+)?', s or '')
    return float(m.group(0).replace(',', '.')) if m else None


def main():
    src = json.load(open(sys.argv[1]))
    out, seen = [], set()
    for x in src:
        n, u = x['name'].strip(), x.get('href', '')
        low = n.lower()
        if not u or u in seen or re.search(EXCL, low):
            continue
        tip = next((t for t, rx in TIP if re.search(rx, low)), None)
        if tip == 'plinta' and not re.search(r'\balb', low):
            continue  # doar plintele albe, vopsibile, sunt alternative la plintele decorative
        if not tip:
            continue
        seen.add(u)
        s = get(u)
        spec = {html.unescape(k).strip(): html.unescape(re.sub('<[^>]+>', '', v)).strip()
                for k, v in re.findall(r'<th class="col label" scope="row">(.*?)</th>\s*<td class="col data"[^>]*>(.*?)</td>', s, re.S)}
        img = re.search(r'og:image" content="([^"?]+)', s)
        dims = [float(a.replace(',', '.')) for a in re.findall(r'(\d+(?:[.,]\d+)?)\s*(?=x|X|×|mm)', n)]
        m = re.search(r'(\d+(?:[.,]\d+)?)\s*[xX×]\s*(\d+(?:[.,]\d+)?)\s*[xX×]\s*(\d+(?:[.,]\d+)?)\s*(mm|cm|m)?', n)
        W = D = L = None
        if m:
            a = [float(v.replace(',', '.')) for v in m.groups()[:3]]
            k = 10 if m.group(4) == 'cm' else 1
            a = [v * k for v in a]
            L = max(a)
            r_ = sorted([v for v in a if v != L] or a[:2])
            W, D = (r_ + r_)[:2] if len(r_) == 1 else (max(r_), min(r_))
        W = W or nr(spec.get('Inaltime (mm)') or spec.get('Latime (mm)'))
        D = D or nr(spec.get('Grosime (mm)') or spec.get('Adancime (mm)'))
        L = L or nr(spec.get('Lungime (mm)')) or (nr(spec.get('Lungime (m)')) or 0) * 1000 or None
        diam = nr(spec.get('Diametru (mm)')) or (max(dims) if tip == 'rozeta' and dims else None)
        pret = nr(x['price'].replace('.', '').replace(',', '.')) if re.search(r'\d\.\d{3},', x['price']) else nr(x['price'])
        out.append({'nume': n, 'pret': pret, 'url': u, 'q': x.get('q', ''), 'tip': tip, 'brand': spec.get('Brand', ''),
                    'material': spec.get('Material', ''), 'culoare': spec.get('Culoare', ''), 'W': W, 'D': D, 'L': L, 'diam': diam,
                    'img': x.get('img') or (img.group(1) if img else ''), 'spec': spec})
        print(len(out), tip, n[:70], pret, W, D, L, spec.get('Brand', ''), '|', spec.get('Material', ''), flush=True)
    json.dump(out, open(os.path.join(H, 'date', 'dedeman-interior-20261210.json'), 'w'), ensure_ascii=False, indent=1)
    print(len(out), 'produse de interior')


if __name__ == '__main__':
    main()
