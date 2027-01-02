# Publicare în jurnalul Deco&Flair Hub

| Câmp | Valoare |
|---|---|
| H1 / Title | Baghete decorative de interior: montaj și 6 proiecte DIY |
| Meta Title recomandat | Baghete decorative de interior: montaj și 6 idei DIY |
| Meta Description | Alege materialul și învață să montezi baghete decorative la interior. Șase proiecte DIY pentru tavan, galerie, pereți, oglindă și mobilă. |
| Slug | `baghete-decorative-interior-montaj-diy` |
| URL și canonical propuse | `https://decoflairhub.ro/blog/baghete-decorative-interior-montaj-diy/` |
| Autor / categorie | Deco & Flair Hub / Amenajări interioare |
| Copertă și imagine socială | `/blog-data/baghete-decorative-interior-montaj-diy/montaj-baghete-decorative-taiere.jpg` |

## Instalarea articolului și a butonului de coș

1. Copiază JSON-ul și directorul cu același slug în directorul public `blog-data/`. Adaugă obiectul din `intrare-index.json` în lista `posts` din indexul Hub curent. Generatorul din repo poate îmbina o copie a indexului: `python3 decoflairhub-blog-baghete-diy/build.py <ieșire> --index <index-curent.json>`.
2. Adaugă următoarea etichetă în șablonul site-ului care servește jurnalul. Scriptul este inclus în directorul articolului, iar rendererul inserează corpul JSON asincron. Hub folosește o politică CSP bazată pe hashuri. Adaugă în directiva `script-src`, lângă hashurile existente, valoarea `'sha256-s61cnqFz1G548VZmYcTDBMUnJHkoVEjlJEHH2jZ/z0M='`. Păstrează politica existentă și aplică aceeași intrare în antet dacă politica este servită și prin HTTP. Alternativ, integrează fișierul în scriptul de storefront la build și regenerează hashul acelui script.

```html
<script defer src="/blog-data/baghete-decorative-interior-montaj-diy/cos-blog.js" integrity="sha256-s61cnqFz1G548VZmYcTDBMUnJHkoVEjlJEHH2jZ/z0M="></script>
```

3. Butonul **Adaugă în coș** se afișează pentru un produs pe care catalogul Hub îl poate comanda. Trimite o bucată prin funcția nativă `DFH.add`, care salvează coșul și îl deschide prin routerul magazinului. Linkul **Vezi produsul** rămâne disponibil pe fiecare card, inclusiv în previzualizarea offline. Din fișa produsului se poate alege o cantitate diferită.
4. Adaugă URL-ul în sitemap și configurează canonicalul, metadatele și imaginea Open Graph pe ruta finală. Jurnalul completează titlul și descrierea după încărcare. Dacă pipeline-ul permite, servește metadatele și în HTML-ul inițial. După publicare verifică URL-ul în Search Console. [Ghidul Google pentru funcții generative](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
5. Confirmă că articolul are un singur H1, o singură copertă, fără dată, și că linkurile editoriale deschid fișele potrivite. Testează dintr-un coș gol adăugarea unei singure bucăți, apoi verifică produsul și cantitatea afișate în coș.

## Carduri de produs

| Produs | Preț cu TVA / buc. | Fișa |
|---|---:|---|
| Cornișă SL NOMASTYL® | 69,84 lei | [DFSL](https://decoflairhub.ro/produse/dfsl/) |
| Baghetă WL7 WALLSTYL® | 32,59 lei | [DFWL7](https://decoflairhub.ro/produse/dfwl7/) |
| Profil decorativ Z1 ARSTYL® | 305,17 lei | [DFZ1](https://decoflairhub.ro/produse/dfz1/) |
| Adeziv ADEFIX® 310 ml | 48,10 lei | [ADEFIX®](https://decoflairhub.ro/produse/adefix/) |

Prețuri și fotografii din fișele publice Hub, verificate pe 2 ianuarie 2027. Verifică prețurile înainte de activare. Cele șapte imagini editoriale sunt ilustrative și separate de cardurile de produs.

Indicator principal în primele 45 de zile: ponderea sesiunilor cu ghidul care avansează la adăugarea unui produs în coș. Monitorizează separat clickurile pe fișe, interogările organice și comenzile, dacă site-ul le măsoară.
