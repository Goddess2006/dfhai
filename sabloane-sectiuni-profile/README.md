# Secțiuni tehnice: decupajele șabloanelor de profil

Sursa: 10 fotografii WhatsApp din 09.12.2026 cu plăci-șablon din oțel (229, 232, 233, 235, 236, 237, 238, 239, NKCT 1207/1208), salvate în `surse/foto-00…09.jpg`.

## Livrabile (`out/`)
- `Sectiuni-sabloane-profile.pdf`: planșa A4 landscape. Pagina 1 are notele și tabelul; urmează 20 de fișe, câte 3 pe pagină. Fiecare fișă are conturul secțiunii, muchia plăcii (linie-punct), cotele de înălțime și adâncime și decupajul din poză.
- `planse.html`: aceeași planșă, de deschis în browser.
- `svg/NN-cod.svg`: câte un desen contur cu cote pentru fiecare decupaj.
- `dxf/NN-cod.dxf`: conturul închis în mm (DXF R12, stratul `PROFIL`) plus muchia plăcii (stratul `MUCHIE`), pentru CAD/CNC.

## Cum s-a lucrat
Fiecare contur este trasat manual, punct cu punct, pe fotografie, peste o grilă de coordonate. Punctele sunt în `profile.json`, în pixeli ai fotografiei; cele marcate cu `1` sunt puncte de curbă. `build.py` face pașii următori:
1. rotește conturul astfel încât muchia plăcii (dreapta dintre capetele decupajului) să fie verticală;
2. oglindește desenul dacă e nevoie, ca toate profilele să fie desenate spre dreapta;
3. netezește curbele (Catmull-Rom);
4. convertește în mm.

## Limite (de citit înainte de folosire)
- **Cotele sunt estimative.** Scara presupune o placă lată de 500 mm (`latime_placa_mm`). Lățimea plăcii în pixeli a fost măsurată separat pe fiecare poză. Cu lățimea reală se refac toate cotele: `python3 sabloane-sectiuni-profile/build.py`.
- Pozele sunt făcute din mână, ușor în perspectivă, iar plăcile sunt suprapuse. Abaterile pot fi de câțiva mm. Pentru tăiere, cotele se verifică pe șablon.
- Pe placa NKCT sunt scrise două coduri, 1207 (CNC 123) și 1208 (ST 109), dar nu se vede cărui decupaj îi aparține fiecare. Decupajele fără cod scris poartă numărul plăcii.
- Nu au fost desenate: decupajul mic din dreapta jos al plăcii 238, pe care nu l-am putut separa de plăcile din spate, și plăcile din spatele teancurilor. `foto-07` arată tot placa 238 (aceeași cu `foto-08`), fotografiată de mai departe.
- Cele mai nesigure contururi sunt 16 (ST122, cârligul de sus), 08 și 14, unde sunt mai multe plăci suprapuse.

Regenerare PDF: deschideți `out/planse.html` în Chromium și tipăriți pe A4 landscape. Alternativ, folosiți Playwright `page.pdf({format:'A4', landscape:true})`.
