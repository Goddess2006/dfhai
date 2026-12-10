# Deco&Flair Hub · Listare și ofertare

[Deschide spațiul privat](https://decoflairhub-listare-ofertare.nmcromania-5784.chatgpt.site)

Pagina HTML reunește calculatorul original de ofertă NMC și Deco&Flair, listările de exterior și interior și comparatorul comun cu Dedeman. Din comparator, codul produsului deschide fișa editabilă. Din fișă, butonul „Adaugă la oferta Deco&Flair” preia codul și prețul de la momentul adăugării. Prețurile din rândurile deja adăugate pot fi editate în calculator.

În pagina găzduită, prefixul, decizia de listare, clasa, codul nou, prețul și nota se salvează în baza comună. Modificările se văd în comparator imediat în sesiunea curentă și în celelalte sesiuni conectate după sincronizare. Schimbările simultane ale unor câmpuri diferite se păstrează ambele. Pentru același câmp se păstrează ultima valoare primită de server. Pagina arată starea sincronizării și reîncearcă automat în caz de întrerupere. Descărcările CSV includ alegerile curente. Ofertele, ciornele, avizele și borderourile folosesc în continuare stocarea locală din calculator.

Sursele din depozit includ selecțiile și prețurile de lansare de exterior. Modificările făcute în baze private ale artefactelor Claude au nevoie de un export din acele artefacte pentru migrare. Referința Dedeman vine din snapshot-urile versionate ale celor două selecții.

## Actualizarea surselor HTML și a cataloagelor

Din rădăcina depozitului rulează:

```bash
python3 decoflairhub-lucru/build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory decoflairhub-lucru/dist/client
```

[Previzualizare locală](http://127.0.0.1:8765/). Previzualizarea salvează deciziile în browser. Imaginile folosesc URL-urile originale din cataloage.

Build-ul preia versiunea curentă a calculatorului din `nmc-calculator-oferta/` și datele de listare și Dedeman din cele două proiecte `decoflairhub-selectie-*/`. Prețul implicit curent de exterior este preluat din CSV-ul de listare când există pentru codul de bază. La interior se pornește de la prețul de pe site, iar coloana „Țintă” rămâne disponibilă pentru decizia comercială. Regenerarea și publicarea unei noi versiuni la același Site actualizează interfața și cataloagele. Baza D1 păstrează modificările comerciale pe produs și câmp între publicări.
