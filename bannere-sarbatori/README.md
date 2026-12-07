# Bannere de sărbători: nmcromania.ro + decoflair.ro

Pereche cu reel-urile de Crăciun (`nmc-reel-sarbatori/`, `decoflair-reel-sarbatori/`): aceleași camere, aceiași brazi, același mesaj.

| Fișier | Site | Mărime | Stil |
|---|---|---|---|
| `out/nmc-sarbatori-desktop-1920x970.jpg` (+ `@2x`) | nmcromania.ro | 1920×970 | „Sărbători liniștite”: noapte, ivoriu, auriu cald; brad din luminițe în spirală, living de seară |
| `out/nmc-sarbatori-mobil-1080x1350.jpg` (+ `@2x`) | nmcromania.ro | 1080×1350 | idem, pe verticală |
| `out/decoflair-sarbatori-desktop-1480x800.jpg` (+ `@2x`) | decoflair.ro | 1480×800 | „Sărbători de poveste”: auriu pe cărbune, sigla originală, ramă aurie; brad din particule de aur, sufragerie cu rozetă |
| `out/decoflair-sarbatori-mobil-900x1200.jpg` (+ `@2x`) | decoflair.ro | 900×1200 | idem, pe verticală |

Dimensiunile sunt aceleași ca la bannerele de 1 Decembrie, deci intră în aceleași poziții din slider.

**Texte**
- NMC: „NMC România vă urează · Sărbători liniștite. · Lumină caldă. Oameni dragi. Acasă.” Pe desktop apare în plus „Mulțumim pentru încrederea din 2026. Vă dorim un Crăciun liniștit și un 2027 frumos.” Buton: „Descoperă profilele de interior →”.
- Deco&Flair: „Deco&Flair vă urează · Sărbători de poveste. · În casa în care se întorc toți.” Pe desktop apare în plus „Crăciun fericit și un 2027 de poveste! Mulțumim că ați fost alături de noi.” Buton: „Descoperă colecția”.

**Link sugerat pe banner**
- NMC: `https://www.nmcromania.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`
- Deco&Flair: `https://decoflair.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`

**Text ALT:** „Sărbători liniștite de la NMC România” / „Sărbători de poveste de la Deco&Flair”.
**Perioadă:** de la ~15 decembrie până pe 6 ianuarie.

Imagini: biblioteca Codex `decoflair-inspiratie-50` (07 living, 04 dining). Bradul e desenat pe canvas, peste fotografie; pe desktop-ul NMC camera e oglindită ca bradul să stea în dreapta.
Rulare: `python3 build.py && node render.cjs`
