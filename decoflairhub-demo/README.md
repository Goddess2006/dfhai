# Deco&Flair Hub

Demo independent pentru noul magazin de profile decorative. Prima pagină pune în relație interiorul și exteriorul prin aceleași proporții, lumină temperată și materiale mate. Cele două game au intrări proprii, iar riflajele completează amenajarea fără să ocupe un al doilea banner principal.

## Pornește demo-ul

Din rădăcina repository-ului:

```bash
python3 decoflairhub-demo/build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory decoflairhub-demo/dist
```

Deschide `http://127.0.0.1:8765/`. Poți deschide și `dist/index.html` direct, însă persistența coșului între pagini este verificată pe HTTP. Scoate pachetul complet din `dist` dacă vrei să-l copiezi pe alt calculator.

Traseul include pagina principală, trei categorii, șase fișe cu specificații și fotografii din catalog, căutare după nume sau cod, sortare după preț, coș cu cantități, rezumat de comandă și ghid de amenajare. Demo-ul folosește instantaneul public din exportul din 9 decembrie 2026. Magazinul final are nevoie de prețuri și stocuri sincronizate, livrare, plăți, comenzi, facturare, acces la istoricul comenzilor, politici și informări comerciale aprobate. Verifică și fluxul de ofertare pentru profilele personalizate.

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
- `dist/mapare-demo.csv` propune nouă destinații verificate în demo. Extinde maparea din `decoflair-export-migrare/mapare-url/redirect-301.csv`, inclusiv pentru articolele cu trafic, paginile comerciale, aliasuri și imagini cu backlinks. Tratează individual destinațiile produselor excluse. Aplică 301 doar unde există echivalent și urmărește lanțurile, 404 și canonical. Folosește Change of Address doar dacă domeniul vechi se mută integral și se califică. [Migrare de domeniu](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- După validarea destinațiilor și a regulilor de indexare, activează sitemap-ul de producție și monitorizează ambele proprietăți Search Console. Măsoară separat evoluția clicurilor organice ale URL-urilor migrate și comenzile din căutare. Ca indicator de comerț pentru interfață, urmărește rata de adăugare în coș din vizitele pe fișe, cu segmentare mobil/desktop după lansare.

## Consultare creativă

Biblioteca comună Deco&Flair a fost consultată înainte de generare. Conceptul și revizia au fost trimise către Claude Code prin fluxul creativ comun, cu brief-uri fără date interne. Sesiunea OAuth era expirată la ambele verificări, astfel că nu există feedback confirmat de la Claude. La concept s-a cerut un cadraj și o prioritate mobilă. La revizie s-au cerut o îmbunătățire vizuală și una comercială pentru prima pagină cu interiorul și exteriorul vizibile.
