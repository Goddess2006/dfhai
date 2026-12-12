"""Pagina HTML de sine stătătoare cu descrierile SEO, de trimis colegilor (WhatsApp, e-mail) sau de publicat.

Tot conținutul e în fișier (comprimat gzip, ~0,5 MB): nu cere internet, cont sau server.
Utilizare: python3 pagina_partajare.py <dir_aplicatie_comuna> [alegeri.json] [iesire.html]
  <dir_aplicatie_comuna>: ieșirea lui aplicatie_comuna.py (data.json + seo.json)
  alegeri.json: opțional, alegerile din aplicație {cod: {l: listat, p: preț, n: cod nou}}
"""
import base64, datetime, gzip, json, sys
from pathlib import Path

D = Path(__file__).parent
APP = Path(sys.argv[1])
ALEG = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] else {}
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else D / 'descrieri-seo-deco-flair-hub.html'

data = json.load(open(APP / 'data.json'))
seo = json.load(open(APP / 'seo.json'))
items = []
for it in data['items']:
    a = ALEG.get(it['k'], {})
    implicit = it['niv'] in ('A', 'ACC') or bool(it.get('ved')) or bool(it.get('kit'))
    x = dict(k=it['k'], cod=it['cod'], niv=a.get('c') or it['niv'], fam=it['fam'], zona=it['zona'], si=it.get('si'),
             pret=it.get('pret'), l=a['l'] if isinstance(a.get('l'), bool) else implicit,
             var=[dict(cod=v['cod'], si=v.get('si'), pret=v.get('pret'), ean=v.get('ean', ''), stoc=v.get('stoc', '')) for v in it['var']])
    if isinstance(a.get('p'), (int, float)):
        x['p'] = a['p']
    if a.get('n'):
        x['n'] = a['n']
    items.append(x)
pack = dict(generat=datetime.date.today().strftime('%d.%m.%Y'), prefix=data.get('prefix', 'DF'), coduri=data['coduri'], items=items,
            seo=[None if r is None else {k: v for k, v in r.items() if k not in ('n', 'k', 'l', 'src')} for r in seo])
blob = base64.b64encode(gzip.compress(json.dumps(pack, ensure_ascii=False, separators=(',', ':')).encode(), 9)).decode()
html = (D / 'pagina-partajare.html').read_text().replace('__DATA__', blob)
OUT.write_text(html)
print(OUT, len(html) // 1024, 'KB;', sum(1 for x in items if x['l']), 'listate')
