# Imagini de produs de pe noel-marquet.net

Site-ul producătorului (Noël & Marquet) are 320 de pagini de produs, cu EAN, cod SAP, galerie și desen tehnic (SVG).
Pozele de aici înlocuiesc pozele de produs din calculatorul de ofertă și din propunerile de listare decoflairhub.

- `nm.py scrape` → `produse-noel-marquet.json` (din sitemap-ul de produse, versiunea franceză).
- `nm.py potriviri` → `potriviri.csv`: fiecare produs din catalogul decoflair.ro și nmcromania.ro din calculator (fără tapet),
  cu potrivirea găsită. Ordinea: EAN (EAN-ul belgian 5412938… din `decoflair-export-migrare/produse/produse-complet.csv`), apoi codul
  normalizat (`Z1360FLEX` = „Z1360 FLEX ARSTYL®”, `A2.` = „A2 NOMASTYL®”) și câteva echivalențe (IL7 → IL7 MEMORY, NE1 → NE1 PURE,
  AD MITRE BOX → AD Boîte à onglets, PYRAMID 3D → PYRAMID). La conflict câștigă codul exact (FL6 are în export EAN-ul lui FL2).
- `imagini_selectie.py`: rescrie `decoflairhub-selectie-*/imagini/<FOLDER>/` pentru codurile potrivite (packshot, desen tehnic
  randat din SVG cu `desene.cjs`, max. 4 poze de aplicare; 1200 px) și `imagini/imagini.csv` (sursa = noel-marquet.net, URL 1600×1600).
- Calculatorul: `nmc-calculator-oferta/tools/imagini_nm.py` (miniaturi 160×160 din poza principală), apoi `python3 build.py`.

Acoperire (12.12.2026): 230 din 989 de produse decoflair.ro și 207 din 561 nmcromania.ro în calculator; 227 de coduri în selecții
(18 exterior, 209 interior); 157 din 291 de rânduri în `listare-decoflairhub.csv`. Fără corespondent: Domostyl de exterior
NA/NC/NS/NP…, ADRo, Dynamic LX, Accent 3D A1xx, tapet și modelele scoase din gama producătorului (Z1/Z18/Z30–32 Flex, C15–C33, BUMP,
CUBE, CORAL…); acestea își păstrează pozele de pe decoflair.ro / nmcromania.ro.

Refacere completă: `python3 noel-marquet/nm.py scrape && python3 noel-marquet/imagini_selectie.py && (cd nmc-calculator-oferta && python3 tools/imagini_nm.py && python3 build.py)`,
apoi aplicațiile de listare (`tools/aplicatie_listare.py`), `aplicatie_comuna.py` și `propunere-listare/export_dev.py`.

## Demo Deco&Flair Hub

`media.py` folosește potrivirea `nm.potrivire` pe cod și EAN din export și leagă imaginile locale prin identificatorul
asset din URL-ul oficial. Site-ul `noel-marquet.ro` redirecționează către `noel-marquet.be`; biblioteca locală
folosește URL-urile aceleiași galerii de pe `noel-marquet.net`. Fotografia ADEFIX PLUS provine direct din
catalogul oficial și este inclusă în `media/`.

În demo sunt acoperite 210 din 267 de fișe din ramura Interior. 196 coincid și pe cod și pe EAN.
La 14 este confirmat codul. Același model poate avea fotografie de produs, secțiune și exemple de montaj.
Cele 57 fără corespondent își păstrează imaginea disponibilă. Imaginile de secțiune comercială (ambianțe
de categorie) pot rămâne ca alternative în `SECTIONS`, iar cadrele decorative contemporane se aleg din `decoflairhub-demo/ambients.py`. Modulul este folosit și la generarea catalogului 2027.
