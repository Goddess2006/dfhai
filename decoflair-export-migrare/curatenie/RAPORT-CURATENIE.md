# Raport curățenie catalog decoflair.ro

Generat: 2026-12-09 15:07. Produse analizate: **998** (paginile publice ale site-ului).

## Recomandări

| Recomandare | Produse |
|---|---:|
| OK | 776 |
| CURATA INAINTE DE IMPORT | 222 |

Regula: „NU IMPORTA” = preț 0 + fără imagine, fără imagine + fără descriere, sau duplicat real (același cod și același nume; rămâne varianta cu scorul cel mai bun). Codurile duplicate cu nume diferite (mostră vs. rolă, diametre diferite, arcadă vs. ancadrament din același profil) rămân „de curățat”: au nevoie de cod unic. „CURATA INAINTE DE IMPORT” = are cel puțin o problemă blocantă sau de curățat (vezi tabelul). Coloana `decizie_finala` din CSV e pentru decizia ta.

## Probleme găsite

| Cod | Problemă | Gravitate | Produse |
|---|---|---|---:|
| `COD_DUPLICAT` | Cod produs (model) folosit la mai multe produse – pe platforma nouă SKU-ul trebuie să fie unic | blocantă | 91 |
| `PRET_ZERO` | Preț 0 (apare „Solicită ofertă”) | blocantă | 9 |
| `FARA_IMAGINE` | Nicio imagine de produs | blocantă | 5 |
| `DESCRIERE_DUPLICAT` | Descriere identică cu a altor produse | informativă | 488 |
| `STOC_INDISPONIBIL` | Fără stoc afișat | informativă | 428 |
| `FARA_PRODUCATOR` | Fără producător | informativă | 338 |
| `FARA_META_DESCRIERE` | Fără meta description | informativă | 289 |
| `COD_NESTANDARD` | Cod lipsă, doar cifre sau cu spații (ex. „NA117 1.25”, „Super Heavy”) – de verificat la recodificare | informativă | 142 |
| `META_TITLE_DUPLICAT` | Meta title identic cu al altui produs | informativă | 74 |
| `FARA_EAN` | Fără EAN | informativă | 73 |
| `O_SINGURA_IMAGINE` | O singură imagine | informativă | 71 |
| `MOSTRA` | Produs „Mostră” (decide dacă migrează ca produs separat sau ca variantă) | informativă | 15 |
| `HTML_INLINE_STYLE` | Descriere cu stiluri inline / fonturi copiate | informativă | 10 |
| `EAN_DUPLICAT` | EAN folosit la mai multe produse | de curățat | 79 |
| `SLUG_NON_ASCII` | URL cu diacritice / caractere speciale | de curățat | 75 |
| `EAN_INVALID` | EAN cu cifră de control greșită | de curățat | 31 |
| `FARA_ATRIBUTE` | Fără specificații (atribute) | de curățat | 23 |
| `FARA_CATEGORIE` | Nu apare în nicio categorie de produs | de curățat | 17 |
| `NUME_INCONSISTENT_COD` | Numele sau slug-ul conține alt cod decât codul produsului | de curățat | 7 |
| `NUME_E_COD` | Numele produsului e doar codul / prea scurt | de curățat | 6 |
| `DESCRIERE_SCURTA` | Descriere scurtă (sub 250 de caractere) | de curățat | 2 |

## Pe categorii

| Categorie | Produse | OK | De curățat | Nu importa | Scor mediu |
|---|---:|---:|---:|---:|---:|
| Adezivi si accesorii | 11 | 8 | 3 | 0 | 89 |
| Fara categorie | 17 | 0 | 17 | 0 | 33 |
| Panel decorativ Dolce&Gabbana Casa | Tapet premium | 1 | 1 | 0 | 0 | 85 |
| Profile decorative exterior > Ancadramente | 121 | 84 | 37 | 0 | 91 |
| Profile decorative exterior > Arcade Decorative din Polistiren – Exterior | 4 | 0 | 4 | 0 | 46 |
| Profile decorative exterior > Brau decorativ exterior | 6 | 0 | 6 | 0 | 66 |
| Profile decorative exterior > Capace gard | 6 | 4 | 2 | 0 | 94 |
| Profile decorative exterior > Capiteluri polistiren | 7 | 6 | 1 | 0 | 94 |
| Profile decorative exterior > Chei de bolta polistiren | 18 | 13 | 5 | 0 | 96 |
| Profile decorative exterior > Coloane decorative exterior | 58 | 24 | 34 | 0 | 80 |
| Profile decorative exterior > Coltare polistiren exterior | 10 | 10 | 0 | 0 | 100 |
| Profile decorative exterior > Cornisa decorativa exterior | 37 | 33 | 4 | 0 | 95 |
| Profile decorative exterior > Frontoane | 3 | 0 | 3 | 0 | 46 |
| Profile decorative exterior > Ornamente polistiren 3D | 22 | 20 | 2 | 0 | 95 |
| Profile decorative exterior > Solbanc | 58 | 42 | 16 | 0 | 94 |
| Profile decorative exterior > Termosistem decorativ | 29 | 29 | 0 | 0 | 97 |
| Profile decorative interior | 3 | 2 | 1 | 0 | 96 |
| Profile decorative interior > Adezivi profiluri decorative | 4 | 3 | 1 | 0 | 96 |
| Profile decorative interior > Bagheta polistiren | 22 | 21 | 1 | 0 | 99 |
| Profile decorative interior > Brau decorativ interior | 29 | 28 | 1 | 0 | 99 |
| Profile decorative interior > Chenare decorative perete | 13 | 7 | 6 | 0 | 94 |
| Profile decorative interior > Cornisa decorativa interior | 84 | 80 | 4 | 0 | 100 |
| Profile decorative interior > Panouri decorative 3D | 14 | 14 | 0 | 0 | 99 |
| Profile decorative interior > Plinta | 34 | 30 | 4 | 0 | 98 |
| Profile decorative interior > Profil Decorativ Flexibil | 14 | 14 | 0 | 0 | 100 |
| Profile decorative interior > Profil banda led | 8 | 8 | 0 | 0 | 100 |
| Profile decorative interior > Rozeta | 26 | 20 | 6 | 0 | 98 |
| Profile decorative interior > Scafa tavan | 16 | 16 | 0 | 0 | 100 |
| Riflaje Acustice 3D | 3 | 0 | 3 | 0 | 79 |
| Roberto Cavalli 8 | 1 | 1 | 0 | 0 | 85 |
| Tapet | 99 | 59 | 40 | 0 | 84 |
| Tapet > Adeziv pentru tapet | 3 | 0 | 3 | 0 | 67 |
| Tapet > Dolce & Gabbana | 12 | 12 | 0 | 0 | 91 |
| Tapet > Tapet Decori & decori > Tapet Carrara 3 | 48 | 48 | 0 | 0 | 88 |
| Tapet > Tapet Decori & decori > Tapet Carrara Best | 26 | 8 | 18 | 0 | 67 |
| Tapet > Tapet Emiliana | 48 | 48 | 0 | 0 | 87 |
| Tapet > Tapet Roberto Cavalli > Tapet Roberto Cavali 8 | 83 | 83 | 0 | 0 | 87 |

## Coduri duplicate

| Cod | Produse (ID – nume) |
|---|---|
| ADRO-KIT A+B | 84467 – Adro-Kit A+B Ext 3kg<br>84529 – Adro-Kit A+B Ext 6kg |
| C82603 | 84514 – Mostra tapet Carrara Best - 82603<br>83393 – Tapet Carrara Best - 82603 |
| C82605 | 84512 – Mostra tapet Carrara Best - 82605<br>83395 – Tapet Carrara Best - 82605 |
| C82608 | 84510 – Mostra tapet Carrara Best - 82608<br>83397 – Tapet Carrara Best - 82608 |
| C82636 | 84500 – Mostra tapet Carrara Best - 82636<br>83412 – Tapet Carrara Best - 82636 |
| C82639 | 84504 – Mostra tapet Carrara Best - 82639<br>83414 – Tapet Carrara Best - 82639 |
| C82657 | 84502 – Mostra tapet Carrara Best - 82657<br>83425 – Tapet Carrara Best - 82657 |
| C82667 | 84508 – Mostra tapet Carrara Best - 82667<br>83428 – Tapet Carrara Best - 82667 |
| C82670 | 84518 – Mostra tapet Carrara Best - 82670<br>83430 – Tapet Carrara Best - 82670 |
| C82672 | 84506 – Mostra tapet Carrara Best - 82672<br>83432 – Tapet Carrara Best - 82672 |
| C83602 | 84516 – Mostra tapet Carrara Best - 83602<br>83338 – Tapet Carrara Best - 83602 |
| C85601 | 84524 – Mostra tapet Carrara Best - 85601<br>84521 – Tapet Carrara Best - 85601 |
| C85604 | 84525 – Mostra tapet Carrara Best - 85604<br>84522 – Tapet Carrara Best - 85604 |
| C85606 | 84526 – Mostra tapet Carrara Best - 85606<br>84520 – Tapet Carrara Best - 85606 |
| C85607 | 84527 – Mostra tapet Carrara Best - 85607<br>84519 – Tapet Carrara Best - 85607 |
| C85614 | 84528 – Mostra tapet Carrara Best - 85614<br>84523 – Tapet Carrara Best - 85614 |
| NA104 | 77547 – Ancadrament decorativ fereastra NA104 120X30X2000<br>84459 – Arcada decorativa NA104 |
| NA118 | 77544 – Ancadrament decorativ fereastra NA118 120X40X2000<br>84460 – Arcada decorativa NA118 |
| NA121 | 77677 – Ancadrament decorativ fereastra NA121 150X40X2000<br>84461 – Arcada decorativa NA121 |
| NA214 | 84462 – Arcada decorativa NA214<br>84611 – Ancadrament decorativ fereastra NA214 120x30x2000 |
| NC103 | 77564 – Cornisa decorativa exterior NC103 190X50X2000<br>84463 – Fronton decorativ NC103 |
| NC104 | 77626 – Cornisa decorativa exterior NC104 220X80X2000<br>84464 – Fronton decorativ NC104 |
| NC158 | 79222 – Cornisa decorativa exterior NC158 200X127X2000<br>84466 – Fronton decorativ NC158 |
| NFC101 | 84468 – Coloana decorativa NFC101 Ø200×2500 mm<br>84476 – Coloana decorativa NFC101 Ø250×2500 mm<br>84484 – Coloana decorativa NFC101 Ø300×2500 mm<br>84492 – Coloana decorativa NFC101 Ø350×2500 mm |
| NFC102 | 84469 – Coloana decorativa NFC102 Ø200×2500 mm<br>84477 – Coloana decorativa NFC102 Ø250×2500 mm<br>84485 – Coloana decorativa NFC102 Ø300×2500 mm<br>84493 – Coloana decorativa NFC102 Ø350×2500 mm |
| NFC103 | 84470 – Coloana decorativa NFC103 Ø200×2500 mm<br>84478 – Coloana decorativa NFC103 Ø250×2500 mm<br>84486 – Coloana decorativa NFC103 Ø300×2500 mm<br>84494 – Coloana decorativa NFC103 Ø350×2500 mm |
| NFC104 | 84471 – Coloana decorativa NFC104 200×2500 mm<br>84479 – Coloana decorativa NFC104 250×2500 mm<br>84487 – Coloana decorativa NFC104 300×2500 mm<br>84495 – Coloana decorativa NFC104 350×2500 mm |
| NFC105 | 84472 – Coloana decorativa NFC105 200×2500 mm<br>84480 – Coloana decorativa NFC105 250×2500 mm<br>84488 – Coloana decorativa NFC105 300×2500 mm<br>84496 – Coloana decorativa NFC105 350×2500 mm |
| NFC106 | 84473 – Coloana decorativa NFC106 200×2500 mm<br>84481 – Coloana decorativa NFC106 250×2500 mm<br>84489 – Coloana decorativa NFC106 300×2500 mm<br>84497 – Coloana decorativa NFC106 350×2500 mm |
| NFC111 | 84474 – Coloana decorativa NFC111 Ø200×2500 mm<br>84482 – Coloana decorativa NFC111 Ø250×2500 mm<br>84490 – Coloana decorativa NFC111 Ø300×2500 mm<br>84498 – Coloana decorativa NFC111 Ø350×2500 mm |
| NFC112 | 84475 – Coloana decorativa NFC112 Ø200×2500 mm<br>84483 – Coloana decorativa NFC112 Ø250×2500 mm<br>84491 – Coloana decorativa NFC112 Ø300×2500 mm<br>84499 – Coloana decorativa NFC112 Ø350×2500 mm |
| REMA1 | 75749 – Ancadrament decorativ fereastra REMA1 140X30X2000<br>82502 – Brau decorativ polistiren REMA1 140X30X2000 |
| REMA16 | 77606 – Ancadrament decorativ fereastra REMA16 100X30X2000<br>82504 – Brau decorativ polistiren REMA16 100X30X2000 |
| REMA20 | 75741 – Ancadrament decorativ fereastra REMA20 180X35X2000<br>82507 – Brau decorativ polistiren REMA20 180X35X2000 |
| REMA21 | 75735 – Ancadrament decorativ fereastra REMA21 120X25X2000<br>82509 – Brau decorativ polistiren REMA21 120X25X2000 |
| REMA22 | 75738 – Ancadrament decorativ fereastra REMA22 150X30X2000<br>82511 – Brau decorativ polistiren REMA22 150X30X2000 |
| SUPER HEAVY | 83985 – Adeziv Tapet 2.5 KG Super Heavy WALLFIX CONTRACT<br>83986 – Adeziv Tapet 5 KG Super Heavy WALLFIX CONTRACT<br>83987 – Adeziv Tapet 10 KG Super Heavy WALLFIX CONTRACT |

## Nume / URL cu alt cod decât codul produsului

| ID | Cod | Nume | Slug |
|---|---|---|---|
| 82507 | REMA20 | Brau decorativ polistiren REMA20 180X35X2000 | brau-decorativ-polistiren-adro-decor-rema16-180x35x2000 |
| 82986 | LX-141 | Cornisa decorativa Dynamic LX-141 105X95X2000 | cornisa-decorativa-lx14-dynamic |
| 76817 | Z101 | Set coltar decorativ accesoriu Arstyl Z101 pentru profil Z10- 4 BUC. | ornament-decorativz101-arstyl |
| 76823 | Z102 | Set coltar decorativ accesoriu Arstyl Z102 pentru profil Z10- 4 BUC. | ornament-decorativz102-arstyl |
| 76830 | Z103 | Set coltar decorativ accesoriu Arstyl Z103 pentru profil Z10- 4 BUC. | ornament-decorativz103-arstyl |
| 76838 | Z104 | Set ornament decorativ caroiaje accesoriu Arstyl z104 pentru profil Z10- 2 BUC. | coltar-decorativz104-arstyl |
| 75360 | Z42 | Set colt cornisa decorativa poliuretan Z42 174X174X2000 | plinta-decorativa-tavan-arstyl-z42-profil-colt-z41 |

## Limite

- Exportul vede doar ce e public pe site. Produsele dezactivate în admin, prețurile de achiziție, stocurile reale din gestiune, opțiunile ascunse și clienții/comenzile nu apar aici. Pentru ele e nevoie de un export din admin OpenCart (sau din baza de date).
- „Legături” = modulul Journal „Produse asemănătoare / Cumpărate împreună” de pe pagina produsului (relațiile OpenCart). Tab-urile automate „Din aceeași categorie / Același producător” nu sunt exportate, fiind generate automat.
