# Listare Altex NMC — migrare în șablonul XLSM, 08.12.2026

Transfer al conținutului din fișierul vechi al lui Claude, fără rescrierea descrierilor sau schimbarea prețurilor. Nu au fost publicate produse în Altex și nu au fost executate macrocomenzi.

## Livrare

- **`out/Listare-Altex-NMC-noul-sablon.xlsm`**: cele 24 de produse, rândurile 6–29, în noul șablon „Plinte, izolații și accesorii parchet”. Fișierul păstrează exact cele două foi ale șablonului, macrocomenzile, stilurile, listele și validările originale.
- **`out/Anexa-Altex-continut-integral-si-verificari.xlsx`**: toate cele șase foi originale, intacte, plus „De completat” și „Mapare coloane”. Astfel sunt păstrate și câmpurile fără echivalent în noul șablon: descriere scurtă, SEO, colecție, MPN, rubrica propusă, finisaj, utilizare, instrucțiuni de montaj/vopsire, conținut pachet și observații.
- `out/verificare-transfer.json`: verificările și observațiile pe fiecare SKU.
- `surse/`: copiile originale nemodificate ale celor două fișiere furnizate de utilizator.

## Ce a fost păstrat

24 de SKU-uri și EAN-uri (EAN ca text, fără notație științifică), 24 de titluri și descrieri HTML integrale, prețurile de vânzare, TVA, prețurile recomandate, stocurile și cele 70 de referințe la imagini, în ordinea originală. Seturile Z101/Z103 rămân de 4 bucăți, cu prețul pe set; nu a fost împărțit la 4.

Fișierul vechi nu include fișierele foto, ci căi către imaginile pregătite și URL-uri sursă. În noul XLSM sunt folosite cele 70 de URL-uri originale din foaia „Imagini”, potrivite după SKU și cale; căile imaginilor pregătite și rezoluțiile lor rămân în anexă. Nu au fost regenerate, descărcate sau modificate imagini. Pozele prelucrate la 1500 px nu pot fi reconstituite din simpla referință din Excel.

## Adaptări la noua structură

- Setul de atribute și categoria sunt cele exacte din noul șablon; rubricile vechi propuse sunt păstrate în anexă. Tipurile de produs sunt normalizate la valorile acceptate `Plinta`, `Profil` și `Coltar`.
- Materialele folosesc valorile acceptate: HDPS → `Polimer`, poliuretan → `Poliuretan`, XPS → `Polistiren`. Specificația originală detaliată rămâne în descriere și anexă.
- Pentru bare, coloana sursă „Lățime/grosime” devine „Grosime”, „Înălțime” devine „Lățime”, iar lungimea rămâne lungime. Pentru Z101/Z103, dimensiunile plane merg la lățime și lungime; grosimea nu este inventată.
- Canalul de cablu este `Da` numai pentru cele șase produse unde este declarat explicit în conținutul sursă. Lipsa mențiunii nu a fost transformată în `Nu`.
- Montajul prin lipire devine `Adeziv`, iar garanția generică de 24 luni din sursă este transferată la garanția de conformitate. Nu este inventată o garanție comercială separată pentru persoane juridice.
- Termenul de **expediere** din sursă este păstrat ca atare în „Delivery info”. Nu este prezentat automat ca durată totală de **livrare**.

## Câmpuri care necesită completare înainte de import

Fișierul este migrat, dar **nu este încă o listare completă pentru import**: sursa nu furnizează toate câmpurile obligatorii din noul șablon.

| Câmp obligatoriu | Celule necompletate | Motiv |
|---|---:|---|
| AW — Preț minim de vânzare | 24 | Decizie comercială absentă din sursă; nu îl deducem automat din prețul curent. |
| BA — Timp de livrare | 24 | Există doar termenul de expediere de 3 zile lucrătoare; nu și timpul total de livrare. |
| G — Canal cablu | 18 | Nu este declarat explicit în conținutul respectivelor produse. |
| I/J — Grosime (interval/valoare) | 2 + 2 | Grosimea colțarelor Z101 și Z103 nu este dată în sursă. |

Greutățile reale și dimensiunile măsurate ale coletelor lipsesc. Estimările vechi nu au fost convertite în măsurători; rămân în anexă. Pentru Z101, observația veche despre 200 × 200 mm versus cota 232 mm este păstrată pentru confirmare. Prețurile și stocurile sunt cele din fișierul sursă, extrase de Claude la 08.12.2026; nu au fost actualizate de pe site.

## Reproducere și verificare

```bash
python3 altex-listare-2026-12/transfer.py \
  --source altex-listare-2026-12/surse/Listare-Altex-NMC-original.xlsx \
  --template altex-listare-2026-12/surse/Sablon-Altex-plinte-original.xlsm
node altex-listare-2026-12/verify.cjs
```

Generatorul folosește doar biblioteca standard Python. Modifică XML-ul celulelor foii `Creare produse`, în interiorul pachetului ZIP, fără resalvarea VBA printr-o bibliotecă care ar putea elimina elemente Excel. Toate celelalte părți ale XLSM sunt comparate byte cu byte cu șablonul. SHA-256 pentru `xl/vbaProject.bin`: `9785f60eba2dde6a2aac2028d2cc9bb413a125bfb4a0050f66828d063ebf22de`.

Verificări: 24 produse, EAN-uri valide ca text, titluri/HTML/prețuri/TVA/stocuri identice, 70 URL-uri de imagini păstrate în ordine, valori categorice existente în `Valori`, antetele și cele 12 reguli de validare intacte, arhive ZIP valide. Pentru anexă, toate părțile originale de conținut sunt identice cu vechiul workbook; se adaugă numai cele două foi de audit și referințele lor. O verificare independentă cu SheetJS confirmă citirea ambelor rezultate, identitatea datelor și a VBA. Nu a fost făcută o încărcare de probă în portalul Altex sau o execuție a macrocomenzilor în Excel.
