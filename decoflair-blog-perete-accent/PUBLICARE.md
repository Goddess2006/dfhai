# Publicare în OpenCart 3 cu Journal 3

## Câmpuri de copiat

| Câmp | Valoare |
|---|---|
| Titlu articol / H1 | Perete accent în living cu chenare decorative |
| Meta Title | Perete accent în living cu chenare decorative \| Deco&Flair |
| Meta Description | Amenajează un perete accent cu chenare decorative în living, dormitor sau hol. Alege culori calde, calculează baghetele și verifică modelele și prețurile. |
| SEO URL Keyword | `perete-accent-living-chenare-decorative` |
| URL estimat după salvare | `https://decoflair.ro/blog/perete-accent-living-chenare-decorative` |
| Copertă Journal / Image | `catalog/Blog/perete-accent/coperta-journal-perete-accent.jpg` |
| Categorie blog | Design interior - lux & funcționalitate |
| Meta Keywords | Lasă câmpul gol |
| Meta Robots | Lasă implicit, cu pagina eligibilă pentru indexare și fragment |
| Magazin și limbă | Magazinul public Deco&Flair, română |

**Rezumat pentru listarea blogului**, dacă versiunea are câmp separat:

> O idee de amenajare pentru fiecare cameră, trei nuanțe calde și un calculator pentru baghetele de 2 m. Vezi cum poți crea un perete accent cu chenare decorative.

## Încărcare și copy-paste

1. În **Image Manager** creează `catalog/Blog/perete-accent/` sub `image/` și urcă cele nouă JPEG-uri din [imagini](imagini/). Păstrează majuscula din `Blog`. HTML-ul așteaptă fișierele la `/image/catalog/Blog/perete-accent/`.
2. În **Journal → Blog → Posts → New**, completează valorile de mai sus, selectează coperta și setează starea și data reală a publicării în admin. Conținutul ghidului apare fără dată. Journal afișează H1 din titlul articolului. În [articol-opencart.html](articol-opencart.html) găsești corpul cu H2 și H3. Lipește fișierul integral în **Content / Description → modul HTML `</>`** și salvează din acel mod dacă editorul permite.
3. Adaugă conținutul din [journal-custom.css](journal-custom.css) în **Journal → System → Settings → Custom Code → Custom CSS** și conținutul din [journal-custom.js](journal-custom.js) în **Custom JS**. Adaugă codul după regulile existente, fără etichetele `<style>` și `<script>`. CSS-ul aplică paleta și ascunde, la această postare, imaginea duplicată de șablon și data de pe ea. JavaScript-ul activează calculatorul. Cuprinsul, secțiunile expandabile și exemplul de calcul funcționează și cu JavaScript dezactivat. [Documentația Journal pentru Custom Code](https://docs.journal-theme.com/docs/system/settings)
4. Păstrează cardurile de produs din corp. Dacă folosești și modulul Journal **Related Products**, lasă postarea fără repere în acel modul pentru a evita o a doua grilă identică.
5. Curăță cache-ul Journal după salvare. În previzualizarea magazinului, verifică un singur H1, data ascunsă pe articol, coperta din listare, ancorele, cele trei carduri și butonul de consultanță. În calculator, 60 × 120 cm și 3 rame trebuie să dea 10,8 m și 7 bucăți incluzând rezerva. Confirmă că editorul a păstrat elementele `details`, `form`, `input` și atributele `name`. Dacă editorul filtrează formularul, lipește corpul într-un modul HTML Journal care păstrează codul și atașează-l doar la layout-ul acestui articol, pentru a publica o singură copie a conținutului.
6. După publicare verifică URL-ul final, răspunsul 200, canonical către URL-ul final, accesul public la imagini și absența unui `noindex` sau `nosnippet` accidental. Dacă Journal generează `BlogPosting`, verifică titlul, imaginea și autorul în codul paginii. Solicită indexarea din Search Console după verificare. Pune un link firesc din ghidul existent despre chenare, cu textul „idei pentru un perete accent în living”. [Google Search Central](https://developers.google.com/search/docs/essentials)

## Prețuri și imagini

Prețuri publice cu TVA și produse în stoc la verificarea din 16 decembrie 2026. Revalidează suma înainte de activare și la modificări de catalog. Cardurile afișează prețuri editoriale, iar fișele magazinului afișează prețul actual.

| Produs | Preț / bucată | Fișa verificată |
|---|---:|---|
| WALLSTYL® WD5 | 55,44 lei | [Deco&Flair WD5](https://decoflair.ro/cornisa-brau-polimer-dur-wallstyl-wd5-38x10x2m) |
| ARSTYL® SP3 | 68,15 lei | [Deco&Flair SP3](https://decoflair.ro/brau-decorativ-sp3-arstyl) |
| WALLSTYL® WL3 | 61,37 lei | [Deco&Flair WL3](https://decoflair.ro/brau-decorativwl3-wallstyl) |

Cele patru ambianțe noi sunt generate pentru acest articol, iar cadrul vertical de living provine din [galeria comună](../biblioteca-comuna/decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png). Coperta Journal este un export al imaginii principale. Cardurile folosesc fotografiile din galeria fișelor de produs.

Pentru indicatorul principal, măsoară **cererile de consultanță trimise din sesiunile care au vizitat articolul**, pe primele 45 de zile de la lansare. Dacă evenimentul de confirmare a formularului există în GA4, folosește-l în explorare pe segmentul de sesiuni cu pagina ghidului. Clickul pe consultanță este un semnal intermediar, iar comenzile din același segment sunt un rezultat separat. Pentru vizibilitate urmărește afișările, clicurile și interogările URL-ului în Search Console.
