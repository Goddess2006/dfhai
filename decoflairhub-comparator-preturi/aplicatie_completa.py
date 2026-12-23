"""Aplicația comună de listare într-un singur fișier HTML, de trimis pe WhatsApp sau e-mail.

Conține tot: poze, listare da/nu, clase, prețuri, comparatorul cu Dedeman, descrierile SEO și exporturile.
Merge fără internet și fără cont; alegerile se salvează în browserul fiecăruia.
Utilizare: python3 aplicatie_completa.py <dir_aplicatie_comuna> [alegeri.json] [iesire.html]
  --intern date-interne/vanzari.json: versiune PRIVATĂ cu vânzările în pagină (-> ...-INTERN.html, ignorat de git; nu se trimite în afara firmei)
  alegeri.json: alegerile de pornire {cod: {l: listat, p: preț, c: clasă, n: cod nou}} (colecția `alegeri` din aplicația publicată)
"""
import base64, gzip, io, json, os, sys
from pathlib import Path
from PIL import Image

ARG = sys.argv[1:]
INTERN = None
if '--intern' in ARG:  # versiunea privată: vânzările (și costurile) din date-interne/vanzari.json, în pagină
    j = ARG.index('--intern'); INTERN = json.load(open(ARG[j + 1])); del ARG[j:j + 2]
sys.argv[1:] = ARG
APP = Path(sys.argv[1])
ALEG = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and sys.argv[2] else {}
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(__file__).parent / ('decoflairhub-listare-completa-INTERN.html' if INTERN else 'decoflairhub-listare-completa.html')
MAX, Q = 420, 68


def mic(url):
    """poze mai ușoare pentru telefon: max 420 px, JPEG q68"""
    head, b = url.split(',', 1)
    im = Image.open(io.BytesIO(base64.b64decode(b))).convert('RGB')
    im.thumbnail((MAX, MAX))
    o = io.BytesIO()
    im.save(o, 'JPEG', quality=Q, optimize=True, progressive=True)
    nou = 'data:image/jpeg;base64,' + base64.b64encode(o.getvalue()).decode()
    return nou if len(nou) < len(url) else url


def bloc(nume, text, gz=False):
    if gz:
        text = base64.b64encode(gzip.compress(text.encode(), 9)).decode()
    return '<script type="text/plain" id="f:%s"%s>%s</script>\n' % (nume, ' data-gz="1"' if gz else '', text.replace('</', '<\\/'))


blocuri = [bloc('data.json', (APP / 'data.json').read_text(), True), bloc('seo.json', (APP / 'seo.json').read_text(), True)]
# foaia „Decizie decoflairhub.ro” și „Propunere de verificat”: datele lor au vânzări și costuri, deci intră doar în versiunea privată
if (APP / 'asocieri-interior.json').exists():  # Cross-sell interior (asocieri/completeaza.py --interior)
    blocuri.append(bloc('asocieri-interior.json', (APP / 'asocieri-interior.json').read_text(), True))
if (APP / 'colectie.json').exists():  # Colecția decoflairhub (colectie/genereaza.py)
    blocuri.append(bloc('colectie.json', (APP / 'colectie.json').read_text(), True))
DECIZIE = INTERN is not None and (APP / 'decizie.json').exists()
if DECIZIE:
    blocuri += [bloc('decizie.json', (APP / 'decizie.json').read_text(), True), bloc('decizie-poze.json', (APP / 'decizie-poze.json').read_text())]
for p in sorted((APP / 'img').glob('p*.json'), key=lambda p: int(p.stem[1:])):
    o = json.load(open(p))
    blocuri.append(bloc('img/' + p.name, json.dumps({k: mic(v) for k, v in o.items()}, separators=(',', ':'))))

alegeri = {k: {x: v[x] for x in ('l', 'p', 'c', 'n', 'o', 'd') if x in v} for k, v in ALEG.items()}
shim = """<script>
window.__ALEGERI=%s;%s
// fișierele aplicației sunt în pagină: fetch('data.json') etc. le citește de aici
(()=>{const f0=window.fetch?window.fetch.bind(window):null;
window.fetch=async(u,o)=>{const el=document.getElementById('f:'+String(u).replace(/^\\.\\//,''));
  if(!el)return f0?f0(u,o):Promise.reject(new Error('lipsă '+u));
  let t=el.textContent.replace(/<\\\\\\//g,'</');
  if(el.dataset.gz){const b=Uint8Array.from(atob(t),c=>c.charCodeAt(0));t=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).text()}
  return new Response(t,{headers:{'content-type':'application/json'}})}})();
</script>
""" % (json.dumps(alegeri, separators=(',', ':')), '\nwindow.__VANZARI=%s;' % json.dumps(INTERN, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') if INTERN else '')
# DECIZIE_SEED: Listare manuală, poziții noi și Decizie finală, citite din cont (date-interne/listare-din-cont.json);
# în fișierul unic se adaugă în browser doar ce lipsește acolo, o singură dată pe versiune
SEED = os.environ.get('DECIZIE_SEED')
if SEED and Path(SEED).exists():
    shim = shim.replace('<script>\n', '<script>\nwindow.__SEED=%s;\n' % json.dumps(json.load(open(SEED)), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'), 1)
html = (Path(__file__).parent / 'aplicatie-comuna' / 'index.html').read_text()
html = html.replace('<title>decoflairhub — listare și prețuri</title>', '<title>decoflairhub — listare, prețuri și descrieri SEO</title>')
i = html.index('<script>\n{')
html = html[:i] + ''.join(blocuri) + shim + html[i:]
KIT = json.loads(ARG_KIT) if (ARG_KIT := os.environ.get('DECIZIE_KITURI')) else None  # kiturile din baza aplicației, ca punct de pornire
js = (Path(__file__).parent / 'aplicatie-comuna' / 'decizie.js').read_text().replace('</script', '<\\/script')
html = html.replace('<script src="decizie.js"></script>', ('<script>window.__DECIZIE_KITURI=%s;</script>\n' % json.dumps(KIT) if KIT and DECIZIE else '') + '<script>\n' + js + '\n</script>')
OUT.write_text(html)
print(OUT, round(len(html) / 1e6, 1), 'MB;', len(blocuri) - 2, 'pachete de poze;', len(alegeri), 'alegeri')
