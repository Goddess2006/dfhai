# Publicare în jurnalul Deco&Flair Hub

| Câmp | Valoare |
|---|---|
| Titlu articol / H1 | Amenajare spații mici: 7 idei de la garsonieră la container |
| Meta Title recomandat | Amenajare spații mici: 7 idei practice și imagini |
| Meta Description | Ghid ilustrat pentru garsoniere, holuri și băi mici, mansarde, case înguste, rulote și containere. Idei de mobilier, depozitare și lumină. |
| Slug | `amenajare-spatii-mici` |
| URL și canonical propuse | `https://decoflairhub.ro/blog/amenajare-spatii-mici/` |
| Autor / categorie | Deco & Flair Hub / Amenajări interioare |
| Copertă și imagine socială | `/blog-data/amenajare-spatii-mici/garsoniera-mica-mobilier-multifunctional.jpg` |

## Integrare

1. Copiază `blog-data/amenajare-spatii-mici.json` și directorul cu același slug în directorul public `blog-data`. Articolul păstrează imaginea și cuprinsul compatibile cu rendererul Hub. Câmpul `date` este gol.
2. Inserează obiectul din `intrare-index.json` în lista `posts` din indexul Hub curent. Generatorul din repo poate face îmbinarea fără să modifice indexul de intrare: `python3 decoflairhub-blog-spatii-mici/build.py <director-ieșire> --index <index-curent.json>`.
3. Include permalinkul în sitemap și configurează canonicalul, metadatele și imaginea Open Graph pe ruta finală. Rendererul actual completează la încărcare titlul din articol și descrierea din câmpul `intro`. Pentru crawlere și partajări, servește metadatele articolului și în HTML-ul inițial dacă pipeline-ul permite. Verifică indexabilitatea, sitemapul, imaginea socială și URL-ul în Search Console după publicare. [Documentația Google pentru căutare generativă](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
4. Verifică un singur H1, data ascunsă, cuprinsul, imaginile, întrebările expandabile, lista bifabilă și legăturile către fișele de produs. Corpul HTML și CSS-ul sunt incluse separat pentru editare. H1 vine din câmpul `title` al jurnalului.

## Produse verificate în fișele Hub

| Produs | Preț cu TVA / buc. | Fișa |
|---|---:|---|
| Plintă WALLSTYL® FL13 | 73,23 lei | [DFFL13](https://decoflairhub.ro/produse/dffl13/) |
| Profil pentru bandă LED WALLSTYL® IL12 | 105,81 lei | [DFIL12](https://decoflairhub.ro/produse/dfil12/) |
| Baghetă WALLSTYL® WL7 | 32,59 lei | [DFWL7](https://decoflairhub.ro/produse/dfwl7/) |

Prețuri citite în browser pe 2 ianuarie 2027. Verifică prețul și disponibilitatea înainte de publicare. IL12 folosește un detaliu din galeria Hub. FL13 și WL7 folosesc fotografii publice ale acelorași repere din catalogul Deco&Flair.

Ghidul include șapte ambianțe generate special pentru articol. Scenele ilustrează alegeri de mobilare și lumină. Dimensiunile exemplelor sunt prezentate în text și nu se citesc din imagini.

În text apar și fișele FD2 și WAVE, verificate în magazinul Hub. Plintele MDF sunt menționate fără link. Indicator principal în primele 45 de zile: ponderea sesiunilor cu ghidul care continuă către o fișă de produs. Urmărește separat căutările organice ale URL-ului. [Cercetarea termenilor și intențiilor](CERCETARE-SEO.md)
