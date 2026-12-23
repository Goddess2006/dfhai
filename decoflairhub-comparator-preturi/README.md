# Comparator de preț decoflairhub vs Dedeman (exterior + interior)

Pentru profilele din selecția noastră (listate DA): prețul decoflair.ro lângă produsul cel mai asemănător de la Dedeman, diferența pe metru liniar, verdictul și prețul la care trebuie coborât.

- `comparator-preturi.xlsx`: foaia Rezumat + o foaie pe gamă (EXT Ancadramente, EXT Cornișe, EXT Solbancuri, EXT Colțare, INT Cornișe, INT Scafe și LED, INT Plinte, INT Brâuri).
- `html/index.html`: aceeași comparație cu poze, publicată ca artefact Claude.
- Refacere: `python3 build.py`, după comparatoarele din `../decoflairhub-selectie-exterior` și `../decoflairhub-selectie-interior`.

## Aplicația comună (publică)

`aplicatie_comuna.py` unește aplicațiile de listare de exterior și de interior într-o singură aplicație (listare + comparator), fără date interne: vânzări, marje, prețuri partener, note private-label. Artefact: https://claude.ai/artifact/VrYEqLznCFuHDQ6uC7p7AV.

Pagina aplicației comune e `aplicatie-comuna/index.html`; scriptul o copiază lângă data.json.

## Propunerea de listare pentru dev (11.12.2026)

`propunere-listare/` conține fișierele de import date mai departe către dev, cu documentul „Propunere de listare decoflairhub.ro” (https://claude.ai/artifact/CnMNJ1s9WSw1vx9E2ChGPD):
- `listare-decoflairhub.xlsx` (foaia Toate + o foaie pe categoria de pe site) și `listare-decoflairhub.csv`: 271 de produse, 291 de rânduri.
- `export_dev.py`: refacere din CSV-ul descărcat din aplicația comună (`python3 export_dev.py listare-decoflairhub-DF.csv propunere-listare`). Adaugă `categorie_site`, căi complete la imagini și scoate coloanele de comparație cu Dedeman.


## Poze noel-marquet.net (12.12.2026)
În aplicația comună și în `propunere-listare/` pozele produselor Noël & Marquet vin de pe noel-marquet.net (potrivire după EAN sau cod, vezi `../noel-marquet/README.md`). Listarea are coloanele `sursa_imagini`, `imagini_url` (URL-uri la sursă, 1600×1600) și `imagini_locale`; `imagini_decoflair` a ieșit. `aplicatie_comuna.py` numără acum singur pachetele de poze ale exteriorului.

## Descrieri SEO în aplicația comună

`seo/genereaza.py` scrie pentru fiecare produs un nume (H1), un titlu SEO cu dimensiuni, o meta descriere, un slug, o descriere lungă (problemă rezolvată, atmosferă, date tehnice, cantități, montaj, FAQ), JSON-LD și legături interne către profile, adezivi și scule. Detaliile sunt în `seo/README.md`. `aplicatie_comuna.py` leagă fiecare variantă de fișa ei, după slug și apoi după cod, și pune `seo.json` lângă aplicație. În aplicație, vizualizarea **Descrieri SEO** are bifa pentru prefixul DF și exportul la alegere (CSV, JSON sau HTML; ce produse; ce coloane). Acoperire: 742 din cele 765 de produse ale aplicației.

## Vânzări și vedete (14.12.2026)
A patra vedere a aplicației comune, `#vanzari`. Are patru tab-uri:
- **Top pe categorii**: după valoare sau cantitate, pe 2025, 2026 la zi sau ambii ani.
- **Best-sellere de listat**: cod nou cu DF și nume nou luat din H1-ul SEO; se trimit în listare cu bifă, cod și notă.
- **Vedete de preț**: preț propus = Dedeman ±%, sau preț mediu de distribuție × 1,21 + %, plafonat la o reducere maximă și la cel puțin 2× costul; „→ Preia” pune prețul în listare.
- **ADRo în lanțuri și eMAG**: H/HN = Hornbach, BD = Brico Dépôt, AD = eMAG, legate de codul NMC. XXX este marcajul intern „se vinde puțin”: intră la codul de bază, cu etichetă. BG-LX = baghete Dynamic, vândute doar la bax; SELIT = izolație sub parchet, nu e pe site.

Din fiecare rând se poate deschide fișa (care are și un bloc de vânzări), comparatorul sau descrierea SEO.

Vânzările NU intră în aplicația publicată și nici în git:
- Aplicația publicată și HTML-ul complet citesc fișierul .xlsx în browser și îl țin doar în localStorage.
- Versiunea privată se generează cu `python3 vanzari.py <xlsx>` (scrie `date-interne/vanzari.json`), apoi `python3 aplicatie_completa.py --intern date-interne/vanzari.json <dir_app> [alegeri.json]`, care produce `decoflairhub-listare-completa-INTERN.html`.
- Ambele, `date-interne/` și `*INTERN*.html`, sunt ignorate de git. Fișierul INTERN conține costuri și numele lanțurilor: nu se trimite în afara firmei.

## Niveluri de preț pe dimensiuni (15.12.2026)
A cincea vedere a aplicației comune, `#niveluri`, pentru prețurile de exterior de pe decoflairhub.ro.

Cum se calculează:
- Produsele fiecărei categorii sunt ordonate după gabarit (lățime × adâncime × lungime).
- Apoi sunt împărțite optim în cel mult N niveluri cu același preț. Implicit: ancadramente 3, solbancuri 3, cornișe 2; la celelalte categorii, numărul recomandat, cel mult 3.
- Prețul de nivel e mediana referinței, rotunjită la …9,90 / …4,90. Nivelurile sunt crescătoare, la cel puțin +5% unul față de altul.
- Referința poate fi prețul de pe site, ținta din comparator sau prețul ales.
- Excepțiile (preț de peste 1,8× față de curba preț–gabarit, de exemplu Domostyl NA) rămân în afara grilei.

Codurile noi fără dimensiuni se completează în coloana „Gabarit”.

Best-of și colecția specială (15.12):
- Pe decoflairhub.ro listăm tot ce se vinde, adică cel puțin 10 buc. în 2 ani (propriu + lanțuri + eMAG; pragul se poate schimba), la prețul nivelului.
- Restul intră în colecția specială, în aceleași niveluri, cu preț special: −25%, editabil pe nivel.
- Pragurile se calculează din best-of. Dacă o categorie are mai puțin de 6 best-of, se calculează din toată categoria.
- Fără vânzări încărcate, toate produsele sunt tratate ca best-of.

Din vedere, prețurile trec în listare cu `l=true` și nota „Nivel N” (plus „Colecția specială”). Exportul listării are coloana `colectie`.

Variantele de 1,25 m de exterior nu se mai listează: nu apar în exportul listării, în statistici și în niveluri.

Excelul se face cu `niveluri_pret_xlsx.py`, din JSON-ul scos din pagină (nCalc/nRows). Conține vânzări, deci se scrie în `date-interne/` (ignorat de git).

## Selecție exterior și listare interior (15.12.2026)
Două vederi noi în aplicația comună, cu paleta și categoriile site-ului nou al lui Codex (`decoflairhub-demo/store.css`, `CATEGORY_LABELS`).

Ele se deschid din header sau din adresă:
- `#selectie-exterior`
- `#listare-interior`

**O singură clasă de prețuri.** Funcția `price(it)` dă același preț în toate vederile (listare, comparator, vânzări, niveluri, selecție, export CSV/Excel):
- Exterior: prețul nivelului pentru best-of, prețul special pentru colecția specială. Un preț ales anterior care diferă e înlocuit și marcat cu o notă.
- Interior: prețul de listă de pe decoflair.ro, nemodificat, din cauza conflictului de interese cu lanțurile. Se poate da doar discount (`d`, %, maximum `dmax`, implicit 20). Sugestia vine din Dedeman, același cod, sau din ținta comparatorului, în pași de 5%. Vedetele au implicit 10%, colecția specială `dspec`.

**Statusuri:** Best seller, Vedetă, Best-of (se vinde), Colecția specială, În gamă, Nou pe site, Scos din listă.

**Implicit se listează tot.** Bifa scoate produsul din listă (`l=false`). Grupurile au butoane „toate în listă” și „scoate filtrate”.

**Grila publică.** Fără vânzări, grila de niveluri, best sellerele și vedetele vin din `date-interne/niveluri-grila.json`, inclus de `aplicatie_comuna.py` în `data.json.grila`. Grila conține doar prețuri și coduri de status, fără volume. Astfel, versiunea publică dă aceleași prețuri ca versiunea INTERN: 0 diferențe pe 776 de rânduri.

**Excelul** se face cu `selectie_finala_xlsx.py`, din JSON-ul scos din pagină cu `hRowsX('ext')`, `hRowsX('int')` și `nCalc`. Are trei sheet-uri:
- Selecție exterior: preț țintă, preț actual, Dedeman același cod sau cel mai similar, media ADRo în lanțuri, vândut 2 ani, coloană „În listă” DA/NU;
- Listare interior: preț de listă, discount editabil, preț promo prin formulă;
- Niveluri de preț.

Excelul se scrie în `date-interne/selectie-finala-decoflairhub-INTERN.xlsx`, care este ignorat de git.

## Previzualizare pe structura decoflairhub.ro (15.12.2026)
`previzualizare/genereaza.py <comuna-construita> <iesire>` scrie un site separat cu toate codurile, așezat pe structura și culorile demo-ului Codex: rădăcinile Interior / Exterior / Riflaje / Adezivi, categoriile din `CATEGORY_LABELS` și `store.css`.

Fiecare produs are:
- cod nou;
- descriere SEO și FAQ cu codurile noi;
- preț unic (`price`) și status;
- variante (fără 1,25 m la exterior);
- poze sau, unde lipsesc, schița secțiunii.

Generatorul nu modifică demo-ul și nici aplicația comună. Extrage datele cu `dump.js` (Chromium) din aplicația construită, fără vânzări, și publică într-un artifact privat.

### Site complet

`previzualizare/site_complet.py <comuna> <iesire> --poze-noi <dir>` folosește build-ul demo-ului pentru homepage, categorii, configuratoare, ghiduri, servicii și catalog. Pentru o construcție fără descărcări de imagini, generează aplicațiile Exterior și Interior cu `tools/aplicatie_listare.py <iesire> --hub` din fiecare proiect. Unește-le cu `aplicatie_comuna.py <dir_exterior> <dir_interior> <dir_comun>`. Generatorul de site folosește pozele locale dacă aplicația nu conține pachetele de imagini.

Scriptul înlocuiește în modulul importat doar trei funcții:
- `products`: codurile listate, cu prețul din aplicație și pozele după cod. Din cele 765 de repere sursă, linia XPS verde (10 coduri) este exclusă;
- `category_pages`: grila fiecărei categorii, cu status;
- `product_page`: fișa în stilul demo-ului, cu SEO, FAQ, variante și Offer dacă există preț.

Căutarea din catalog acceptă codurile noi și codurile vechi. Când `date-interne/niveluri-grila.json` este disponibil la construirea aplicației comune, prețurile de nivel vin din grila salvată. În lipsa ei, site-ul folosește calculul implicit din aplicația comună. Reperele fără preț apar cu „Preț la cerere”.

`impacheteaza.py <dist> <iesire>` face varianta pentru artifact:
- paginile sunt în `pagini/N.json`;
- imaginile sunt în pachete `img/N.json`, încărcate pe măsură ce derulezi;
- `runtime.js` este adaptat după `offline-demo.js`.

Poze găsite pentru codurile fără fotografie:
- 13 coduri pe nmcromania.ro, în `previzualizare/poze-noi/`, cu sursele în `surse.csv`;
- 9 coduri `E` de pe paginile Dedeman, păstrate doar local.

Restul de 157 de coduri nu au poze publice: apar cu o planșă cu codul și gabaritul.

## Aplicația completă într-un singur fișier (WhatsApp)

`aplicatie_completa.py <iesirea aplicatie_comuna.py> [alegeri.json]` pune toată aplicația comună într-un singur HTML, `decoflairhub-listare-completa.html` (~22 MB, nu se comite). Conține pozele (max. 420 px), listarea da/nu, clasele, prețurile, comparatorul cu Dedeman, descrierile SEO și toate exporturile. Merge fără internet și fără cont, iar alegerile fiecăruia rămân în browserul lui. `alegeri.json` aduce alegerile din aplicația publicată (colecția `alegeri`) ca punct de pornire. Fișierele (data.json, seo.json, pachetele de poze) stau în pagină, iar `fetch` le citește de acolo.

## Centralizatorul de matrițe (17.12.2026)
`matrite/importa.py <Centralizator_matrite.xlsx>` citește foile „Matrite” și „MAGAOAIE” (desenele secțiunilor, inclusiv cele puse direct în celulă, și dimensiunile H × G, L) și scrie `matrite/sectiuni.json`. Costurile din foaia „Costuri” merg în `date-interne/costuri-matrite.json` (ignorat de git).
- `aplicatie_comuna.py` completează dimensiunile și pune secțiunea ca poză acolo unde produsul de exterior nu are dimensiuni sau poze. Pozele stau în pachetul `img/p<N>.json`, după celelalte pachete. Codurile din centralizator care lipsesc din aplicație (fără codurile lanțurilor) intră ca poziții noi, cu statusul „Nou pe site”.
- Prețul codurilor care au primit dimensiuni vine din grila pe dimensiuni (Niveluri). Codurile vechi fără vânzări primesc prețul colecției speciale; pozițiile noi primesc prețul nivelului.
- `seo/genereaza.py` ia dimensiunile din centralizator când numele și fișele nu le au. `decizie-listare/genereaza.py` folosește costurile din centralizator pentru codurile fără cost.
- Listare → „+ Poziție nouă”: cod, zonă, categorie, dimensiuni, preț opțional. Fără preț, la exterior prețul vine din dimensiuni. Pozițiile se salvează în cont (colecția `pozitii-noi`) și în browser, apar în toate foile aplicației și în CSV, și se pot șterge din rândul lor.
- Foaia „Listare manuală” (`#listare-manuala`) conține doar produsele alese de mână: bifate în Listare și trimise cu „→ Listare manuală”, adăugate după cod sau create cu „+ Poziție nouă”. Pentru fiecare rând se alege categoria de pe site-ul nou, individual sau în bloc cu „Mută”. Există categoria nouă „Profile pentru soclu”.
  - Codul decoflairhub.ro se schimbă după categorie: DF + prefixul categoriei + cifrele codului NMC (NA177 în Profile pentru soclu devine DFSC177, NA108 în Solbancuri devine DFS108). Prefixe: A, S, C, SC, CL, CB.
  - Codul se poate rescrie de mână în căsuța lui; căsuța golită revine la codul automat. Codul NMC rămâne neschimbat, iar pe el se dă comanda la furnizor și în producție.
  - Denumirea și prețul se pot edita. Secțiunea și dimensiunile vin din centralizatorul de matrițe.
  - Datele se salvează în colecția `listare-manuala`. CSV-ul are coloanele `cod_decoflairhub` și `cod_nmc_productie`, plus categoria inițială și marcajele de mutare și de cod rescris.
- Listare manuală → „Salvează în Decizie finală” trimite toate rândurile în foaia **Decizie finală decoflairhub.ro** (`#decizie-finala`, colecția `decizie-finala`). Produsele noi se adaugă, cele existente se actualizează.
  - Decizia finală e împărțită pe zone: Exterior, Interior, Altele (adezivi, accesorii, kituri). Are filtre pe zonă și categorie, căutare și o listă cu categoriile fiecărei zone.
  - Produsele se pot adăuga direct din catalog, după cod, sau ca produs nou. Categoria se poate schimba pe rând sau în bloc, inclusiv între interior și exterior.
  - La exterior, prețul vine din grila pe dimensiuni a categoriei alese (`CAT_FAM` → `gridPrice`). Aceeași regulă se aplică și în Listare manuală.
  - Fiecare rând are „SEO și transformare”: cod NMC → cod decoflairhub.ro, categorie inițială → categorie nouă, apoi H1, titlu, meta, slug și descriere. La categoria inițială se folosesc textele din `seo.json`, cu codul din decizie. La categorie nouă, titlul și descrierea se refac automat din textele pe categorie (`CT`), iar specificațiile și întrebările se păstrează.
  - „Printează / PDF” are bife pentru produse (bifate, filtrate sau toate), zone și coloane. PDF-ul se generează în browser, fără bibliotecă: A4 culcat, paginile ca imagini JPEG.
- Categorii noi la exterior: „Profile pentru soclu” (prefix SC) și „Cornișe LED fațadă” (prefix CLD; în Semrush RO, „cornisa led” are 210 căutări pe lună, „cornisa iluminat” niciuna).
- Descrieri SEO: filtru pe categorie (efectivă: Decizie finală → Listare manuală → catalog), cu „Pagina categoriei” (H1, titlu, meta, slug, text și lista produselor; texte dedicate în `CPAGE` pentru Cornișe LED fațadă și Profile pentru soclu). Produsele mutate în altă categorie arată textele refăcute deasupra textului inițial, iar exportul folosește textele refăcute.
- Fișierul INTERN primește prin `DECIZIE_SEED=date-interne/listare-din-cont.json` (gitignorat) Listare manuală, pozițiile noi și Decizie finală, citite din cont. În browser se adaugă doar ce lipsește, o singură dată pe versiune, deci ce ștergi nu revine. Fișierul se reface din colecțiile `listare-manuala` și `pozitii-noi`.
- **Căutare globală după cod** (antet, în toate sheet-urile): arată starea produsului în Listare / Listare manuală / Decizie finală / imagini / SEO; butoane Listez–Nu listez, → Listare manuală, → Decizie finală, Mută LM ↔ Decizie (preia categoria, codul nou, denumirea, prețul, nota), Scoate, Deschide în orice sheet cu rândul evidențiat.
- **Imagini încărcate per produs** (fișa produsului, „Încarcă imagini”, cu drag & drop): principală / secundară / secțiune, redimensionate în browser (JPEG 1600 px, secțiune PNG 1400 px). În aplicația din cont: capability `assets` + colecția db `imagini` {id,k,tip,aid,src,n,t}; în fișierul INTERN: IndexedDB `dfh-imagini` (doar în acel browser). Intră automat în `it.img` (principala prima, secțiunea înaintea celor originale) → Listare, LM, Decizie finală, PDF.
- **Feed dinamic**: `onSnapshot` pe listare-manuala, decizie-finala, pozitii-noi, alegeri, stare, imagini; modificările altcuiva apar singure, editările locale din ultimele 8 s nu sunt suprascrise, randarea așteaptă cât e un câmp în editare. Salvarea rămâne automată (`persist` → `flush`).
- **Domenii** (buton în antet; `stare/setari.dom`): domeniul de listare (implicit decoflairhub.ro, folosit și ca bază URL în Descrieri SEO) și sursele de date (decoflair.ro, nmcromania.ro). Fișa fiecărui produs are „Sursa datelor” (domeniu + URL, `sd`/`su` în alegeri) și linkuri de căutare pe surse; CSV-ul Deciziei finale are coloanele preluat_de_pe, url_sursa, url_pe_site_listare, imagini_incarcate.
- **Poze din surse** pentru produsele fără nicio imagine: `poze_surse.py <comuna>/data.json` caută codul în sitemap-urile de produse decoflair.ro și nmcromania.ro (pagini publice cu poze și titluri), descarcă pozele micșorate în `poze-surse/<COD>/` (+ `surse.csv`, `negasite.txt`) și preia pozele deja luate de pe nmcromania.ro din `previzualizare/poze-noi` (fără imaginile generice de categorie). `aplicatie_comuna.py` le pune în pachetul matrițelor (`SURSE/...`). La 18.12.2026: A142–A145 și NCO5 au primit poze; 49 de coduri nu sunt publicate pe niciuna dintre surse (ST109–ST124, linia XPS NAE/NSE/NCE, NC201–NC204, NCB105/106/118/119 etc.) → se încarcă manual din fișa produsului.
- **Colecția decoflairhub** (sheet nou, `#colectie`; `colectie/genereaza.py` → `<comuna>/colectie.json`, elementele de formă ale secțiunilor în `colectie/elemente.json`): vedetele cu stoc la fabrică, alese din Decizia finală — 6 ancadramente + NA147 (impus de voi ca vedetă, `FIX` în genereaza.py), 4 solbancuri, 2 cornișe, colțarul și cheia de boltă NCB119 (15 profile). Reguli de ambient verificate live: fiecare ancadrament are ≥2 solbancuri și ≥1 cornișă potrivite, fiecare solbanc ≥2 ancadramente; solbanc cu înălțimea feței între lățimea ancadramentului și min(1,6×, +70 mm), care iese cu 15–75 mm mai mult; cornișă 1,2–2,2× lățimea; cel puțin un element comun (rotund / scoție / S / linii). Codurile DF deja stabilite în Decizia finală / Listarea manuală NU se schimbă (ex. NA236 rămâne DFA236, NA211 rămâne DFA211); redenumirea e doar pentru produsele fără cod stabilit. Redenumirea include și profilele cerute de voi (`FORTE` în genereaza.py), cunoscute de achizitorii din lanțuri: NA102 → DFA301, NA187 → DFA302 (aproape identic cu NA107: aceeași secțiune în S, 120 × 45 în loc de 120 × 40; NA107 rămâne rezervă) și NS111 → DFS301; restul s-au renumerotat după ele. Fiecare redenumit primește și o denumire de model fără codul NMC (ex. „Ancadrament fereastră Siena DFA301”), editabilă și scrisă în Decizia finală la „Aplică”. Plus redenumirea în seria 300 (DFA301–304, DFS301–303, DFC301–302) a profilelor de bază vândute în lanțuri, ordonate după valoarea vânzărilor (decoflair + lanțuri), câte o secțiune o singură dată. Alegerile se salvează în db `colectie/selectie`; „Aplică în Decizie finală” scrie codurile noi acolo. Cifrele de vânzări rămân în `date-interne/colectie-intern.json`.
- **Cross-selling** (sheet nou, `#cross-selling`): strategia (pagina produsului „Completează fereastra”, coș „Pentru montaj ai nevoie de”, varianta mai amplă, ambientele colecției, e-mail după comandă, script de telefon, fără schimbări de preț, KPI) și recomandarea directă la fiecare produs din Decizia finală, calculată live, doar din produse listate: ancadrament → 2 solbancuri + cornișă + cheie (regulile colecției; fără desen: după dimensiuni; altfel „cea mai apropiată ca mărime”), solbanc/cornișă → ancadramentele potrivite, pilaștri → bază + capitel, soclu ↔ termosistem, colțare ↔ brâuri; montaj (ADRO-FIX, ADRO-QUARTZ, cutie 45°, kit bicomponent la coloane/termosistem); upsell în același stil; set pentru o fereastră 120 × 140. Recomandări manuale în db `cross-selling/manual`; export CSV. Fără date de coș încă: de calibrat când avem exportul comenzilor.
- **Colecția, varianta finală (Claude Code)**: NA107 listat cu cod propriu DFA307. Prețurile colecției: vedetele sub cel mai mic preț comparabil din piață (X,90); redenumitele vândute la Dedeman sub același cod (NA102, NA121, NA107, NS111, NS118) exact la prețul Dedeman; celelalte redenumite (asemănătoare cu Hornbach / Brico Dépôt) la cel mai bun preț comparabil din piață, fără prețul Hornbach. Comparabil = același cod la Dedeman, profil Dedeman cu formă ≥ 70% și dimensiuni ≥ 75%, profil Freshouse verificat pe desen (`colectie/forme-concurenta.json`), altfel doar dimensiuni (marcat). Fabrica de Profile nu intră; paginile Freshouse protejate anti-robot nu se ocolesc. Decizia finală arată la fiecare produs similaritățile din piață, cross-sellingul și regula de preț (și în CSV); descrierile SEO primesc „Se potrivește cu” + „Pentru montaj”.
- **Colecția: comparator de preț pe praguri și denumiri** (sheet Colecția decoflairhub): la fiecare produs, pragul stabilit în Niveluri de preț (grilă + colecție specială), comparabilele din piață, unde ne situăm (%) și dropdown de alegere a prețului (scris direct în Decizia finală). Denumiri de colecție în 5 variante (actuală, familii pe formă, stilul fațadei, familie + stil — recomandat, descriptiv după formă), cu bifă „Rămâne” și „Salvează preferințele”. Familiile se fac pe forma secțiunii (scoție, S / ogee, rotund, trepte), din `colectie/elemente.json` + `colectie/elemente-redenumite.json` (acestea din urmă nu intră în alegerea vedetelor). Butonul „Mută selecția în Listarea finală decoflairhub.ro” scrie vedetele și redenumitele (coduri, denumiri, prețuri) în Decizia finală.
- **Coduri REMA → DFMA**: REMA16 devine DFMA16 (fără „RE”). Codurile MA (același profil, fără rășină, nelistate în Decizia finală) devin DFMA16S, ca să nu se dubleze. Regula e aceeași în `aplicatie-comuna/index.html` (auto), `decoflairhub-selectie-exterior/tools/aplicatie_listare.py` (cod_nou) și `seo/genereaza.py`.
- **Colecția, Redenumire**: fiecare rând (inclusiv rezervele) are „Mută în selecție” (intră la vedetele colecției, pe rolul după familie; „Scoate din selecție” îl scoate). Mai multe vedete decât ținta nu mai apar ca problemă, doar mai puține. La finalul sheet-ului: „Mută selecția în Decizia finală decoflairhub.ro” (vedete, coduri și denumiri noi, prețuri alese).
- **Montaj, peste tot (cross-selling și SEO)**: ADRo-Fix (lipirea pe fațadă), ADRo-Kit A+B (îmbinare) și ADRo-Quartz (rosturi, finisare) se recomandă la TOATE profilele exterior (inclusiv XPS); barele tăiate primesc și cutia de tăiere și fierăstrăul. Fierăstrăul are lama de 55 cm: codul pe site e FIERASTRAU 55CM (NMC rămâne FIERASTRAU 60CM), aceeași regulă în `auto` (JS), `cod_nou` și `seo/genereaza.py`.
- **Decizia finală: colecțiile** — sus, rezumat cu câte produse are fiecare colecție (Colecția decoflairhub = vedete, Selectate din lanțuri = redenumite, Colecțiile Verona / Toscana / Siena / Milano pe familii de formă) și buton spre prețuri; rândurile redenumite arată „Selectat din lanțuri · codul DF anterior”. Jos, denumirile colecțiilor cu produsele exacte, preț editabil (intră în Decizia finală), „Alocă alt produs din Decizia finală” și „Scoate din colecție” (alocările în `st.col.alloc`, db colectie/selectie). Sub ele, sheet-ul Cross-selling (tabul Cross-selling duce acolo), cu „Exportă pentru developer (HTML complet)”: pagină de sine stătătoare cu strategia și recomandările pe produs, imaginile incluse, fără prețuri sau date interne.
- **Asocieri ERP (Asocieri-DFH.xlsx, șablonul Codex)**: `asocieri/extrage.js` scoate din aplicație (funcția `asocData`) cross-sellingul și colecțiile; `asocieri/completeaza.py` completează foaia Asocieri după Ghid: model doar din Catalog (după referința NMC, apoi codul ERP), tip din TipuriDFH, mesaj doar la materialele de montaj obligatorii (ADRO-FIX, ADRo-Kit A+B, ADRO-QUARTZ), inversul doar unde există în recomandări, fără dubluri, exemplele existente neatinse. Tipuri noi adăugate la finalul TipuriDFH: Unealtă de montaj, Variantă mai amplă, Aceeași colecție. Modelele care lipsesc din Catalog (seria 300) merg în foaia „De verificat”. Prima rulare: 781 rânduri, toate „OK”; 237 de verificat. Fișierul xlsx (catalog ERP) nu se comite.
- **Cross-sell interior**: `asocieri/interior.py` (apelat cu `completeaza.py ... --interior data.json noel-and-marquet-product-descriptions-en.csv asocieri-interior.json`) pune în foaia Asocieri și asocierile de interior: combinațiile din descrierile Noël & Marquet (traduse), variantele FLEX, asemănătoarele și „recomandate împreună” de pe decoflair.ro, adezivii (ADEFIX lipire/chituire, ADEFIX PLUS îmbinare, ADEFIX BLACK la profilele negre) și uneltele. O singură asociere pe pereche, tipul cel mai precis câștigă. Fierăstrăul de 55 cm este NM-3049481 peste tot (și în Catalog, la FIERASTRAU 60CM). Tipuri noi: Produs similar, Variantă flexibilă; tabelul Asocieri se lungește singur cu formula de verificare. Foaia nouă „Cross-sell interior” din aplicație citește `asocieri-interior.json` (în date-interne, nu se comite) și are export HTML pentru developer.
- **Familii interior (Aceeași familie)**: în `asocieri/interior.py`, lista `FAMILII` = același design în mărimi diferite, cu variantele FLEX, finisate (F), BLACK și S: FL1/FL2/FL14/FL17, FB1/FB2, Z13/Z1360 (decizia Deco&Flair), FD7/11/15/20 (+S), ST2/3/4 (Noël & Marquet), A1/A2/A3, NE1/NE2/NE4, IL6/IL8, IL7/IL9, FD2/FD2S (secțiuni comparate), FT1, FT2, IL10–IL12 (variante). Fiecare pereche primește tipul nou „Aceeași familie” cu motivul (mai mare/mai mic în mm, flexibilă, finisată, de bază); în sheet-ul Cross-sell interior familia apare sub produs. Familie nouă = un rând nou în `FAMILII`.
- **Fierăstrău unic: NM-3049481 (HDPS și PU, lama 55 cm)**. Fierăstrăul NOMASTYL (NM-3003766) iese din portofoliu: nu mai e recomandat nicăieri (Asocieri, Cross-sell interior); în Catalog are nota „IESE DIN PORTOFOLIU”. AD MITRE BOX are peste tot atenționarea „nu conține fierăstrău” (Catalog, motiv și mesaj în Asocieri, rândul AD MITRE BOX → NM-3049481, cross-selling exterior, descrierea SEO). Uneltele nu mai primesc adezivi ca recomandare.
- **Atenție, legătura cod de lanț ↔ profil NMC**: centralizatorul de matrițe (`cod_initial`, confirmat pe dimensiuni) dă BDA102 = NA231, BDA101 = NA229, BDA103 = NA230, BDA104 = NA232, HNA201 = NA212, HNA202 = NA213, HNA203 = NA214, HNA204 = NA210, HNA206 = NA236, HNS101 = NS166, BDS101 = NS162, HNC201 = NC160, HNC204 = NC174. `decizie-listare/genereaza.py` (și analiza veche de selecție exterior) leagă după număr (BDA102 = NA102), deci marchează greșit ca „în lanțuri” profile ca NA102, NA101, NA103, NA104 și ratează NA210, NA231, NA236 etc. De corectat acolo înainte de a folosi din nou excluderea pe lanțuri.
