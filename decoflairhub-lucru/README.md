# Deco&Flair Hub · Listări și comparator

[Deschide pagina HTML de distribuit](https://decoflairhub-listare-ofertare.nmcromania-5784.chatgpt.site/listari.htm)

Linkul oferă acces de consultare la listările de exterior și interior, comparatorul Dedeman și descărcarea CSV. Accesul se acordă destinatarilor prin adresele lor de e-mail din setările Site-ului. Din comparator, codul produsului deschide fișa acestuia. În pagina partajată, notele de lucru sunt vizibile doar proprietarului.

Proprietarul intră prin „Autentificare pentru editare”, cu contul ChatGPT care deține Site-ul. Prefixul, decizia de listare, clasa, codul nou, prețul și nota se salvează în baza comună D1. Modificările se văd în comparator imediat în sesiunea de editare și după sincronizare pentru vizitatori. Schimbările simultane ale unor câmpuri diferite se păstrează ambele. Pentru același câmp se păstrează ultima valoare primită de server. Pagina arată starea sincronizării și reîncearcă automat în caz de întrerupere.

Sursele din depozit includ selecțiile și prețurile de lansare de exterior. Modificările făcute în bazele private ale artefactelor Claude au nevoie de un export din acele artefacte pentru migrare. Referința Dedeman vine din snapshot-urile versionate ale celor două selecții.

## Actualizarea surselor HTML și a cataloagelor

Din rădăcina depozitului rulează:

```bash
python3 decoflairhub-lucru/build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory decoflairhub-lucru/dist/client
```

[Previzualizare locală](http://127.0.0.1:8765/listari.htm). Previzualizarea salvează deciziile în browser. Imaginile folosesc URL-urile originale din cataloage.

Build-ul preia datele de listare și Dedeman din cele două proiecte `decoflairhub-selectie-*/`. Prețul implicit curent de exterior este preluat din CSV-ul de listare când există pentru codul de bază. La interior se pornește de la prețul de pe site, iar coloana „Țintă” rămâne disponibilă pentru decizia comercială. Regenerarea și publicarea unei noi versiuni la același Site actualizează interfața și cataloagele. Baza păstrează modificările comerciale pe produs și câmp între publicări. Variabila de mediu `LISTARE_EDITOR_EMAIL` identifică proprietarul autorizat să editeze.
