# Aduna ce stie repo-ul despre Hub pentru aplicatie: produse, ghiduri, servicii, reguli de comunicare
import json,re,glob,html,pathlib
R=pathlib.Path(__file__).resolve().parent.parent
P=json.load(open(R/'decoflairhub-catalog-produse/date/produse.json'))
prod=[[p['sku'],p['name'],p['category'],p['zone'],p.get('dimensions') or ''] for p in P]
G=[]
for d in sorted(glob.glob(str(R/'decoflairhub-blog-*'))):
    m=open(d+'/PUBLICARE.md').read();f=lambda k:(re.search(r'^\| *(?:'+k+r')[^|]*\| *(.+?) *\|',m,re.M) or [0,''])[1].strip('`')
    a=next((x for x in ('articol.html','index.html') if pathlib.Path(d,x).exists()),None) or next(iter(glob.glob(d+'/*.html')))
    h=open(pathlib.Path(d,a)).read();h=re.sub(r'(?s)<(script|style|nav)\b.*?</\1>','',h)
    t=[re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>','',x))).strip() for x in re.findall(r'(?s)<p\b[^>]*>(.*?)</p>',h)]
    t=[x for x in t if len(x)>90]
    G.append({'t':f('H1|Titlu articol'),'d':f('Meta Description|Descriere SEO'),'u':f('URL'),'x':t[:14]})
fl=open(R/'FLUX-CREATIV.md').read();s=re.search(r'(?s)## Comunicare pentru amenajări exterioare\s+(.*?)(?=\n## |\Z)',fl)
o={'data':'2027-01-02','produse':prod,'ghiduri':G,'comunicare':s[1].strip() if s else '','servicii':'Consiliere online, măsurători la adresă în București și Ilfov, randări 3D cu profile din portofoliul Hub. Pachetele au tarife propuse, încă neconfirmate: nu scrie tarifele, trimite spre cerere de ofertă.'}
q=R/'decoflairhub-configurator-texte/cunostinte.js';q.write_text('window.STIE='+json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';')
print(q.stat().st_size,len(prod),[(g['t'],len(g['x'])) for g in G]);print(o['comunicare'][:900]);print(sorted({p[2] for p in prod}))
