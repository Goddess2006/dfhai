# Publicare în jurnalul Deco&Flair Hub

| Câmp | Valoare |
|---|---|
| H1 / Title | Fațade pentru case înguste: idei pentru casa tip vagon și cabană |
| Meta Title recomandat | Fațade pentru case înguste și cabane: culori și idei |
| Meta Description | Ghid ilustrat pentru case înguste, lungi sau înalte și cabane. Alege culorile, profilele și detaliile fațadei în funcție de teren, lumină și acces. |
| Slug | `fatade-case-inguste-lungi-inalte` |
| URL și canonical propuse | `https://decoflairhub.ro/blog/fatade-case-inguste-lungi-inalte/` |
| Autor / categorie | Deco & Flair Hub / Amenajări exterioare |
| Copertă și imagine socială | `/blog-data/fatade-case-inguste-lungi-inalte/casa-tip-vagon-fatada-fildes.jpg` |

## Instalarea articolului și a butonului de coș

1. Copiază JSON-ul și directorul cu același slug în directorul public `blog-data/`. Adaugă obiectul din `intrare-index.json` în lista `posts` din indexul Hub curent. Generatorul din repo poate îmbina o copie a indexului: `python3 decoflairhub-blog-case-inguste/build.py <ieșire> --index <index-curent.json>`.
2. Adaugă scriptul de mai jos în șablonul site-ului care servește jurnalul. Hub folosește o politică CSP bazată pe hashuri. Adaugă în `script-src`, lângă hashurile existente, valoarea `'sha256-qI8kszoKX59wkdYPX+urf312KGYsSexJpzmu3Sd3EJo='`. Păstrează politica existentă și aplică aceeași intrare în antet dacă politica este servită și prin HTTP. Alternativ, integrează scriptul în bundle-ul de storefront și regenerează hashul bundle-ului.

```html
<script defer src="/blog-data/fatade-case-inguste-lungi-inalte/cos-blog.js" integrity="sha256-qI8kszoKX59wkdYPX+urf312KGYsSexJpzmu3Sd3EJo="></script>
```

3. Butonul **Adaugă în coș** se afișează pentru produsele cu preț disponibil în catalog. Butonul folosește coșul nativ Hub pentru o bucată. Linkul către fiecare fișă rămâne disponibil și permite alegerea unei cantități diferite.
4. Adaugă URL-ul în sitemap și configurează canonicalul, metadatele și imaginea Open Graph la destinația finală. Jurnalul completează titlul și descrierea după încărcare. Dacă pipeline-ul permite, servește metadatele și în HTML-ul inițial. După publicare verifică URL-ul în Search Console. [Ghidul Google pentru funcții generative](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
5. Confirmă o singură copertă, lipsa datei în articol, afișarea H1 o singură dată, navigarea pe secțiuni și cele patru fișe. Testează adăugarea dintr-un coș gol. Cele șapte imagini editoriale sunt ilustrative; fotografiile cardurilor provin din catalogul Hub.

## Carduri de produs

| Produs | Preț cu TVA / buc. | Fișa |
|---|---:|---|
| Ancadrament DFA147 | 102,58 lei | [DFA147](https://decoflairhub.ro/produse/dfa147/) |
| Solbanc DFS116 | 146,29 lei | [DFS116](https://decoflairhub.ro/produse/dfs116/) |
| Brâu DFA191 | 114,28 lei | [DFA191](https://decoflairhub.ro/produse/dfa191/) |
| Cornișă DFC113 | 181,96 lei | [DFC113](https://decoflairhub.ro/produse/dfc113/) |

Prețuri citite în fișele publice Hub pe 2 ianuarie 2027. Verifică actualitatea prețurilor înainte de activare. Indicator principal în primele 45 de zile: ponderea sesiunilor cu ghidul care avansează la o fișă de produs sau la coș. Monitorizează separat afișările organice și interogările pe pagina articolului.
