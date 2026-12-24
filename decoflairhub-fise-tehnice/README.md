# Fișe tehnice în română pentru decoflairhub.ro

| Document (ediția originalului) | Livrare, în `livrare/` | Pagini |
|---|---|---|
| Manual cap. 5, Profile pentru iluminat (01·2026) | `manual-montaj-profile-pentru-iluminat-…-ro.pdf` | 14 |
| Manual cap. 6, Elemente flexibile (01·2026) | `manual-montaj-elemente-flexibile-…-ro.pdf` | 2 |
| Manual cap. 7, Elemente decorative (01·2026) | `manual-montaj-elemente-decorative-…-ro.pdf` | 5 |
| Fișă ARSTYL® FLEX · WALLSTYL® FLEX (02-2026) | `fisa-tehnica-arstyl-flex-wallstyl-flex-…-ro.pdf` | 3 |
| Fișă ARSTYL® (05-2023) | `fisa-tehnica-arstyl-…-ro.pdf` | 4 |
| Fișă WALLSTYL® (01-2026) | `fisa-tehnica-wallstyl-noel-marquet-ro.pdf` | 4 |
| Fișă WALLSTYL® finished black (05-2023) | `fisa-tehnica-wallstyl-finisat-negru-…-ro.pdf` | 3 |
| Fișă NOMASTYL® (05-2023) | `fisa-tehnica-nomastyl-…-ro.pdf` | 3 |
| Fișă ADEFIX® (05-2023, original EN/IT/ES/PT) | `fisa-tehnica-adefix-noel-marquet-ro.pdf` | 3 |
| Fișă ADEFIX® PLUS (05-2023) | `fisa-tehnica-adefix-plus-…-ro.pdf` | 3 |

Originalele sunt în `surse/`. JPG-ul cu același nume este previzualizarea primei pagini.

## Regenerare
`node extrage.cjs` scoate grafica vectorială din originale (cere `pdftocairo`). Apoi:
- `node build-flex.cjs`: documentele FLEX
- `node build-fise.cjs`: celelalte șase fișe tehnice
- `node build-manuale.cjs`: manualele 5 și 7

Fonturile, siglele și rândurile de tabel comune sunt în `comun.cjs`.

## Regulile seriei
- Marca, desenele și valorile producătorului rămân neschimbate. Sigla Deco&Flair Hub apare în subsol, cu „Distribuitor în România”.
- Fonturile originale (Miller Display, Helvetica LT Pro) sunt comerciale și sunt încorporate parțial, fără ă, ș, ț. Titlurile ARSTYL/WALLSTYL păstrează conturul original. Restul folosește TeX Gyre Heros, Inter Tight Light, Libre Caslon Display și Montserrat, toate cu licență liberă.
- Termeni: cornice = cornișă, chair rail = brâu, skirting = plintă, wall panel = panou de perete, filler = chituire, mitre box = cutie de tăiat la unghi, ceiling center = rozetă, cover skirting = plintă de acoperire, protractor = echer reglabil.

## Diferențe în originale, de confirmat cu NMC
1. Fișa tehnică are la montajul pe perete doar un „20” izolat, fără tabel. L-am înlocuit cu trimiterea la manual, unde tabelul este complet.
2. Toleranța la lungime este ± 30 mm la produsele flex (pag. 2 din original) și ± 5 mm la profile (pag. 4). Ambele sunt păstrate.
3. Z1360 FLEX apare în manual, dar lipsește din tabelul fișei tehnice. Nu a fost adăugat.
4. Curățarea ADEFIX PLUS: terebentină în EN/FR/NL, înlocuitor de terebentină (white spirit) în DE. S-a tradus „terebentină”.
5. Manualul trimite la capitolele „Consumul de adeziv” și „Cornișe”, care nu fac parte din acest PDF. La fel, manualele 5 și 7 trimit la „Consumul de adeziv” și „Finisaj”.
6. Difuzorul profilelor IL10/11/12: policarbonat în fișa finished black (2023), ABS – OPAL în manualul 5 (2026).
7. Rozetele ARSTYL: „pentru interior” în fișă, dar manualul 7 permite și exteriorul, cu grund sintetic și DOMOSTYL.
8. Termenul pentru vopseaua de finisaj în manualul 7: 4 săptămâni la rozete, 2 săptămâni la pilaștri.
9. NOMASTYL: „rezistent la apă” și, în aceeași fișă, „evitați contactul direct cu apa”.
10. Fișa ARSTYL (2023) listează ca flexibile Z1, Z18, Z30, Z31 și Z32; de verificat cu gama FLEX 2026.
11. Fișa ARSTYL dă duritatea ≈ 30/25/22 fără unitate de măsură. A rămas așa.
12. Pilaștrii ARSTYL apar numai în descrierea germană, nu și în EN/FR/NL. Fișa română urmează versiunea engleză.
13. Fișa finished black nu are clasă de reacție la foc.
