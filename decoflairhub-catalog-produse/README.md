# Catalog de produse Deco&Flair Hub 2027

Catalogul digital și tipăribil pentru decoflairhub.ro. **Ediția completă** este sursa. Din ea se extrag volumele **Interior** și **Exterior**, 14 **ghiduri scurte** (câte unul pentru fiecare capitol) și 4 **reels** pentru social media. Gamele nu se amestecă: fiecare volum are copertă, cuprins, legendă, capitole și ghid de montaj proprii.

Paleta imaginilor este pală: crem, gri cald, salvie și albastru deschis, fără pereți roz, mov sau culori saturate. Identitatea vizuală urmează site-ul: sigla nouă (simbolul bronz și „Deco&Flair HUB”), fontul Roboto și paleta caldă. Capitolele sunt numerotate continuu, 01–08 la interior și 09–14 la exterior. Paginile poartă numerotarea ediției complete și în volumele extrase, astfel că trimiterile din cuprins rămân valabile. Catalogul nu afișează numărul de produse.

## Livrare

| Fișier | Pagini | Pentru |
|---|---|---|
| `livrare/DecoFlairHub-Catalog-Complet-2027.pdf` | 104 | trimis clienților, descărcare de pe site |
| `livrare/DecoFlairHub-Catalog-Interior-2027.pdf` | 68 (p. 03–70) | clienți de amenajări interioare |
| `livrare/DecoFlairHub-Catalog-Exterior-2027.pdf` | 34 (p. 71–104) | clienți de fațade |
| `livrare/ghiduri/Ghid-NN-*.pdf` | 5–17 | un capitol, cu copertă proprie și pagină finală cu QR |
| `livrare/reels/Reel-0N-*.mp4` | 17 s | 1080 × 1920, 30 fps, fără sunet, cu copertă JPG |
| `livrare/*-print.pdf` | aceleași | tipografie: imagini la rezoluție mare, bleed 3 mm, semne de tăiere, TrimBox/BleedBox setate; coala 236 × 323 mm (nu se comit, se generează) |

Format A4 portret, fonturi încorporate (TrueType), fără prețuri și fără date de contact în afară de site. Ultima pagină are un cod QR spre decoflairhub.ro.

Reels:

1. **Reel-01: 5 detalii care schimbă o cameră.** Cornișe, lumină indirectă, chenare, panouri și rozete.
2. **Reel-02: Câte chenare încap pe peretele tău?** Compoziția pe un perete de 4 m și pe unul de 2 m, desenată animat, plus regulile de distanță.
3. **Reel-03: Fațada începe cu ferestrele.** Ancadramente, solbancuri, cornișe și pilaștri.
4. **Reel-04: Noul catalog 2027.** Răsfoirea paginilor reale și îndemnul de descărcare.

Reels-urile nu au numerotare pe ecran. Muzica se alege în aplicație, la publicare.

## Structură

- **Interior**: Cornișe decorative (discrete, medii, ample), Lumină indirectă, Chenare de perete, Panouri de perete, Plinte și profile de finisare, Rozete de tavan, Pilaștri și ancadramente, Montaj (adezivi și unelte).
- **Exterior**: Ancadramente pentru ferestre; Solbancuri, chei de boltă și console; Cornișe și brâuri; Pilaștri, coloane și colțare; Termosistem, ornamente și garduri; Montaj la exterior (sistemul ADRo).
- Fiecare capitol are o deschidere foto pe toată pagina, o pagină de introducere cu reguli de alegere (înălțimea cornișei după tavan, compoziția chenarelor, diametrul rozetei) și fișele produselor: imagine, secțiune tehnică, cod de comandă, denumire, dimensiuni și pictograme de proprietăți. Între fișe sunt pagini-galerie cu ambianțe.

## Surse de date și imagini

- `date/produse.json`: lista publicată pe decoflairhub.ro (cod, denumire, categorie, zonă, dimensiuni), completată cu datele tehnice ale gamei de interior. Se generează cu `scripts/date.py`, care descarcă și imaginile în `cache/` (ignorat de git).
- Interior: packshot, secțiune SVG și fotografii de ambianță ale fiecărui produs (galeria produsului). Legenda fiecărei fotografii numește produsul din imagine.
- Exterior: randările, secțiunile și aplicările din `decoflairhub-selectie-exterior/imagini/`, plus fotografiile de pe site. Imaginile de ambianță vin din `biblioteca-comuna/decoflair-inspiratie-50` și `catalog-fatade`; sunt marcate „Imagine de ambianță”.
- Textele sunt scrise în română pentru catalog. Afirmațiile tehnice vin din fișele produselor: amorsare, rezistențe, clasa de foc, materialul profilelor de exterior și pașii de montaj ADRo.

## Regenerare

```bash
python3 decoflairhub-catalog-produse/scripts/date.py          # date + imagini în cache/ (o singură dată)
python3 decoflairhub-catalog-produse/scripts/build.py         # ediția completă, apoi volumele și ghidurile extrase din ea
python3 decoflairhub-catalog-produse/scripts/reels.py         # cele 4 reels (după build, reelul 4 folosește PDF-ul complet)
python3 decoflairhub-catalog-produse/scripts/build.py --calitate digital --fara-pdf   # doar HTML, rapid
```

Fișierele folosite la generare:

- `scripts/continut.py`: textele, capitolele și imaginile alese;
- `scripts/imagini.py`: pregătirea imaginilor;
- `src/catalog.css`: machetarea;
- `scripts/pdf.cjs`: exportul PDF prin Chromium;
- `scripts/reels.py`: reels-urile (PIL și ffmpeg).

Fontul din `fonturi/` este Roboto (licență OFL), fontul site-ului, în instanțe statice TrueType, ca să se încorporeze curat în PDF. Simbolul siglei este în `assets/simbol.svg`, vectorizat după cel de pe site.

Produsele fără imagine (DFST108, fierăstrăul de 60 cm) apar cu un câmp neutru care poartă codul produsului. Când vor exista fotografii, adăugați-le în `cache/site/` sau în selecția de exterior și rulați din nou build-ul.
