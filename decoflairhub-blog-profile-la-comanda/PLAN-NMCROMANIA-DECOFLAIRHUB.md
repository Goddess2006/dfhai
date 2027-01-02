# Cum poate NMC România să trimită proiecte către Deco&Flair Hub

NMC România are deja pagini de producție personalizată, randare și inspirație. Folosește aceste pagini pentru a trimite vizitatorul către următorul pas de care are nevoie. Pagina tehnică explică produsul și posibilitățile de producție. Hub îl ajută să pregătească schița și să discute proiectul. Paginile sunt propuneri de editare, gata de implementat după publicarea ghidului.

## 1. Lansează întâi de pe pagina „Produse personalizate”

Adaugă un bloc lângă invitația existentă de a trimite schița, după descrierea producției. Păstrează denumirea Deco&Flair Hub în text, ca vizitatorul să știe unde ajunge. Aceasta este prima amplasare de testat deoarece vizitatorul se află deja în pagina serviciului. [Pagina NMC de produse personalizate](https://www.nmcromania.ro/produse-personalizate)

Text propus:

> Ai deja o schiță sau dimensiunile? Echipa Deco&Flair Hub te ajută să pregătești cererea pentru o arcadă, o coloană sau capace de gard realizate pe cote.

Buton: **Trimite schița către Deco&Flair Hub**. [Destinație cu parametri de campanie verificată](https://decoflairhub.ro/?utm_source=nmcromania.ro&utm_medium=referral&utm_campaign=profile_exterior_la_comanda&utm_content=produse_personalizate#produse-personalizate)

## 2. Adaugă un pas după randarea 3D

După exemplele sau explicația de randare, adaugă un link pentru vizitatorul care vrea să vadă ce informații trebuie validate înainte de producție. Pagina NMC își păstrează traseul principal pentru solicitarea unei randări. [Pagina NMC de randare](https://www.nmcromania.ro/randare)

Text propus:

> Vrei să duci un detaliu din randare în execuție? Ghidul Deco&Flair Hub arată ce cote, fotografii și secțiuni pregătești înainte de ofertă.

Buton: **Vezi ghidul de la schiță la fabrică**. Activează destinația după publicarea articolului. [Link planificat pentru randare](https://decoflairhub.ro/blog/profile-exterior-la-comanda/?utm_source=nmcromania.ro&utm_medium=referral&utm_campaign=profile_exterior_la_comanda&utm_content=randare_3d)

## 3. Actualizează trimiterea existentă din articolul despre case mici

În articolul „Design exterior case mici” există o trimitere către DecoFlair.ro. Adaugă lângă pasajul despre consultanță linkul către ghidul nou, ca răspuns la o întrebare concretă. Dacă trimiterea veche le este utilă cumpărătorilor de produse standard, păstreaz-o în acel context. [Articolul NMC despre case mici](https://www.nmcromania.ro/blog?journal_blog_post_id=125)

Text propus:

> Dacă un ancadrament nu se potrivește golului tău, vezi cum se măsoară o arcadă sau un profil pe cote, în ghidul Deco&Flair Hub.

Ancoră: **Cum pregătești o comandă pe cote**. Activează după publicarea ghidului. [Link planificat pentru articolul NMC](https://decoflairhub.ro/blog/profile-exterior-la-comanda/?utm_source=nmcromania.ro&utm_medium=referral&utm_campaign=profile_exterior_la_comanda&utm_content=blog_case_mici)

## 4. Extinde după ce vezi unde apar cereri

- Adaugă legături pe paginile de produse unde cumpărătorul are frecvent nevoie de alte cote. Pentru o coloană sau un capac, explică într-o singură propoziție ce dimensiuni să trimită.
- Pregătește un studiu de caz documentat. NMC poate publica secțiunea produsului, verificările de producție și fotografii autorizate din fabrică. Hub poate publica adaptarea la locuință, discuția cu consultantul și lecțiile de măsurare. Folosește legături editoriale între materiale acolo unde îl ajută pe cititor să continue.
- Dacă traficul justifică investiția, construiește pe Hub o rută publică dedicată consultanței, cu răspuns HTTP 200, titlu, canonical propriu și acces la trimiterea cererii. În verificare, ruta de tip `/produse-personalizate/` a răspuns cu 404, iar secțiunea `/#produse-personalizate` a funcționat. Folosește secțiunea existentă pentru programul-pilot.

## Măsurare în primele 45 de zile

Publică mai întâi ghidul pe Hub, verifică destinațiile, apoi activează pe NMC prima amplasare. Adaugă celelalte două după ce poți vedea traficul în rapoarte. Păstrează sursa `nmcromania.ro`, canalul `referral` și campania `profile_exterior_la_comanda`, cu un `utm_content` distinct pentru fiecare amplasare. Verifică și că parametrii rămân în URL înainte de fragmentul pentru consultanță. [Documentația Google Analytics despre UTM](https://support.google.com/analytics/answer/11242870)

**Indicator principal:** cereri calificate de profil la comandă provenite din NMC România. O cerere este calificată când echipa primește date de contact, tipul piesei și suficiente informații pentru următorul pas. Clicul pe e-mail sau telefon este un semnal de intenție. În fluxul actual, confirmă cererea în registrul echipei și notează sursa dacă poate fi atribuită. Dacă introduci un formular pe Hub, declanșează `generate_lead` după trimiterea confirmată și raportează separat cererile calificate. [Evenimente recomandate GA4](https://support.google.com/analytics/answer/9267735)

Scrie ancore scurte și specifice în linkuri HTML normale. Păstrează textul Hub original, iar NMC poate avea un rezumat tehnic ori un studiu de caz propriu, cu legătura în locul relevant. Paginile originale își păstrează canonicalul, iar varianta Hub pentru campanie indică URL-ul Hub curat ca adresă canonică. [Google despre linkuri accesibile](https://developers.google.com/search/docs/crawling-indexing/links-crawlable) și [canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
