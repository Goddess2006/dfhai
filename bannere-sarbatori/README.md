# Bannere de sărbători: nmcromania.ro + decoflair.ro

**Regulă (client, 07.12.2026): NMC și Deco&Flair au stiluri complet diferite**: alte culori, fonturi, imagini, concepte și ton, chiar dacă produsele sunt aceleași. Nu trebuie să pară copy-paste sau aceeași persoană.
NMC = luminos, direct, tehnic-jucăuș (Inter/IBM Plex Mono, ivoriu/verde/salvie, fără auriu). Deco&Flair = luxos, emoțional (Cormorant, auriu pe cărbune, fotografie de lux).

| Fișier | Site | Mărime | Stil |
|---|---|---|---|
| `out/nmc-sarbatori-desktop-1920x970.jpg` (+ `@2x`) | nmcromania.ro | 1920×970 | „Sărbători liniștite”: luminos, editorial, Inter bold; ivoriu + verde pădure + salvie; brad construit din 9 profile NMC cu coduri reale, pe panou verde cu grilă tehnică |
| `out/nmc-sarbatori-mobil-1080x1350.jpg` (+ `@2x`) | nmcromania.ro | 1080×1350 | idem, pe verticală |
| `out/decoflair-sarbatori-desktop-1480x800.jpg` (+ `@2x`) | decoflair.ro | 1480×800 | „Sărbători de poveste”: auriu pe cărbune, sigla originală, ramă aurie; brad din particule de aur, sufragerie cu rozetă |
| `out/decoflair-sarbatori-mobil-900x1200.jpg` (+ `@2x`) | decoflair.ro | 900×1200 | idem, pe verticală |

Dimensiunile sunt aceleași ca la bannerele de 1 Decembrie, deci intră în aceleași poziții din slider.

**Texte**
- NMC: „Crăciun 2026 · NMC România vă urează · Sărbători liniștite. · Un brad care nu lasă ace. L-am construit din ce știm mai bine: profile.” Pe panou: „9 profile · 0 ace căzute”. Buton: „Vezi profilele de interior →”.
- Deco&Flair: „Deco&Flair vă urează · Sărbători de poveste. · În casa în care se întorc toți.” Pe desktop apare în plus „Crăciun fericit și un 2027 de poveste! Mulțumim că ați fost alături de noi.” Buton: „Descoperă colecția”.

**Link sugerat pe banner**
- NMC: `https://www.nmcromania.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`
- Deco&Flair: `https://decoflair.ro/profile-decorative-interior?utm_source=site&utm_medium=banner&utm_campaign=sarbatori-2026`

**Text ALT:** „Sărbători liniștite de la NMC România” / „Sărbători de poveste de la Deco&Flair”.
**Perioadă:** de la ~15 decembrie până pe 6 ianuarie.

Deco&Flair: imagine Codex `decoflair-inspiratie-50` (04 dining), brad din particule de aur pe canvas. NMC: fără fotografie; bradul e un SVG din profile tăiate la 45° (WO2, Z1360, FT2, WT10, IL11, Z11, IL18, FL2) cu rozeta R15 în vârf.
Rulare: `python3 build.py && node render.cjs`
