# Selecție exterior pentru decoflairhub — „crème de la crème”

Data: 2026-12-10. Fișierul de lucru este `selectie/selectie-exterior.xlsx`, cu o foaie pe fiecare nivel. Coloanele aurii `cod_nou` și `decizie_finala` sunt de completat.

## Regula de bază

Pe decoflairhub nu listăm profilele pe care le vând lanțurile DIY. Toate sunt produse NMC, iar lanțurile le vând mai ieftin. Din cele 77 coduri care apar și pe decoflair.ro și pe Dedeman, la 74 decoflair.ro are prețul mai mare (diferența mediană: +17%).

| Nivel | Coduri | Ce înseamnă |
|---|---:|---|
| A - CREM DE LA CREM | 77 | Nu se găsește în lanțuri, are cerere dovedită (cel puțin 40 buc în 2 ani, sau cel puțin 15 buc pentru profilele premium), se poate produce și marja e de cel puțin 2× costul. **Cu acestea pornim.** |
| B - COMPLETARE GAMA | 132 | Nu se găsește în lanțuri, dar s-a vândut puțin, are marjă mică, sau e un profil premium prezent pe site care nu s-a vândut în 2 ani. Completează gama după lansare. |
| ACC - ACCESORII | 10 | Accesorii de montaj ADRo (adezivi, rășină, amorsă, vopsea, cutie de tăiere, fierăstrău). Rămân pe site, deși sunt și pe Dedeman (decizia ta, 10.12.2026). |
| C - LA CERERE / PROIECT | 158 | Nu s-a vândut în 2 ani (și adesea nu e nici pe site). Se oferă doar la cerere, pentru proiecte, prin formularul de ofertă. |
| X - EXCLUS (lanturi DIY) | 118 | Exclus: listat pe Dedeman, vândut cu cod propriu la Brico Dépôt (BD*), Hornbach (HN*) sau sub prefixul AD* sau din linia XPS de 1,2 m. |

Cum s-a decis:
- **Concurența DIY.** Am căutat produsele NMC/ADRo pe dedeman.ro și am găsit 89 de coduri de exterior (prețurile din 10.12.2026 sunt în `date/`). Dedeman vinde sub codurile de catalog NMC (confirmat). Hornbach și Brico Dépôt blochează accesul automat, așa că pentru ei am folosit codurile proprii din vânzări: **BD = Brico Dépôt** (`BDA/BDC/BDS/BDCB/BDCL`) și **HN = Hornbach** (`HNA/HNC/HNS/HCL/HNSE`), ambele confirmate. Am presupus că prefixul lanțului plus număr înseamnă profilul NMC cu același număr (BDA102 = NA102). Prefixul `AD` (ADA/ADC/ADS/ADCL/ADMA) nu e încă identificat; până atunci îl tratez tot ca lanț și exclud codurile respective.
- **Cererea.** Am adunat vânzările din ultimii 2 ani pe codul de bază, cu toate variantele lui (2 m, 1,25 m, C90, CFC). Vânzările private-label sunt într-o coloană separată.
- **Marja.** Am comparat prețul de pe site fără TVA cu costul de producție din centralizatorul de matrițe. În tabelele publice apare doar categoria (mare ≥3×, medie 2–3×, mică <2×). Multiplicatorul exact e în `date-interne/selectie-exterior-INTERN.xlsx`, care nu se urcă pe GitHub.
- **Profil premium** = preț ≥ 150 lei, înălțimea secțiunii ≥ 180 mm, sau familie ornamentală (coloane, capiteluri, console, baze, accente 3D).

## Nivelul A — lista de pornire

| Familie | Cod | Vânzări 2 ani | Pe decoflair.ro | Preț site (lei cu TVA) | Dimensiuni (matriță) | Marjă | Observații |
|---|---|---:|---|---:|---|---|---|
| Ancadramente | NA108 | 3732 | DA | 119.09 | 120 x 30 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA214 | 1497 | DA | 88.38 | L = La comanda mm |  | pagina de produs trebuie curățată; cost lipsă în centralizator |
| Ancadramente | NA230 | 1059 | DA | 79.53 |  |  | cost lipsă în centralizator |
| Ancadramente | NA211 | 806 | DA | 85.95 | 130 x 30 mm, L 2000 mm | medie (2-3x) |  |
| Ancadramente | REMA16 | 660 | DA | 132.74 | 100 x 30 mm, L 2000 mm | mare (>=3x) | pagina de produs trebuie curățată |
| Ancadramente | NA129 | 336 | DA | 118.69 | 120 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA161 | 257 | DA | 134.52 | 150 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA212 | 135 | DA | 83.87 | 90 x 55 mm, L 2000 mm | medie (2-3x) | pagina de produs trebuie curățată |
| Ancadramente | NA115 | 118 | NU |  | 70 x 30 mm, L 2000 mm |  | **fără pagină pe site** |
| Ancadramente | NA236 | 111 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Ancadramente | NA147 | 107 | DA | 102.58 | 80 x 35 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA151 | 85 | DA | 163.33 | 200 x 50 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA136 | 64 | DA | 169.84 | 225 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA194 | 62 | DA | 122.32 | 120 x 30 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA186 | 46 | DA | 124.46 | 120 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA149 | 30 | DA | 152.94 | 170 x 60 mm, L 2000 mm | mare (>=3x) |  |
| Ancadramente | NA223 | 28 | DA | 147.86 | 200 x 25 mm, L 2000 mm | mare (>=3x) |  |
| Baze pilastru | NPB1 | 39 | DA | 388.4 |  |  | cost lipsă în centralizator |
| Capace gard | ST105 | 195 | DA | 200.58 |  |  | pagina de produs trebuie curățată; cost lipsă în centralizator |
| Capace gard | ST103 | 131 | DA | 90.51 |  |  | cost lipsă în centralizator |
| Capiteluri | NCC104 | 70 | DA | 85.63 |  |  | cost lipsă în centralizator |
| Capiteluri | NCC105 | 62 | DA | 84.12 |  |  | cost lipsă în centralizator |
| Capiteluri pilastru | NPC1 | 26 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Chei de boltă | NCB119 | 348 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Chei de boltă | NCB118 | 206 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Chei de boltă | NCB111 | 125 | DA | 91.06 |  |  | cost lipsă în centralizator |
| Chei de boltă | NCB106 | 97 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Chei de boltă | NCB109 | 73 | DA | 93.05 |  |  | cost lipsă în centralizator |
| Colțare / bosaje | NCL108 | 1730 | DA | 272.92 |  |  | cost lipsă în centralizator |
| Colțare / bosaje | NCL109 | 811 | DA | 297.72 |  |  | cost lipsă în centralizator |
| Colțare / bosaje | NCL113 | 150 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Colțare / bosaje | NCL114 | 112 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Colțare / bosaje | NCL112 | 96 | DA | 237.39 |  |  | cost lipsă în centralizator |
| Console / decor | NCD105 | 31 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Cornișe | NC158 | 663 | DA | 276.76 | 200 x 127 mm, L 2000 mm | mare (>=3x) | pagina de produs trebuie curățată |
| Cornișe | NC160 | 352 | DA | 172.57 | 190 x 60 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC113 | 272 | DA | 181.96 | 170 x 110 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC146 | 164 | DA | 298.58 | 290 x 130 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC114 | 158 | DA | 316.38 | 250 x 170 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC174 | 158 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Cornișe | NC140 | 153 | DA | 232.22 | 225 x 145 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC145 | 139 | DA | 248.9 | 200 x 200 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC165 | 117 | DA | 286.06 | 275 x 120 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC164 | 99 | DA | 284.31 | 180 x 180 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC161 | 83 | DA | 347.96 | 236 x 300 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC134 | 78 | DA | 301.44 | 215 x 160 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC121 | 67 | DA | 344.77 | 250 x 200 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC169 | 50 | DA | 283.71 | 270 x 125 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC153 | 47 | DA | 392.08 | 250 x 250 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC117 | 43 | DA | 382.61 | 250 x 240 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC173 | 34 | DA | 192.39 | 120 x 90 mm, L 2000 mm |  | cost lipsă în centralizator |
| Cornișe | NC137 | 29 | DA | 313.62 | 280 x 150 mm, L 2000 mm | mare (>=3x) |  |
| Cornișe | NC118 | 21 | DA | 310.87 | 275 x 150 mm, L 2000 mm | mare (>=3x) |  |
| Ornamente 3D | A119 | 20 | DA | 506.09 |  |  | cost lipsă în centralizator |
| Panouri / plăci | NP42 | 24 | DA | 274.55 | 415 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Panouri / plăci | NP7 | 15 | DA | 234.66 | 375 x 40 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS162 | 659 | DA | 98.37 |  |  | cost lipsă în centralizator |
| Solbancuri | NS166 | 181 | NU |  |  |  | **fără pagină pe site**; cost lipsă în centralizator |
| Solbancuri | NS163 | 166 | DA | 127.21 |  |  | cost lipsă în centralizator |
| Solbancuri | NS117 | 159 | DA | 172.57 | 150 x 95 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS136 | 79 | DA | 183.36 | 150 x 130 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS107 | 60 | DA | 196.13 | 140 x 100 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS143 | 58 | DA | 156.01 | 150 x 75 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS124 | 56 | DA | 142.66 | 130 x 65 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS129 | 55 | DA | 194.47 | 200 x 100 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS161 | 53 | DA | 165.58 | 155 x 80 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS160 | 35 | DA | 207.08 | 270 x 85 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS137 | 34 | DA | 161.09 | 150 x 90 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS159 | 18 | DA | 221.14 | 200 x 150 mm, L 2000 mm | mare (>=3x) |  |
| Solbancuri | NS126 | 17 | DA | 179.71 | 125 x 140 mm, L 2000 mm | mare (>=3x) |  |
| Termosistem decorativ | FUGA PANEL1 | 5223 | DA | 219.57 | 500 x 40 mm, L 2000 mm | medie (2-3x) |  |
| Termosistem decorativ | SIDDING3 | 1985 | DA | 223.31 | 500 x 50 mm, L 2000 mm | medie (2-3x) |  |
| Termosistem decorativ | FUGA PANEL2 | 1326 | DA | 219.57 |  | medie (2-3x) |  |
| Termosistem decorativ | SIDDING1 | 347 | DA | 223.31 |  | medie (2-3x) |  |
| Termosistem decorativ | SIDDING2 | 27 | DA | 223.31 |  |  | cost lipsă în centralizator |
| Termosistem decorativ | FUGA5 | 26 | DA | 246.82 |  |  | cost lipsă în centralizator |
| Termosistem decorativ | FUGA10 | 15 | DA | 319.23 |  |  | cost lipsă în centralizator |

Total vânzări pe nivelul A: 26800 buc în 2 ani.

## Ce reiese din date

- **11 coduri din nivelul A se vând bine, dar nu sunt pe decoflair.ro:** NA115, NA236, NPC1, NCB119, NCB118, NCB106, NCL113, NCL114, NCD105, NC174, NS166. Pentru ele trebuie făcute pagini noi (poze, descriere, specificații) înainte de lansare.
- **Liniile 2xx (NA201–206, NC201–204) se vând doar la Hornbach.** Fiind dedicate unui lanț, rămân excluse.
- **Termosistemul decorativ (Sidding, Fuga) și colțarele mari NCL108/NCL109 nu se găsesc pe Dedeman**, dar au vânzări mari. Sunt candidați buni pentru vitrina decoflairhub.
- **Adezivii și consumabilele ADRo** rămân ca accesorii (nivelul ACC), la decizia ta. Pe decoflair.ro sunt cu 10–32% mai scumpi decât pe Dedeman (Kit 3 kg, Fix 4 kg, Quartz 1,5 kg, Prime 1 și 4 l). Prețul lor pe decoflairhub e de decis.
- **Variantele de 1,25 m** urmează decizia luată pentru profilul de 2 m.
- **12 coduri sunt excluse doar din cauza prefixului AD** (nu sunt la Dedeman, Brico Dépôt sau Hornbach): NA210, NA232, NA231, NA213, NA229, NA182, NA190, NC159, NC168, NC116, MA3, NS108. Dacă AD nu e un lanț DIY, acestea trec în A sau B.

## Poze și secțiuni

Am descărcat 972 imagini în `imagini/<COD>/` (`<COD>-NN-<tip>.jpg`): 396 poze de produs, 367 poze aplicate pe fațadă și 209 desene de secțiune. Sursele sunt decoflair.ro (892), nmcromania.ro (73), matrita (7). Lista completă, cu URL-ul original, este în `imagini/imagini.csv`. Toate se pot vedea în `selectie/galerie.html`.

| Nivel | Coduri | Cu imagini | Cu secțiune |
|---|---:|---:|---:|
| A | 77 | 70 | 52 |
| ACC | 10 | 10 | 0 |
| B | 132 | 119 | 52 |

- **Nivelul A, fără nicio imagine (7):** NA236, NCB119, NCB118, NCB106, NCD105, NC174, NS166.
- **Nivelul A, fără desen de secțiune (18):** NA230, NA115, NA151, NPB1, ST105, ST103, NCC104, NCC105, NPC1, NCB111, NCB109, NCL112, NC173, A119, NS162, NS163, FUGA5, FUGA10.
- Desenele din centralizatorul de matrițe ar fi fost folosite doar pentru codurile fără nicio secțiune găsită pe site-uri. Codurile care au desen în centralizator aveau deja o secțiune, așa că niciun desen din centralizator nu a fost folosit.
- Pentru codurile de mai sus e nevoie de poze din producție sau de desenele tehnice din SharePoint.

## De confirmat de tine

1. Ce lanț sau client se află în spatele prefixelor **AD** (ADA/ADC/ADS/ADCL/ADMA)? (BD = Brico Dépôt, HN = Hornbach și codurile de catalog NMC la Dedeman sunt confirmate.)
2. Este corectă echivalența prefix lanț + număr = profilul NMC cu același număr (BDA102 = NA102, HCL101 = NCL101, HNA201 = NA201)?
3. Folderul SharePoint `sproductie - Documente` nu poate fi deschis din sesiunea cloud, fiind o cale locală Windows. Dacă acolo sunt fișe tehnice, poze sau desene pentru codurile din nivelul A care nu au pagină pe site, pune-le în `BAZE/` pe calculatorul de lucru și le poate prelua Codex local, sau trimite-le aici.
4. Centralizatorul de matrițe nu e complet: unele coduri nu au dimensiuni sau cost. Marja lor nu a putut fi verificată.
5. Poze și secțiuni lipsă pentru codurile din nivelul A (lista din secțiunea de mai sus).

## Refacere

```bash
node decoflairhub-selectie-exterior/tools/dedeman_scrape.js <termeni>   # opțional, reîmprospătează listările Dedeman
python3 decoflairhub-selectie-exterior/tools/selectie.py
python3 decoflairhub-selectie-exterior/tools/raport.py
```
Pragurile (40 buc, 15 buc premium, marjă 2×, 150 lei, 180 mm) sunt în `tools/selectie.py`. Centralizatorul de matrițe trebuie pus local în `date-interne/centralizator-matrite.xlsx` (nu se comite, conține costuri).
