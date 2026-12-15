# Feed special de listare eMAG — 15.12.2026

32 de produse pe **codurile noi DF**, cu imaginile noi din fișierul de listare (`decoflairhub-comparator-preturi/propunere-listare/listare-decoflairhub.csv`: noel-marquet.net pentru interior, galeriile decoflair.ro pentru exterior) și **prețurile actuale de pe decoflair.ro**, citite live din fișa fiecărui produs pe 15.12.2026.

## Fișiere (`out/`)
- `feed-emag.html`: previzualizare cu poze și butoanele „Copiază tot (cu antet)” / „Copiază doar rândurile”. Se lipește direct în Excel / șablonul eMAG, cu Ctrl+V.
- `feed-emag.tsv`: aceleași rânduri separate prin TAB, pentru copy-paste.
- `feed-emag.xlsx`: o foaie, cu EAN ca text.

Coloane: categorie eMAG propusă, cod vânzător (DF…), nume, brand, EAN, preț cu TVA, preț fără TVA (TVA 21%), preț vechi (dacă există promoție), unitate, garanție 24 luni, expediere 3 zile lucrătoare, stoc, culoare, material, dimensiuni, utilizare, descriere HTML, imaginile 1–6, URL-ul sursei de preț și o notă.

## Selecție
- **Ancadramente (5):** NA147, NA175 (vedete), NA108, NA211, NA129 (clasa A). Toate fără prefix AD, deci fără dublură cu listările eMAG existente. NA210, deși e vedetă, nu e inclus: are prefixul AD.
- **Termosistem:** SIDDING PANEL 3, FUGA PANEL 1.
- **Vedete în plus:** cornișele NC158 și NC164 și solbancul NS117 (din kitul tablou).
- **Iluminat:** IL10, IL11, IL12, IL10 BLACK, IL11 BLACK, IL3, IL4.
- **Brâuri:** WL11, WL12, WD5.
- **Plinte:** FL12, FL13, FL1, FB2, FD2, FL9.
- **Cornișe:** WT5, WT10, GL, GP, Z1220, Z17.

## Prețuri după similaritate
Patru coduri nu sunt pe decoflair.ro. Ele primesc prețul celui mai asemănător produs de pe site:

| Cod | Preț preluat de la | Motiv |
|---|---|---|
| IL10 BLACK | IL10 | aceeași secțiune |
| IL11 BLACK | IL11 | aceeași secțiune |
| WL11 (49×15) | WL1/WL2 (61,37 lei) | secțiunea se încadrează între 38×18 și 40×20 |
| WL12 (24,5×11) | WL7 (32,59 lei) | secțiunea cea mai apropiată, 25×13 |

FL13 apărea în exportul vechi cu promoție (65,91 lei). Pe site, promoția s-a încheiat, deci feed-ul are prețul actual, 73,23 lei.

## Descrieri
Descrierile vin din `seo/seo.json`, cu codurile DF. Față de varianta de pe site am făcut următoarele modificări:
- Am scos linkurile, pe care eMAG nu le acceptă.
- Am scos secțiunile de cross-sell („Completează-l cu”, „Profile care se potrivesc”) și pe cele care promovează magazinul.
- Am scos rândurile „Comercializat de” și „Cod produs magazin”.

IL10 BLACK nu avea fișă SEO, așa că am construit-o pornind de la IL10. La ambele variante BLACK, textul spune acum „finisaj negru semimat din fabrică”, conform fișei NOËL & MARQUET, în loc de „preamorsat, de vopsit”. Imaginile SVG (desenele tehnice) sunt excluse, pentru că eMAG acceptă doar JPG/PNG. Am verificat toate URL-urile de imagini și toate răspund cu HTTP 200.

## De confirmat la încărcare
- Categoria eMAG exactă (coloana conține doar o propunere) și caracteristicile obligatorii ale categoriei.
- Prețul minim și prețul maxim cerute de eMAG: sunt decizii comerciale, nu le-am completat.
- Pozele noi de test „nisipiu” (`decoflairhub-test-nisipiu/`, pentru NA147, NA108 și NA118) nu sunt publicate la un URL și nu sunt încă aprobate. Feed-ul folosește galeria publică.

## Refacere
```bash
python3 emag-feed-2026-12/build.py            # cu prețuri live
python3 emag-feed-2026-12/build.py --offline  # cu prețurile din exportul de catalog
```
