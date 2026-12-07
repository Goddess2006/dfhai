# Bannere de sărbători: nmcromania.ro + decoflair.ro

**Regulă (client, 07.12.2026): NMC și Deco&Flair au stiluri complet diferite**: alte culori, fonturi, imagini, concepte și ton, chiar dacă produsele sunt aceleași. Nu trebuie să pară copy-paste sau aceeași persoană.
NMC = luminos, elegant, lumină de zi (Inter subțire, ivoriu/verde pădure, fără auriu, fără fundal închis). Deco&Flair = luxos, emoțional (Cormorant, auriu pe cărbune, fotografie de lux).

| Fișier | Site | Mărime | Stil |
|---|---|---|---|
| `out/nmc-sarbatori-desktop-1920x970.jpg` (+ `@2x`) | nmcromania.ro | 1920×970 | „Sărbători liniștite”: fotografie reală de ambient (living ivoriu cu chenare) îmbrăcată de sărbători: brad natural cu luminițe calde și globuri mate ivoriu/salvie/verde, ghirlandă de brad cu funde ivorii pe cornișă, coroniță în chenarul stâng; mesajul în chenarul mare; Inter, verde pădure pe ivoriu |
| `out/nmc-sarbatori-mobil-1080x1350.jpg` (+ `@2x`) | nmcromania.ro | 1080×1350 | sus fotografia cu bradul în fața chenarului mare, jos mesajul pe ivoriu |
| `out/decoflair-sarbatori-desktop-1480x800.jpg` (+ `@2x`) | decoflair.ro | 1480×800 | „Sărbători de poveste”: auriu pe cărbune, sigla originală, ramă aurie; brad din particule de aur, sufragerie cu rozetă |
| `out/decoflair-sarbatori-mobil-900x1200.jpg` (+ `@2x`) | decoflair.ro | 900×1200 | idem, pe verticală |

Dimensiunile sunt aceleași ca la bannerele de 1 Decembrie, deci intră în aceleași poziții din slider.

**Texte**
- NMC: „nmc · Crăciun 2026 · Sărbători liniștite. · Mulțumim pentru încrederea din 2026. Lumină, liniște și oameni dragi aproape. · Profile de interior →”.
- Deco&Flair: „Deco&Flair vă urează · Sărbători de poveste. · În casa în care se întorc toți.” Pe desktop apare în plus „Crăciun fericit și un 2027 de poveste! Mulțumim că ați fost alături de noi.” Buton: „Descoperă colecția”.

**Link sugerat pe banner**
- NMC: `https://www.nmcromania.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`
- Deco&Flair: `https://decoflair.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`

**Text ALT:** „Sărbători liniștite de la NMC România” / „Sărbători de poveste de la Deco&Flair”.
**Perioadă:** de la ~15 decembrie până pe 6 ianuarie.

Deco&Flair: imagine Codex `decoflair-inspiratie-50` (04 dining), brad din particule de aur pe canvas. NMC: `decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png` (Codex); bradul, ghirlanda și coronița sunt desenate ac cu ac pe canvas (funcțiile `firTree`, `garland`, `wreath` din `NMC_JS`). Istoric: brad grafic din profile, respins („exclus”); cameră fără decor, respinsă („prea clean, vreau un brad”). Codex are un brief (`CODEX-BRIEF.md`) pentru o variantă a aceleiași camere cu brad natural.
Postări NMC Facebook + Instagram (feed 4:5, pătrat, story) + texte și calendar: `POSTARI-NMC.md`. Postări Deco&Flair (feed 4:5, pătrat, story): `POSTARI-DECOFLAIR.md`.
Rulare: `python3 build.py && node render.cjs`
