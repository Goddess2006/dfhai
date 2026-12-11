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
for r in R:
    r['categorie_site']=cat(r)
    z=r['gama'].split(' · ')[0]
    r['imagini_locale']=' | '.join(img_root[z]+p.strip() for p in r['imagini_locale'].split('|') if p.strip())
cols=['categorie_site']+[c for c in R[0] if c not in('categorie_site','listez','verdict_pret','cel_mai_asemanator_dedeman','pret_dedeman_asemanator','conflict_diy')]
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
