#!/usr/bin/env python3
"""Scrie selectie/RAPORT.md din selectie/selectie-exterior.csv (rulează după tools/selectie.py)."""
import csv, collections, os, statistics
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = list(csv.DictReader(open(os.path.join(H, 'selectie', 'selectie-exterior.csv'), encoding='utf-8-sig')))
cnt = collections.Counter(r['nivel'] for r in R)
X = [r for r in R if r['nivel'].split(' ')[0] == 'X']
d = [(float(r['pret_site_cu_tva']), float(r['dedeman_pret'])) for r in X
     if r['pret_site_cu_tva'] and r['dedeman_pret'] and float(r['pret_site_cu_tva']) > 0]
mai_scump = sum(1 for a, b in d if a > b)
med = statistics.median([(a - b) / b * 100 for a, b in d]) if d else 0
A = [r for r in R if r['nivel'].split(' ')[0] == 'A']
noA = [r['cod'] for r in A if r['pe_decoflair_ro'] == 'NU']
desc = {'A': 'Nu se găsește în lanțuri, are cerere dovedită (cel puțin 40 buc în 2 ani, sau cel puțin 15 buc pentru profilele premium), se poate produce și marja e de cel puțin 2× costul. **Cu acestea pornim.**',
        'B': 'Nu se găsește în lanțuri, dar s-a vândut puțin, are marjă mică, sau e un profil premium prezent pe site care nu s-a vândut în 2 ani. Completează gama după lansare.',
        'C': 'Nu s-a vândut în 2 ani (și adesea nu e nici pe site). Se oferă doar la cerere, pentru proiecte, prin formularul de ofertă.',
        'ACC': 'Accesorii de montaj ADRo (adezivi, rășină, amorsă, vopsea, cutie de tăiere, fierăstrău). Rămân pe site, deși sunt și pe Dedeman (decizia ta, 10.12.2026).',
        'X': 'Exclus: listat pe Dedeman, vândut cu cod propriu la Brico Dépôt (BD*), Hornbach (HN*) sau sub prefixul AD* sau din linia XPS de 1,2 m.'}
L = ['# Selecție exterior pentru decoflairhub — „crème de la crème”', '',
     'Data: 2026-12-10. Fișierul de lucru este `selectie/selectie-exterior.xlsx`, cu o foaie pe fiecare nivel. Coloanele aurii `cod_nou` și `decizie_finala` sunt de completat.', '',
     '## Regula de bază', '',
     f'Pe decoflairhub nu listăm profilele pe care le vând lanțurile DIY. Toate sunt produse NMC, iar lanțurile le vând mai ieftin. Din cele {len(d)} coduri care apar și pe decoflair.ro și pe Dedeman, la {mai_scump} decoflair.ro are prețul mai mare (diferența mediană: +{med:.0f}%).', '',
     '| Nivel | Coduri | Ce înseamnă |', '|---|---:|---|']
L += [f'| {k} | {v} | {desc[k.split(" ")[0]]} |' for k, v in sorted(cnt.items(), key=lambda kv: ['A', 'B', 'ACC', 'C', 'X'].index(kv[0].split(' ')[0]))]
L += ['', 'Cum s-a decis:',
      '- **Concurența DIY.** Am căutat produsele NMC/ADRo pe dedeman.ro și am găsit 89 de coduri de exterior (prețurile din 10.12.2026 sunt în `date/`). Dedeman vinde sub codurile de catalog NMC (confirmat). Hornbach și Brico Dépôt blochează accesul automat, așa că pentru ei am folosit codurile proprii din vânzări: **BD = Brico Dépôt** (`BDA/BDC/BDS/BDCB/BDCL`) și **HN = Hornbach** (`HNA/HNC/HNS/HCL/HNSE`), ambele confirmate. Am presupus că prefixul lanțului plus număr înseamnă profilul NMC cu același număr (BDA102 = NA102). Prefixul `AD` (ADA/ADC/ADS/ADCL/ADMA) nu e încă identificat; până atunci îl tratez tot ca lanț și exclud codurile respective.',
      '- **Cererea.** Am adunat vânzările din ultimii 2 ani pe codul de bază, cu toate variantele lui (2 m, 1,25 m, C90, CFC). Vânzările private-label sunt într-o coloană separată.',
      '- **Marja.** Am comparat prețul de pe site fără TVA cu costul de producție din centralizatorul de matrițe. În tabelele publice apare doar categoria (mare ≥3×, medie 2–3×, mică <2×). Multiplicatorul exact e în `date-interne/selectie-exterior-INTERN.xlsx`, care nu se urcă pe GitHub.',
      '- **Profil premium** = preț ≥ 150 lei, înălțimea secțiunii ≥ 180 mm, sau familie ornamentală (coloane, capiteluri, console, baze, accente 3D).', '',
      '## Nivelul A — lista de pornire', '',
      '| Familie | Cod | Vânzări 2 ani | Pe decoflair.ro | Preț site (lei cu TVA) | Dimensiuni (matriță) | Marjă | Observații |',
      '|---|---|---:|---|---:|---|---|---|']
for r in A:
    obs = []
    if r['pe_decoflair_ro'] == 'NU':
        obs.append('**fără pagină pe site**')
    if 'pagina de produs de curatat' in r['motive']:
        obs.append('pagina de produs trebuie curățată')
    if r['cost_cunoscut'] == 'NU':
        obs.append('cost lipsă în centralizator')
    L.append(f"| {r['familie']} | {r['cod']} | {r['vanzari_2ani_cod_nmc']} | {r['pe_decoflair_ro']} | {r['pret_site_cu_tva'] or ''} | "
             f"{r['dimensiuni_matrita'].replace(' L = ', ', L ')} | {r['marja_categorie']} | {'; '.join(obs)} |")
L += ['', f'Total vânzări pe nivelul A: {sum(int(r["vanzari_2ani_cod_nmc"]) for r in A)} buc în 2 ani.', '',
      '## Ce reiese din date', '',
      f'- **{len(noA)} coduri din nivelul A se vând bine, dar nu sunt pe decoflair.ro:** {", ".join(noA)}. Pentru ele trebuie făcute pagini noi (poze, descriere, specificații) înainte de lansare.',
      '- **Liniile 2xx (NA201–206, NC201–204) se vând doar la Hornbach.** Fiind dedicate unui lanț, rămân excluse.',
      '- **Termosistemul decorativ (Sidding, Fuga) și colțarele mari NCL108/NCL109 nu se găsesc pe Dedeman**, dar au vânzări mari. Sunt candidați buni pentru vitrina decoflairhub.',
      '- **Adezivii și consumabilele ADRo** rămân ca accesorii (nivelul ACC), la decizia ta. Pe decoflair.ro sunt cu 10–32% mai scumpi decât pe Dedeman (Kit 3 kg, Fix 4 kg, Quartz 1,5 kg, Prime 1 și 4 l). Prețul lor pe decoflairhub e de decis.',
      '- **Variantele de 1,25 m** urmează decizia luată pentru profilul de 2 m.',
      '- **12 coduri sunt excluse doar din cauza prefixului AD** (nu sunt la Dedeman, Brico Dépôt sau Hornbach): ' + ', '.join(r['cod'] for r in X if 'AD (' in r['private_label'] and not r['dedeman_pret'] and 'Brico' not in r['private_label'] and 'Hornbach' not in r['private_label']) + '. Dacă AD nu e un lanț DIY, acestea trec în A sau B.', '',
      '## Poze și secțiuni', '']
if 'nr_imagini' in R[0]:
    IMG = list(csv.DictReader(open(os.path.join(H, 'imagini', 'imagini.csv'), encoding='utf-8-sig')))
    tipuri = collections.Counter(i['tip'] for i in IMG)
    surse = collections.Counter(i['sursa'] for i in IMG)
    L += [f'Am descărcat {len(IMG)} imagini în `imagini/<COD>/` (`<COD>-NN-<tip>.jpg`): {tipuri["produs"]} poze de produs, {tipuri["aplicare"]} poze aplicate pe fațadă și {tipuri["sectiune"]} desene de secțiune. Sursele sunt ' + ', '.join(f'{k} ({v})' for k, v in surse.most_common()) + '. Lista completă, cu URL-ul original, este în `imagini/imagini.csv`. Toate se pot vedea în `selectie/galerie.html`.', '',
          '| Nivel | Coduri | Cu imagini | Cu secțiune |', '|---|---:|---:|---:|']
    for n in ['A', 'ACC', 'B']:
        G = [r for r in R if r['nivel'].split(' ')[0] == n]
        L.append(f"| {n} | {len(G)} | {sum(1 for r in G if r['nr_imagini'] not in ('', '0'))} | {sum(1 for r in G if r['are_sectiune'] == 'DA')} |")
    fara = [r['cod'] for r in A if r['nr_imagini'] in ('', '0')]
    fs = [r['cod'] for r in A if r['nr_imagini'] not in ('', '0') and r['are_sectiune'] != 'DA']
    L += ['', f'- **Nivelul A, fără nicio imagine ({len(fara)}):** {", ".join(fara)}.',
          f'- **Nivelul A, fără desen de secțiune ({len(fs)}):** {", ".join(fs)}.',
          '- Desenele din centralizatorul de matrițe ar fi fost folosite doar pentru codurile fără nicio secțiune găsită pe site-uri. Codurile care au desen în centralizator aveau deja o secțiune, așa că niciun desen din centralizator nu a fost folosit.',
          '- Pentru codurile de mai sus e nevoie de poze din producție sau de desenele tehnice din SharePoint.', '']
L += ['## De confirmat de tine', '',
      '1. Ce lanț sau client se află în spatele prefixelor **AD** (ADA/ADC/ADS/ADCL/ADMA)? (BD = Brico Dépôt, HN = Hornbach și codurile de catalog NMC la Dedeman sunt confirmate.)',
      '2. Este corectă echivalența prefix lanț + număr = profilul NMC cu același număr (BDA102 = NA102, HCL101 = NCL101, HNA201 = NA201)?',
      '3. Folderul SharePoint `sproductie - Documente` nu poate fi deschis din sesiunea cloud, fiind o cale locală Windows. Dacă acolo sunt fișe tehnice, poze sau desene pentru codurile din nivelul A care nu au pagină pe site, pune-le în `BAZE/` pe calculatorul de lucru și le poate prelua Codex local, sau trimite-le aici.',
      '4. Centralizatorul de matrițe nu e complet: unele coduri nu au dimensiuni sau cost. Marja lor nu a putut fi verificată.',
      '5. Poze și secțiuni lipsă pentru codurile din nivelul A (lista din secțiunea de mai sus).', '',
      '## Refacere', '', '```bash',
      'node decoflairhub-selectie-exterior/tools/dedeman_scrape.js <termeni>   # opțional, reîmprospătează listările Dedeman',
      'python3 decoflairhub-selectie-exterior/tools/selectie.py',
      'python3 decoflairhub-selectie-exterior/tools/raport.py', '```',
      'Pragurile (40 buc, 15 buc premium, marjă 2×, 150 lei, 180 mm) sunt în `tools/selectie.py`. Centralizatorul de matrițe trebuie pus local în `date-interne/centralizator-matrite.xlsx` (nu se comite, conține costuri).']
open(os.path.join(H, 'selectie', 'RAPORT.md'), 'w').write('\n'.join(L) + '\n')
print(len(A), noA)
