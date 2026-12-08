# Preț 0 = „Solicită ofertă” (OCMOD pentru decoflair.ro)

OpenCart 3.0.4.0 + Journal 3. Fișierul de instalat: `out/decoflair-pret-zero-oferta.ocmod.zip`.

## Ce face
- Orice produs activ cu **preț 0** (fără ofertă specială activă cu preț > 0) apare pe site cu eticheta **„Solicită ofertă”** în locul prețului.
- Butonul „Adaugă în coș” e înlocuit cu butonul **„Solicită ofertă”**, care deschide pagina de Contact cu mesajul gata completat: „Bună ziua, doresc o ofertă pentru produsul Fronton NC103 (cod NC103).”
- Se aplică în categorii, căutare, modulele Journal (carusele, produse similare), pe pagina produsului și în quickview.
- **Dinamic:** lista se calculează la fiecare afișare. Când pui un preț produsului, eticheta dispare și produsul redevine cumpărabil. Nu ai nimic de bifat.
- **Protecție pe server:** un produs cu preț 0 nu mai poate fi pus în coș. Cine încearcă este trimis la pagina produsului.

## Instalare (5 minute)
1. **Extensii → Instalare extensii → Upload** → alege `decoflair-pret-zero-oferta.ocmod.zip`.
2. **Extensii → Modificări** → butonul albastru **Refresh** (dreapta sus).
3. Golește cache-ul: **Panou General → rotița** (Theme + SASS) și **Journal → System → Clear Cache**.
4. Verifică pe site: categoria *Profile decorative exterior > Frontoane* (NC103, NC104, NC158 au preț 0).

## Setări opționale
În `upload/catalog/view/javascript/decoflair/pret-zero.js`, blocul `CFG` de la început:
- `whatsapp: '40722000000'` → butonul deschide WhatsApp în loc de formularul de contact.
- `label`, `button`, `message` → textele afișate.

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
