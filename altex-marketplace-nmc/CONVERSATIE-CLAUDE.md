# Listare Altex NMC: rezumatul conversației cu Claude Code (08–09.12.2026), pentru preluare de către Codex

Utilizatorul a cerut ca acest rezumat să fie disponibil pentru Codex, ca să poată prelua lucrul.

## 1. Cererile utilizatorului, în ordine

1. **08.12:** „Vreau să listez în Altex Marketplace produse de pe nmcromania.ro”, cu codurile IL10, WL3, Z17, Z19, WT17, WT10, Nomastyl SL, IL12, IL3, IL4, FL9, FL1, FD2, WD2, FL1 Flex, WD2 Flex, WD4, WL11, WL7, Z13, Z13 Flex, Z10 și seturile Z101 și Z103. A cerut „documentele de listare directă cu toate datele necesare, inclusiv rubrica de listare” și „descriere unică de produse, optimizată SEO, full, ca un specialist de renume mondial”.
2. **08.12:** a trimis șablonul oficial Altex `plinte_izolatii_si_accesorii_parchet_20261208050920.xlsm`, cu cererea: „modifică fișierul anterior fix pe această structură, ca să îl pot încărca direct”.
3. **09.12:** „vreau să vadă Codex această conversație, ca să poată prelua”.

## 2. Ce a livrat Claude

### Etapa 1: pachetul de conținut (`altex-marketplace-nmc/`, commit afa5bf7)
- Datele au fost extrase de pe paginile nmcromania.ro la 08.12.2026, în `tools/sursa-nmcromania.json`: EAN, dimensiuni, material, preț cu și fără TVA, stoc, 70 de URL-uri de imagini originale. Z17 și Z13 lipseau din `nmc-calculator-oferta/data/catalog.json`; au fost găsite prin căutare pe site.
- `continut.py` conține 24 de texte originale: titlu SEO, descriere scurtă, cuvinte cheie și descriere HTML de circa 250–350 de cuvinte. Unicitatea a fost măsurată cu secvențe de 5 cuvinte: maximum 4% între produse și 0–1,7% față de textele de pe nmcromania.ro.
- `build.py` produce `Listare-Altex-NMC.xlsx` (format propriu, cu 6 foi), `descrieri/<COD>.html`, `imagini/<COD>/` (prima imagine pătrată, 1500 px, pe fundal alb) și `previzualizare.html`.

### Etapa 2: fișierul de import în șablonul Altex (09.12)
- `sablon-altex/`: șablonul primit de la utilizator, nemodificat.
- `altex_import.py` → **`altex-import/NMC-Altex-plinte_izolatii_si_accesorii_parchet.xlsm`**, gata de încărcat.
  - Se modifică doar `xl/worksheets/sheet1.xml`, rândurile 6–29. Celelalte părți ale arhivei (Valori, stiluri, VBA, validări) rămân identice byte cu byte cu șablonul, în aceeași ordine.
  - Verificări automate: fiecare valoare din câmpurile Select și Multiselect există în foaia `Valori`; **toate coloanele „Obligatoriu” sunt completate**; EAN-ul are 13 cifre și e scris ca text; fișierul e recitit și comparat cu valorile scrise. Fișierul a fost deschis și în LibreOffice (24 de rânduri), iar toate cele 70 de URL-uri de imagini răspund.

## 3. Relația cu migrarea făcută de Codex (`altex-listare-2026-12/`, commit 70e7b61)

Codex a migrat, tot pe 08.12, fișierul `Listare-Altex-NMC.xlsx` în același șablon, fără să presupună nimic. Din această cauză a lăsat goale câmpuri **obligatorii**, deci fișierul lui nu poate fi încărcat direct:

| Câmp obligatoriu | Codex | Claude (fișierul gata de import) |
|---|---|---|
| AW: preț minim de vânzare | gol (24) | = prețul de vânzare de pe nmcromania.ro (nu permite scăderi automate sub prețul de raft) |
| BA: timp de livrare (zile) | gol (24) | `3`, termenul propus inițial |
| G: canal cablu | gol (18) | `Da` pentru IL10, FL1, FD2, WD2, Z13, Z13 Flex, FL1 Flex, WD2 Flex; `Nu` pentru cornișe, brâuri fără canal și colțare |
| I/J: grosime colțare Z101/Z103 | gol | 18 mm: secțiunea brâului Z10 pe care se montează. coving.online dă 18 x 200 x 200 mm pentru Z101 |

Câmpuri opționale completate în plus de Claude:
- **GPSR:** producătorul „NMC sa (Noël & Marquet)”, cu adresa Gert-Noël-Strasse, 4731 Eynatten, Belgia (de verificat), și un text de informații de siguranță.
- **URL-ul produsului** de pe nmcromania.ro.
- **Fluid description:** „Nu”.

Restul (titluri, descrieri, prețuri, stoc, 70 de imagini) este identic în cele două fișiere, pentru că provine din aceeași sursă.

**Recomandare pentru preluare:** folosiți `altex-marketplace-nmc/altex-import/NMC-Altex-plinte_izolatii_si_accesorii_parchet.xlsm` pentru încărcare. Anexa lui Codex (`altex-listare-2026-12/out/Anexa-...xlsx`) rămâne utilă ca audit.

## 4. Încă deschise (de confirmat cu utilizatorul)

1. Prețul minim (AW) și timpul de livrare (BA) sunt valori implicite, nu decizii comerciale confirmate.
2. Greutatea și dimensiunile coletelor (Y, AD–AG, opționale) nu au fost completate; trebuie măsurate. O bară de 2 m înseamnă colet lung.
3. Z101: site-ul dă 200 x 200 mm, desenul tehnic arată 232 mm.
4. Adresa GPSR a producătorului NMC trebuie verificată. Adresa de e-mail GPSR lipsește (e opțională).
5. Stoc: WD2 Flex = 1, Z13 Flex = 24 la extragere. Prețurile și stocurile sunt din 08.12.2026; reverificați înainte de import.
6. Prețul trebuie ajustat după comisionul Altex, dacă e cazul.
7. Nu s-a încărcat nimic în portalul Altex și nu s-au executat macrocomenzile.

## 5. Reproducere

```bash
cd altex-marketplace-nmc
python3 build.py          # conținut, descrieri, imagini, Listare-Altex-NMC.xlsx, previzualizare
python3 altex_import.py   # XLSM-ul gata de import, în șablonul Altex
```

Pentru a schimba o valoare implicită (preț minim, livrare, adresă GPSR), editați constantele de la începutul `altex_import.py`. Pentru texte, editați `continut.py` și rulați ambele scripturi.
