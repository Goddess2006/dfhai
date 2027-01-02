"""Lista de cuvinte cheie pentru decoflairhub.ro. Date Semrush, baza RO, extrase la 2.01.2027."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
C="/categorii/"
# prioritate, pagina, rol, cuvant, volum, KD, pozitie decoflair.ro, competitori (pozitie), observatie
R=[
(1,"/","principal","profile decorative",880,22,"48","elegance-decor 1, nmcromania 5, fabricadeprofile 7",""),
(1,"/","secundar","profile decorative interior",1000,23,"39","elegance-decor 1, fabricadeprofile 4, nmcromania 5","Merită o pagină proprie „Interior”"),
(1,"/","secundar","profile decorative exterior",1300,15,"","fabricadeprofile 1, elegance-decor 2, nmcromania 4","Merită o pagină proprie „Exterior”"),
(1,C+"plinte/","principal","plinta duropolimer",2900,7,"","lumeatapetului 1, malldeco 2, xtdeco 5","Cel mai bun raport volum/dificultate"),
(1,C+"plinte/","secundar","plinta alba",1300,14,"","dedeman 1, bellacasa 2, leroymerlin 3",""),
(1,C+"plinte/","secundar","plinta polimer",1000,12,"","",""),
(1,C+"plinte/","secundar","plinte decorative",390,8,"","elegance-decor 3, fabricadeprofile 5",""),
(1,C+"cornise-decorative/","principal","cornisa tavan",1300,14,"","fabricadeprofile 1, nmcromania 2, elegance-decor 3",""),
(1,C+"cornise-decorative/","secundar","cornisa decorativa",320,17,"","fabricadeprofile 1, elegance-decor 4",""),
(1,C+"cornise-decorative/","secundar","cornise decorative",260,11,"","fabricadeprofile 1, nmcromania 5",""),
(1,C+"cornise-decorative/","secundar","baghete decorative",720,14,"","dedeman 1, fabricadeprofile 2, leroymerlin 4",""),
(1,C+"cornise-decorative/","secundar","bagheta polistiren",2900,16,"","nmcromania 4","Doar pentru gama din polistiren (Nomastyl)"),
(1,C+"chenare-de-perete/","principal","chenare decorative perete",260,6,"8","elegance-decor 1","Aveți și configurator de chenare, util ca argument pe pagină"),
(1,C+"chenare-de-perete/","secundar","bagheta decorativa perete",880,20,"34","nmcromania 3, fabricadeprofile 6",""),
(1,C+"chenare-de-perete/","secundar","baghete decorative perete",480,19,"","fabricadeprofile 2",""),
(1,C+"chenare-de-perete/","secundar","profil decorativ perete",320,10,"14","","Cerere în creștere spre final de an"),
(1,C+"chenare-de-perete/","secundar","brau decorativ perete",210,8,"","elegance-decor 1",""),
(1,C+"chenare-de-perete/","secundar","chenare decorative",210,7,"7","fabricadeprofile 1",""),
(1,C+"profile-pentru-banda-led/","principal","scafa tavan",1000,10,"","elegance-decor 1, fabricadeprofile 2 (pentru „scafe tavan”)","Google tratează la fel „scafe tavan”; nu cumulați volumele"),
(1,C+"profile-pentru-banda-led/","secundar","profil led tavan",480,7,"","elegance-decor 4",""),
(1,C+"profile-pentru-banda-led/","secundar","plinta led",480,12,"","","Produs distinct: merită subcategorie"),
(1,C+"profile-pentru-banda-led/","secundar","cornisa tavan led",320,8,"31","nmcromania 4",""),
(1,C+"profile-pentru-banda-led/","secundar","scafa led",260,10,"","",""),
(1,C+"profile-pentru-banda-led/","secundar","cornisa led",210,6,"","elegance-decor 1",""),
(1,C+"ancadramente-ferestre/","principal","ancadramente ferestre",1300,10,"32","nmcromania 1, fabricadeprofile 2","Vârf de cerere primăvara și la început de toamnă"),
(1,C+"ancadramente-ferestre/","secundar","ancadramente ferestre exterior",480,10,"30","fabricadeprofile 2, elegance-decor 3, nmcromania 4",""),
(1,C+"ancadramente-ferestre/","secundar","ancadrament fereastra",390,8,"","fabricadeprofile 1, nmcromania 4",""),
(1,C+"ancadramente-ferestre/","secundar","ancadramente exterior",170,8,"21","",""),
(1,C+"termosistem-decorativ/","principal","termosistem decorativ exterior",480,9,"27","fabricadeprofile 1, nmcromania 4",""),
(1,C+"termosistem-decorativ/","secundar","panouri decorative fatade exterior",1600,15,"41","fabricadeprofile 1",""),
(1,C+"termosistem-decorativ/","secundar","termosistem decorativ",210,8,"","fabricadeprofile 1",""),
(2,C+"placi-decorative/","principal","placi decorative exterior",1600,8,"43","dedeman 1, q-home 2, nmcromania 4","Doar 3 produse acum; intenție parțial spre cărămidă aparentă"),
(2,C+"coltare-bosaje/","principal","coltare decorative exterior",590,6,"","fabricadeprofile 1, nmcromania 6","Doar 2 produse acum"),
(2,C+"coltare-bosaje/","secundar","coltare polistiren",590,14,"23","fabricadeprofile 3",""),
(2,C+"solbancuri/","principal","solbanc",720,10,"","dedeman 1, fabricadeprofile 2, nmcromania 4",""),
(2,C+"cornise-de-fatada/","principal","cornise decorative exterior",70,6,"","fabricadeprofile 1","Volum mic, intenție foarte precisă"),
(2,C+"cornise-de-fatada/","secundar","profile decorative fatada",140,7,"60","elegance-decor 1",""),
(2,C+"cornise-de-fatada/","secundar","cornisa exterior",110,24,"","",""),
(2,C+"brauri-de-fatada/","principal","brau decorativ exterior",90,3,"","fabricadeprofile 1","Cea mai mică dificultate din listă"),
(2,C+"brauri-de-fatada/","secundar","elemente decorative fatada",210,7,"54","elegance-decor 2",""),
(2,C+"panouri-de-perete/","principal","panouri decorative perete",590,20,"","xtdeco 1, vbndekor 2, hornbach 3",""),
(2,C+"panouri-de-perete/","secundar","panouri decorative 3d",480,17,"44","",""),
(2,C+"panouri-de-perete/","secundar","panouri 3d perete",260,10,"","",""),
(2,C+"rozete-de-tavan/","principal","rozeta tavan",210,9,"","","Cerere în creștere spre final de an"),
(2,C+"rozete-de-tavan/","secundar","rozeta polistiren",320,14,"","elegance-decor 4 (pentru „rozete polistiren”)","Numai pentru modelele din polistiren"),
(2,C+"plinte-flexibile/","principal","plinta flexibila",390,9,"","edil-italy 1, nmcromania 3","Un singur produs în categorie"),
(2,C+"plinte-finisate/","principal","plinta neagra",260,9,"","","FT2 BLACK; se poate uni cu „Profile negre”"),
(2,C+"coloane/","principal","coloane decorative",140,8,"36","nmcromania 3",""),
(2,C+"capace-gard/","principal","capace gard",1000,14,"","","Un singur produs"),
(2,C+"capace-gard/","secundar","capace gard polistiren",140,7,"6","nmcromania 1","Intenție mai precisă; confirmați materialul DFST108"),
(3,"/blog/ (articol)","principal","montaj plinta duropolimer",110,10,"","","Articol de scris, cu link spre Plinte"),
(3,"/blog/ (articol)","principal","modele ancadramente ferestre",110,7,"9","","Aveți articol, dar textul e dublat pe decoflair.ro"),
(3,"/blog/ (articol)","principal","fatade case moderne",170,10,"21","","Doar informare"),
(3,"/blog/ (articol)","principal","boiserie",140,27,"","","CPC mare (1,18 $): public cu buget, temă pentru chenare"),
(3,C+"chei-de-bolta/","principal","cheie de bolta",140,12,"30","","Parte din căutări sunt despre arhitectură"),
]
T=[("/","Profile decorative interior și exterior | Deco&Flair Hub","Plinte, cornișe, chenare de perete și ancadramente pentru casa ta. Vezi dimensiuni și prețuri și cere consultanță pentru proiect."),
(C+"plinte/","Plinte din duropolimer, albe și decorative | Deco&Flair Hub","Plinte din duropolimer în mai multe înălțimi, gata de vopsit. Compară dimensiuni și prețuri și alege modelul potrivit."),
(C+"cornise-decorative/","Cornișe de tavan decorative | Deco&Flair Hub","Cornișe de tavan clasice și moderne. Filtrează după dimensiune și compară prețurile."),
(C+"chenare-de-perete/","Chenare decorative perete | Deco&Flair Hub","Baghete și profile pentru chenare de perete. Desenează compoziția în configurator și află necesarul."),
(C+"profile-pentru-banda-led/","Scafe de tavan și cornișe LED | Deco&Flair Hub","Scafe de tavan, cornișe și plinte pentru bandă LED și lumină indirectă. Vezi dimensiuni și prețuri."),
(C+"ancadramente-ferestre/","Ancadramente ferestre exterior | Deco&Flair Hub","Ancadramente pentru ferestre exterioare în mai multe lățimi. Alege profilul potrivit fațadei tale."),
(C+"termosistem-decorativ/","Termosistem decorativ exterior | Deco&Flair Hub","Termosistem decorativ cu relief pentru fațade. Vezi modelele și cere ofertă pentru proiect."),
(C+"coltare-bosaje/","Colțare decorative exterior și bosaje | Deco&Flair Hub","Colțare decorative și bosaje pentru fațadă. Vezi modelele și dimensiunile disponibile."),
(C+"solbancuri/","Solbanc decorativ exterior | Deco&Flair Hub","Solbancuri decorative pentru ferestre, asortate cu ancadramentele. Compară profilele și dimensiunile."),
(C+"panouri-de-perete/","Panouri decorative perete 3D | Deco&Flair Hub","Panouri decorative 3D pentru perete, cu dimensiuni și prețuri afișate."),
(C+"rozete-de-tavan/","Rozete de tavan decorative | Deco&Flair Hub","Rozete de tavan în mai multe diametre, pentru camere clasice și moderne. Compară modele și prețuri.")]
X=[("adeziv polistiren",6600,20,"Foarte general: căutare legată mai ales de termoizolație, nu de profile"),("plinta parchet",5400,14,"Dominat de plinte pentru parchet, nepotrivit ca țintă principală"),
("lambriu",5400,21,"Primele rezultate pentru „lambriu perete”: PVC și lemn. Hub are 2 produse"),("panouri decorative exterior",4400,15,"Rezultate amestecate: cărămidă aparentă, panouri 3D"),
("profil banda led",2900,12,"Primele rezultate: magazine de iluminat și profile pentru benzi. Folosiți „scafa tavan”, „profil led tavan”"),("polistiren decorativ exterior",2400,7,"Semrush a găsit doar 2 rezultate; semnal prea slab"),
("perete decorativ",2900,22,"Rezultatele pentru varianta cu „living” sunt decorațiuni de perete și idei"),("plinta mdf",1300,13,"Alt material"),("nmc romania",1300,26,"Căutare de marcă"),
("capac stalp gard",1000,8,"Rezultate: capace pentru stâlpi metalici"),("glaf exterior",720,9,"Rezultate: glafuri din aluminiu și PVC"),("coltar perete",320,10,"Amestec cu profile metalice de gips-carton"),
("cornisa perdea",320,5,"Potrivit doar dacă adăugați mascări de galerie; competitorul fabricadeprofile e pe 1"),("profil soclu",170,5,"Rezultate: profile din aluminiu pentru termosistem"),
("chenare perete",0,None,"Fără volum; folosiți „chenare decorative perete”"),("profile decorative usi",0,None,"Fără volum în Semrush"),("solbancuri",30,0,"Folosiți singularul „solbanc” în titlu"),("solbanc polistiren",10,0,"Volum neglijabil"),
("arstyl / wallstyl",20,0,"10 și 20 căutări: rămân pe fișele de produs, nu ca țintă de categorie")]
S=[("În Google","Semrush nu are nicio poziție pentru decoflairhub.ro, iar o căutare site: nu a returnat pagini. Confirmarea sigură se face în Google Search Console."),
("Adrese","Toate cele 442 de adrese din sitemap răspund 200. Nu există noindex, iar robots.txt permite accesul."),
("Blocaj: același HTML","Toate cele 442 de pagini trimit același HTML și titlu. Titlul, H1 și produsele apar doar după JavaScript. De rezolvat: HTML propriu, generat pe server, pentru fiecare pagină."),
("Blocaj: linkuri cu #","Meniul și produsele folosesc linkuri ca #categorie/Plinte. Google nu le tratează ca pagini separate. De înlocuit cu /categorii/plinte/ și /produse/dffb2/."),
("Blocaj: previzualizare","Paginile afișează „Previzualizare privată · Comenzi simulate”. De scos înainte de indexare."),
("Blocaj: blog dublat","Secvențe de 6 cuvinte de pe Hub regăsite pe decoflair.ro: chenare 93%, ancadramente 82%, cornișe exterior 64%. De rescris sau de ales un singur domeniu, cu canonical."),
("Lipsesc","Canonical și date structurate (Product, BreadcrumbList) pe paginile verificate; categoriile nu au text de prezentare."),
("Concurență internă","decoflair.ro și nmcromania.ro apar deja pe multe dintre aceste cuvinte. Decideți ce domeniu țintește fiecare categorie.")]
wb=Workbook()
def foaie(ws,t,h,rows,w):
    ws.title=t; ws.append(h)
    for r in rows: ws.append(list(r))
    for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="3A2F2C")
    for row in ws.iter_rows():
        for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    for i,x in enumerate(w,1): ws.column_dimensions[get_column_letter(i)].width=x
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
foaie(wb.active,"Cuvinte cheie",["Prioritate","Pagina Hub","Rol","Cuvânt cheie","Căutări/lună (RO)","Dificultate (KD)","Poziție decoflair.ro","Competitori (poziție)","Observații"],[(a,b,c,d,e,f,int(g) if g else "–",h or "neverificat",i) for a,b,c,d,e,f,g,h,i in R],[11,34,12,34,13,13,13,44,48])
ws=wb["Cuvinte cheie"]
for r in ws.iter_rows(min_row=2):
    r[0].fill=PatternFill("solid",fgColor={1:"CFE3CF",2:"F6E7C1",3:"E6E6E6"}[r[0].value])
    if r[2].value=="principal": r[3].font=Font(bold=True)
foaie(wb.create_sheet(),"Titluri propuse",["Pagina","Titlu SEO","Meta descriere"],T,[34,60,90])
foaie(wb.create_sheet(),"De evitat",["Cuvânt","Căutări/lună","KD","De ce"],X,[32,14,8,80])
foaie(wb.create_sheet(),"Indexare Hub",["Verificare","Rezultat"],S,[26,120])
K=[r[3] for r in R]; assert len(K)==len(set(K)); assert all(len(t[1])<=60 and len(t[2])<=155 for t in T),[(t[0],len(t[1]),len(t[2])) for t in T]
wb.save(Path(__file__).parent/"cuvinte-cheie-decoflairhub.xlsx"); print(len(R),{p:sum(r[0]==p for r in R) for p in(1,2,3)},sum(r[2]=="principal" for r in R))
