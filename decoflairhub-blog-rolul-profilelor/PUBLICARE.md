# Publicare în jurnalul Deco&Flair Hub

| Câmp | Valoare |
|---|---|
| H1 / Meta Title | Elementele fațadei: termosistem, profile și culori |
| Meta Description | Ghid despre termosistem, tencuieli decorative, colțare în L, coloane și ancadramente. Vezi culorile pentru 2027 și cum alegi profile la comandă. |
| Slug | `rolul-elementelor-fatada` |
| URL și canonical propuse | `https://decoflairhub.ro/blog/rolul-elementelor-fatada/` |
| Autor / categorie | Deco & Flair Hub / Amenajări exterioare |
| Copertă și imagine socială | `/blog-data/rolul-elementelor-fatada/fatada-intrare-lumina-calda.jpg` |

## Instalare

1. Copiază JSON-ul și directorul cu același slug în directorul public `blog-data/`. Adaugă obiectul din `intrare-index.json` în lista `posts` din indexul Hub curent. Generatorul din repo poate îmbina o copie a indexului: `python3 decoflairhub-blog-rolul-profilelor/build.py <ieșire> --index <index-curent.json>`.
2. Adaugă scriptul de mai jos în șablonul site-ului care servește jurnalul. Adaugă valoarea `'sha256-B5UOvVpVtxfqhoT0Dbpi6Q2Kj4D+/GmxWTjqkxfAko8='` în directiva CSP `script-src`, lângă hashurile existente. Aplică aceeași intrare dacă politica CSP este servită și prin antet HTTP. Dacă scriptul este integrat în bundle-ul de storefront, regenerează hashul bundle-ului.

```html
<script defer src="/blog-data/rolul-elementelor-fatada/cos-blog.js" integrity="sha256-B5UOvVpVtxfqhoT0Dbpi6Q2Kj4D+/GmxWTjqkxfAko8="></script>
```

3. Butonul **Adaugă în coș** se afișează la cele patru produse cu preț de catalog și adaugă o bucată prin coșul nativ. Cardurile DFCL113 și DFCL114 duc la fișele cu cerere de ofertă. Apelul la consultanță duce la secțiunea Hub pentru produse personalizate.
4. Adaugă URL-ul în sitemap și configurează canonicalul, metadatele și imaginea Open Graph. Servește metadatele și în HTML-ul inițial dacă pipeline-ul permite. Verifică URL-ul în Search Console după publicare.
5. Confirmă că apar un singur H1, o singură copertă și câmpul dată gol. Verifică pe mobil cele două imagini de colț și secțiunile cu cote. Cele cinci imagini editoriale sunt generate. Cele șase imagini de produs și cele două secțiuni tehnice provin din catalogul Hub.

## Carduri de produs

| Produs | Preț cu TVA / buc. | Fișa |
|---|---:|---|
| Colțar DFCL113 | La cerere | [DFCL113](https://decoflairhub.ro/produse/dfcl113/) |
| Colțar DFCL114 | La cerere | [DFCL114](https://decoflairhub.ro/produse/dfcl114/) |
| Ancadrament DFA211 | 85,95 lei | [DFA211](https://decoflairhub.ro/produse/dfa211/) |
| Solbanc DFS116 | 146,29 lei | [DFS116](https://decoflairhub.ro/produse/dfs116/) |
| Coloană DFFC105 | 2.055,40 lei | [DFFC105](https://decoflairhub.ro/produse/dffc105/) |
| Cornișă DFC113 | 181,96 lei | [DFC113](https://decoflairhub.ro/produse/dfc113/) |

Prețuri verificate în fișele publice Hub pe 2 ianuarie 2027. Indicator principal la 45 de zile: ponderea sesiunilor cu ghidul care avansează către consultanță sau către o fișă de colțar cu cerere de ofertă. Urmărește separat afișările organice și adăugările în coș.
