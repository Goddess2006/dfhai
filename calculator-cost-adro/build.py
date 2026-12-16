"""Construiește pagina calculatorului din template.html și datele locale.

Utilizare:
    python3 -I build.py              # date reale din date-interne/
    python3 -I build.py --exemplu    # date fictive din exemplu/ (pentru dezvoltare și teste)

Scrie date-interne/calculator-cost-adro.html (sau exemplu/calculator-exemplu.html).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HEAD = ('<!doctype html><html lang="ro"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<style>body{margin:0}[hidden]{display:none!important}img{max-width:100%}</style></head><body>\n')


def main():
    exemplu = "--exemplu" in sys.argv
    src = os.path.join(HERE, "exemplu" if exemplu else "date-interne")
    out = os.path.join(src, "calculator-exemplu.html" if exemplu else "calculator-cost-adro.html")
    with open(os.path.join(HERE, "template.html"), encoding="utf-8") as f:
        page = f.read()
    for key, name in (("__PRODUSE__", "produse.json"), ("__PARAMETRI__", "parametri.json")):
        p = os.path.join(src, name)
        if not os.path.exists(p):
            sys.exit(f"Lipsește {p}. Rulează întâi scripts/extract.py pe macheta Excel (sau build.py --exemplu).")
        with open(p, encoding="utf-8") as f:
            page = page.replace(key, f.read().replace("</", "<\\/"))
    with open(out, "w", encoding="utf-8") as f:
        f.write(HEAD + page + "\n</body></html>\n")
    print(out)


if __name__ == "__main__":
    main()
