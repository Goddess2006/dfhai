# Comparația ADRO — istoric achiziție Dedeman

Extinde HTML-ul „Comparație prețuri ADRO” furnizat de utilizator din „Plan creștere vânzări ADRO”. Păstrează structura, graficele, selecția lanțurilor și conectorii Claude existenți. Adaugă achiziția istorică și creșterile în lei/procente, cu export Excel și HTML.

## Date private și acces

**Prețurile negociate, XLS-ul original și HTML-ul completat rămân în `local/`, exclus din Git.** Repository-ul conține doar template-ul, codul și teste cu valori sintetice.

Pe acest host: `local/Comparatie-preturi-ADRO.html` se deschide în browser. Este un fișier autonom, cu parserul Excel inclus și lista veche încorporată. Alături este `local/dedeman-anterior-lunii-oct.xls`, atașat prin link de descărcare în pagină; păstrează-l lângă HTML. `local/achizitie-veche.json` păstrează proveniența și rândul XLS pentru fiecare articol.

HTML-ul primit **nu conține valorile actuale**. Citește `cmp/current` și `cmp/achizitie` prin `window.claude`. Acea bază nu este accesibilă din această sesiune; pagina live nu a fost modificată. Copia locală pornește cu lista veche și afișează explicit lipsa prețurilor noi.

## Completarea comparației

1. În pagina Claude originală, bifează **Achiziție și adaos Dedeman** și așteaptă încărcarea datelor.
2. Folosește preferabil **Descarcă pagina HTML** din interiorul comparatorului. Astfel se păstrează și `ded_2610`, dacă istoricul este în baza live. Salvarea generică a interfeței din browser poate să nu includă datele.
3. Importă acel fișier cu **Importă exportul actual Excel / HTML** în copia locală. Fișierul se citește ca date; scripturile HTML importate nu sunt executate.
4. Alternativ, importă Excel-ul descărcat din comparator cu achiziția bifată. Excel-ul original exportă achiziția actuală și raftul actual, dar nu exportă `ded_2610`; în acest caz creșterea raftului rămâne necalculabilă. Poți folosi o coloană explicită „Preț raft Dedeman 26.10.2026” când există această evidență.
5. Descarcă din pagina completată HTML-ul pentru a păstra datele importate sau Excel-ul cu coloanele noi. Datele nu se trimit la un server.

## Definiții

- Creștere achiziție (%) = achiziție nouă fără TVA / achiziție veche fără TVA − 1. Diferența în lei este tot fără TVA.
- Creștere raft (%) = raft actual cu TVA / raft cu TVA din **26.10.2026** − 1. Diferența în lei este cu TVA. Nu folosim un `ded_prev` fără dată ca înlocuitor pentru acest reper.
- Lista veche este „anterioară lunii octombrie”, conform utilizatorului; o dată exactă nu este furnizată. Intervalul achiziției diferă de cel al raftului. Nu atribuim automat evoluția raftului majorării noastre.
- Potrivire după cod exact normalizat (majuscule, spații eliminate). Nu se folosește potrivire aproximativă după denumire.
- Lipsa unui preț sau o bază zero produce „—”, nu 0% și nici o estimare.
- Comparația existentă este pe articol. Implicit, unitatea nouă este BUC; dacă sursa o declară, `um` are prioritate. Cele patru poziții vechi la SET nu primesc majorare calculată fără confirmarea aceleiași unități. Nu convertim automat seturi, bare sau metri liniari.
- Adaos = raft / cost cu TVA − 1, distinct de marja raportată la vânzări. Mediile de creștere sunt simple pe articolele cu ambele valori, fără ponderare după volume.

## Verificarea fișierului primit

XLS-ul are o foaie, 11.650 de rânduri de date, 207 prețuri fără TVA pozitive. 77 de coduri corespund categoriilor NA/NS/NC/NCL/NCB: 73 BUC și 4 SET, fără coduri duplicate în selecție. Moneda este verificată ca LEU; prețurile vechi cu TVA corespund celor fără TVA și cotei din rând, în toleranță de 0,021 lei pentru rotunjire. Prețurile zero din restul catalogului nu sunt prețuri vechi valide.

SheetJS semnalează 31 de înregistrări XLS 0x27d neimplementate. Avertismentele sunt numărate în proveniență; verificarea efectuată pe valori și TVA nu constituie o validare independentă a întregului format Excel.

## Reproducere

Folosește Node.js și parserul SheetJS deja versionat în `nmc-calculator-oferta/data/lib/`:

```bash
node adro-comparatie-preturi/build.cjs '/cale/dedeman anterior lunii oct.xls'
node adro-comparatie-preturi/tests/history.test.cjs
```

Testele folosesc valori sintetice pentru majorări, istoric de raft lipsă, bază zero, unități incompatibile, parsarea numerelor și coduri duplicate. Testul Chromium verifică separat cele 77 de rânduri istorice reale, importul unui snapshot sintetic, majorările +25%/+21%, salvarea HTML și exportul Excel, precum și afișarea la 390 px. Aceste procente sunt exclusiv cazuri de test, nu rezultate comerciale Dedeman.
