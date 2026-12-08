"""Migrate supplied product content to the Altex XLSM without executing VBA.
Only sheet1.xml changes in the XLSM; all other ZIP parts remain byte-identical.
"""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
from decimal import Decimal
from collections import Counter
from xml.sax.saxutils import escape,quoteattr
import argparse,re,json,hashlib
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
MAIN=NS['s'];REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
ROOT=Path(__file__).resolve().parent

def workbook(path):
    out={}
    with ZipFile(path) as z:
        strings=[''.join(t.itertext()) for t in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',NS)] if 'xl/sharedStrings.xml' in z.namelist() else []
        targets={r.attrib['Id']:r.attrib['Target'] for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sh in ET.fromstring(z.read('xl/workbook.xml')).find('s:sheets',NS):
            target=targets[sh.attrib['{'+REL+'}id']];target=target.lstrip('/') if target.startswith('/') else 'xl/'+target
            rows={}
            for row in ET.fromstring(z.read(target)).findall('s:sheetData/s:row',NS):
                values={}
                for c in row:
                    v=c.find('s:v',NS);inline=c.find('s:is',NS)
                    value=v.text if v is not None else ''.join(inline.itertext()) if inline is not None else None
                    if c.attrib.get('t')=='s' and value is not None:value=strings[int(value)]
                    values[re.sub(r'\d','',c.attrib['r'])]=value
                rows[int(row.attrib['r'])]=values
            out[sh.attrib['name']]={'part':target,'rows':rows}
    return out

def colnum(c):
    n=0
    for a in c:n=n*26+ord(a)-64
    return n

def colname(n):
    c=''
    while n:n,r=divmod(n-1,26);c=chr(65+r)+c
    return c

def cell(address,value,original=None,numeric=False):
    attrs=re.search(r'<c\b([^>]*)',original).group(1).rstrip('/ ') if original else ' r='+quoteattr(address)
    attrs=re.sub(r'\s+t="[^"]*"','',attrs)
    if numeric:return '<c'+attrs+' t="n"><v>'+str(Decimal(str(value)))+'</v></c>'
    return '<c'+attrs+' t="inlineStr"><is><t xml:space="preserve">'+escape(str(value))+'</t></is></c>'

def replace_row(xml,number,values,numeric):
    pattern=re.compile(r'(<row\b[^>]*\br="'+str(number)+r'"[^>]*>)(.*?)(</row>)',re.S)
    m=pattern.search(xml)
    if not m:raise ValueError('Template row missing: '+str(number))
    cells={a:raw for a,raw in [(re.search(r'\br="([A-Z]+)\d+"',t).group(1),t) for t in re.findall(r'<c\b[^>]*(?:/>|>.*?</c>)',m.group(2),re.S)]}
    for col,value in values.items():
        if value is not None and value!='':cells[col]=cell(col+str(number),value,cells.get(col),col in numeric)
    body=''.join(cells[c] for c in sorted(cells,key=colnum))
    return xml[:m.start()]+m.group(1)+body+m.group(3)+xml[m.end():]

def thickness_bin(n):
    if n is None:return None
    n=Decimal(str(n))
    if n<10:return 'Sub 10 mm'
    for lo,hi in [(11,15),(16,20),(21,30)]:
        if lo<=n<=hi:return f'{lo} - {hi} mm'
    return 'Peste 31 mm' if n>31 else None

def ean_ok(v):
    if not re.fullmatch(r'\d{13}',v or ''):return False
    return sum(int(a)*(1 if i%2==0 else 3) for i,a in enumerate(v[:12]))%10==(10-int(v[-1]))%10

def xmlsheet(rows):
    body=[]
    for i,row in enumerate(rows,1):
        body.append('<row r="'+str(i)+'">'+''.join(cell(colname(j)+str(i),v) for j,v in enumerate(row,1) if v is not None)+'</row>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="'+MAIN+'"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols><col min="1" max="1" width="20" customWidth="1"/><col min="2" max="8" width="40" customWidth="1"/></cols><sheetData>'+''.join(body)+'</sheetData><autoFilter ref="A1:'+colname(len(rows[0]))+str(len(rows))+'"/></worksheet>').encode()

def append_annex(source,dest,issues,mapping):
    with ZipFile(source) as zin:
        wb=zin.read('xl/workbook.xml').decode();rels=zin.read('xl/_rels/workbook.xml.rels').decode();ct=zin.read('[Content_Types].xml').decode()
        entries={}
        extra=[('De completat',[['SKU','Nivel','Coloana','Camp Altex','Observatie','Valoare sursa']]+issues),('Mapare coloane',[['Coloana','Camp Altex','Sursa / regula']]+mapping)]
        ids=[int(n) for n in re.findall(r'Id="rId(\d+)"',rels)];nextid=max(ids)+1
        count=len(ET.fromstring(wb).find('s:sheets',NS))
        for i,(name,rows) in enumerate(extra,1):
            sid=count+i;rid='rId'+str(nextid+i-1);part=f'xl/worksheets/sheet{sid}.xml'
            wb=wb.replace('</sheets>',f'<sheet xmlns:r="{REL}" name="{name}" sheetId="{sid}" r:id="{rid}"/></sheets>')
            rels=rels.replace('</Relationships>',f'<Relationship Type="{REL}/worksheet" Target="/xl/worksheets/sheet{sid}.xml" Id="{rid}"/></Relationships>')
            ct=ct.replace('</Types>',f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>')
            entries[part]=xmlsheet(rows)
        changed={'xl/workbook.xml':wb.encode(),'xl/_rels/workbook.xml.rels':rels.encode(),'[Content_Types].xml':ct.encode()}
        with ZipFile(dest,'w') as zout:
            for info in zin.infolist():zout.writestr(info,changed.get(info.filename,zin.read(info.filename)))
            for name,data in entries.items():zout.writestr(name,data)

def migrate(source,template,out):
    src=workbook(source);tpl=workbook(template)
    products=list(src['Listare produse']['rows'].values())[1:];offers={r['A']:r for n,r in src['Oferte']['rows'].items() if n>1}
    images={r['C']:r for n,r in src['Imagini']['rows'].items() if n>1}
    assert len(products)==24 and len({r['A'] for r in products})==24
    assert len({r['C'] for r in products})==24
    headers=tpl['Creare produse']['rows'][2];labels=tpl['Creare produse']['rows'][4];required=[c for c,v in tpl['Creare produse']['rows'][3].items() if v=='Obligatoriu']
    category=tpl['Creare produse']['rows'][6]
    allowed={c:{r[c] for n,r in tpl['Valori']['rows'].items() if n>=5 and r.get(c)} for c in ['B','F','G','H','I','M','N','O','P','V','W','X']}
    issues=[];records=[]
    def issue(sku,level,col,why,value=''):issues.append([sku,level,col,labels.get(col,''),why,str(value or '')])
    numeric={'AR','AV','AX','AZ','AD','AE','AF','AG','AW','BA'}
    imagecount=0
    for r in products:
        sku=r['A'];o=offers[sku]
        for oldcol,offercol in [('C','B'),('Z','F'),('AB','H'),('AD','I'),('AE','J'),('Y','K')]:
            a,b=r.get(oldcol),o.get(offercol)
            if oldcol=='C':assert a==b,(sku,oldcol,a,b)
            else:assert Decimal(a)==Decimal(b),(sku,oldcol,a,b)
        is_corner=r['B'] in ['Z101','Z103']
        values={'A':category['A'],'B':category['B'],'C':r['C'],'D':r['F'],'E':r['L'],'F':r['G'],'H':r['N'],'J':None if is_corner else r['Q'],'K':r['Q'] if is_corner else r['P'],'L':r['R'],'M':{'Polimer dur (HDPS)':'Polimer','Polimer dur grafitat (HDPS)':'Polimer','Poliuretan':'Poliuretan','Polistiren extrudat':'Polistiren'}[r['M']],'N':r['T'],'O':'Adeziv','P':'Coltar' if is_corner else 'Plinta' if r['J'].startswith('Plintă') else 'Profil','U':f"Termen de expediere din fișierul sursă: {o['J']} zile lucrătoare.",'X':r['Y']+' luni','AC':r['H'],'AR':o['F'],'AV':o['H'],'AX':r['AC'],'AY':sku,'AZ':o['I'],'BC':r['AS']}
        text=' '.join(r.get(k) or '' for k in ['J','K','L','X','AP']).lower()
        if any(t in text for t in ['canal pentru cabluri','cablurile dispar','ascunde cabluri','ascunde cablurile','permite cabluri','spațiu pentru cabluri','permite trecerea cablur']):values['G']='Da'
        values['I']=thickness_bin(values['J'])
        for j,c in enumerate(['AI','AJ','AK','AL','AM','AN']):
            filename=r.get(c)
            if not filename:continue
            img=images.get(filename)
            assert img and img['A']==sku and int(img['B'])==j+1,(sku,filename)
            assert img['G'].startswith('https://'),filename
            values[colname(colnum('AH')+j)]=img['G'];imagecount+=1
        assert values.get('AH')==r['AO'],sku
        assert ean_ok(r['C']),(sku,'EAN invalid')
        for c,valid in allowed.items():
            if values.get(c) is not None:assert values[c] in valid,(sku,c,values[c])
        for c in required:
            if not values.get(c):
                why={'G':'Canalul de cablu nu este declarat explicit în conținutul sursă; nu presupunem Nu.','I':'Grosimea profilului nu este furnizată; dimensiunea plană a colțarului nu este grosime.','J':'Grosimea profilului nu este furnizată; nu folosim lățimea în locul grosimii.','AW':'Prețul minim de vânzare nu este stabilit în sursă; necesită decizia vânzătorului.','BA':'Sursa indică expediere, nu durata totală a livrării; confirmați timpul de livrare în zile.'}.get(c,'Câmp obligatoriu fără corespondent confirmat.')
                issue(sku,'Obligatoriu',c,why)
        issue(sku,'Informativ','Y','Greutatea produsului/coletului lipsește din sursă. Nu am convertit DE COMPLETAT într-o valoare.',r.get('AG'))
        issue(sku,'Informativ','AD:AG','Dimensiunile coletului sunt estimări, nu măsurători; păstrate în anexa originală, fără valori inventate în câmpurile numerice.',r.get('AH'))
        if sku=='NMC-Z101':issue(sku,'De confirmat','K:L','Sursa semnalează 200 × 200 mm vs. cota 232 mm din desen. Valorile 200 × 200 au fost păstrate, fără a rezolva arbitrar diferența.','200 × 200 / 232 mm')
        records.append({'sku':sku,'row':len(records)+6,'values':values})
    assert imagecount==len(images)==70
    out.mkdir(parents=True,exist_ok=True)
    dest=out/'Listare-Altex-NMC-noul-sablon.xlsm'
    with ZipFile(template) as zin:
        before=zin.read('xl/worksheets/sheet1.xml').decode();after=before
        for record in records:after=replace_row(after,record['row'],record['values'],numeric)
        with ZipFile(dest,'w') as zout:
            for info in zin.infolist():zout.writestr(info,after.encode() if info.filename=='xl/worksheets/sheet1.xml' else zin.read(info.filename))
    mapping=[[c,headers.get(c) or labels.get(c,''),rule] for c,rule in {
        'A':'Set de atribute exact din noul șablon','B':'Categoria exactă din noul șablon, pentru toate cele 24 de produse','C':'Listare produse / EAN (text, 13 cifre)','D':'Listare produse / Titlu produs, integral','E':'Listare produse / Descriere completă HTML, integral și nerescris','F':'Brand NMC, existent în Valori','G':'Da doar dacă descrierea sursă declară explicit canal/mascare cabluri; altfel necompletat','H':'Culoare sursă','I':'Intervalul grosimii, din Q; colțare: necompletat','J':'Lățime/grosime Q din sursă pentru bare; la colțare nu reprezintă grosimea și rămâne necompletat','K':'Înălțime P pentru bare; lățime Q pentru colțare','L':'Lungime R','M':'HDPS → Polimer; poliuretan → Poliuretan; XPS → Polistiren; materialul original detaliat rămâne în descriere și anexă','N':'Bucăți în ofertă; colțarele rămân set de 4, fără împărțirea prețului','O':'Lipire din sursă → Adeziv','P':'Plintă → Plinta; colțare → Coltar; alte profile → Profil','U':'Termenul de expediere din sursă, etichetat distinct de livrare','X':'Garanție 24 luni din sursă → 24 luni; nu duplicăm automat în garanție comercială B2B','AC':'Producător din sursă','AH:AQ':'Imagini în ordinea originală; URL-uri sursă din foaia Imagini, identitate prin SKU și calea fișierului','AR':'Oferte / Preț vânzare cu TVA, fără recalculare','AV':'Oferte / Cotă TVA','AW':'Lipsă în sursă; nu este dedus automat din prețul de vânzare','AX':'Preț recomandat din sursă','AY':'SKU vânzător, identic','AZ':'Stoc din Oferte, identic; este cel de la extragerea din 08.12.2026','BA':'De confirmat; termenul de expediere nu este durata totală de livrare','BC':'Pagina sursă nmcromania.ro','AD:AG':'Estimările coletului se păstrează în anexă, nu sunt prezentate ca măsurători','Fără coloană echivalentă':'Descriere scurtă, SEO, colecție, MPN, rubrica propusă, finisaj, utilizare, montaj detaliat, vopsire, conținut pachet și tot restul sursei: păstrate integral în anexa cu cele 6 foi originale'}.items()]
    annex=out/'Anexa-Altex-continut-integral-si-verificari.xlsx';append_annex(source,annex,issues,mapping)
    result=workbook(dest)['Creare produse']['rows']
    for record in records:
        row=result[record['row']]
        for c,v in record['values'].items():
            if v is not None and v!='':assert (Decimal(row[c])==Decimal(v) if c in numeric else row[c]==str(v)),(record['sku'],c)
        assert row['E']==next(r['L'] for r in products if r['A']==record['sku'])
    with ZipFile(template) as a,ZipFile(dest) as b:
        assert a.namelist()==b.namelist()
        changed=[n for n in a.namelist() if a.read(n)!=b.read(n)];assert changed==['xl/worksheets/sheet1.xml'],changed
        macrohash=hashlib.sha256(a.read('xl/vbaProject.bin')).hexdigest();assert hashlib.sha256(b.read('xl/vbaProject.bin')).hexdigest()==macrohash
        assert b.testzip() is None
        oldSheet=ET.fromstring(a.read('xl/worksheets/sheet1.xml'));newSheet=ET.fromstring(b.read('xl/worksheets/sheet1.xml'))
        assert ET.tostring(oldSheet.find('s:dataValidations',NS))==ET.tostring(newSheet.find('s:dataValidations',NS))
        for i in range(1,6):assert ET.tostring(oldSheet.find(f's:sheetData/s:row[@r="{i}"]',NS))==ET.tostring(newSheet.find(f's:sheetData/s:row[@r="{i}"]',NS))
    with ZipFile(source) as a,ZipFile(annex) as b:
        for n in a.namelist():
            if n not in ['xl/workbook.xml','xl/_rels/workbook.xml.rels','[Content_Types].xml']:assert a.read(n)==b.read(n),n
        assert b.testzip() is None
    audit={'source':Path(source).name,'template':Path(template).name,'products':len(records),'htmlDescriptionsPreserved':len(records),'imageReferencesPreserved':imagecount,'EANsPreservedAsText':24,'pricesVatStocksPreserved':24,'macroSHA256':macrohash,'onlyTemplatePartChanged':'xl/worksheets/sheet1.xml','validationRulesPreserved':len(newSheet.findall('s:dataValidations/s:dataValidation',NS)),'sourceSheetsPreservedInAnnex':list(src),'mandatoryMissingByColumn':dict(Counter(i[2] for i in issues if i[1]=='Obligatoriu')),'issues':[dict(zip(['sku','level','column','field','reason','sourceValue'],i)) for i in issues]}
    (out/'verificare-transfer.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in audit.items() if k!='issues'},ensure_ascii=False,indent=2))
    return audit

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--source',required=True);ap.add_argument('--template',required=True);ap.add_argument('--out',type=Path,default=ROOT/'out');a=ap.parse_args();migrate(a.source,a.template,a.out)
