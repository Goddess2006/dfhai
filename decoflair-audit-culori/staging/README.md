# Paleta Deco&Flair pentru staging OpenCart / Journal 3

`paleta-journal-2027.css` este un override reversibil pentru skinul activ al magazinului actual, OpenCart 3.0.4.0 si Journal 3.2.5. Vizeaza clasele publice pentru header Classic 1040, Mobile 2 679, Bottom Menu 266, anuntul pentru arhitecti 926, filtre 36 si newsletter 720. A fost verificat local in Chromium pe HTML-ul si CSS-ul public al homepage-ului, categoriei Riflaje acustice 3D si fisei de produs stejar deschis. Asignarile si modulele pot diferi daca staging-ul foloseste alt skin sau alt export Journal.

## Instalare pe copia izolata

1. Creeaza sau confirma un subdomeniu HTTPS de staging cu propriul document root, propria baza de date si propriile configuratii OpenCart. Copia foloseste public catalogul si configuratia temei. Exclude conturile de clienti, comenzi, adrese, sesiuni, chei si tokenuri de productie. Pastreaza restrictia de acces pentru admin. Foloseste un cont administrativ separat si goleste cache-urile copiate.
2. Inaintea accesului public verifica URL-urile de baza si actiunile din storefront. Dezactiveaza pe copie platile de productie, e-mailurile, webhookurile, exporturile de comenzi, trackingul si joburile programate care pot atinge sistemele live. Pentru un test vizual, checkout-ul poate fi dezactivat.
3. Pe copia izolata, in Journal intra in `System → Settings → Custom CSS` si adauga continutul stylesheet-ului la setarile deja existente. Pastreaza o copie a setarii anterioare. Pentru revenire scoate blocul adaugat. Nu modifica fisierele generate ale temei.
4. Adauga raspunsurilor publice de pe subdomeniul de staging headerul `X-Robots-Tag: noindex, nofollow`. Exemplu pentru virtual host Nginx dedicat: `add_header X-Robots-Tag "noindex, nofollow" always;`. Exemplu Apache in virtual host: `Header always set X-Robots-Tag "noindex, nofollow"`. Inspecteaza eventualele override-uri ale headerelor in configuratia locatiilor si la proxy/CDN. Pastreaza accesul crawlerelor la paginile publice ca sa poata citi directiva.
5. Goleste cache-ul copiei si verifica dintr-o sesiune anonima, pe desktop si la 390 px: homepage, meniu, filtre, categorie, fisa, cos daca este disponibil. Pentru fiecare ruta publica confirma HTTP 200 si `noindex` in raspunsul GET, fara cookie si fara redirectionare la magazinul live. Furnizeaza linkul de test numai dupa verificare.

Documentatie [Journal Custom CSS](https://docs.journal-theme.com/docs/system/settings) · [Google Search Central, noindex](https://developers.google.com/search/docs/crawling-indexing/block-indexing).

Stare: CSS verificat local pe HTML public salvat, fara instalare pe un server OpenCart de staging. Lansarea necesita acces la o instalare separata sau la hostingul magazinului.
