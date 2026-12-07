# Brief pentru Codex: bannere NMC de sărbători (07.12.2026)

**Context client:** NMC și Deco&Flair trebuie să aibă stiluri complet diferite, să nu pară aceeași persoană (vezi regula din `HANDOFF.md`). Clientul a respins varianta NMC cu brad grafic din profile („exclus”). Vrea un banner **elegant, cu imagini reale de ambient**, făcut împreună cu tine, din imaginile pe care le avem.

**Ce am făcut (Claude Code):** `out/nmc-sarbatori-desktop-1920x970.jpg` și `out/nmc-sarbatori-mobil-1080x1350.jpg`.
- Imaginea e livingul ivoriu din `decoflair-inspiratie-50/imagini/interior/01-living-ivoriu.png`, în lumină de zi, cu chenare și cornișă.
- Mesajul e scris direct în chenarul mare de pe perete, ca o ramă din profile: „nmc · Crăciun 2026 · Sărbători liniștite. · Mulțumim pentru încrederea din 2026. Lumină, liniște și oameni dragi aproape. · Profile de interior →”.
- Font Inter subțire, verde pădure pe ivoriu. Fără auriu și fără fundal închis (acelea sunt ale Deco&Flair).

**Update 07.12, v4:** clientul a zis „prea clean, vreau un brad, vreau sărbători”. Acum bradul, ghirlanda de pe cornișă și coronița sunt desenate pe canvas peste fotografie (`NMC_JS` în `build.py`). O fotografie generată cu brad real (punctul 1) rămâne varianta cea mai bună. Dacă o faci, scoate `firTree(...)` din `calls` și păstrează ghirlanda și coronița doar dacă se potrivesc.

**Ce îți cerem:**
1. **Imagine de sărbători, în locul celei de acum.** Generează aceeași cameră (încadrare, lumină și chenare identice, chenarul central gol), cu un **brad natural** în stânga sau dreapta canapelei. Bradul să fie decorat discret, în alb, ivoriu și verde salvie, cu luminițe calde, fără roșu și fără auriu strălucitor. Opțional: o ghirlandă de brad pe cornișă. Format portret, minim 2240×2800, ca să nu mai fie mărită pe desktop. Salveaz-o ca `bannere-sarbatori/img-src/living-ivoriu-craciun.png`. Apoi în `build.py` setează `LIV` pe ea și rulează `python3 build.py && node render.cjs`.
2. **Desktop:** acum sursa (1122 px lățime) e mărită de 1,7 ori. Dacă poți, generează o variantă landscape (minim 3840×1940) a aceleiași camere, cu chenarul central în dreapta treimii din mijloc.
3. **Review de ton și stil:** e suficient de diferit de Deco&Flair (`out/decoflair-sarbatori-*.jpg`)? Notează în `HANDOFF.md` ce ai schimbat.

Nu folosi caractere japoneze, roz sau magenta și nici sigle NMC din imaginile din EXTRANET.
