"""Asocierile de interior pentru foaia Asocieri (șablonul Codex), din:
 - descrierile Noël & Marquet (engleză, traduse aici): combinațiile spuse explicit de producător;
 - variantele FLEX (X FLEX <-> X), gamele cu același design în alte dimensiuni;
 - „produse asemănătoare” și „recomandate împreună” de pe decoflair.ro (data.json);
 - adezivii din atributele produsului (Adefix lipire / chituire, Adefix Plus îmbinare) și uneltele de tăiere.
Folosit de completeaza.py (funcția randuri)."""
import csv, json, re

N = lambda s: re.sub(r'[\s\-®_]+', '', str(s or '')).upper()

# combinațiile din descrierile N&M, traduse: (de la, recomandă, tip, motiv)
NM_REL = [
    ('WB3', 'WL6-2200', 'Potrivire estetică', 'Ancadrament de ușă complet: baza WB3, profilul WL6-2200 și plinta FL5 (recomandare Noël & Marquet).'),
    ('WB3', 'FL5', 'Potrivire estetică', 'Ancadrament de ușă complet: baza WB3, profilul WL6-2200 și plinta FL5 (recomandare Noël & Marquet).'),
    ('WL6-2200', 'WB3', 'Potrivire estetică', 'WL6-2200 (2,2 m, pentru ancadramentul ușii) se potrivește cu baza WB3 și plinta FL5.'),
    ('WL6-2200', 'FL5', 'Potrivire estetică', 'WL6-2200 (2,2 m, pentru ancadramentul ușii) se potrivește cu baza WB3 și plinta FL5.'),
    ('WB2', 'WL6-2200', 'Potrivire estetică', 'Ancadrament de ușă complet: baza WB2, profilul WL6-2200 și plinta FL5.'),
    ('WB2', 'FL5', 'Potrivire estetică', 'Ancadrament de ușă complet: baza WB2, profilul WL6-2200 și plinta FL5.'),
    ('WD2', 'WD2-2200', 'Potrivire estetică', 'Pentru un ancadrament de ușă unitar, WD2 se combină cu WD2-2200.'),
    ('WD2-2200', 'FD2S', 'Potrivire estetică', 'Cu plinta FD2S și baza WB2 formează un ancadrament de ușă complet.'),
    ('WD2-2200', 'WB2', 'Potrivire estetică', 'Cu plinta FD2S și baza WB2 formează un ancadrament de ușă complet.'),
    ('FD2S', 'WB2', 'Potrivire estetică', 'Plinta FD2S cu baza WB2 și profilul WD2: ancadrament de ușă unitar și profesionist.'),
    ('FD2S', 'WD2', 'Potrivire estetică', 'Plinta FD2S cu baza WB2 și profilul WD2: ancadrament de ușă unitar și profesionist.'),
    ('CF2', 'FD2', 'Potrivire estetică', 'Plinta de renovare CF2 are aceleași dimensiuni și același design ca plinta FD2: continuitate în proiect.'),
    ('FD2', 'CF2', 'Potrivire estetică', 'Unde plinta veche rămâne pe loc, CF2 o acoperă și păstrează designul FD2.'),
    ('CF3', 'FL2', 'Potrivire estetică', 'Plinta de renovare CF3 are aceleași dimensiuni și același design ca plinta FL2: finisaj uniform.'),
    ('FL2', 'CF3', 'Potrivire estetică', 'Unde plinta veche rămâne pe loc, CF3 o acoperă și păstrează designul FL2.'),
    ('CF2S', 'FD2S', 'Potrivire estetică', 'Plinta de renovare CF2S are același design ca plinta FD2S.'),
    ('FD2S', 'CF2S', 'Potrivire estetică', 'Unde plinta veche rămâne pe loc, CF2S o acoperă și păstrează designul FD2S.'),
    ('SCURETTO', 'FL11', 'Potrivire estetică', 'Profilele de finisare FL11 și WL10 completează compoziția cu panouri.'),
    ('SCURETTO', 'WL10', 'Potrivire estetică', 'Profilele de finisare FL11 și WL10 completează compoziția cu panouri.'),
    ('CANELE', 'FL11', 'Potrivire estetică', 'FL11 sus și jos finisează panoul; WL10 permite combinarea mai multor panouri.'),
    ('CANELE', 'WL10', 'Potrivire estetică', 'FL11 sus și jos finisează panoul; WL10 permite combinarea mai multor panouri.'),
    ('DORIQUE', 'FL11', 'Potrivire estetică', 'Panoul 3D DORIQUE se combină cu profilele de finisare FL11 și WL10 și cu panourile CANELÉ.'),
    ('DORIQUE', 'WL10', 'Potrivire estetică', 'Panoul 3D DORIQUE se combină cu profilele de finisare FL11 și WL10 și cu panourile CANELÉ.'),
    ('O', 'O16', 'Accesoriu compatibil', 'Colțarul O16 pentru cornișa O (recomandare Noël & Marquet).'),
    ('O16', 'O', 'Profil necesar', 'Setul de colțare O16 se montează cu cornișa O.', 'Setul conține doar colțarele. Pentru montaj ai nevoie și de cornișa O.'),
    ('O', 'O24', 'Accesoriu compatibil', 'Setul de colțare O24 pentru bagheta O.'),
    ('O24', 'O', 'Profil necesar', 'Setul de colțare O24 se montează cu bagheta O.', 'Setul conține doar colțarele. Pentru montaj ai nevoie și de bagheta O.'),
    ('Z40', 'Z41', 'Potrivire estetică', 'Z40 (dreaptă) se combină cu cornișa ornamentală Z41 și cu profilul de colț Z42.'),
    ('Z40', 'Z42', 'Potrivire estetică', 'Z40 (dreaptă) se combină cu cornișa ornamentală Z41 și cu profilul de colț Z42.'),
    ('Z41', 'Z40', 'Potrivire estetică', 'Z41 se combină de obicei cu cornișele Z40 și Z42.'),
    ('Z41', 'Z42', 'Potrivire estetică', 'Z41 se combină de obicei cu cornișele Z40 și Z42.'),
    ('Z42', 'Z40', 'Potrivire estetică', 'Fiecare bară Z42 face 2 colțuri interioare; se combină cu Z40 (dreaptă) sau Z41 (ornamentală).'),
    ('Z42', 'Z41', 'Potrivire estetică', 'Fiecare bară Z42 face 2 colțuri interioare; se combină cu Z40 (dreaptă) sau Z41 (ornamentală).'),
    ('WG1', 'W1', 'Potrivire estetică', 'Lambriul WG1 se finisează cu profilul W1.'),
    ('W1', 'WG1', 'Potrivire estetică', 'W1 finisează lambriul WG1 și formează chenare și rame.'),
    ('SP2', 'SP2-5', 'Accesoriu compatibil', 'Colțarul SP2-5 cu profilul SP2: modele pe perete sau rame pentru tablouri și oglinzi.'),
    ('SP2-5', 'SP2', 'Profil necesar', 'Colțarul SP2-5 se montează cu profilul SP2.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul SP2.'),
    ('SP2', 'SP2-4', 'Accesoriu compatibil', 'Setul de colțare SP2-4 pentru profilul SP2.'),
    ('SP2-4', 'SP2', 'Profil necesar', 'Setul de colțare SP2-4 se montează cu profilul SP2.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul SP2.'),
    ('SP3', 'SP3-4', 'Accesoriu compatibil', 'Colțarul SP3-4 cu profilul SP3: chenare cu colțuri rotunjite.'),
    ('SP3-4', 'SP3', 'Profil necesar', 'Colțarul SP3-4 se montează cu profilul SP3, pentru chenare cu colțuri rotunjite.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul SP3.'),
    ('SP3', 'SP3-3', 'Accesoriu compatibil', 'Setul de colțare SP3-3 pentru profilul SP3.'),
    ('SP3-3', 'SP3', 'Profil necesar', 'Setul de colțare SP3-3 se montează cu profilul SP3.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul SP3.'),
    ('Z10', 'Z101', 'Accesoriu compatibil', 'Colțarul Z101 pentru profilul Z10: chenare de perete (recomandare Noël & Marquet).'),
    ('Z10', 'Z102', 'Accesoriu compatibil', 'Colțarul Z102 pentru profilul Z10: chenare de perete (recomandare Noël & Marquet).'),
    ('Z10', 'Z103', 'Accesoriu compatibil', 'Colțarul Z103 pentru profilul Z10: chenare de perete (recomandare Noël & Marquet).'),
    ('Z10', 'Z104', 'Accesoriu compatibil', 'Piesa centrală Z104 pentru chenarele din profil Z10.'),
    ('Z101', 'Z10', 'Profil necesar', 'Colțarul Z101 se combină cu profilul Z10 pentru chenare de perete.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul Z10.'),
    ('Z102', 'Z10', 'Profil necesar', 'Colțarul Z102 se combină cu profilul Z10 pentru chenare de perete.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul Z10.'),
    ('Z103', 'Z10', 'Profil necesar', 'Colțarul Z103 se combină cu profilul Z10 pentru chenare de perete.', 'Setul conține doar colțarele. Pentru un chenar complet ai nevoie și de profilul Z10.'),
    ('Z104', 'Z10', 'Profil necesar', 'Piesa centrală Z104 se montează în chenarele din profil Z10.', 'Piesa centrală se montează în chenarul din profil Z10.'),
    ('Z101', 'Z104', 'Accesoriu compatibil', 'Colțarul Z101 și profilul Z10 se combină cu piesa centrală Z104.'),
    ('Z103', 'Z104', 'Accesoriu compatibil', 'Z103 și Z10 se combină cu piesa centrală Z104.'),
    ('WL11', 'WL12', 'Potrivire estetică', 'WL11 se combină cu profilul WL12 și accentuează stilul clasic al camerei.'),
    ('WL12', 'WL11', 'Potrivire estetică', 'WL12 se combină cu profilul WL11 pentru un finisaj rafinat.'),
    ('BA10', 'BA11', 'Potrivire estetică', 'BA10 și BA11 împreună dau un efect vizual interesant.'),
    ('BA11', 'BA10', 'Potrivire estetică', 'BA11 și BA10 împreună dau un efect vizual interesant.'),
    ('ST2', 'ST3', 'Variantă mai amplă', 'Același design ca ST2, la scară mai mare, pentru un efect mai puternic.'),
    ('ST2', 'ST4', 'Variantă mai amplă', 'Același design ca ST2, la scară mai mare, pentru un efect mai puternic.'),
]
PILASTRU = [('PB1', 'PP1', 'PC1'), ('PB2', 'PP2', 'PC2')]
# Familii: același design în mărimi diferite, plus variantele lor (FLEX, S, finisată F, BLACK).
# Surse: decizia Deco&Flair (FL1/FL2/FL14/FL17, FB1/FB2, Z13/Z1360), descrierile Noël & Marquet (FD7/11/15/20, ST2/3/4),
# secțiunile comparate (A1/A2/A3, NE1/NE2/NE4, IL6/IL8, IL7/IL9, FD2/FD2S).
FAMILII = [
    ['FL1', 'FL2', 'FL14', 'FL17'],
    ['FB1', 'FB2'],
    ['Z13', 'Z1360'],
    ['FD7', 'FD11', 'FD15', 'FD20', 'FD7S', 'FD15S', 'FD20S'],
    ['FD2', 'FD2S'],
    ['ST2', 'ST3', 'ST4'],
    ['A1', 'A2', 'A3'],
    ['NE1', 'NE2', 'NE4'],
    ['IL6', 'IL8'],
    ['IL7', 'IL9'],
    ['FT1'], ['FT2'], ['IL10'], ['IL11'], ['IL12'],
]
GAME = []
for b, p, c in PILASTRU:
    for x in (b, p, c):
        for y in (b, p, c):
            if x != y:
                NM_REL.append((x, y, 'Potrivire estetică', f'Pilastru complet: baza {b}, pilastrul {p} și capitelul {c} (recomandare Noël & Marquet).'))
for g in GAME:
    for x in g:
        for y in g:
            if x != y:
                NM_REL.append((x, y, 'Produs similar', f'Același design în altă dimensiune ({", ".join(g)}), pentru tot spațiul (Noël & Marquet).'))

def familii(mod, dims):
    """(de la, recomandă, motiv) pentru fiecare pereche din aceeași familie; FLEX, F și BLACK intră în familie"""
    out, lab = [], {}
    for f in FAMILII:
        mem = []
        for b in f:
            for v in (b, b + ' FLEX', b + 'F', b + ' BLACK'):
                m = mod(v)
                if m and m not in mem:
                    mem.append(m)
        if len(mem) < 2:
            continue
        nume = ' · '.join(mem)
        for m in mem:
            lab[m] = nume
        for a in mem:
            for b in mem:
                if a == b:
                    continue
                baza = lambda x: re.sub(r'(\s*FLEX|\s*BLACK|F)$', '', x) if x not in f else x
                da, db = dims(a) or dims(baza(a)), dims(b) or dims(baza(b))
                if re.search(r'FLEX$', b) and not re.search(r'FLEX$', a) and N(b[:-4]) == N(a):
                    continue  # varianta flexibilă a aceluiași produs are tipul ei
                if re.search(r'FLEX$', a) and N(a[:-4]) == N(b):
                    continue
                if 'FLEX' in b.upper():
                    cum = 'varianta flexibilă, pentru porțiunile curbe'
                elif b.endswith('F') and N(b[:-1]) in map(N, mem):
                    cum = 'varianta finisată, gata vopsită'
                elif 'BLACK' in b.upper():
                    cum = 'varianta neagră'
                elif baza(a) == b:
                    cum = 'varianta de bază (albă, de vopsit), aceeași mărime'
                elif N(b) == N(a) + 'S' or N(b) + 'S' == N(a):
                    cum = 'varianta S a aceluiași design, aceeași mărime'
                elif da and db and db != da:
                    cum = f'același design, {"mai mare" if db > da else "mai mic"} ({db} mm față de {da} mm)'
                else:
                    cum = 'același design în altă mărime'
                out.append((a, b, f'Aceeași familie ({nume}): {b} este {cum}.'))
    return out, lab

PROFILE = {'Cornișe decorative', 'Chenare de perete', 'Plinte', 'Profile pentru bandă LED', 'Plinte de renovare', 'Plinte finisate',
           'Profile de finisare', 'Profile în L', 'Ancadramente de uși', 'Protecții de colț', 'Profile negre', 'Plinte flexibile'}
PANOURI = {'Panouri de perete', 'Plăci decorative', 'Lambriuri'}

def randuri(wb, data_json, nm_csv):
    """lista de (de_la_model, recomandă_model, tip, motiv, mesaj) pentru interior, doar cu modele din Catalog,
    plus lista celor cu modele care lipsesc (pentru „De verificat”)"""
    CAT = [r for r in wb['Catalog'].iter_rows(min_row=7, values_only=True) if r[1]]
    NM = {r['Article number']: r for r in csv.DictReader(open(nm_csv, encoding='utf-8-sig'))}
    A, info = {}, {}
    for r in CAT:
        m, erp, nume, zona, cat, ref = r[1:7]
        info[m] = (nume, zona, cat, str(ref))
        for a in (m, erp, ref):
            A.setdefault(N(a), m)
        nm = NM.get(str(ref))
        if nm:
            n = nm['Product name'].replace('®', '')
            n = re.sub(r'\s+(NOMASTYL|ARSTYL|WALLSTYL|DOMOSTYL|MEMORY|PURE)\b.*$', '', n).strip()
            A.setdefault(N(n), m)
            A.setdefault(N(n.split()[0]) if ' FLEX' not in n and ' BLACK' not in n else N(n), m)
    mod = lambda c: A.get(N(c))
    desc = {m: NM[info[m][3]]['Product description'] for m in info if info[m][3] in NM}
    D = json.load(open(data_json))
    rows, lipsa = [], []
    FAM = {}
    def add(a, b, tip, motiv, mesaj=''):
        ma, mb = mod(a), mod(b)
        if ma and mb and ma != mb:
            rows.append((ma, mb, tip, motiv, mesaj))
        elif not (ma and mb):
            lipsa.append((ma or a, mb or b, tip, motiv, mesaj, '; '.join(f'{z} lipsește din Catalog' for z, m in ((a, ma), (b, mb)) if not m)))
    for r in NM_REL:
        add(*r)
    DIM = {}
    for it in D['items']:
        mm = [float(x) for x in re.findall(r'[\d.]+', it.get('dim') or '')[:2]]
        if mm and mod(it['cod']):
            DIM.setdefault(mod(it['cod']), int(max(mm)))
    def dims(m):
        if m in DIM:
            return DIM[m]
        x = re.findall(r'(\d+)\s*[xX×]\s*(\d+)', str(info.get(m, ('',))[0]))
        return int(max(map(int, x[0]))) if x else None
    fr, FAM = familii(mod, dims)
    for a, b, mo in fr:
        add(a, b, 'Aceeași familie', mo)
    # variantele FLEX
    for m, (nume, zona, cat, ref) in info.items():
        mm = re.match(r'^(.*?)\s*FLEX$', str(m), re.I)
        if zona == 'Interior' and mm and mod(mm.group(1)):
            base = mod(mm.group(1))
            add(m, base, 'Variantă flexibilă', f'{m} este varianta flexibilă a lui {base}, pentru pereți curbați; se folosesc împreună pentru un aspect unitar.')
            add(base, m, 'Variantă flexibilă', f'Pentru porțiunile curbe ale peretelui: {m}, varianta flexibilă a lui {base}.')
    # decoflair.ro: asemănătoare și recomandate împreună
    for it in D['items']:
        if it['zona'] != 'int' or not it['var'] or not mod(it['cod']):
            continue
        v = it['var'][0]
        if info[mod(it['cod'])][1] == 'Altele':
            continue  # adezivi, unelte: au regulile de montaj
        for c in [c for c in v.get('sim') or [] if not (mod(c) and info[mod(c)][1] == 'Altele')]:
            add(it['cod'], c, 'Produs similar', 'Produs asemănător ca stil și utilizare (alternativă, decoflair.ro).')
        for c in v.get('imp') or []:
            if N(c) in ('ADEFIX', 'ADEFIX+', 'ADEFIXPLUS') or (mod(c) and info[mod(c)][1] == 'Altele'):
                continue  # adezivii vin din atribute, mai jos
            if re.match(r'^' + re.escape(N(it['cod'])) + r'\d|FLEX$', N(c)):
                continue  # colțarele și variantele flexibile au regulile lor
            add(it['cod'], c, 'Potrivire estetică', 'Recomandate împreună pe decoflair.ro.')
    # montaj: adezivi și unelte, după tipul produsului
    for m, (nume, zona, cat, ref) in info.items():
        if zona != 'Interior':
            continue
        d = desc.get(m, '')
        negru = 'BLACK' in N(m) or cat == 'Profile negre'
        if cat in PANOURI:
            add(m, 'Adefix+', 'Material de montaj', 'Adeziv ADEFIX PLUS pentru lipirea panoului (recomandarea Noël & Marquet).', 'Pentru montaj ai nevoie și de adezivul ADEFIX PLUS.')
            add(m, 'Adefix', 'Material de montaj', 'Adeziv ADEFIX pentru chituirea rosturilor dintre panouri.')
            add(m, 'NM-3056661', 'Unealtă de montaj', 'Netezitor pentru rosturile panourilor de perete.')
        elif cat == 'Rozete de tavan':
            add(m, 'Adefix', 'Material de montaj', 'Adeziv ADEFIX pentru lipirea rozetei pe tavan și pentru chituire.', 'Pentru montaj ai nevoie și de adezivul ADEFIX.')
        elif cat in PROFILE or cat == 'Pilaștri de interior':
            if negru:
                add(m, 'Adefix+', 'Material de montaj', 'Adeziv ADEFIX PLUS pentru lipirea profilului (recomandarea Noël & Marquet).', 'Pentru montaj ai nevoie și de adezivul ADEFIX PLUS.')
                add(m, 'NM-3027630', 'Material de montaj', 'ADEFIX BLACK pentru îmbinări și rosturi la profilele negre, fără urme albe.')
            else:
                lip = 'Adefix+' if re.search(r'(install|glue)\w*\s+(?:\w+\s+){0,3}with\s+ADEFIX® PLUS', d) else 'Adefix'
                if lip == 'Adefix':
                    add(m, 'Adefix', 'Material de montaj', 'Adeziv ADEFIX pentru lipirea pe perete sau tavan și pentru chituirea rosturilor.', 'Pentru montaj ai nevoie și de adezivul ADEFIX.')
                    add(m, 'Adefix+', 'Material de montaj', 'Adeziv ADEFIX PLUS pentru îmbinarea barelor la capete și colțuri.', 'Pentru îmbinarea barelor ai nevoie și de ADEFIX PLUS.')
                else:
                    add(m, 'Adefix+', 'Material de montaj', 'Adeziv ADEFIX PLUS pentru lipire și îmbinări (recomandarea Noël & Marquet).', 'Pentru montaj ai nevoie și de adezivul ADEFIX PLUS.')
                    add(m, 'Adefix', 'Material de montaj', 'Adeziv ADEFIX pentru chituirea rosturilor.')
            if cat != 'Pilaștri de interior' and not str(m).startswith('WB'):  # bazele de ancadrament nu se taie
                # fierăstrăul NOMASTYL (NM-3003766) iese din portofoliu: fierăstrăul HDPS de 55 cm taie și profilele NOMASTYL
                add(m, 'NM-3049481', 'Unealtă de montaj', 'Fierăstrău pentru HDPS și PU, lama de 55 cm, pentru tăierea curată a profilelor (și a celor din polistiren NOMASTYL).')
                add(m, 'AD MITRE BOX', 'Unealtă de montaj', 'Cutie de tăiere pentru îmbinările la 45° de la colțuri. Atenție: cutia nu conține fierăstrău.',
                    'Cutia de tăiere nu conține fierăstrău: ai nevoie și de fierăstrăul HDPS de 55 cm (NM-3049481).')
    add('AD MITRE BOX', 'NM-3049481', 'Unealtă de montaj', 'Cutia de tăiere nu conține fierăstrău; se folosește cu fierăstrăul HDPS și PU, lama de 55 cm.',
        'Cutia de tăiere nu conține fierăstrău: ai nevoie și de fierăstrăul HDPS de 55 cm (NM-3049481).')
    add('NM-3049481', 'AD MITRE BOX', 'Unealtă de montaj', 'Cutia de tăiere pentru tăieturile la 45° de la colțuri (se vinde fără fierăstrău).')
    # o singură asociere pe pereche (de la, recomandă): tipul cel mai precis câștigă
    PR = ['Profil necesar', 'Accesoriu compatibil', 'Variantă flexibilă', 'Aceeași familie', 'Material de montaj', 'Unealtă de montaj', 'Variantă mai amplă', 'Potrivire estetică', 'Produs similar']
    best = {}
    for r in rows:
        k = r[:2]
        if k not in best or PR.index(r[2]) < PR.index(best[k][2]) or (r[2] == best[k][2] and 'Noël' in r[3] and 'Noël' not in best[k][3]):
            best[k] = r
    rows = [r for r in rows if best[r[:2]] is r]
    return rows, lipsa, info, FAM
