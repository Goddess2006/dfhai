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
| `exemplu/` | da (fără `.html`) | date **fictive** pentru dezvoltare și teste |
| `tests/test_calculator.js` | da | test Playwright: formulele de consum față de Excel |
| `date-interne/` | **nu** | `produse.json`, `parametri.json`, pagina finală cu date reale |

## Pași

```bash
cd calculator-cost-adro
# date reale: macheta se ține local, de ex. în /home/dfh/workspace/BAZE/
python3 -I scripts/extract.py /home/dfh/workspace/BAZE/MACHETA_CALCUL_PRETURI_ADRO_2026.xlsx
python3 -I build.py                     # -> date-interne/calculator-cost-adro.html
# dezvoltare fără date reale
python3 -I build.py --exemplu           # -> exemplu/calculator-exemplu.html
node tests/test_calculator.js exemplu/calculator-exemplu.html
```

Necesită `openpyxl` (pentru extract) și `playwright` (pentru test).

## Modelul de cost

**Cost NIR = materii prime + manoperă + costuri indirecte (inclusiv amortizarea mijloacelor fixe).**

- **Materii prime:** mc polistiren × preț pe tip (A100/A120/A150/A200/extrudat) + kg rășină × preț (NMC = mașină de tras, P = pistol) + cutii + adeziv + alte materiale, cu o ajustare opțională în procente.
- **Consumuri:** din foaia `RETETE PRODUCTIE` (norma de producție) sau din formulele foii `formula calcul` (rețetele 1–11 și arcadă din profil NA), implementate în obiectul `F` din `template.html`. Dimensiunile intră în metri, cu toleranța de 2 mm aplicată în metri, ca în `formula calcul`. Foaia `clasificare produse` aplică aceeași formulă pe milimetri, deci acolo toleranța nu mai contează.
- **Manoperă:** manoperă rășină (lei/kg pe tip, din `cost rasini si adezivi`) + manoperă fasonare profile = salarii − manoperă rășini − manoperă adezivi, alocată pe produs.
- **Costuri indirecte:** (indirecte totale − salarii) × (1 − cota adezivilor din vânzări) + amortizarea anuală a mijloacelor fixe (proporțional cu lunile perioadei), alocate pe produs.
- **Baza de alocare:** per kg de produs finit (implicit), pe valoarea vânzării (metoda din `REEVALUARE PRET`) sau proporțional cu materiile prime. Kilogramele vândute se estimează din kg/buc din rețetă × cantitatea vândută, scalate la totalul vânzărilor de profile.
- **Scenariu 2026:** manoperă +10%; indirecte = 85% + 15% transport × 1,3.
- **Preț:** NNN = NIR × 1,20 × 1,10; preț de listă pe lanț = NNN / (1 − taxe): Dedeman 7%, Hornbach 15%, Altex 21%.

## Persistență în pagina publicată

Pagina folosește capabilitățile artefactului claude.ai: `db` (parametrii echipei în `config/parametri`, calcule salvate în `calcule/`, comenzi în `comenzi/`), `user` (doar editorii salvează parametrii) și `downloads` (export CSV). Deschisă local din fișier, rămâne funcțională, cu parametrii păstrați în `localStorage`.

## De completat

- Prețul cutiei de ambalaj și al adezivului (nu există în machetă; acum intră cu 0).
- Lista mijloacelor fixe.
- Densitățile pentru A100 și A200 sunt estimate (17 și 30 kg/mc) și influențează doar greutatea.
