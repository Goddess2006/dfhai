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

## Aplicația completă într-un singur fișier (WhatsApp)

`aplicatie_completa.py <iesirea aplicatie_comuna.py> [alegeri.json]` pune toată aplicația comună într-un singur HTML, `decoflairhub-listare-completa.html` (~22 MB, nu se comite). Conține pozele (max. 420 px), listarea da/nu, clasele, prețurile, comparatorul cu Dedeman, descrierile SEO și toate exporturile. Merge fără internet și fără cont, iar alegerile fiecăruia rămân în browserul lui. `alegeri.json` aduce alegerile din aplicația publicată (colecția `alegeri`) ca punct de pornire. Fișierele (data.json, seo.json, pachetele de poze) stau în pagină, iar `fetch` le citește de acolo.
