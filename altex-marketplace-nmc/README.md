# Listare Altex Marketplace: 24 de produse NMC

Pachet de listare directă pe Altex Marketplace pentru profile decorative de interior NMC (Noël & Marquet), cu datele luate de pe nmcromania.ro la 08.12.2026.

## Fișierul de încărcat pe Altex

**`altex-import/NMC-Altex-plinte_izolatii_si_accesorii_parchet.xlsm`** este șablonul oficial Altex („Plinte, izolatii si accesorii parchet”), completat cu cele 24 de produse pe rândurile 6–29, cu toate câmpurile obligatorii. Se regenerează cu `python3 altex_import.py`. Ipotezele și diferențele față de migrarea Codex sunt în [CONVERSATIE-CLAUDE.md](CONVERSATIE-CLAUDE.md).

## Ce conține

| Fișier | Rol |
|---|---|
| `Listare-Altex-NMC.xlsx` | Documentul de listare, cu 6 foi: Instrucțiuni, Listare produse (45 de câmpuri pe produs), Oferte, Rubrici, Imagini, Control calitate |
| `descrieri/<COD>.html` | Descrierea completă, unică, în HTML simplu (h2, h3, p, ul, strong), cu specificațiile tehnice la final |
| `imagini/<COD>/NMC-<COD>-N.jpg` | 70 de imagini. Imaginea 1 este pătrată, 1500 x 1500 px, pe fundal alb; celelalte sunt desene tehnice și ambiente |
| `previzualizare.html` | Toate listările, așa cum vor arăta: titlu, rubrică, galerie, descriere, SEO |
| `continut.py` | Textele editoriale: titlu, descriere scurtă, cuvinte cheie, descriere |
| `build.py` | Regenerează tot pachetul: `python3 build.py` |
| `tools/sursa-nmcromania.json` | Datele brute extrase: EAN, dimensiuni, material, preț, stoc, URL-uri imagini |

## Produse

| Rubrică propusă | Coduri |
|---|---|
| Profile pentru bandă LED | IL10, IL12, IL3, IL4 |
| Cornișe decorative tavan | Z17, Z19, WT17, WT10, SL (Nomastyl) |
| Plinte decorative | FL9, FL1, FD2 |
| Brâuri și baghete de perete | WD2, WD4, WL3, WL11, WL7, Z13, Z10 |
| Profile flexibile | FL1 Flex, WD2 Flex, Z13 Flex |
| Colțare și ornamente | Z101 (set 4 buc.), Z103 (set 4 buc.) |

## Calitatea textelor

- Fiecare descriere are 245–350 de cuvinte și abordează produsul din alt unghi: problema pe care o rezolvă, unde se potrivește, montajul, combinațiile recomandate.
- Cea mai mare suprapunere dintre două descrieri este de 4% (secvențe de 5 cuvinte). Suprapunerea cu textele de pe nmcromania.ro este de 0–1,7%, deci nu există conținut duplicat.
- Titlurile au 80–98 de caractere și urmează formula: tip + brand + gamă + cod + material + dimensiuni + lungime + culoare.

## De făcut înainte de publicare

1. **Rubrica:** taxonomia Altex nu e publică. Alege în portal rubrica cea mai apropiată de cea propusă sau cere managerului de cont să o creeze.
2. **Șablonul de import:** descarcă din contul de vânzător șablonul pentru rubrica aleasă și copiază coloanele. EAN-ul trebuie lipit ca text.
3. **Greutatea și dimensiunile coletului** (celulele galbene). Bara de 2 m înseamnă colet lung, deci verifică tariful curierului.
4. **Prețul:** valoarea inițială e prețul de pe nmcromania.ro. Ajustează-l după comisionul Altex și transport.
5. **Stocul:** WD2 Flex avea stoc 1, iar Z13 Flex avea stoc 24 la extragere.
6. **Dimensiunea Z101:** site-ul indică 200 x 200 mm, dar desenul tehnic arată 232 mm. Confirmă la NMC.
