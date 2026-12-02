# decoflair.ro/dolce-gabbana — conținut și SEO, gata de publicat

Unde se completează: **Catalog › Categorii › Dolce & Gabbana › Editează** (OpenCart 3 / Journal 3).

## 1. Tab „General”

| Câmp | Valoare (copiază exact) | Lungime |
|---|---|---|
| **Nume categorie (H1)** | `Tapet Dolce & Gabbana` | – |
| **Descriere** | tot conținutul din `out/descriere-categorie.html`. În editor apeși `</>` (Cod sursă), lipești, apeși din nou `</>` și salvezi | ~800 cuvinte |
| **Meta Tag Title** | `Tapet Dolce & Gabbana – Panouri de Lux \| Deco&Flair` | 51 caractere |
| **Meta Tag Description** | `Tapet Dolce & Gabbana pentru living, dormitor și spații de lux: panouri 3 × 3 m, motive baroce și florale, suport textil lavabil. Consultanță gratuită.` | 151 caractere |
| **Meta Tag Keywords** | `tapet dolce gabbana, tapet dolce & gabbana, tapet de lux, tapet designer, tapet baroc, tapet floral, panou tapet 3x3, tapet living, tapet dormitor` | – |

Google ignoră câmpul de keywords la clasare, dar nu strică să fie completat.

## 2. Tab „SEO”
- **Cuvânt cheie SEO (URL):** păstrează `dolce-gabbana`. Nu îl schimba: URL-ul are deja istoric în Google, iar o schimbare ar pierde poziția.
- Dacă vrei totuși un URL mai bun (`tapet-dolce-gabbana`), fă un redirect 301 de la vechiul URL, nu doar redenumire.

## 3. Ce s-a corectat față de textul actual
- **Linkurile spre alt site:** textul actual trimitea vizitatorii și autoritatea SEO spre alt site, prin 4 linkuri externe și formularea „exclusivitate în colecția [alt magazin]”. Am eliminat complet referințele. Toate linkurile din noul text sunt **interne decoflair.ro** (10 linkuri, verificate HTTP 200).
- **Lungimea:** textul vechi avea ~180 de cuvinte, fără structură. Noul text are ~800 de cuvinte, cu H2/H3, liste și întrebări frecvente. Paginile de categorie cu text util și structurat se clasează mai ușor.

## 4. Cum am optimizat (practicile Google)
- **Cuvântul-cheie principal**, „tapet Dolce & Gabbana”, apare în H1, la începutul Meta Title, la începutul Meta Description, în primul paragraf și într-un H2. Densitatea e naturală, fără repetiții forțate.
- **Variante și intenții de căutare acoperite:** tapet de lux, panou 3 × 3 m, tapet baroc / floral, tapet living / dormitor / dining / HoReCa, întreținere, cantitate necesară, montaj.
- **Întrebări frecvente:** răspund la întrebări reale de cumpărare și pot apărea în „People also ask”.
- **Conținut util, nu text de umplutură (E-E-A-T):** sfaturi de design concrete, informații tehnice reale preluate de pe paginile produselor (300 × 300 cm, Teletta, super-lavabil; un model pe rolă de 1,06 × 10,05 m, vinil) și un îndemn clar spre consultanță și randare 3D.
- **Afirmațiile:** nu am folosit afirmații pe care nu le putem dovedi („exclusiv”, „distribuitor oficial”, „cel mai bun preț”). Dacă Deco&Flair are un statut oficial de distribuitor, se poate adăuga ulterior.
- **Fără prețuri și fără date în text**, ca pagina să rămână corectă în timp.
- **Linkuri interne cu text descriptiv** spre categoriile complementare (cornișe, LED, chenare, rozete, adeziv, Roberto Cavalli, Carrara Best). Ajută Google să înțeleagă structura site-ului și cresc timpul petrecut pe site.

## 5. Date structurate (opțional, recomandat)
`out/schema-faq.json` conține schema **FAQPage** pentru cele 6 întrebări.
- **Cum se adaugă:** în Journal › Custom Code › Header, doar pentru această categorie, între `<script type="application/ld+json">` și `</script>`.
- **Dacă tema nu permite cod pe o singură pagină**, nu adăuga schema pe tot site-ul: ar fi o eroare de date structurate.
- **Verificare:** https://search.google.com/test/rich-results

## 6. Imagini (alt text recomandat)
- **Pe produse:** completează textul alternativ în formatul `Tapet Dolce & Gabbana [cod model] – panou 300 × 300 cm`. Exemplu: `Tapet Dolce & Gabbana TCW001 TCAI5 UL005 – panou 300 × 300 cm`.
- **Imaginea categoriei, dacă există:** `Tapet Dolce & Gabbana pe peretele unui living de lux`.

## 7. După publicare
1. **Cache:** golește cache-ul Journal 3 și pe cel al OpenCart.
2. **Indexare:** în Google Search Console, folosește Inspectare URL › Solicită indexarea pentru `https://decoflair.ro/dolce-gabbana`.
3. **Verificare:** după 2–4 săptămâni, urmărește în Search Console › Performanță interogările „tapet dolce gabbana”, „tapet de lux” și „tapet baroc”.

## Observații
- **Stoc:** la 02.12.2026 toate cele 12 modele din categorie apar „în afara stocului” pe site. Textul spune corect „se livrează la comandă”. Dacă unele modele nu mai pot fi comandate, scoate-le sau marchează-le ca „la comandă” cu termen, ca pagina să nu genereze nemulțumiri.
- **Paginile de produs:** descrierea lor e generică și identică pentru toate modelele. Pentru SEO mai bun, merită câte 2–3 fraze unice pe model (culoare, motiv, cameră recomandată). Le pot scrie la cerere.
