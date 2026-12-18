# Calculator Cost ADRO

Platformă de calcul pentru costul de NIR al produselor ADRO (profile, arcade, coloane, accente), necesarul de materii prime pe comandă și costul cu și fără rășină. Construită din macheta `MACHETA_CALCUL_PRETURI_ADRO_2026.xlsx`.

Versiunea publicată (privată, cu datele reale): https://claude.ai/artifact/Sa9sZNJWYiKbGe9sJxjqNC

## Date: ce e în git și ce nu

Salariile, costurile indirecte, prețurile de la furnizori și vânzările pe produs **nu se comit** (regula repo-ului: „vânzări, prețuri medii, lanțuri și costuri: doar local”).

| Cale | În git | Conținut |
| --- | --- | --- |
| `template.html` | da | pagina (HTML, CSS, JS), fără date |
| `scripts/extract.py` | da | citește macheta Excel și scrie `date-interne/*.json` |
| `build.py` | da | pune datele în template și scrie pagina finală |
| `scripts/excel_nir_2027.py` | da | adaugă la machetă foile „PARAMETRI 2027” și „NIR 2027”, cu formule |
| `exemplu/` | da (fără `.html`) | date **fictive** pentru dezvoltare și teste |
| `tests/test_calculator.js` | da | test Playwright: formulele de consum față de Excel |
| `date-interne/` | **nu** | `produse.json`, `parametri.json`, pagina finală cu date reale |

## Pași

```bash
cd calculator-cost-adro
# date reale: macheta se ține local, de ex. în /home/dfh/workspace/BAZE/
python3 -I scripts/extract.py /home/dfh/workspace/BAZE/MACHETA_CALCUL_PRETURI_ADRO_2026.xlsx \
    /home/dfh/workspace/BAZE/Retete_si_grupe_ADRO_2025_2026.xlsx   # al doilea fișier e opțional
python3 -I build.py                     # -> date-interne/calculator-cost-adro.html
# dezvoltare fără date reale
python3 -I build.py --exemplu           # -> exemplu/calculator-exemplu.html
node tests/test_calculator.js exemplu/calculator-exemplu.html
```

Necesită `openpyxl` (pentru extract) și `playwright` (pentru test).

## Prețuri NIR 2027

- **Online:** tab-ul „Prețuri NIR 2027” listează toate produsele cu consum în rețetă: MP, manoperă, indirecte, NIR, NIR fără rășină, preț NNN și prețuri de listă, plus comparația cu prețul Dedeman 2025. Are export CSV. Perioada implicită este „Buget 2027”: pornește de la anul complet 2025 și se înlocuiește în Parametri cu cifrele 2026 complete.
- **Norme 2027 pe produs:** în Calculator, „Salvează normă 2027” păstrează consumurile modificate (mc, kg, cutii, adeziv, preț de referință) în colecția `normative/` a bazei de date. Lista de prețuri le folosește automat. Doar editorii pot salva; local, fără bază de date, normele stau în `localStorage`.
- **Excel:** `scripts/excel_nir_2027.py` adaugă foaia `PARAMETRI 2027` (intrări cu albastru, ipoteze principale pe galben) și foaia `NIR 2027`, unde fiecare produs are formule legate de parametri. Consumurile pe produs (coloanele D–K) se pot modifica direct.

## Rețete și grupe (fișierul 2025–2026)

`extract.py` primește opțional fișierul `Retete_si_grupe_ADRO_2025_2026.xlsx`, din care ia dimensiunile (H, G, L, Ø, W, R), metoda, rețeta R1–R11, buc/cutie și tipul cutiei, grupa (ANC 1–4, SOL 1–3, COR 1–3 etc.) și cantitățile 2026 până la 14.12. Cele 309 coduri care nu există în machetă sunt adăugate ca produse noi.

- **Consumuri:** implicit din rețeta de producție. Unde aceasta lipsește, se calculează formula din dimensiuni (obiectul `RF` din `template.html`), înmulțită cu factorii de corecție pe rețetă (`PRM.cal`). Normele 2027 au prioritate.
- **Tab-ul „Rețete”:** sursa consumurilor, factorii de corecție (cu raportul median producție/formulă) și verificările față de machetă: tip polistiren diferit, R1 pistol calculat cu 5 mm, metodă diferită, dimensiuni lipsă, coduri noi, abateri de peste 50%, buc/cutie lipsă.
- **Corecții aplicate la import:** R1 cu pistol folosește formula de pistol (ca R7). Setul de colț, notat R1 în fișier, folosește R9, ca formula lui de rășină (NS102CFC). „POLIA.” este ignorat. Tipul de polistiren vine din rețeta de producție.
- **Categorii:** implicit „mixt”. Ancadramentele, solbancurile și cornișele sunt împărțite automat din costul real, iar celelalte familii folosesc grupele din fișier. Pagina compară eroarea medie a celor două variante.

## Modelul de cost

**Cost NIR = materii prime + manoperă + costuri indirecte (inclusiv amortizarea mijloacelor fixe).**

- **Materii prime:** mc polistiren × preț pe tip (A100/A120/A150/A200/extrudat) + kg rășină × preț (NMC = mașină de tras, P = pistol) + cutii + adeziv + alte materiale, cu o ajustare opțională în procente.
- **Consumuri:** din foaia `RETETE PRODUCTIE` (norma de producție) sau din formulele foii `formula calcul` (rețetele 1–11 și arcadă din profil NA), implementate în obiectul `F` din `template.html`. Dimensiunile intră în metri, cu toleranța de 2 mm aplicată în metri, ca în `formula calcul`. Foaia `clasificare produse` aplică aceeași formulă pe milimetri, deci acolo toleranța nu mai contează.
- **Manoperă:** manoperă rășină (lei/kg pe tip, din `cost rasini si adezivi`) + manoperă fasonare profile = salarii − manoperă rășini − manoperă adezivi, alocată pe produs.
- **Costuri indirecte:** (indirecte totale − salarii) × (1 − cota adezivilor din vânzări) + amortizarea anuală a mijloacelor fixe (proporțional cu lunile perioadei), alocate pe produs.
- **Baza de alocare:** per kg de produs finit (implicit), pe valoarea vânzării (metoda din `REEVALUARE PRET`) sau proporțional cu materiile prime. Kilogramele vândute se estimează din kg/buc din rețetă × cantitatea vândută, scalate la totalul vânzărilor de profile.
- **Ajustări pentru anul de calcul:** manoperă +10%; indirecte = indirecte × (1 − 15%) × (1 + creștere indirecte, implicit 0) + indirecte × 15% × 1,3.
- **Preț:** NNN = NIR × 1,20 × 1,10; preț de listă pe lanț = NNN / (1 − taxe): Dedeman 7%, Hornbach 15%, Altex 21%.

## Persistență în pagina publicată

Pagina folosește capabilitățile artefactului claude.ai: `db` (parametrii echipei în `config/parametri`, calcule salvate în `calcule/`, comenzi în `comenzi/`), `user` (doar editorii salvează parametrii) și `downloads` (export CSV). Deschisă local din fișier, rămâne funcțională, cu parametrii păstrați în `localStorage`.

## De completat

- Prețul cutiei de ambalaj și al adezivului (nu există în machetă; acum intră cu 0).
- Lista mijloacelor fixe.
- Densitățile pentru A100 și A200 sunt estimate (17 și 30 kg/mc) și influențează doar greutatea.
