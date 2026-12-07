# NMC România · newsletter decembrie 2026

„Ca în filme. Începe cu un perete.” Un newsletter cu proiect mic, produs recognoscibil, ambient real și calcul orientativ pentru două chenare. Paletă NMC verde pădure/ivoriu, tipografie sans-serif; logo-ul oficial este păstrat în culoarea sa originală. Trei produse: WL1, WO2 și IL18. Fără promisiuni de montaj instant, reduceri sau livrare garantată de Crăciun.

## Livrare

- `out/newsletter-brevo.html`: **varianta importabilă imediat** în editorul HTML Brevo. Fotografiile și logo-ul au URL-uri publice existente pe nmcromania.ro. Nu trebuie urcate pentru această variantă.
- `out/newsletter-preview.html`: previzualizarea locală **cu GIF animat**; deschide în browser. Nu folosi acest fișier la trimitere: imaginile sale sunt relative.
- `assets/chenare-ambient-produs.gif`: animația discretă ambient → detaliu → profil WL1. Primul cadru funcționează și separat. Fotografiile sunt reale, din pagina WL1; nu simulează un proiect înainte/după.
- `out/newsletter.txt`: alternativa text simplu.
- `CAMPANIE.txt`: subiect, preheader, variantă B, expeditor, audiență și măsurare.
- `products.json`, `sources/`: verificările produselor și proveniența imaginilor publice.
- `out/preview-*.png`, `out/verification.json`: previzualizări și verificarea în Chromium.
- `out/pachet-brevo.zip`: fișierele HTML/text și imaginile, pentru predare. Arhiva este un pachet de lucru, nu presupune import automat ZIP în Brevo.

## În Brevo

1. Creează campania de email și alege editorul HTML / cod propriu. Copiază integral `out/newsletter-brevo.html`.
2. Completează subiectul și preheaderul din `CAMPANIE.txt`; selectează expeditorul NMC verificat în cont.
3. **Pentru animație:** urcă `assets/chenare-ambient-produs.gif` în Content library, copiază URL-ul public generat de Brevo și înlocuiește sursa imaginii mari de ambient WL1. Alternativ, generează un fișier complet cu URL-ul tău:

   ```bash
   python3 nmc-newsletter-decembrie-2026/build.py --hero-url 'https://URL-PUBLIC-BREVO/chenare.gif'
   ```

   Importă apoi `out/newsletter-brevo-animat.html`. Nu există un URL Brevo inventat în pachet; fișierul animat pentru trimitere se produce numai când se furnizează URL-ul real. Nu am acces la contul Brevo pentru încărcare sau trimitere.
4. Păstrează linkurile native `{{ unsubscribe }}` și `{{ mirror }}`. Previzualizează pentru un contact și trimite un test către adrese interne. Verifică imaginile, legăturile, prețurile și subsolul expeditorului. Confirmă că adresa poștală publicată de magazin corespunde identității expeditorului configurat.
5. Alege lista de marketing din cont și trimite când echipa a confirmat calendarul de livrare. Nicio campanie nu este trimisă sau programată de acest pachet.

Brevo acceptă GIF-uri de maximum 5 MB. Unele versiuni Outlook afișează numai primul cadru; textele, prețurile și CTA-urile sunt HTML și nu depind de animație. Prețurile din email nu se sincronizează automat după trimitere; paginile de produs păstrează oferta actuală.

Surse oficiale pentru integrare: [variabile Brevo](https://help.brevo.com/hc/en-us/articles/4402386448530--Manual-Personalize-your-messages-with-dynamic-content-Brevo-Template-Language), [biblioteca de imagini](https://help.brevo.com/hc/en-us/articles/4504463584786-Add-and-manage-images-in-the-Content-library), [limitele Outlook](https://help.brevo.com/hc/en-us/articles/8094168023186-Why-does-my-email-look-different-in-Outlook).

## Reproducere și limitele verificării

`python3 build.py` reconstruiește HTML-urile și arhiva din metadatele locale. Pentru actualizarea datelor publice: `python3 tools/fetch.py`, apoi `python3 tools/download-assets.py`, apoi verifică imaginile și rulează `build.py`. Nu se citesc baze de clienți, BAZE sau EXTRANET.

`npm install`, `python3 build.py`, `node tools/render.cjs`, apoi din nou `python3 build.py` pentru a include GIF-ul generat în arhivă. Generatorul de GIF și capturile folosesc Chromium prin Playwright. Verificarea în Chromium nu echivalează cu testarea în aplicațiile Gmail/Outlook/Apple Mail; testul real prin Brevo rămâne necesar înainte de trimitere.

Consultarea Claude Code a fost încercată la concept și revizie, dar autentificarea OAuth este expirată. `consultare/` păstrează brief-urile și starea. Nu a fost primit feedback editorial confirmat. Obiectiv: comenzi atribuite în 7 zile; ipoteza și limitele măsurării sunt în `CAMPANIE.txt`.
