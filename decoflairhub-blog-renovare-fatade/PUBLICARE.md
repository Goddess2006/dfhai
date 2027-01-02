# Publicare în jurnalul Deco&Flair Hub

| Câmp | Valoare |
|---|---|
| H1 / Title | Renovare fațade case vechi: 3 exemple înainte și după |
| Meta Title | Renovare fațade case vechi: 3 exemple înainte și după |
| Meta Description | Trei renovări ilustrate înainte și după. Vezi cum verifici tencuiala și umezeala, alegi culorile și păstrezi detaliile unei case vechi. |
| Slug | `renovare-fatade-case-vechi` |
| URL și canonical propuse | `https://decoflairhub.ro/blog/renovare-fatade-case-vechi/` |
| Autor / categorie | Deco & Flair Hub / Amenajări exterioare |
| Copertă și imagine socială | `/blog-data/renovare-fatade-case-vechi/fatada-casa-veche-detaliu-renovat.jpg` |

## Instalarea articolului și a butonului de coș

1. Copiază JSON-ul și directorul cu același slug în directorul public `blog-data/`. Adaugă obiectul din `intrare-index.json` în lista `posts` din indexul Hub curent. Generatorul din repo poate îmbina o copie a indexului: `python3 decoflairhub-blog-renovare-fatade/build.py <ieșire> --index <index-curent.json>`.
2. Adaugă scriptul de mai jos în șablonul site-ului care servește jurnalul. Adaugă valoarea `'sha256-/06U92Exi3XD9gshuo3sCrcIDMSnCOrHbvB+ShS8mpE='` în directiva CSP `script-src`, lângă hashurile existente. Aplică aceeași intrare dacă politica CSP este servită și prin antet HTTP. Dacă scriptul este integrat în bundle-ul de storefront, regenerează hashul bundle-ului.

```html
<script defer src="/blog-data/renovare-fatade-case-vechi/cos-blog.js" integrity="sha256-/06U92Exi3XD9gshuo3sCrcIDMSnCOrHbvB+ShS8mpE="></script>
```

3. Butonul **Adaugă în coș** apare pentru produsele cu preț disponibil în catalog și adaugă o bucată prin coșul nativ. Verifică în fișa produsului dimensiunile, cantitatea, prețul și disponibilitatea.
4. Adaugă URL-ul în sitemap și configurează canonicalul, metadatele și imaginea Open Graph. Dacă pipeline-ul permite, servește metadatele și în HTML-ul inițial. După publicare verifică URL-ul în Search Console. [Ghidul Google pentru funcții generative](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
5. Confirmă o singură copertă și un singur H1, cuprinsul, cele trei perechi și cele patru fișe. Articolul are câmpul dată gol. Verifică adăugarea dintr-un coș gol. Cele șapte imagini editoriale sunt simulări generate pentru ghid. Fotografiile cardurilor provin din catalogul Hub.

## Carduri de produs

| Produs | Preț cu TVA / buc. | Fișa |
|---|---:|---|
| Ancadrament DFA211 | 85,95 lei | [DFA211](https://decoflairhub.ro/produse/dfa211/) |
| Solbanc DFS116 | 146,29 lei | [DFS116](https://decoflairhub.ro/produse/dfs116/) |
| Brâu DFA191 | 114,28 lei | [DFA191](https://decoflairhub.ro/produse/dfa191/) |
| Adeziv ADRO-FIX 4 kg | 105,71 lei | [ADRO-FIX 4 kg](https://decoflairhub.ro/produse/adro-fix4/) |

Prețuri verificate în fișele publice Hub pe 2 ianuarie 2027. Verifică actualitatea prețurilor înainte de activare. În primele 45 de zile, urmărește afișările și interogările organice ale paginii, clicurile din articol către fișele de produs și adăugările în coș.
