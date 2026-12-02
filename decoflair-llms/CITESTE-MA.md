# llms.txt pentru decoflair.ro

`llms.txt` este fișierul pe care asistenții AI (ChatGPT, Claude, Perplexity, Gemini) îl citesc ca să înțeleagă rapid ce vinde un site și unde găsesc fiecare informație.

## Ce s-a schimbat față de versiunea de pe site
- **Prețuri:** am scos toate prețurile. Prețurile pentru Z19, WT6, ICON, NA105 și R5 expiraseră. Linkurile produselor au rămas.
- **Mărci:** am listat toate mărcile, cu link spre pagina fiecăreia: ARSTYL, WALLSTYL, ADRo, Noel & Marquet, DOMOSTYL, NOMASTYL, ADEFIX, SACHEX, DYNAMIC și NMC. Am adăugat și mărcile de tapet: Roberto Cavalli, Dolce & Gabbana, Emiliana Parati și Decori & Decori. Noel & Marquet nu are pagină de marcă pe site, așa că apare fără link.
- **Adresă:** sediul social este pe Str. Renului nr. 3, Sector 2, București, iar punctul de ridicare este în Domnești, Ilfov. Str. Făurei nu mai apare nicăieri.
- **Telefon:** a rămas un singur număr, 0765 740 280.
- **Conținut nou:** fișierul descrie fiecare categorie de interior, exterior, riflaje și tapet, plus serviciile: consultanță, randare 3D, produse personalizate și parteneriate B2B. Conține și plata și livrarea, întrebările frecvente și 25 de ghiduri din blog.
- **Linkuri:** toate cele 107 linkuri au fost verificate și se deschid (HTTP 200).

## Cum se publică
Fișierul `llms.txt` se urcă în rădăcina site-ului, lângă `index.php` și `robots.txt`, astfel încât să se deschidă la https://decoflair.ro/llms.txt. Se urcă prin FTP sau prin File Manager din cPanel și înlocuiește fișierul existent.

Dacă serverul nu afișează corect diacriticele, adaugă în `.htaccess`: `AddCharset UTF-8 .txt`
