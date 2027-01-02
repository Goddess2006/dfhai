# Publicare în OpenCart 3 cu Journal 3

| Câmp | Valoare de copiat |
|---|---|
| Titlu articol / H1 | Amenajări interioare 2027: idei și plan pe camere |
| Meta Title | Amenajări interioare 2027: idei, culori și plan pe camere |
| Meta Description | Idei de amenajări interioare în 2027 pentru apartamente mici și open space. Alege culorile, iluminatul și finisajele pentru fiecare cameră. |
| SEO URL Keyword | `amenajari-interioare-2027-apartament` |
| URL estimat după salvare | `https://decoflair.ro/blog/amenajari-interioare-2027-apartament` |
| Image / Copertă Journal | `catalog/Blog/amenajari-interioare-2027/coperta-journal-amenajari-2027.jpg` |
| Categorie blog | Design interior - lux & funcționalitate |
| Meta Keywords | Lasă câmpul gol |
| Meta Robots | Setarea implicită, cu pagina eligibilă pentru indexare și fragment |
| Magazin și limbă | Magazinul public Deco&Flair, română |

**Rezumat pentru listare**, dacă există un câmp separat:

> Un plan de amenajare pentru apartamentul de bloc, cu idei pe camere, palete calde, iluminat în straturi și o listă de verificare înainte de comandă.

## Încărcare și copy-paste

1. În **Image Manager** creează `catalog/Blog/amenajari-interioare-2027/` în folderul `image/`. Urcă cele zece JPEG-uri din [imagini](imagini/). HTML-ul folosește calea `/image/catalog/Blog/amenajari-interioare-2027/`, cu majusculă în `Blog`.
2. În **Journal → Blog → Posts → New**, completează valorile din tabel și selectează coperta. Setează data reală a publicării în admin. Titlul din Journal furnizează H1. În **Content / Description → modul HTML `</>`**, lipește integral [articol-opencart.html](articol-opencart.html). Corpul conține H2 și H3.
3. Adaugă [journal-custom.css](journal-custom.css) în **Journal → System → Settings → Custom Code → Custom CSS**, după regulile existente, fără eticheta `style`. CSS-ul aplică stilul articolului și ascunde imaginea dublată și data din șablonul acestei postări. Cuprinsul, secțiunile expandabile și lista bifabilă folosesc controale HTML. [Setările Journal](https://docs.journal-theme.com/docs/system/settings)
4. Curăță cache-ul Journal și verifică previzualizarea de mobil. Confirmă că editorul a păstrat elementele `details`, `summary` și `input type="checkbox"`. În articol ar trebui să vezi un singur H1, o singură copertă, fără dată, și trei carduri la final. Dacă editorul filtrează controalele, folosește un modul Journal HTML pe layout-ul postării pentru a păstra o singură copie a corpului.
5. După publicare verifică URL-ul final, canonical, imaginile, fragmentul indexabil și Open Graph. Dacă tema generează `BlogPosting`, verifică titlul, autorul și imaginea. Adaugă un link editorial din articolul existent despre personalizarea apartamentului și solicită indexarea URL-ului în Search Console. [Ghidul Google pentru funcții AI](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)

## Produse și măsurare

Prețurile cu TVA au fost citite direct din fișele magazinului pe 2 ianuarie 2027. Verifică prețul și disponibilitatea înainte de activare.

| Model | Lei / bucată | Fișă publică |
|---|---:|---|
| Cornișă IL18 | 217,56 | [IL18](https://decoflair.ro/cornisa-led-il18-121x90x2000) |
| Plintă FL13 | 73,23 | [FL13](https://decoflair.ro/plinta-polimer-dur-fl13-58-13-2000) |
| Panou ARSTYL® RAY | 166,27 | [RAY](https://decoflair.ro/panou-decorativ-3d-ray-arstyl) |

Indicator principal în primele 45 de zile: cereri de consultanță trimise în sesiuni care au vizitat articolul. Dacă site-ul măsoară trimiterea formularului în GA4, folosește un segment de sesiuni cu URL-ul ghidului. Consultă separat clickurile pe produs, comenzile și afișările organice. În Search Console filtrează pe pagina nouă și pe România. Folosește raportarea generativă dacă este disponibilă în proprietate.
