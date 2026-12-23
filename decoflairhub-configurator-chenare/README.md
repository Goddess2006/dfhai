# Configurator de chenare pentru perete · decoflairhub.ro

Pagină interactivă pentru ruta propusă `configuratoare/compozitie-perete/`. Clientul introduce dimensiunile peretelui, încăperea și stilul. Primește o compoziție recomandată și alege tipul și numărul de chenare. Schița peretelui se redesenează la scară la fiecare alegere: 3 chenare apar ca 3 chenare, 2 ca 2, cu brâu, dublare, colțare, tapet, mobilier și culoare. Sub schiță se calculează necesarul de bare, adeziv și prețul.

```bash
python3 decoflairhub-configurator-chenare/build.py
```

Rezultatul este în `dist/` (`index.html` + `imagini/`), fără dependențe externe. Build-ul produce și **`livrare/configurator-chenare-complet.html`**, un singur fișier HTML (~585 KB) cu toate imaginile incluse. Acesta se deschide direct în browser sau se încarcă pe orice server.

## Ce face

- **Compoziții**: serie egală, central lat + laterale, sus + jos cu brâu (boiserie), lambriu jos cu brâu, chenar pe mobilier. Numărul de chenare pe rând este 1–6. Opțiunile care ar da chenare sub 22 cm sunt dezactivate.
- **Imaginea**: SVG la scară, cu pereți laterali, podea, plintă, cornișă, umbra profilului, mobilier pe dimensiunea reală și cote. Fila „Fotografie de inspirație” afișează randarea exactă din `imagini/compozitii/` dacă există, altfel cea mai apropiată imagine din biblioteca comună. Cererea pentru randări este în [PROMPTURI-CODEX.md](PROMPTURI-CODEX.md).
- **Profile**: 17 profile din exportul decoflair.ro (9 decembrie 2026), cu prețul cu TVA, fața profilului și fotografia. Colțarele SP2-4 și SP3-3, adezivii ADEFIX și ADEFIX PLUS. Consumul de adeziv vine din `decoflairhub-demo/consum-interior.json`.
- **Necesar**: fiecare latură se tăie din bare de 2 m (first-fit descrescător, 3 mm pe tăietură). Laturile mai lungi decât bara se împart cu îmbinare. Rezerva implicită este de 10% din bare, rotunjită în sus. Formula afișată este cea din ghid: (lățime × 2) + (înălțime × 2).
- **Partajare**: starea completă este în URL (`#w=4&h=2.7&layout=registru&n=3…`). Lista se copiază ca text. Schița se poate printa.

## Regulile recomandării

| Perete | Recomandare |
|---|---|
| Hol, orice lățime | serie verticală, aproximativ un chenar la 85 cm, dublată peste 3 m |
| sub 1,4 m | un singur chenar, baghetă subțire |
| 1,4–2,6 m, până la 2,85 m înălțime | 2 chenare lungi dublate cu un chenar subțire |
| 1,4–2,6 m, peste 2,85 m | 2 sus + 2 jos cu brâu |
| 2,6–3,4 m | chenar pe canapea sau pat cu laterale; fără mobilier, central lat + 2 laterale |
| 3,4–4,8 m, 2,5–3 m înălțime | 3 chenare sus, 3 jos, brâu la o treime din înălțime |
| 3,4–4,8 m, dormitor | chenar dublat pe pat, cu laterale |
| peste 4,8 m | registru dublu, câte un chenar la ~1,35 m |
| tavan sub 2,5 m | fără brâu, numai verticale |
| peste 3 m înălțime | dublare și profil cu fața de cel puțin 55 mm |

Profilul urmează stilul și mărimea peretelui: modern WD5 (WL7 pe pereți mici, WD4 pe pereți mari), contemporan premium WL1 (WD5 / W1), clasic SP3 cu colțare (SP2 / W1). Chenarul interior este WL7, SP1 sau SP2, iar brâul WD1, WL5 sau Z13.

Marginile implicite sunt egale lateral și între chenare (3,5% din lățime, între 8 și 16 cm). Sub cornișă se lasă 6,5% din înălțime, iar deasupra plintei 5%. Toate se pot modifica în „Distanțe și finisaje”.

Avertismentele preiau greșelile frecvente din ghid: chenare prea mici pe un perete mare, prea multe rame, profil subțire pe un perete înalt, brâu sub un tavan jos, contrast care scoate în evidență îmbinările, prize și aplice stabilite înainte de montaj.

## Ce caută clienții (Semrush RO, decembrie 2026)

| Expresie | Căutări/lună | Tendință pe 12 luni |
|---|---:|---|
| baghete decorative perete | 480 | în creștere, maxim în ultima lună |
| lambriu perete | 320 | maxim la începutul anului |
| chenare decorative perete | 260 | KD 6, maxim primăvara |
| baghete perete | 260 | stabil |
| brâu decorativ | 210 | în creștere, maxim în ultima lună |
| boiserie | 140 | stabil |
| profile decorative perete | 140 | maxim în ultima lună |

De aceea interfața folosește „baghete”, „lambriu”, „brâu” și „boiserie” alături de „chenare”. Istoricul de căutare internă al magazinului nu este în repository. Dacă apare un export, se pot recalibra compozițiile și profilele implicite.

## Integrare în demo

`decoflairhub-demo/build.py` adaugă cardul „Compoziție pe perete” în pagina Configuratoare și copiază `dist/` la `configuratoare/compozitie-perete/`, dacă pachetul a fost construit. Antetul paginii este o variantă simplificată a celui din demo. Pe site-ul final se înlocuiește cu antetul comun și se leagă butonul „Cere consultanță” de formularul real.
