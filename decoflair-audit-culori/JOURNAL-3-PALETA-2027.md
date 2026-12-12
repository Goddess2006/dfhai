# Deco&Flair.ro — audit cromatic si setari Journal pentru 2027

Audit din 11 decembrie 2026. Am citit HTML-ul si CSS-ul live si am verificat culorile calculate in Chromium pe homepage, categoria Riflaje acustice 3D si fisa Riflaj stejar deschis, inclusiv headerul mobil la 390 px. Magazinul declara OpenCart 3.0.4.0, Journal 3.2.5 si skinul public `skin-1`. Caile de administrare vin din documentatia Journal. Identificatorii sunt confirmati in pagina publica. Denumirile pe care echipa le-a dat stilurilor in admin se citesc din campurile de asignare ale skinului activ.

## Ce este acum

| Zona | Culoare calculata |
|---|---|
| Header desktop si navigatie | Antracit `#262626`, meniu alb `#FFFFFF` |
| Header mobil | Negru `#000000` |
| Fundal principal | Alb `#FFFFFF`, suprafete functionale gri `#F5F5F5` |
| Cautare desktop | Camp `#F5F5F5`, buton `#C5A46D` |
| Titlu de categorie si de produs, plus traseul breadcrumb | Fundal auriu `#D6BC84` |
| Anuntul pentru arhitecti | `#D6BC84` la 30% opacitate |
| CTA de cumparare pe homepage, in zona de produse examinata | `#C5A46D` cu text `#F5F4FB`, contrast 2,16:1 |
| CTA de cumparare pe fisa examinata | `#2B2B2C` la 90% opacitate cu text `#FFFFFF` |
| Footer si zona newsletter | Antracit `#262626` |

Pagini sursa [Homepage](https://decoflair.ro/), [Riflaje acustice 3D](https://decoflair.ro/riflaje-acustice-3d), [fisa Riflaj stejar deschis](https://decoflair.ro/riflaj-acustic-panou-3d-stejar-deschis).

## Directie vizuala

Fildesul cald si albul lasa sa se citeasca muchiile profilelor de interior si tonurile fatadelor. Rozul de tencuiala sta pe suprafetele editoriale, iar cacao are rolul de a indica actiunea principala. Pastreaza aceeasi paleta pentru interior si exterior. Diferentiaza familiile prin fotografii si etichete. Paleta propusa preia nuanta `#EEE3E0` din bannerele realizate deja.

Referinte pentru 2027 [WGSN × Coloro, Clay din paleta S/S 27](https://www.wgsn.com/en/wgsn/press/press-releases/wgsn-and-coloro-reveal-colour-year-2027-luminous-blue-and-s-s-27-key), [Graham & Brown, Rose Earth](https://www.grahambrown.com/uk/inspiration/introducing-design-and-colour-of-the-year-2027/), [Benjamin Moore 2027, Wild Aster si White Down](https://www.benjaminmoore.com/en-us/press/benjamin-moore-announces-color-of-the-year-2027). Codurile HEX sunt propunerea Deco&Flair pentru ecran, inspirata de aceste directii.

## 1. Creeaza si asigneaza schema globala

`Journal → Variables → Color Schemes`. Creeaza schema „Deco&Flair 2027” pornind de la schema activa. Asigneaz-o in `Journal → Skins → skinul activ → Global → Global Styles → Color Scheme`. Numele de mai jos corespund rolurilor folosite in CSS-ul public al skinului.

| Camp in schema | HEX |
|---|---|
| Body Background si Site Background | `#FAF7F2` |
| Background Primary si Image Background | `#FFFFFF` |
| Background Secondary | `#F2EBE5` |
| Background Tertiary | `#EEE3E0` |
| Background Border, pentru separatoare decorative | `#E5D9D2` |
| Foreground Primary | `#3A2F2C` |
| Foreground Secondary si Tertiary | `#6B5A54` |
| Brand Primary si Button Background | `#58403C` |
| Brand Primary Foreground si Button Foreground | `#FFFFFF` |
| Brand Secondary | `#EEE3E0` |
| Brand Secondary Foreground | `#3A2F2C` |
| Text Link | `#75504C` |
| Text Link Hover | `#45322E` |

In dropdown-ul color picker selecteaza rolul din noua schema. Cand campul are HEX sau o variabila de culoare proprie, schimba-l in stilul concret. In oferta live, clasele `scheme-3` si `scheme-4` apar separat de schema globala pe header, titluri si parti din footer. Verifica fiecare asignare la nivel de modul sau rand. [Journal Color Schemes](https://docs.journal-theme.com/docs/variables/color-schemes) · [Journal Color Variables](https://docs.journal-theme.com/docs/variables/colors)

## 2. Schimba zonele care au stiluri proprii

| Zona | Unde in Journal | Valori |
|---|---|---|
| Header desktop Classic, ID 1040 | `Skins → Header → Desktop Header` pentru identificare. Apoi `Header → Classic → modul activ`. Controleaza randul superior, bara logo si Main Menu. Pentru linkuri intra in `Styles → Menu Item` din campul de stil al meniului. | Rand superior `#F2EBE5`, bara logo si meniu `#FAF7F2`, text si iconuri `#3A2F2C`. Hover/activ `#EEE3E0` cu text `#58403C`. |
| Header mobil Mobile 2, ID 679 | `Skins → Header → Mobile Header`, apoi `Header → Mobile 2 → modul activ`. Verifica bara sticky si meniul lateral. Pentru bara de jos cauta `Modules → Bottom Menu`. | Header si bara de jos `#FAF7F2`, meniu lateral `#FFFFFF`, text/iconuri `#3A2F2C`, activ `#58403C` pe `#EEE3E0`. |
| Sigla | `Skins → Edit → Header → Logo`, plus setarile Logo din headerul activ si campul Alternate Logo. Fisierul live este `logo-deco-wide.png`. | Pastreaza forma siglei si pregateste o varianta transparenta cu wordmark si semn in `#58403C`, folosita pe headerul deschis. Incarca fisierul pentru desktop, mobil si sticky unde exista override. |
| Cautare | In `Header → Classic → Search` identifica stilul aplicat si editeaza-l in `Styles → Search`. Verifica si stilul asignat versiunii mobile. | Camp si buton `#FFFFFF`, lupa `#58403C`, text `#3A2F2C`, placeholder `#6B5A54`, contur `#92766A` daca e singura delimitare a campului. |
| Bara pentru arhitecti, ID 926 | `Modules → Header Notice`. Campul Background al modulului cu mesajul pentru arhitecti. | Fundal `#EEE3E0` opac, text `#3A2F2C`, link `#75504C`. |
| Titlurile si breadcrumb | `Skins → Global → Global Styles` indica stilurile de `Title` si `Breadcrumbs`. Modifica fundalul in stilul sau containerul efectiv. Daca ramane auriu, verifica `Layouts → Category / Product → Styles Override` si stilul Page Title din `Styles → Product Page`. | Titlu de categorie, titlu de produs si breadcrumb `#FAF7F2`. Titlu `#3A2F2C`, breadcrumb `#6B5A54`. |
| Carduri, filtre si preturi | `Skins → Product Listing → General → Product Grid Style`, apoi `Styles → Product Grid`. Verifica stilurile cardurilor asignate direct modulelor Products de pe homepage si stilul butonului. | Card `#FFFFFF`, fundal filtre `#F2EBE5`, selectat `#EEE3E0`, pret `#3A2F2C`, pret redus `#783F43`, pret vechi `#6B5A54` si taiat. |
| CTA pe produs, cos si checkout | `Styles → Product Page → stil activ → Buttons → Add to Cart`. Pentru cos si checkout verifica in skinul activ stilurile asignate zonei si extensiei de checkout. Alege acelasi stil pentru actiunea principala din listing, fisa, cos si checkout. | Normal `#58403C` / `#FFFFFF`, hover `#45322E` / `#FFFFFF`, focus vizibil `#8C605C` cu decalaj pentru separare de umplutura butonului. Secundar `#FFFFFF` / `#58403C`, contur `#92766A`. |
| Etichete produs | `Product Extras → Product Labels` si stilul asignat in `Styles → Product Label`. | Nou `#EEE3E0` / `#58403C`. Reducere sau eroare `#F4E3E1` / `#783F43`. In stoc `#E8EFE9` / `#365647`. La comanda `#F3EBDD` / `#7B623D`. |
| Footer si newsletter | `Skins → Footer` identifica footerul activ. In `Footer → modul activ` editeaza randurile si modulele Newsletter 720 si Footer Menu 1098. CSS-ul public al modulului Footer Menu 1098 aplica `#262626` la `footer > div`. Verifica selectorul dupa salvare daca fundalul nu se schimba din rand. | Footer `#F2EBE5`, panou newsletter `#EEE3E0`, text `#3A2F2C`, link `#75504C`, separatoare `#E5D9D2`. |

Documentatie [Header Classic si Search](https://docs.journal-theme.com/docs/demos/demo-01-header) · [Logo](https://docs.journal-theme.com/docs/skins/logo) · [Main Menu](https://docs.journal-theme.com/docs/header/main-menu) · [Header Notice](https://docs.journal-theme.com/docs/modules/header-notice) · [Titluri](https://docs.journal-theme.com/docs/styles/page-title) · [Breadcrumbs](https://docs.journal-theme.com/docs/styles/breadcrumbs) · [Product Grid](https://docs.journal-theme.com/docs/styles/product-grid-style) · [Product Page](https://docs.journal-theme.com/docs/styles/product-page) · [Footer](https://docs.journal-theme.com/docs/footer).

## 3. Ordine si control vizual

1. Schimba impreuna headerul desktop, headerul mobil si sigla. Pune aceeasi schema pe bara sticky si revizuieste mega meniul deschis.
2. Scoate benzile aurii de titlu, unifica fundalurile din categorii si muta rozul pudra in banner, anunt si newsletter. Textul desenat direct in imaginile sliderului se schimba prin inlocuirea imaginii, din modulul Slider activ al homepage-ului.
3. Unifica CTA-urile si etichetele de produs. Deschide homepage, o categorie interioara, o categorie exterioara, fisa de produs, cosul si checkout-ul pe desktop si la 390 px. Verifica hover, focus, meniul deschis, promotia, stocul si campurile cu eroare.
4. Dupa salvare, goleste cache-ul Journal si verifica dintr-o sesiune privata. Contrast calculat pentru paleta propusa: alb pe cacao 9,49:1, text de baza pe fildes 12,11:1, text secundar pe fildes 6,11:1, link pe roz pudra 5,55:1.

Auditul si specificatia sunt pregatite pentru implementare. Setarile din admin si fluxul de checkout nu au fost modificate sau testate.
