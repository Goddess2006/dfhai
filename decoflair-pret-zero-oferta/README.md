# Preț 0 = „Solicită ofertă” (OCMOD pentru decoflair.ro)

OpenCart 3.0.4.0 + Journal 3. Două variante, instalezi **una singură**:

| Fișier | Butonul „Solicită ofertă” |
|---|---|
| `out/decoflair-pret-zero-whatsapp-v110.ocmod.zip` | deschide WhatsApp spre **0765 740 280** cu mesajul gata scris (buton verde cu sigla WhatsApp) |
| `out/decoflair-pret-zero-oferta-v110.ocmod.zip` | deschide pagina de Contact cu mesajul gata scris |

Mesajul WhatsApp se completează automat din pagina de pe care vine cererea:
```
Mă interesează acest produs:
Fronton NC103
Cod: NC103
https://decoflair.ro/fronton-nc103
```
Denumirea vine din card sau din titlul paginii, codul e modelul din OpenCart, iar linkul e cel al produsului (linkul din card sau linkul canonic al paginii, inclusiv în quickview).

## Ce face
- Orice produs activ cu **preț 0** (fără ofertă specială activă cu preț > 0) apare pe site cu eticheta **„Solicită ofertă”** în locul prețului.
- Butonul „Adaugă în coș” e înlocuit cu butonul **„Solicită ofertă”**, care deschide pagina de Contact cu mesajul gata completat: „Bună ziua, doresc o ofertă pentru produsul Fronton NC103 (cod NC103).”
- Se aplică în categorii, căutare, modulele Journal (carusele, produse similare), pe pagina produsului și în quickview.
- **Dinamic:** lista se calculează la fiecare afișare. Când pui un preț produsului, eticheta dispare și produsul redevine cumpărabil. Nu ai nimic de bifat.
- **Protecție pe server:** un produs cu preț 0 nu mai poate fi pus în coș. Cine încearcă este trimis la pagina produsului.

## Instalare (5 minute)
1. **Extensii → Instalare extensii → Upload** → alege varianta dorită (`…-whatsapp.ocmod.zip` sau `….ocmod.zip`).
2. **Extensii → Modificări** → butonul albastru **Refresh** (dreapta sus).
3. Golește cache-ul: **Panou General → rotița** (Theme + SASS) și **Journal → System → Clear Cache**.
4. Verifică pe site: categoria *Profile decorative exterior > Frontoane* (NC103, NC104, NC158 au preț 0).

## Schimbarea variantei
Ambele variante au același cod de modificare, deci nu pot fi active simultan. Pentru a trece de la una la alta: **Extensii → Modificări** → șterge „Deco&Flair - Pret 0 = Solicita oferta” → încarcă cealaltă arhivă → Refresh → golește cache-urile.

## Setări și reconstruire
În `src/upload/catalog/view/javascript/decoflair/pret-zero.js`, blocul `CFG`: `label`, `button`, `message` (Contact), `messageWhatsapp` (`{name}`, `{model}`, `{url}`).
Numărul WhatsApp e în `build.sh` (`WA=40765740280`, format internațional fără +). După orice modificare rulează `./build.sh`, care refă ambele arhive în `out/`.

## Actualizare (versiune nouă a arhivei)
**Extensii → Modificări** → șterge „Deco&Flair - Pret 0 = Solicita oferta” → încarcă arhiva nouă (**Upload** suprascrie fișierele) → **Refresh** → golește cache-urile. Cloudflare ține fișierele JS 4 ore. Fiecare variantă și versiune are alt `?v=` în adresa scriptului, deci se vede imediat după Refresh.

## Dezinstalare
**Extensii → Modificări** → bifează „Deco&Flair - Pret 0 = Solicita oferta” → Șterge → Refresh.
Fișierele din `catalog/view/javascript/decoflair/` și `catalog/controller/extension/decoflair/` pot rămâne; nu sunt folosite fără modificare.

## Dacă eticheta nu apare
- Deschide `https://decoflair.ro/index.php?route=extension/decoflair/pret_zero`. Trebuie să vezi lista, de ex. `{"ids":{"123":"NC103",...}}`.
- Dacă lista apare, dar eticheta nu, Journal nu încarcă scriptul din header. Adaugă în **Journal → Skins → Custom Code → Header**:
  ```html
  <link rel="stylesheet" href="catalog/view/javascript/decoflair/pret-zero.css">
  <script src="catalog/view/javascript/decoflair/pret-zero.js" defer></script>
  ```
- Uită-te în **Sistem → Mentenanță → Jurnal erori** și în log-ul de modificări (Extensii → Modificări → Log).

## Note
- Eticheta se pune după încărcarea paginii, deci „0,00 lei” poate apărea o fracțiune de secundă.
- Feed-ul Google (Update feed) și datele structurate ale temei pot trimite în continuare preț 0. Google Merchant respinge produsele cu preț 0, deci exclude-le din feed.
- Testat în Chromium pe pagini simulate cu marcaj Journal 3 (listă, card încărcat prin AJAX, pagină produs). Nu a fost testat pe site-ul live.

## Butonul nu deschide WhatsApp
- Verifică pe site, cu **Ctrl+U** pe pagina produsului, că scriptul are `pret-zero.js?v=110-wa`. Dacă vezi `?v=110` fără `-wa` sau `?v=1.0.0`, e instalată altă variantă sau modificările n-au fost reîmprospătate (Refresh).
- Pe calculator fără aplicația WhatsApp se deschide pagina WhatsApp cu „Continuă spre chat” → „folosește WhatsApp Web”. E comportamentul normal al WhatsApp.
- Pe telefon, bannerul de cookie-uri acoperă butonul până se apasă „Acceptă toate” sau „Setări cookie”.

## „Fișierul este invalid” la Upload
OpenCart acceptă doar fișiere al căror nume se termină exact în `.ocmod.zip`. Dacă browserul a salvat arhiva ca `… (1).zip` sau `….ocmod(1).zip`, redenumește-o (șterge ` (1)`) sau folosește arhiva cu versiunea nouă în nume.
