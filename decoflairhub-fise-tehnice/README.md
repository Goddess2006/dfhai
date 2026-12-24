# Fișe tehnice în română pentru decoflairhub.ro

| Document | Original | Livrare | Pagini |
|---|---|---|---|
| Manual de montaj, cap. 6 Elemente flexibile, 01·2026 | `surse/…installation-manual-en.pdf` | `livrare/manual-montaj-…-ro.pdf` | 2 |
| Fișă tehnică ARSTYL® FLEX · WALLSTYL® FLEX, 02-2026 | `surse/…tds-…-en-de-fr-nl.pdf` | `livrare/fisa-tehnica-…-ro.pdf` | 3 (originalul are 4, în patru limbi) |

JPG-ul cu același nume este previzualizarea primei pagini.

## Regenerare
`node extrage.cjs` scoate grafica vectorială din originale (cere `pdftocairo`), apoi `node build.cjs` scrie PDF-urile. Textele sunt în `build.cjs`.

## Regulile seriei
- Marca, desenele și valorile producătorului rămân neschimbate. Sigla Deco&Flair Hub apare în subsol, cu „Distribuitor în România”.
- Fonturile originale (Miller Display, Helvetica LT Pro) sunt comerciale și sunt încorporate parțial, fără ă, ș, ț. Titlurile ARSTYL/WALLSTYL păstrează conturul original. Restul folosește TeX Gyre Heros, Inter Tight Light, Libre Caslon Display și Montserrat, toate cu licență liberă.
- Termeni: cornice = cornișă, chair rail = brâu, skirting = plintă, wall panel = panou de perete, filler = chituire, mitre box = cutie de tăiat la unghi.

## Diferențe în originale, de confirmat cu NMC
1. Fișa tehnică are la montajul pe perete doar un „20” izolat, fără tabel. L-am înlocuit cu trimiterea la manual, unde tabelul este complet.
2. Toleranța la lungime este ± 30 mm la produsele flex (pag. 2 din original) și ± 5 mm la profile (pag. 4). Ambele sunt păstrate.
3. Z1360 FLEX apare în manual, dar lipsește din tabelul fișei tehnice. Nu a fost adăugat.
4. Curățarea ADEFIX PLUS: terebentină în EN/FR/NL, înlocuitor de terebentină (white spirit) în DE. S-a tradus „terebentină”.
5. Manualul trimite la capitolele „Consumul de adeziv” și „Cornișe”, care nu fac parte din acest PDF.
