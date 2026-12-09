# Export decoflair.ro pentru migrare pe domeniu nou

Export complet al catalogului și al conținutului de pe **decoflair.ro** (OpenCart 3 + Journal 3), pregătit pentru curățenie și import pe o platformă nouă, încă neleasă (probabil custom). Formatele sunt neutre: CSV, JSON, XML și Excel.

Generat: 2026-12-09, din paginile publice ale site-ului (sitemap + categorii). Cifrele exacte sunt în `meta.json`.

| Ce | Câte |
|---|---:|
| Produse | 998 (379 de exterior, 619 de interior/tapet) |
| Categorii de produs | 41 (plus aliasuri și căi lungi în harta de redirect) |
| Atribute distincte (specificații) | 57 |
| Articole de blog | 25, cu 50 de imagini descărcate |
| Categorii de blog / pagini de informații / producători | 5 / 17 / 13 |

## Unde găsești ce

### `produse/`: catalogul
| Fișier | Conținut |
|---|---|
| `decoflair-catalog.xlsx` | **Fișierul de lucru.** O foaie pe categorie rădăcină, plus foile Exterior recodificare, Prefixe exterior, Curatenie, Categorii, Legaturi, Atribute, Imagini, Redirect 301 și Blog. Coloanele cu antet auriu sunt de completat. |
| `produse-complet.csv` | Un rând pe produs cu toate câmpurile, ordonat pe categorie → prefix → număr cod. Atributele apar în format lat (coloanele `atr: …`) și în JSON (`atribute_json`). |
| `pe-categorii/*.csv` | Același tabel, câte un fișier pe categoria principală. |
| `feed-complet.xml` / `feed-complet.json` | Feed grupat pe categorii: `<categorie>` → `<produs>` cu toate informațiile (atribute, imagini, legături, SEO, mapare, curățenie). |
| `feed-google-merchant.xml` | Feed standard Google Merchant (`g:`), cu `product_type` = calea categoriei, `custom_label_0` = exterior/interior și `custom_label_1` = prefixul codului. |
| `produse-atribute.csv` | Format lung: produs, grup, atribut, valoare, ordine. E cel mai ușor de importat într-o platformă custom. |
| `produse-imagini.csv` | Imaginile în ordine: URL-ul fișierului original, calea OpenCart (`catalog/produse/...`) și alt. |
| `produse-legaturi.csv` | Legăturile dintre produse: „Produse asemanatoare” și „Cumparate impreuna” (relațiile OpenCart), cu ID și cod. |
| `produse-categorii.csv` | Toate categoriile fiecărui produs, cu marcajele principală și promo. |

Coloanele principale din `produse-complet.csv`:
- **Mapare categorie**: `categorie_radacina`, `categorie_cale` (ex. `Profile decorative exterior > Ancadramente`), `categorie_id`, `toate_categoriile`, `breadcrumb`.
- **Cod**: `cod_produs` (codul actual), `prefix_cod` / `numar_cod` / `sufix_cod` (ex. NA / 102 / „1.25”), `este_exterior`, **`cod_nou` (gol, de completat)**.
- **Date comerciale**: `nume`, `producator`, `ean`, `pret_cu_tva`, `pret_special_cu_tva`, `pret_fara_tva`, `stoc_text`, `in_stoc`, `stoc_cantitate`, `greutate`, `cantitate_minima`.
- **Conținut**: `descriere_text`, `descriere_html` (fără resturile `data-start`/`data-end`), `taguri`, imagini, atribute.
- **SEO și mapare URL**: `slug`, `url_vechi`, `slug_propus` (fără diacritice), **`url_nou` (gol)**, `meta_title`, `meta_description`, `meta_keywords`.
- **Curățenie**: `scor_calitate` (0–100), `probleme`, `recomandare`, **`decizie_finala` (gol, pentru tine)**.

### `exterior-recodificare/`: coduri noi pentru exterior
- `prefixe-exterior.csv`: un rând pe prefix (NA, NS, NC, NP, NFC, REMA…). Completezi `prefix_nou` o singură dată, de exemplu NA → DHA sau NS → DFS.
- `exterior-recodificare.csv`: toate cele 379 de produse de exterior, cu `prefix_vechi`, `numar`, `sufix` și coloanele **goale** `prefix_nou` și `cod_nou`. Regula propusă: `cod_nou = prefix_nou + numar (+ sufix)`. După ce completezi prefixele, Claude sau Codex poate genera automat codurile noi și poate verifica unicitatea lor.

Un produs e marcat „exterior” dacă e într-o categorie de sub *Profile decorative exterior* sau dacă atributul *Aplicabilitate* conține „Exterior”.

### `curatenie/`: ce nu merită importat
- `RAPORT-CURATENIE.md`: rezumatul, cu problemele pe tipuri, situația pe categorii, codurile duplicate, numele cu alt cod și limitele exportului.
- `curatenie-produse.csv`: produsele ordonate de la scorul cel mai mic, cu coloana `decizie_finala` (PASTREAZA / STERGE / CORECTEAZA).

Rezultat la 2026-12-09: 776 de produse sunt OK, iar 222 trebuie curățate înainte de import. Nu am marcat automat niciun produs „NU IMPORTA”. Principalele probleme:
- 91 de coduri duplicate: mostră de tapet și rola cu același cod; coloanele NFC în 4 diametre cu același cod; arcade și frontoane cu codul ancadramentului sau al cornișei.
- 79 de EAN duplicate și 31 de EAN cu cifră de control greșită.
- 75 de URL-uri cu diacritice sau caractere ca ø și ×.
- 9 produse cu preț 0, 5 mostre fără imagine și 17 produse care nu apar în nicio categorie.

### `mapare-url/redirect-301.csv`
Toate URL-urile vechi: produse, categorii (cu aliasuri și varianta cu cale lungă, `/profile-decorative-exterior/ancadramente-ferestre`), articole și categorii de blog, pagini de informații și producători. Fiecare are `slug_propus`, iar coloana `url_nou` e goală. După migrare, fișierul devine lista de redirect-uri 301, ca să nu se piardă poziția în Google.

### `categorii/`
`categorii.csv` și `categorii.json` conțin arborele de categorii: ID, părinte, nivel, cale, nume scurt, H1, meta, descriere HTML, imagine și numărul de produse.

### `blog/`: articolele, cu imagini și descrieri
- `articole/<slug>/articol.json`: toate câmpurile articolului (titlu, SEO, data publicării și a modificării, autor, categorii, etichete, vizualizări, conținut HTML și text, imagini, linkuri).
- `articole/<slug>/continut.html`: articolul gata de citit sau importat, cu imaginile rescrise spre `images/` local.
- `articole/<slug>/images/`: imaginea principală și imaginile din text, ca fișiere originale.
- `articole.json` / `articole.csv`: toate articolele într-un singur fișier.
- `legaturi-blog.csv`: linkurile din articole, mapate la `product_id` sau `category_id`, ca să poată fi refăcute pe domeniul nou.
- `blog-categorii.json`: cele 5 categorii de blog și articolele din fiecare.

### `pagini-informatii/` și `producatori/`
Paginile CMS (despre, livrare, retur, termeni, GDPR etc.) și producătorii, cu produsele asociate.

## Cum se reface exportul (Claude Code sau Codex)

```bash
pip install beautifulsoup4 lxml openpyxl
bash decoflair-export-migrare/tools/run_all.sh /tmp/decoflair-export-cache
```

Scriptul descarcă sitemap-urile și paginile, cu 6 fire în paralel și un cache care se poate relua. Apoi rulează `build_export.py` → `export_blog.py` → `build_xlsx.py`. Durează aproximativ 5 minute. Cache-ul HTML (~150 MB) **nu se comite**.

Imaginile de produs (fișierele originale, câteva GB) nu sunt în git. Le descarci cu:

```bash
python3 decoflair-export-migrare/tools/download_product_images.py --out decoflair-export-migrare --dest /cale/imagini --doar-import
```

Structura de foldere a OpenCart (`catalog/produse/...`) se păstrează, iar `--doar-import` sare peste produsele marcate „NU IMPORTA”.

| Script | Rol |
|---|---|
| `tools/fetch.py` | descărcare paralelă, cu cache `<md5(url)>.html.gz` |
| `tools/build_export.py` | extrage datele din HTML și scrie CSV, JSON și XML, raportul de curățenie, recodificarea și harta de redirect |
| `tools/export_blog.py` | descarcă imaginile din blog și scrie câte un folder pe articol |
| `tools/build_xlsx.py` | generează Excel-ul de lucru |
| `tools/download_product_images.py` | descarcă imaginile originale de produs |

Regulile de curățenie (codurile din `probleme`, pragurile și ponderile) sunt în dicționarul `CHECKS` din `build_export.py`.

## Limite
- Exportul vede **doar ce e public** pe site. Nu apar produsele dezactivate în admin, prețurile de achiziție, stocurile reale din DistribNet, grupurile de clienți, clienții, comenzile sau recenziile ascunse. Pentru ele e nevoie de un export din admin OpenCart sau din baza de date.
- „Stocul” e textul afișat pe site (de ex. „77 In stoc”, „14 zile”, „In limita stocului disponibil”), nu stocul din gestiune.
- „Legăturile” sunt relațiile setate manual în OpenCart (modulul *Produse asemănătoare / Cumpărate împreună*). Tab-urile automate *Din aceeași categorie / Același producător* nu sunt exportate.
- `pret_special_cu_tva` e completat doar dacă oferta era activă la data exportului.
