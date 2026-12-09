# Brief pentru Codex: imagini din EXTRANET pentru postările Deco&Flair (09.12.2026)

**Cererea clientului:** postări Facebook + Instagram pentru **decoflair.ro**, cu imaginile din `/home/dfh/workspace/EXTRANET`. Imaginile trebuie să fie ambientale, dar cu produsul clar în prim-plan.
**Problema:** Claude Code lucrează în cloud și nu vede `EXTRANET/`, care e în `.gitignore`. Ai nevoie tu să copiezi imaginile în repo.

## Ce îți cerem
1. Caută în `EXTRANET/` **12–15 imagini de ambient reale**: cameră sau fațadă amenajată, în care **un produs se vede clar și domină cadrul**. Exemple: cornișă LED aprinsă, chenare pe perete, riflaj, rozetă de tavan, plintă LED, panouri 3D, ancadramente sau coloane la exterior.
   - Rezoluție minimă **1500 px pe latura scurtă**, ca să meargă la 1080×1350 fără mărire.
   - Variază produsele: maximum 2 imagini pentru același produs, iar interiorul să fie mai mult decât exteriorul.
   - **Fără sigle sau watermark NMC / Arstyl / Wallstyl vizibile.** Dacă o imagine bună are siglă într-un colț, decupeaz-o fără să tai produsul.
2. Copiază-le în `decoflair-postari-extranet/sursa/` cu nume de forma `01-<cod-produs>-<camera>.jpg`, de exemplu `01-il18-living.jpg`. Folosește JPG, calitate 90, maximum 2400 px pe latura lungă.
3. Completează `decoflair-postari-extranet/sursa/SURSE.csv` cu coloanele:
   `fisier,cod_produs,nume_produs,url_decoflair,cale_extranet,observatii`
   - `url_decoflair` este pagina produsului pe **decoflair.ro**, nu pe nmcromania.ro.
   - Dacă produsul nu există pe decoflair.ro, lasă coloana goală și scrie în `observatii`.
4. **Nu copia nimic altceva din EXTRANET**: fără liste de prețuri de achiziție, baza de clienți sau documente interne. Doar imaginile de mai sus.
5. Commit pe `main` și o notă în `HANDOFF.md`: „imagini EXTRANET pentru postări Deco&Flair copiate în `decoflair-postari-extranet/sursa/`”.

## Ce face Claude Code după aceea
- Verifică prețurile live pe decoflair.ro.
- Face postările în stilul Deco&Flair: auriu pe cărbune, Cormorant, ramă aurie și cardul produsului cu prețul. Stilul rămâne complet diferit de NMC.
- Pentru fiecare imagine face feed 4:5 și story 9:16, plus textele pentru Facebook și Instagram și un calendar decalat față de NMC.
