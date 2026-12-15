# Deco&Flair Hub

Demo independent pentru noul magazin de profile decorative. Prima pagină pune în relație interiorul și exteriorul prin aceleași proporții, lumină temperată și materiale mate. Cele două game au intrări proprii, iar riflajele completează amenajarea fără să ocupe un al doilea banner principal.

## Pornește demo-ul

[Deschide site-ul de test](https://decoflairhub-demo.nmcromania-5784.chatgpt.site) din orice browser, fără autentificare. Versiunea include 1.117 pagini cu noindex.

Din rădăcina repository-ului:

```bash
python3 decoflairhub-demo/build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory decoflairhub-demo/dist
```

Deschide `http://127.0.0.1:8765/`. Poți deschide și `dist/index.html` direct, însă persistența coșului între pagini este verificată pe HTTP. Scoate pachetul complet din `dist` dacă vrei să-l copiezi pe alt calculator.

## Structură și fluxuri

- Catalogul păstrează cele **41 de categorii**, în ierarhia veche, cu intrări directe pentru interior, exterior, riflaje, tapet și adezivi. Accesăm și **998 de fișe** din instantaneul public din 9 decembrie 2026. Șase fac parte din selecția demonstrativă cu preț, galerie, căutare, sortare și coș de test. Restul ilustrează traseul de migrare, cu detalii de produs și, unde este disponibilă, fotografie încărcată de pe domeniul vechi. Aprobarea listei de vânzare rămâne distinctă de existența unei fișe.
- **Caută după formă** filtrează o selecție de cinci modele după secțiune și utilizare. Clasificarea este făcută manual pentru această selecție. Extinderea depinde de secțiunile tehnice și etichetarea verificate pentru fiecare SKU.
- **Configuratoarele funcționale** estimează barele pentru plinte, chenare și ancadramente. Pentru plinte estimarea pornește de la perimetru minus goluri. La rame se distribuie laturile în bare, cu un adaos orientativ de 5 mm pentru fiecare tăietură, iar rezerva se afișează separat. Lungimea introdusă trebuie confirmată pe fișa profilului. Nu se calculează execuția, prețul de proiect sau transportul.
- **Servicii** leagă consultanța, randările 3D, profilele la comandă și parteneriatele de pagina de contact. **Inspirație** aduce 25 de articole, cinci grupări incluzând pagina principală de blog, portofoliul și ghidurile. Textele și imaginile disponibile local provin din export. Interfața folosește și 13 pagini de brand, pagini de informații și o hartă HTML.
- Pagina de contact preia datele publice verificate pe 10 decembrie 2026. Contul, formularul de retur și newsletterul trimit la operațiunile magazinului actual. Textele de plată, retur și confidențialitate sunt copii pentru revizie înainte de aprobare pe noul site. [Contact Deco&Flair](https://decoflair.ro/contact)
- Magazinul final are nevoie de prețuri și stocuri sincronizate, livrare, plăți, comenzi, facturare, istoric, politici aprobate, transferul imaginilor încă servite de domeniul vechi și validarea fluxului de ofertare.

[Variantele de antet](https://decoflairhub-demo.nmcromania-5784.chatgpt.site/identitate/) se aplică în fila curentă. Varianta implicită păstrează simbolul auriu original și îl așază lângă numele Deco&Flair Hub pe fundalul ivoriu al meniului. Se pot compara sigla integrală pe un antet cărbune și semnătura tipografică pe ivoriu.

## Imagini pentru integrare

Toate se găsesc în `assets/`. Cele cinci ambiente au fost generate pentru acest demo și pot fi folosite în aceleași poziții în artefactul Claude Code, după ce sursa e disponibilă în repo.

| Destinație | Fișiere WebP | Dimensiuni |
|---|---|---|
| Imagine principală · living cu chenare | `living-chenare-{800,1440}.webp` | 800 × 450 / 1440 × 810 |
| Intrare Interior | `interior-chenare-{480,800}.webp` | 480 × 600 / 800 × 1000 |
| Intrare Exterior | `fatada-ancadrament-{480,800}.webp` | 480 × 600 / 800 × 1000 |
| Intrare Riflaje | `riflaj-stejar-ambient-{480,800}.webp` | 480 × 600 / 800 × 1000 |
| Ghid · vedere largă de fațadă | `fatada-ghid-{480,800}.webp` | 480 × 480 / 800 × 800 |

Alt-urile și exemplele de `srcset` sunt în `build.py`. Folosește hero-ul cu prioritate ridicată și încarcă imaginile de mai jos la apropierea de ecran. Pentru fișele SKU folosește fotografiile tehnice și de produs din sursele de catalog.

## Structură pentru Google și migrare

- Pagina principală duce prin linkuri HTML la categorii, apoi la produse. Ghidul leagă cele trei categorii. Rutele `/interior/`, `/exterior/` și `/riflaje/` sunt propuneri. Pentru catalogul integral, adaugă subcategorii HTML după intenția de căutare: chenare, plinte, cornișe LED, ancadramente, cornișe de fațadă, solbancuri. Atribuie fiecărui produs un URL unic, chiar dacă apare în mai multe categorii. [Structura magazinelor în Google Search](https://developers.google.com/search/docs/specialty/ecommerce/help-google-understand-your-ecommerce-site-structure)
- Paginile demo au titluri și descrieri proprii, un H1 per pagină și canonical propus pe noul domeniu. Demo-ul este `noindex`. Fișierele `index.html` permit deschiderea locală. Pe host, fă linkurile interne să folosească URL-urile curate din canonical și redirecționează variantele `index.html` către acestea. Înainte de lansare verifică fiecare pagină indexabilă și sitemap-ul. Menține coșul, căutarea internă și finalizarea în afara indexului. Controlează explicit ce filtre merită pagini de intrare și păstrează paginarea accesibilă prin linkuri.
- `WebSite`, `BreadcrumbList`, `ItemList` și `Product` sunt prezente în HTML. Completează `Offer` din prețul real afișat, moneda RON, disponibilitate și URL. Verifică identificatorii GTIN pentru produse și concordanța dintre site și Merchant Center înainte de trimiterea feedului. [Date structurate pentru produse](https://developers.google.com/search/docs/appearance/structured-data/product)
- `dist/mapare-migrare.csv` inventariază cele 1.132 de URL-uri ale exportului și încă 10 rute publice sau de sistem, cu destinații verificate ca fișiere. Starea din CSV indică ce trebuie confirmat la lansare. Pentru imagini, verifică și destinațiile cu backlinkuri, care nu sunt în acest CSV. Tratează individual produsele excluse și rutele de cont. Aplică 301 unde există echivalent și urmărește lanțurile, 404 și canonical. Folosește Change of Address doar dacă domeniul vechi se mută integral și se califică. [Migrare de domeniu](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- Sitemap-ul din demo este o listă de 109 candidați. Exclude fișele de arhivă fără listare confirmată și rutele utilitare. După validarea destinațiilor și a regulilor de indexare, activează sitemap-ul de producție și monitorizează ambele proprietăți Search Console. Măsoară separat evoluția clicurilor organice ale URL-urilor migrate și comenzile din căutare. Ca indicator de comerț pentru interfață, urmărește rata de adăugare în coș din vizitele pe fișe, cu segmentare mobil/desktop după lansare.

## Consultare creativă

Biblioteca comună Deco&Flair a fost consultată înainte de generare. Conceptul și revizia au fost trimise către Claude Code prin fluxul creativ comun, cu brief-uri fără date interne. Sesiunea OAuth era expirată la ambele verificări, astfel că nu există feedback confirmat de la Claude. La concept s-a cerut un cadraj și o prioritate mobilă. La revizie s-au cerut o îmbunătățire vizuală și una comercială pentru prima pagină cu interiorul și exteriorul vizibile.

Pentru discuția în Claude Code despre combinarea demo-urilor, vezi [brief-ul de revizie](CLAUDE-REVIZIE.md). Sursa artefactului privat „variante interfata site nou” rămâne indisponibilă, așa că reproducerile de flux sunt implementate aici ca propuneri funcționale, din cerințele utilizatorului și datele de catalog.

## Demo complet într-un fișier HTML

Rulează `python3 decoflairhub-demo/build.py`, apoi `python3 decoflairhub-demo/export_demo.py` într-un mediu cu Pillow.
Exportul `livrare/DecoFlairHub-Demo-Complet.html` se deschide direct în browser. Include rutele din build,
categoriile, căutarea după formă, configuratoarele, coșul de test și PDF-urile catalogului și cererii de ofertă.
Imaginile care vin din surse externe și linkurile către magazine, e-mail și WhatsApp cer conexiune.

Pentru ruta publică de descărcare, rulează `python3 decoflairhub-demo/prepare_download.py --dist <directorul-static>`.
Ruta `/descarca-demo/` are `noindex` și livrează fișierul HTML prin browser. Compresia servește doar
transferului, iar fișierul descărcat are aceiași octeți ca exportul local.
