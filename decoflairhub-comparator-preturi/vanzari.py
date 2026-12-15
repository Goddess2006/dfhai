"""Vânzările (DistribNet, export „Explorator vânzări”) -> date-interne/vanzari.json, pentru funcția „Vânzări și vedete”.

Fișierul rezultat e INTERN (vânzări, prețuri medii, lanțuri, costuri): stă în date-interne/, care e în .gitignore,
și intră doar în versiunea privată a aplicației (aplicatie_completa.py ... --intern). Aplicația publică nu îl conține:
acolo fișierul .xlsx se încarcă direct în browser și rămâne doar în acel browser.
Utilizare: python3 vanzari.py [vanzari.xlsx]
"""
import json, re, sys
from pathlib import Path
import openpyxl

H = Path(__file__).resolve().parent
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else H / 'date-interne' / 'vanzari_gama_prod_an_intreg_vs_la_zi.xlsx'
OUT = H / 'date-interne' / 'vanzari.json'
INTERN_EXT = H.parent / 'decoflairhub-selectie-exterior' / 'date-interne' / 'selectie-exterior-INTERN.xlsx'
# prefixele de lanț (decoflairhub-selectie-exterior/tools/selectie.py, PRIVATE_LABEL): prefix + cod NMC fără „N”
LANT = {'H': 'Hornbach', 'BD': 'Brico Dépôt', 'AD': 'eMAG (coduri AD)'}  # XXX = marcaj intern „se vinde puțin”, nu canal

wb = openpyxl.load_workbook(SRC, read_only=True, data_only=True)
ws = next((w for w in wb.worksheets if re.search(r'v[aâ]nz', w.title, re.I)), wb.worksheets[0])
rows = list(ws.iter_rows(values_only=True))
hi = next(i for i, r in enumerate(rows) if any(isinstance(x, str) and re.search(r'produs|cod', x, re.I) for x in r)
          and any(isinstance(x, str) and re.search(r'cant', x, re.I) for x in r))
hd = [str(x or '') for x in rows[hi]]
col = lambda rx, n=1: [i for i, h in enumerate(hd) if re.search(rx, h, re.I) and '%' not in h][:n]
cc = col(r'^produs|^cod')[0]
cg = (col(r'gam') or [None])[0]
cq = col(r'cant', 2)
cv = col(r'valoare', 2)
et = [re.sub(r'(?i)^cant\.?\s*', '', hd[i]).strip() for i in cq]
r_ = []
for r in rows[hi + 1:]:
    c = r[cc]
    if c is None or str(c).strip().upper() == 'TOTAL':
        continue
    num = lambda i: round(float(r[i] or 0), 2)
    r_.append([str(c).strip(), str(r[cg] or '') if cg is not None else '', num(cq[0]), num(cq[1]), num(cv[0]), num(cv[1])])
cost = {}
if INTERN_EXT.exists():
    wi = openpyxl.load_workbook(INTERN_EXT, read_only=True, data_only=True)
    for w in wi.worksheets[1:]:
        it = w.iter_rows(values_only=True)
        h = list(next(it))
        if 'cost_productie' not in h:
            continue
        ic, ip, im = h.index('cod'), h.index('cost_productie'), h.index('marja_categorie')
        for r in it:
            if r[ic] and r[ip]:
                cost[str(r[ic]).strip().upper()] = [round(float(r[ip]), 2), r[im] or '']
out = dict(sursa=SRC.name, foaie=ws.title, et=et, r=r_, lant=LANT, cost=cost)
OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')))
print(OUT, len(r_), 'rânduri;', 'perioade', et, ';', len(cost), 'costuri')
