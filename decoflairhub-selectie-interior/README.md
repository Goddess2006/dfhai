# decoflairhub — selecția produselor de interior

Aceeași logică ca la exterior (`../decoflairhub-selectie-exterior/`): pe decoflairhub listăm ce nu ne pune în concurență directă cu lanțurile DIY. Universul: cele 270 de profile decorative de interior de pe decoflair.ro (tapetul nu e inclus).

- **Selecția:** `selectie/selectie-interior.csv` / `.xlsx` și `selectie/RAPORT.md`. Clase: A 117, B 72, ACC 4 (adezivi), C 22 (baghetele Dynamic LX, dubluri Nomastyl cu preț pe bax), X 55 (același cod la Dedeman). Nu avem încă vânzările de interior, deci A/B sunt propuneri după gamă (lumină indirectă, plinte, panouri 3D = A), material și concurență, nu după cerere dovedită.
- **Dedeman:** `tools/dedeman_cautare.js` (un rând pe cardul de produs) + `tools/dedeman_detalii.py` (brand, material, dimensiuni, poză) -> `date/dedeman-interior-20261210.json`, 592 de produse de interior.
- **Comparatorul:** `tools/comparator.py` -> `selectie/comparator-pret.csv`, `date/comparator.json`. Asemănarea = 60% dimensiuni + 40% material (poliuretan / polimer dur / polistiren / MDF-PVC). Sub 60% asemănare verdictul e „fără echivalent” (fără țintă). Prețul țintă care cade sub prețul de listă NMC pentru parteneri primește o atenționare (valoarea nu apare).
- **Poze:** `imagini/<COD>/` (749 de poze, 282 de desene de secțiune recunoscute după pixeli), `imagini/imagini.csv`.
- **Aplicația de listare:** `tools/aplicatie_listare.py <folder>` + `tools/aplicatie/index.html`; listarea implicită în `selectie/listare-interior.csv` / `.xlsx` (cod nou = DF + cod: A2. -> DFA2, Z1Flex -> DFZ1FLEX, riflajele -> DFRIF-ALB/SD/SI; fără coliziuni cu exteriorul).
- **Refacere:** `node tools/dedeman_cautare.js <out.json> "cornisa polistiren" ...` (termenii sunt în HANDOFF), `python3 tools/dedeman_detalii.py <out.json>`, apoi `python3 tools/selectie.py && python3 tools/imagini.py && python3 tools/comparator.py && python3 tools/aplicatie_listare.py <folder>`.
