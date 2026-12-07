#!/usr/bin/env python3
"""Construiește Excelul de comparație din preturi.json (rezultatul sync_preturi.py).

  python3 excel_preturi.py preturi.json iesire.xlsx [--template fisier_vechi.xlsx]

Cu --template se păstrează foile auxiliare (Metodologie, Hornbach, Brico) și se refac
„Unde suntem”, „Comparație prețuri” și „Modificări față de 26.10”.
"""
import argparse, json
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import PatternFill, Font, Alignment
from openpyxl.formatting.rule import CellIsRule

H = PatternFill("solid", fgColor="17365D")
WH = Font(bold=True, color="FFFFFF")
YEL = PatternFill("solid", fgColor="FFF2CC")
CHG = PatternFill("solid", fgColor="E2EFDA")
RED = PatternFill("solid", fgColor="F8CBAD")
GRN = PatternFill("solid", fgColor="C6EFCE")
LEI = '#,##0.00 "lei"'
PCT = '+0.0%;-0.0%;0.0%'


def hdr(ws, row, titles):
    for c, t in enumerate(titles, 1):
        x = ws.cell(row, c, t)
        x.fill = H; x.font = WH; x.alignment = Alignment(wrap_text=True, vertical="center")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out"); ap.add_argument("--template")
    a = ap.parse_args()
    d = json.load(open(a.src, encoding="utf8"))
    rows = d["rows"]
    when = datetime.fromisoformat(d["synced_at"]).strftime("%d.%m.%Y %H:%M")
    if a.template:
        wb = load_workbook(a.template)
        for n in ("Unde suntem", "Comparație prețuri", "Modificări față de 26.10"):
            if n in wb.sheetnames:
                del wb[n]
    else:
        wb = Workbook(); wb.remove(wb.active)

    # --- Comparație prețuri
    ws = wb.create_sheet("Comparație prețuri", 0)
    hdr(ws, 1, ["Categorie", "Cod", "Dimensiuni (mm)", "NMC online (lei)", "Dedeman (lei)", "Hornbach (lei)",
                "Brico (lei)", "Δ NMC vs Brico", "Δ NMC vs Dedeman", "Δ NMC vs Hornbach", "Observații", "Sursă"])
    for i, r in enumerate(rows, 2):
        ws.cell(i, 1, r["cat"]); ws.cell(i, 2, r["cod"]); ws.cell(i, 3, r.get("dim"))
        for col, k in ((4, "nmc"), (5, "ded"), (6, "hornbach"), (7, "brico")):
            c = ws.cell(i, col, r.get(k)); c.number_format = LEI
            if k in ("nmc", "ded"):
                if r.get(k) is None and r.get(k + "_2610"):
                    c.fill = YEL
                elif r.get(k + "_prev") is not None or (r.get(k + "_2610") and r.get(k) and abs(r[k] - r[k + "_2610"]) > 0.005):
                    c.fill = CHG
        ws.cell(i, 8, f'=IF(OR(D{i}="",G{i}=""),"",D{i}/G{i}-1)').number_format = PCT
        ws.cell(i, 9, f'=IF(OR(D{i}="",E{i}=""),"",D{i}/E{i}-1)').number_format = PCT
        ws.cell(i, 10, f'=IF(OR(D{i}="",F{i}=""),"",D{i}/F{i}-1)').number_format = PCT
        notes = []
        if r.get("nmc_name"):
            notes.append("NMC: " + r["nmc_name"] + ("" if r.get("nmc_stoc", True) else " (stoc epuizat)"))
        if r.get("ded_name"):
            notes.append("Dedeman: " + r["ded_name"] + (" – pe comandă" if r.get("ded_status") == "COMANDA" else ""))
        if r.get("nota"):
            notes.append(r["nota"])
        if r.get("hornbach") is not None or r.get("brico") is not None:
            notes.append("Hornbach/Brico: preț din " + d.get("data_hornbach_brico", "26.10.2026"))
        ws.cell(i, 11, ". ".join(notes))
        ws.cell(i, 12, " ; ".join(x for x in (r.get("nmc_url"), r.get("ded_url")) if x))
    n = len(rows) + 1
    for col in "HIJ":
        ws.conditional_formatting.add(f"{col}2:{col}{n}", CellIsRule(operator="greaterThan", formula=["0.05"], fill=RED))
        ws.conditional_formatting.add(f"{col}2:{col}{n}", CellIsRule(operator="lessThan", formula=["-0.05"], fill=GRN))
    for k, w in zip("ABCDEFGHIJKL", [15, 16, 17, 13, 13, 13, 12, 11, 12, 12, 70, 50]):
        ws.column_dimensions[k].width = w
    ws.freeze_panes = "D2"; ws.auto_filter.ref = f"A1:L{n}"

    # --- Modificări față de 26.10
    m = wb.create_sheet("Modificări față de 26.10", 1)
    hdr(m, 1, ["Categorie", "Cod", "NMC 26.10", "NMC acum", "Variație NMC", "Dedeman 26.10", "Dedeman acum", "Variație Dedeman"])
    k = 2
    for r in rows:
        if r.get("nmc_2610") is None and r.get("ded_2610") is None:
            continue
        m.cell(k, 1, r["cat"]); m.cell(k, 2, r["cod"])
        for col, v in ((3, r.get("nmc_2610")), (4, r.get("nmc")), (6, r.get("ded_2610")), (7, r.get("ded"))):
            m.cell(k, col, v).number_format = LEI
        m.cell(k, 5, f'=IF(OR(C{k}="",D{k}=""),"",D{k}/C{k}-1)').number_format = PCT
        m.cell(k, 8, f'=IF(OR(F{k}="",G{k}=""),"",G{k}/F{k}-1)').number_format = PCT
        k += 1
    for c, w in zip("ABCDEFGH", [16, 12, 14, 14, 13, 15, 15, 15]):
        m.column_dimensions[c].width = w
    m.freeze_panes = "C2"; m.auto_filter.ref = f"A1:H{k-1}"

    # --- Unde suntem
    s = wb.create_sheet("Unde suntem", 0)
    s["A1"] = "Unde suntem: prețurile NMC online față de Dedeman, Hornbach și Brico"
    s["A1"].font = Font(bold=True, size=14, color="17365D")
    s["A2"] = (f"Prețuri cu TVA. NMC și Dedeman sincronizate pe {when}; Hornbach și Brico din "
               f"{d.get('data_hornbach_brico', '26.10.2026')}. Diferența = preț NMC / preț retailer − 1 (pozitiv = NMC mai scump).")
    s["A2"].font = Font(italic=True, color="666666")
    R = "'Comparație prețuri'"
    hdr(s, 4, ["Indicator", "față de Dedeman", "față de Hornbach", "față de Brico"])
    ind = [("Produse comparabile", "=COUNT({0}{1})", "0"), ("NMC mai scump", '=COUNTIF({0}{1},">0")', "0"),
           ("NMC mai ieftin", '=COUNTIF({0}{1},"<0")', "0"), ("Diferența medie", '=IFERROR(AVERAGE({0}{1}),"")', PCT),
           ("Diferența mediană", '=IFERROR(MEDIAN({0}{1}),"")', PCT), ("Cea mai mare diferență", '=IF(COUNT({0}{1})=0,"",MAX({0}{1}))', PCT),
           ("Cea mai mică diferență", '=IF(COUNT({0}{1})=0,"",MIN({0}{1}))', PCT)]
    for i, (lab, f, fmt) in enumerate(ind, 5):
        s.cell(i, 1, lab)
        for j, col in enumerate("IJH", 2):
            s.cell(i, j, f.format(R + "!", f"{col}2:{col}{n}")).number_format = fmt
    r0 = 13
    s.cell(r0, 1, "Față de Dedeman, pe categorii").font = Font(bold=True, color="17365D")
    hdr(s, r0 + 1, ["Categorie", "Produse comparate", "NMC mai scump", "Diferența medie"])
    cats = []
    for r in rows:
        if r["cat"] not in cats:
            cats.append(r["cat"])
    for k2, cat in enumerate(cats, r0 + 2):
        s.cell(k2, 1, cat)
        s.cell(k2, 2, f'=COUNTIFS({R}!A2:A{n},A{k2},{R}!I2:I{n},">-10")')
        s.cell(k2, 3, f'=COUNTIFS({R}!A2:A{n},A{k2},{R}!I2:I{n},">0")')
        s.cell(k2, 4, f'=IFERROR(AVERAGEIFS({R}!I2:I{n},{R}!A2:A{n},A{k2}),"")').number_format = PCT
    s.column_dimensions["A"].width = 40
    for c in "BCD":
        s.column_dimensions[c].width = 20
    wb.active = 0
    wb.save(a.out)


if __name__ == "__main__":
    main()
