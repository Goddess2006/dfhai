# Sitemap blog decoflair.ro: adrese curate /blog/...

## Problema
Modulul Complete SEO Package generează `sitemap-journal.xml` cu adrese de forma `index.php?route=journal3/blog/post&journal_blog_post_id=N`. Modulul nu știe să citească SEO URL-urile din blogul Journal 3, așa că Google primește adrese tehnice, care fac redirect sau duplică pagina reală.

Cele 4 „articole lipsă” (design-exterior-profile-fatada, riflaje-acustice-design-functional, studio-de-idei-design-interior-exterior, design-interior-lux-functionalitate) sunt de fapt **categoriile** blogului (ID 2, 4, 6, 5). Erau deja în sitemap, dar cu adresă tehnică.

## Ce conține `sitemap-blog.xml`
32 de adrese curate:
- `/blog`;
- cele 4 categorii;
- cele 27 de articole.

Datele `lastmod` sunt preluate din sitemap-ul modulului.

## De reparat în admin, în Journal › Blog › Posts
1. **ID 31 „Profile decorative pentru uși: ghid de montaj”** nu are SEO URL, iar canonical-ul lui este `/blog?journal_blog_post_id=31`. Pune keyword-ul `profile-decorative-usi-ghid-montaj`. Sitemap-ul folosește deja această adresă.
2. **ID 28 „Chenare decorative pe perete…”** are un spațiu la finalul SEO URL-ului. Șterge spațiul de după `...-proportii`.

## Publicare
1. Urcă `sitemap-blog.xml` în rădăcina site-ului, lângă `robots.txt`.
2. În Complete SEO Package › SEO Configuration › Sitemap, dezactivează secțiunea Journal/Blog, ca `sitemap.xml` să nu mai includă `sitemap-journal.xml`.
3. În `robots.txt`, sub `Sitemap: https://decoflair.ro/sitemap.xml`, adaugă:
   `Sitemap: https://decoflair.ro/sitemap-blog.xml`
4. În Google Search Console › Sitemaps, trimite `sitemap-blog.xml`. Dacă `sitemap-journal.xml` apare în listă, șterge-l.

## La un articol nou
Rulează `python3 decoflair-sitemap-blog/build.py`. Scriptul citește sitemap-ul live, ia canonical-ul fiecărei pagini și regenerează fișierul. Dacă un articol nu are SEO URL sau are spațiu în SEO URL, scriptul semnalează problema.
