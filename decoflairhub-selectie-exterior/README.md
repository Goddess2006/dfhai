# decoflairhub — selecția produselor de exterior

Pe noul site decoflairhub vrem doar „crème de la crème”, fără să concurăm cu lanțurile DIY (Dedeman, Hornbach, Brico Dépôt), care vând aceleași profile NMC/ADRo mai ieftin. Etapa 1 acoperă **exteriorul**.

- **Rezultatul:** `selectie/RAPORT.md` (concluziile și lista A) și `selectie/selectie-exterior.xlsx` / `.csv`, cu toate codurile pe nivelurile A / B / C / X și motivul fiecărei decizii.
- **Surse:** `date/vanzari-2-ani-scai-20261210.csv` (vânzările DistribNet pe 2 ani), `date/dedeman-listari-20261210.json` (listările NMC/ADRo de pe dedeman.ro din 10.12.2026), `../decoflair-export-migrare/` (catalogul decoflair.ro) și centralizatorul de matrițe.
- **Date interne (`date-interne/`, în `.gitignore`):** centralizatorul de matrițe cu costuri de producție și `selectie-exterior-INTERN.xlsx` (cu multiplicatorul preț/cost). Nu se urcă pe GitHub. Pentru refacere, pune centralizatorul în `date-interne/centralizator-matrite.xlsx`.
- **Refacere:** `python3 tools/selectie.py && python3 tools/raport.py`.
