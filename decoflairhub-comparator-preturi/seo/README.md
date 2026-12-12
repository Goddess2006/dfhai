# Descrieri SEO / GEO / AIO pentru produsele Deco&Flair Hub

`genereaza.py` scrie, pentru fiecare produs din catalogul decoflair.ro, produsele NMC și codurile de exterior din selecție care încă nu au pagină (1196 de fișe):

- **nume produs (H1)** în stilul marilor magazine (tip + brand + cod + material + dimensiuni + lungime + culoare), sub 120 de caractere;
- **titlu SEO** sub 62 de caractere, cu dimensiuni și „| Deco&Flair”; **meta descriere** de circa 155 de caractere; **slug** și URL sugerat;
- **descriere lungă** (median ~710 cuvinte): deschidere, „Pe scurt” (bloc de răspuns pentru Google AI Overviews / ChatGPT: ce este, cine îl produce, cine îl vinde), ce problemă rezolvă, atmosfera, tabel tehnic, câte bucăți îți trebuie (calcul pe exemplu), montaj pas cu pas, profile care se potrivesc, adezivi și scule necesare, de ce de la Deco&Flair Hub, întrebări frecvente;
- **JSON-LD** Product (brand, producător, vânzător Deco&Flair Hub), FAQPage, BreadcrumbList;
- **legături interne**: 3 profile din aceeași gamă cu dimensiuni apropiate, câte unul din familiile complementare (cornișă ↔ plintă ↔ brâu ↔ rozetă; ancadrament → solbanc, cheie de boltă, brâu, cornișă; coloană → capitel, bază…), adezivii sistemului (Adefix / Adefix Plus; ADRo-Fix, ADRo-Kit, ADRo-Quartz, ADRo-Prime, ADRo-Optim; ADRo-EPS; Wallfix pentru tapet) și sculele (cutie de tăiere, fierăstrău).

Textele spun explicit că Deco&Flair Hub **comercializează** produsele: Arstyl, Wallstyl, Nomastyl și Domostyl sunt mărci Noël & Marquet (Belgia), ADRo și Dynamic au producătorii lor, iar tapetul își păstrează colecția (Emiliana Parati acolo unde fișa o confirmă). Faptele tehnice vin din fișele noel-marquet.net (`../../noel-marquet/produse-noel-marquet.json`: avantaje, aplicare, clasa de reacție la foc), din atributele decoflair.ro și din fișele ADRo. Nu se inventează consumuri, termene de livrare sau certificări. Cuvintele-cheie sunt în `cuvinte-cheie.json` (Semrush, Google România).

Fișierele:
- `seo.json`: toate fișele, cu marcaje: `⟦i⟧` = codul produsului i, `⟪i⟫` = același cod în slug, `{B}` = adresa magazinului. Aplicația le înlocuiește cu codul cu sau fără prefix DF.
- `descrieri-seo.csv`: export cu codurile producătorului (fără prefix).
- `exemple.md`: șase fișe complete, de citit la revizie.
- `REVIZIE-CODEX.md`: brief-ul pentru revizia editorială.

În aplicația comună de listare, vizualizarea **Descrieri SEO** arată fișele, are bifa „coduri cu prefix DF” (prefixul din bara de sus; codurile alese manual în listare se respectă) și **Export după bunul plac**: CSV, JSON sau HTML; produsele afișate, toate cele listate, toate sau doar produsul deschis; coloanele bifate.

Refacere: `python3 decoflairhub-comparator-preturi/seo/genereaza.py`, apoi `aplicatie_comuna.py` (copiază fișele folosite în `seo.json` lângă aplicație).

Fără fișă: 23 de coduri de exterior fără pagină pe site și cu familie neclară (linia XPS DIY, panouri/plăci, „coloane / ornamente”). La codurile noi de exterior fără dimensiuni (marcate „de completat”), dimensiunile se completează înainte de publicare.

## Pagina de partajat (WhatsApp, e-mail)

`descrieri-seo-deco-flair-hub.html` este un singur fișier HTML (~400 KB) cu toate descrierile produselor din listare, comprimate în pagină. Se deschide în orice browser de telefon sau calculator, fără internet, cont sau server. Are aceleași funcții ca vizualizarea din aplicație: căutare, filtru exterior/interior, „doar produsele listate”, bifă și câmp pentru prefix, copiere pe câmpuri și export CSV/JSON/HTML. Link publicat: https://claude.ai/artifact/97F8qzv9cgVKXjfKEFq7Q6.
Refacere: `python3 pagina_partajare.py <iesirea aplicatie_comuna.py> [alegeri.json]`. `alegeri.json` conține ce e listat și prețurile alese în aplicație (colecția `alegeri` din baza aplicației comune). Șablonul este `pagina-partajare.html`.

## Atribute (model eMAG) și URL-uri — 2026-12-12

- Fiecare produs are o secțiune „Specificații” cu tabele pe grupe, ca pe eMAG: Caracteristici generale, Dimensiuni, Material și finisaj, Proprietăți, Montaj și întreținere, Conținut pachet, Producător și vânzător. Sunt 37 de atribute pe produs (mediana), între 13 și 44.
- Atributele intră și în JSON-LD (`additionalProperty` / `PropertyValue`, cu grupa în `propertyID`). JSON-LD mai primește `color`, `material`, `countryOfOrigin`, `pattern`, `height`/`depth`/`width` în mm (`QuantitativeValue`, `MMT`), `itemCondition` NewCondition, `category` și `isRelatedTo` (6 produse înrudite).
- Exportul are două coloane noi: `atribute` („Nume: valoare; …”) și `atribute_json`.
- URL-uri: am păstrat „x” între dimensiuni. Este corect: literă mică ASCII, cum folosesc eMAG și Dedeman, iar Google tratează „-” ca separator. Nu folosim caracterul „×” (s-ar codifica %C3%97). Slug-ul se termină acum în „-mm”, de exemplu `cornisa-tavan-arstyl-z11-148x69-mm`. Toate slug-urile sunt validate cu `[a-z0-9-]` și au cel mult 84 de caractere.

## Descrieri unice și coduri completate — 2026-12-12

- Cele 23 de coduri de exterior care nu aveau descriere sunt acum generate din `selectie-exterior.csv`:
  - NFC109 și NFC110: nume de pe site;
  - NCO1–7 (coloane) și NP, NP3, NP20, NP46 (panouri de fațadă, familie nouă `panou_ext`): dimensiunile din centralizatorul de matrițe;
  - linia XPS de 1,2 m (NAE…, NSE…, NCE101): dimensiunile din listarea Dedeman, material polistiren extrudat. NAE105 și NAE147 nu au dimensiuni, așa că rămân marcate „de completat”.
  - S-a adăugat și NCL109. Codurile se compară normalizat, deci „A 119” și „A119” nu se mai dublează.
- Textele sunt formulate diferit de la un produs la altul. Formulările se aleg stabil, după cod: deschidere, structura paragrafelor, titlurile secțiunilor, lista de probleme (amestecată și selectată), atmosferă, montaj, întrebări și răspunsuri.
- Fiecare produs are și conținut calculat din datele lui:
  - o secțiune nouă despre alegerea dimensiunii: proporții calculate din dimensiuni, formele din fișa Noël & Marquet, modelele vecine din aceeași gamă cu link;
  - exemple de calcul al cantității pe scenarii diferite.
- Similaritatea medie față de cel mai apropiat produs din aceeași familie (shingle-uri de 5 cuvinte, fără tabele și coduri) a scăzut de la 0,93 la 0,34.
- Tapet: `culori_tapet.py` citește din poza principală de pe decoflair.ro nuanțele dominante, tonul (cald/rece), contrastul, luminozitatea și dungile. Rezultatul e în `culori-tapet.json` și ajunge în H1, în atribute, în JSON-LD (`color`) și în secțiunea „Culoare și motiv”.
- Nu mai scriem „nu este producător”. Peste tot apare doar „distribuitor”.
