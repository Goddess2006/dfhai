# Catalog de produse Deco&Flair Hub 2027

Catalogul digital și tipăribil pentru decoflairhub.ro: un volum **Interior**, un volum **Exterior** și o **ediție completă** care le reunește. Gamele nu se amestecă: fiecare volum are copertă, cuprins, legendă, capitole și ghid de montaj proprii.

## Livrare

| Fișier | Pagini | Pentru |
|---|---|---|
| `livrare/DecoFlairHub-Catalog-Complet-2027.pdf` | 105 | trimis clienților, descărcare de pe site |
| `livrare/DecoFlairHub-Catalog-Interior-2027.pdf` | 68 | clienți de amenajări interioare |
| `livrare/DecoFlairHub-Catalog-Exterior-2027.pdf` | 35 | clienți de fațade |
| `livrare/*-print.pdf` | aceleași | tipografie: imagini la rezoluție mare (nu se comit, se generează) |

Format A4 portret, fonturi încorporate (TrueType), fără prețuri și fără date de contact în afară de site. Ultima pagină are un cod QR spre decoflairhub.ro.

## Structură

- **Interior** (297 de produse): Cornișe decorative (discrete, medii, ample), Lumină indirectă, Chenare de perete, Panouri de perete, Plinte și profile de finisare, Rozete de tavan, Pilaștri și ancadramente, Montaj (adezivi și unelte).
- **Exterior** (57 de produse): Ancadramente pentru ferestre; Solbancuri, chei de boltă și console; Cornișe și brâuri; Pilaștri, coloane și colțare; Termosistem, ornamente și garduri; Montaj la exterior (sistemul ADRo).
- Fiecare capitol are o deschidere foto pe toată pagina, o pagină de introducere cu reguli de alegere (înălțimea cornișei după tavan, compoziția chenarelor, diametrul rozetei) și fișele produselor: imagine, secțiune tehnică, cod de comandă, denumire, dimensiuni și pictograme de proprietăți. Între fișe sunt pagini-galerie cu ambianțe.

## Surse de date și imagini

- `date/produse.json`: lista publicată pe decoflairhub.ro (cod, denumire, categorie, zonă, dimensiuni), completată cu datele tehnice ale gamei de interior. Se generează cu `scripts/date.py`, care descarcă și imaginile în `cache/` (ignorat de git).
- Interior: packshot, secțiune SVG și fotografii de ambianță ale fiecărui produs (galeria produsului). Legenda fiecărei fotografii numește produsul din imagine.
- Exterior: randările, secțiunile și aplicările din `decoflairhub-selectie-exterior/imagini/`, plus fotografiile de pe site. Imaginile de ambianță vin din `biblioteca-comuna/decoflair-inspiratie-50` și `catalog-fatade`; sunt marcate „Imagine de ambianță”.
- Textele sunt scrise în română pentru catalog. Afirmațiile tehnice vin din fișele produselor: amorsare, rezistențe, clasa de foc, materialul profilelor de exterior și pașii de montaj ADRo.

## Regenerare

```bash
python3 decoflairhub-catalog-produse/scripts/date.py          # date + imagini în cache/ (o singură dată)
python3 decoflairhub-catalog-produse/scripts/build.py         # HTML în build/, PDF-urile în livrare/
python3 decoflairhub-catalog-produse/scripts/build.py --calitate digital --fara-pdf   # doar HTML, rapid
```

Fișierele folosite la generare:

- `scripts/continut.py`: textele, capitolele și imaginile alese;
- `scripts/imagini.py`: pregătirea imaginilor;
- `src/catalog.css`: machetarea;
- `scripts/pdf.cjs`: exportul PDF prin Chromium.

Fonturile din `fonturi/` (Cormorant Garamond și Inter, licență OFL) sunt instanțe statice TrueType, ca să se încorporeze curat în PDF.

Produsele fără imagine (DFST108, fierăstrăul de 60 cm) apar cu un câmp neutru care poartă codul produsului. Când vor exista fotografii, adăugați-le în `cache/site/` sau în selecția de exterior și rulați din nou build-ul.
