# Comparator de preț decoflairhub vs Dedeman (exterior + interior)

Pentru profilele din selecția noastră (listate DA): prețul decoflair.ro lângă produsul cel mai asemănător de la Dedeman, diferența pe metru liniar, verdictul și prețul la care trebuie coborât.

- `comparator-preturi.xlsx`: foaia Rezumat + o foaie pe gamă (EXT Ancadramente, EXT Cornișe, EXT Solbancuri, EXT Colțare, INT Cornișe, INT Scafe și LED, INT Plinte, INT Brâuri).
- `html/index.html`: aceeași comparație cu poze, publicată ca artefact Claude.
- Refacere: `python3 build.py`, după comparatoarele din `../decoflairhub-selectie-exterior` și `../decoflairhub-selectie-interior`.

## Aplicația comună (publică)

`aplicatie_comuna.py` unește aplicațiile de listare de exterior și de interior într-o singură aplicație (listare + comparator), fără date interne: vânzări, marje, prețuri partener, note private-label. Artefact: https://claude.ai/artifact/VrYEqLznCFuHDQ6uC7p7AV.
