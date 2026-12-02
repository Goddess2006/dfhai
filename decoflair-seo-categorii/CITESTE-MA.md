# Pachet SEO — categorii decoflair.ro (conținut unic, NMC doar ca furnizor)

## Problema rezolvată
9 categorii aveau textul copiat de pe nmcromania.ro: 94–100% identic, verificat automat. Aveau și 2–7 linkuri fiecare spre nmcromania.ro, cu formulări de tipul „colecția NMC România”.

Pentru Google, conținutul duplicat nu se clasează: Google afișează originalul. Pe deasupra, linkurile externe trimiteau vizitatorii și autoritatea paginii spre alt site.

Rezolvarea: textele noi sunt unice și vorbesc despre Deco&Flair (selecție, consultanță, montaj). Mențiunea „dealer autorizat NMC” NU apare peste tot: doar la consumabilele ADRo (produse NMC), fără link extern. În rest, NMC se amintește doar în articole relevante și în newslettere. Toate linkurile din texte sunt interne decoflair.ro și au fost verificate (HTTP 200).

## Ce conține fiecare folder `out/<categorie>/`
- **`descriere.html`:** se lipește în Catalog › Categorii › Editează › **Descriere**. Apeși `</>` (Cod sursă), lipești și salvezi.
- **`seo.md`:** câmpurile H1, Meta Title, Meta Description, keyword principal și cele secundare, URL, plus structura H1/H2/H3.
- **`schema-faq.json`:** schema FAQPage, opțională, se adaugă numai pe pagina respectivă.

Tabelul cu toate valorile se află în `out/SEO-TOATE-CATEGORIILE.md`.

## Categorii
| Categorie | Text vechi | Text nou |
|---|---|---|
| /dolce-gabbana | 100% copiat, 4 linkuri NMC | 836 cuvinte (textul din `decoflair-seo-dolce-gabbana`) |
| /tapet-decori-decori | 94% copiat, 3 linkuri NMC | 436 cuvinte |
| /tapet-carrara-best | gol | 391 cuvinte |
| /tapet-carrara-3 | 100% copiat, 3 linkuri NMC | 343 cuvinte |
| /tapet-emiliana | 94% copiat, 3 linkuri NMC | 320 cuvinte |
| /tapet-roberto-cavalli | 98% copiat, 3 linkuri NMC | 306 cuvinte |
| /tapet-roberto-cavali-8 | 100% copiat, 3 linkuri NMC | 301 cuvinte |
| /adeziv-pentru-tapet | 7 linkuri NMC | 299 cuvinte |
| /consumabile-profiluri-decorative | 2 linkuri NMC (text de adezivi interior, greșit) | 305 cuvinte (sistemul ADRo de exterior) |
| /adezivi-profiluri-decorative | 1 link NMC (text de consumabile, greșit) | 258 cuvinte (ADEFIX / ADRO-EPS) |

Celelalte 27 de categorii verificate au text propriu (similitudine cu NMC sub 11%) și nu au linkuri spre NMC.

Cele 30 de articole de pe blogul decoflair.ro nu au linkuri spre NMC și nu au corespondent copiat pe nmcromania.ro.

## Regulile SEO aplicate
- **Meta Title:** maximum 60 de caractere. Începe cu cuvântul-cheie principal și se termină cu „| Deco&Flair”.
- **Meta Description:** între 140 și 155 de caractere. Conține cuvântul-cheie, un beneficiu concret (dimensiuni, material, întreținere) și un îndemn (consultanță / vezi colecția).
- **H1:** formulat ca un singur subiect clar, de exemplu „Tapet Carrara Best”.
- **H2/H3:** urmează intenția de cumpărare: de ce să alegi produsul, specificații, unde se potrivește, cum alegi / montezi și întrebări frecvente.
- **Datele tehnice** sunt preluate de pe paginile produselor de pe decoflair.ro: dimensiunile rolelor, gramajul și materialul (vinil / Teletta), lavabilitatea.
- **Ce nu conțin textele:** prețuri, stocuri, date sau superlative fără dovadă („cel mai bun”, „exclusiv”), ca să rămână corecte în timp.
- **URL-urile:** se păstrează cele existente, pentru că au deja istoric în Google.
- **Linkuri interne între categoriile înrudite:** tapet → adeziv, cornișe, LED și plinte; adeziv → colecțiile de tapet; consumabile → profile exterior și blog.

## După publicare
1. **Cache:** golește cache-ul Journal 3 și pe cel al OpenCart.
2. **Indexare:** în Google Search Console, folosește Inspectare URL › Solicită indexarea pentru fiecare categorie.
3. **Datele structurate (opțional):** verifică schema FAQ la https://search.google.com/test/rich-results.
4. **Rezultatele:** după 3–6 săptămâni, urmărește în Search Console › Performanță interogările principale.

## Reproducere
`python3 decoflair-seo-categorii/build.py`. Textele se editează direct în acest fișier.
