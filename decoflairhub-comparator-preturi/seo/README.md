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
