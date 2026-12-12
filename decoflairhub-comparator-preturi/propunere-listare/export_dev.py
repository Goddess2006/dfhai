import csv,re,sys,collections
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter
src,out=sys.argv[1],sys.argv[2]
R=list(csv.DictReader(open(src,encoding='utf-8-sig')))
MAP={'Panouri 3D':'Panouri 3D și riflaje','Riflaje acustice':'Panouri 3D și riflaje'}
def cat(r):
    z,n=r['gama'].split(' · ',1);c=r['cod_baza']
    if n in('Accesorii montaj (ADRo)','Adezivi'):return 'Adezivi și accesorii de montaj'
    if z=='Exterior':
        if re.match(r'N(CC|CD|CB|CL)|A\s?\d',c):n='Ornamente de fațadă'
        elif c.startswith('NP'):n='Pilaștri și capiteluri'
        elif c.startswith('ST'):n='Capace de gard'
    return f'{z} › {MAP.get(n,n)}'
img_root={'Exterior':'decoflairhub-selectie-exterior/','Interior':'decoflairhub-selectie-interior/'}
# pozele: din manifestul fiecărei selecții (imagini/imagini.csv, refăcut de noel-marquet/imagini_selectie.py);
# unde produsul există pe noel-marquet.net, pozele sunt ale producătorului (sursa_imagini = noel-marquet.net)
import os
H=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORD={'produs':0,'sectiune':1,'aplicare':2}
man={}
for z in ('Exterior','Interior'):
    for m in csv.DictReader(open(os.path.join(H,img_root[z],'imagini','imagini.csv'),encoding='utf-8-sig')):
        man.setdefault((z,m['cod']),[]).append(m)
for r in R:
    r['categorie_site']=cat(r)
    z=r['gama'].split(' · ')[0]
    M=sorted(man.get((z,r['cod_baza']),[]),key=lambda m:(ORD.get(m['tip'],3),m['fisier']))
    if M:
        r['imagini_locale']=' | '.join(img_root[z]+'imagini/'+m['fisier'] for m in M)
        nmw=[m for m in M if m['sursa']=='noel-marquet.net']
        r['sursa_imagini']='noel-marquet.net' if nmw else ', '.join(sorted({m['sursa'] for m in M}))
        r['imagini_url']=' | '.join(m['url_original'] for m in (nmw or M))
    else:
        r['imagini_locale']=' | '.join(img_root[z]+p.strip() for p in r['imagini_locale'].split('|') if p.strip())
        r['sursa_imagini']='decoflair.ro' if r['imagini_decoflair'] else ''
        r['imagini_url']=r['imagini_decoflair']
cols=['categorie_site']+[c for c in R[0] if c not in('categorie_site','listez','verdict_pret','cel_mai_asemanator_dedeman','pret_dedeman_asemanator','conflict_diy','imagini_decoflair','imagini_locale','sursa_imagini','imagini_url')]
i=cols.index('atribute')+1
cols[i:i]=['sursa_imagini','imagini_url','imagini_locale']
with open(out+'/listare-decoflairhub.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,cols,extrasaction='ignore');w.writeheader();w.writerows(R)
wb=Workbook();ws=wb.active;ws.title='Toate'
def sheet(ws,rows):
    ws.append(cols)
    for c in ws[1]:c.font=Font(bold=True)
    for r in rows:ws.append([float(r[c]) if c in('pret_cu_tva','pret_decoflairhub') and r[c] else r[c] for c in cols])
    ws.freeze_panes='A2'
    for i,c in enumerate(cols,1):ws.column_dimensions[get_column_letter(i)].width=min(45,max(12,len(c)+2))
sheet(ws,R)
g=collections.OrderedDict()
for r in R:g.setdefault(r['categorie_site'],[]).append(r)
for k,v in g.items():
    t=k.replace('Exterior › ','EXT ').replace('Interior › ','INT ').replace('/','-')[:31];sheet(wb.create_sheet(t),v)
wb.save(out+'/listare-decoflairhub.xlsx')
print(len(R),len(g),cols)
