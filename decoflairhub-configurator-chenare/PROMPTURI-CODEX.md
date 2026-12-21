# Cerere pentru Codex: randări pentru fiecare compoziție

Configuratorul desenează la scară fiecare alegere: peretele, numărul de chenare, brâul, dublarea, mobilierul și culoarea. Fila „Fotografie de inspirație” arată acum cea mai apropiată imagine din biblioteca comună. Dacă există o randare exactă pentru compoziția aleasă, o afișează pe aceasta, cu eticheta „Compoziția aleasă”.

## Cum se adaugă

1. Salvează imaginea ca `imagini/compozitii/<cheie>.webp`, la 1500 × 960 px (raport 25:16), WebP calitate 80.
2. Rulează `python3 decoflairhub-configurator-chenare/build.py`. Randarea este preluată automat.

Cheia este `<tip>-<chenare pe rând>`, cu sufixul `-dublat` când chenarele au chenar interior. Tipuri: `serie`, `central`, `registru` (sus + jos cu brâu), `lambriu`, `mobilier`.

## Prioritate (compozițiile recomandate cel mai des)

| Cheie | Când o recomandă configuratorul | Scenă |
|---|---|---|
| `registru-3` | perete 3,4–4,8 m, înălțime 2,5–3 m | living, canapea de in, 3 chenare înalte sus, 3 casete joase, brâu la ~90 cm |
| `serie-2-dublat` | perete 1,4–2,6 m, înălțime până la 2,85 m | colț de living sau dormitor, 2 chenare lungi pe toată înălțimea, fiecare dublat de o baghetă fină |
| `mobilier-3` | perete 2,6–3,4 m în living | chenar lat centrat pe canapea, câte un chenar înalt pe laterale |
| `mobilier-3-dublat` | dormitor 2,6–4,8 m | chenar lat dublat deasupra tăbliei, laterale deasupra noptierelor |
| `central-3` | living fără mobilier lângă perete | chenar central de 2× lățimea laterale, consolă îngustă |
| `serie-4`, `serie-5` | hol, tavan sub 2,5 m | hol luminos, chenare verticale egale, bancă de lemn |
| `registru-3-dublat` | perete 3,4–4,8 m, peste 3 m înălțime | salon înalt, boiserie cu chenare dublate |
| `registru-4`, `registru-5` | pereți peste 4,8 m | living lung sau recepție |
| `lambriu-4` | alternativă pentru dining și hol | casete joase și brâu, tapet deasupra |
| `serie-1` | perete sub 1,4 m | un singur chenar centrat, consolă și oglindă |

## Prompt de bază

> Fotografie de interior editorială, cadru frontal pe un perete de aproximativ {lățime} m lățime și {înălțime} m înălțime, cameră {încăpere}, lumină naturală caldă dinspre o fereastră din stânga, umbre moi. Pe perete: {compoziție}, profile decorative din polimer dur, cu relief fin, vopsite în aceeași nuanță cu peretele ({culoare}), îmbinări la 45° curate, distanțe egale între chenare și margini constante față de colțuri, plintă și cornișă simple. {mobilier}. Paletă Deco&Flair: ivoriu, greige, lemn natural, in, accente aurii discrete. Fără text, fără logo, fără oameni, fără reflexii puternice, aspect realist, 1500 × 960.

Exemplu `registru-3`: compoziție = „trei chenare înalte în partea de sus, trei casete joase dedesubt și un brâu orizontal continuu la 90 cm de la podea”; mobilier = „o canapea joasă de in bej, centrată, care acoperă parțial casetele din mijloc”.

Numărul de chenare din imagine trebuie să fie exact cel din cheie. Verifică la final: numărul de contururi, brâul (doar la `registru` și `lambriu`) și dublarea (doar la `-dublat`). Consultă înainte [biblioteca comună](../biblioteca-comuna/README.md) pentru tonul de lumină: `interior/01-living-ivoriu.png`, `interior/03-dormitor-greige.png`.
