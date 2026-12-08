# Buton WhatsApp „Aș dori mai multe informații” (OCMOD pentru decoflair.ro)

OpenCart 3.0.4.0 + Journal 3. Fișierul de instalat este `out/decoflair-whatsapp-info-v100.ocmod.zip`.

## Ce face
- Pune un buton WhatsApp fix în dreapta jos pe **toate paginile de produs** și pe **toate paginile de informații** (Despre noi, Livrare, Termeni etc.).
  - **Desktop:** buton verde cu textul „Întreabă pe WhatsApp”.
  - **Mobil și tabletă:** buton rotund cu sigla WhatsApp.
- Deschide conversația cu **0765 740 280** și mesajul gata scris, completat din pagina curentă:
  ```
  Aș dori mai multe informații:
  Fronton decorativ NC103
  https://decoflair.ro/fronton-decorativ-nc103
  ```
- Se ridică singur deasupra săgeții „sus”, a barei fixe de pe mobil, a meniului de jos și a bannerului de cookie-uri, deci nu acoperă nimic.
- Nu apare în categorii, coș, checkout și nici în quickview.
- Dacă pe site există Google Tag Manager, la fiecare click trimite evenimentul `whatsapp_click`, pe care îl poți folosi ca conversie.
- Este independent de modulul „Preț 0 = Solicită ofertă”. Se pot instala amândouă.

## Instalare
1. **Extensii → Instalare extensii → Upload** → `decoflair-whatsapp-info-v100.ocmod.zip`. Numele trebuie să se termine exact în `.ocmod.zip`; dacă browserul a adăugat ` (1)`, șterge-l.
2. **Extensii → Modificări → Refresh**.
3. Golește cache-ul din **Panou General → rotița** și din **Journal → System → Clear Cache**, apoi reîncarcă pagina cu Ctrl+F5.

## Setări
În `src/upload/catalog/view/javascript/decoflair/wa-info.js`, blocul `CFG`:
- `phone`: numărul de telefon.
- `label`: textul butonului.
- `message`: mesajul, cu `{title}` și `{url}`.
- `routes`: paginile pe care apare. De exemplu, adaugă `'route-product-category'` pentru categorii.

După orice modificare, mărește `VER` în `build.sh`, rulează `./build.sh`, apoi încarcă arhiva nouă. Versiunea apare în numele fișierului și în `?v=`, ca să nu rămână în cache varianta veche.

## Dezinstalare
**Extensii → Modificări** → „Deco&Flair - Buton WhatsApp informatii” → Șterge → Refresh.

## Testare
Scriptul a fost injectat pe paginile live (NC103, Despre noi, o categorie), pe desktop 1366 px și pe iPhone 13. Butonul apare pe produs și pe paginile de informații și lipsește din categorie. Nu acoperă și nu este acoperit de alte elemente. Click-ul deschide api.whatsapp.com cu mesajul corect. Modulul nu a fost încă instalat pe site.
