#!/usr/bin/env python3
"""Construiește HTML-ul intern din versiunile curente ale surselor din depozit."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DIST = HERE / 'dist'
PUBLIC = DIST / 'client'


def replace(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'Integrarea trebuie actualizată pentru fragmentul {old[:90]!r}')
    return text.replace(old, new)


def listing(zone):
    source = ROOT / f'decoflairhub-selectie-{zone}'
    dest = PUBLIC / zone
    subprocess.run([sys.executable, source / 'tools/aplicatie_listare.py', dest, '--hub'], check=True)
    data_file = dest / 'data.json'
    data = json.loads(data_file.read_text())
    if zone == 'exterior':
        with (source / 'selectie/listare-exterior.csv').open(encoding='utf-8-sig', newline='') as stream:
            confirmed = {r['cod_baza']: float(r['pret_decoflairhub']) for r in csv.DictReader(stream)
                         if r['listez'] == 'DA' and r['cod_baza'] == r['cod_vechi'] and r['pret_decoflairhub']}
        for item in data['items']:
            if item['cod'] in confirmed:
                item['pret_hub'] = confirmed[item['cod']]
        data_file.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')))

    page = dest / 'index.html'
    text = page.read_text()
    text = replace(text, '<head>', '<head>\n<meta name="referrer" content="no-referrer">')
    text = replace(text, '<script>\n{', '<script src="../sync.js"></script>\n<script>\n{')
    start = text.index('const LKEY=')
    end = text.index('const lei=', start)
    text = text[:start] + """let D,I={},st={prefix:'DF',it:Object.create(null)},sel=new Set(),fG='',fT='Toate',cur='';
const images=new Map();
function fill(im){
  const source=images.get(im.dataset.f);
  if(source&&/^https:\\/\\//.test(source))im.src=source;
}
function hydrate(root){
  root.querySelectorAll('img[data-f]').forEach(im=>{im.loading='lazy';fill(im)});
}
""" + text[end:]
    start = text.index('// salvare: localStorage')
    end = text.index('\nfunction view()', start)
    text = text[:start] + (HERE / 'listare-bridge.js').read_text().replace('__ZONE__', zone) + text[end:]
    text = replace(text, 'const price=it=>S(it.k).p??it.pret;', 'const price=it=>S(it.k).p??it.pret_hub??it.pret;')
    text = replace(text, '    ${cmpBlock(it)}', '''    ${cmpBlock(it)}
    ${price(it)?'<div><button class="btn pri" data-offer>Adaugă la oferta Deco&amp;Flair</button></div>':''}''')
    text = replace(text, 'if(!ok.has(c.tagName)){c.replaceWith', 'if(!ok.has(c.tagName)){walk(c);c.replaceWith')
    text = replace(text, 'id="save"', 'id="save" role="status"')
    text = replace(text, 'id="cn" value=', 'id="cn" maxlength="120" value=')
    text = replace(text, 'id="nt" rows=', 'id="nt" maxlength="4000" rows=')
    text = replace(text, 'isFinite(v)&&v>0?', 'isFinite(v)&&v>0&&v<=1e9?')
    start = text.index("  try{const dw=await window.claude")
    end = text.index("\n});", start)
    text = text[:start] + """  const url=URL.createObjectURL(new Blob([data],{type:'text/csv;charset=utf-8'}));
  const link=document.createElement('a');link.href=url;link.download=name;
  document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);""" + text[end:]
    text = replace(text, "fetch('data.json').then(r=>r.json()).then(async d=>{", """fetch('data.json').then(r=>{if(!r.ok)throw Error(r.status);return r.json()}).then(d=>{""")
    text = replace(text, "for(const it of d.items)I[it.k]=it;", """for(const item of d.items){
    I[item.k]=item;
    for(const image of item.img)images.set(image.f,image.src);
  }
  for(const image of Object.values(d.ext||{}))images.set(image.f,image.src);""")
    start = text.index('  render();if(location.hash')
    end = text.index('}).catch(()=>', start)
    text = text[:start] + """  render();if(location.hash==='#comparator')setView('cmp');
  if(savedState)applyShared(savedState);
  publishChanges();
""" + text[end:]
    if zone == 'exterior':
        text = replace(text, "S(it.k).p!=null&&(!v||v.cod===it.cod)?S(it.k).p:((v&&v.pret)||it.pret||'')",
                       "price(it)!=null&&(!v||v.cod===it.cod)?price(it):((v&&v.pret)||it.pret||'')")
    page.write_text(text)


def calculator():
    dest = PUBLIC / 'calculator'
    dest.mkdir(exist_ok=True)
    page = dest / 'index.html'
    subprocess.run([sys.executable, ROOT / 'nmc-calculator-oferta/build.py', page], check=True)
    text = page.read_text()
    text = replace(text, 'return window.self!==window.top', 'return window.self!==window.top && !window.frameElement?.hasAttribute("data-calculator")')
    if not text.rstrip().endswith('</script>'):
        raise ValueError('Integrarea trebuie actualizată pentru noul final al calculatorului')
    text += '<script src="../calculator-bridge.js"></script>\n</body>\n</html>\n'
    page.write_text(text)


def main():
    PUBLIC.mkdir(parents=True, exist_ok=True)
    for name in ('index.html', 'hub.js', 'sync.js', 'calculator-bridge.js'):
        shutil.copyfile(HERE / name, PUBLIC / name)
    for zone in ('exterior', 'interior'):
        listing(zone)
    calculator()
    server = DIST / 'server'
    server.mkdir(exist_ok=True)
    shutil.copyfile(HERE / 'worker.js', server / 'index.js')
    (server / 'wrangler.json').write_text(json.dumps({
        'main': 'index.js', 'compatibility_date': '2026-01-01',
        'assets': {'directory': '../client', 'binding': 'ASSETS', 'run_worker_first': ['/api/*']}
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
