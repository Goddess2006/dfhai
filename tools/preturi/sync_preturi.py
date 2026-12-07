#!/usr/bin/env python3
"""Sincronizare prețuri ADRO: nmcromania.ro + dedeman.ro (+ Hornbach/Brico statice din baza.json).

Utilizare:
  python3 sync_preturi.py --out preturi.json [--prev prev.json]

--prev  documentul anterior (JSON cu cheia "rows"), ca să marcăm prețurile schimbate.
Rezultatul este un singur obiect JSON {synced_at, rows, stats} care se scrie în baza de date
a paginii online (colecția "cmp", documentul "current").
Folosește doar biblioteca standard + curl.
"""
import argparse, html, json, os, re, subprocess, sys, time
from datetime import datetime, timezone, timedelta

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
HERE = os.path.dirname(os.path.abspath(__file__))
CAT_ORDER = ["Ancadrament", "Solbanc", "Cornișă", "Colțar", "Cheie de boltă", "Capac stâlp și gard", "Adezivi și finisaje"]


def get(url, tries=3):
    for k in range(tries):
        r = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", UA, url], capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 1000:
            return r.stdout.decode("utf8", "replace")
        time.sleep(2 + 2 * k)
    raise RuntimeError("nu pot descărca " + url)


def num(s):
    if not s:
        return None
    s = re.sub(r"[^\d.,]", "", s).replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


# ---------------- NMC ----------------
def scrape_nmc():
    items, page = [], 1
    while page <= 10:
        s = get(f"https://www.nmcromania.ro/adro?limit=200&page={page}")
        parts = s.split('class="product-layout')[1:]
        if not parts:
            break
        for p in parts:
            cls = p[:120]
            m = re.search(r'<div class="name"><a href="([^"]+)"[^>]*>([^<]+)</a>', p)
            if not m:
                continue
            pr = re.search(r'<div class="price">(.*?)</div>', p, re.S)
            block = pr.group(1) if pr else ""

            def g(c):
                x = re.search(r'class="' + c + r'">([^<]*)<', block)
                return x.group(1).strip() if x else None

            items.append(dict(url=m.group(1), name=html.unescape(m.group(2)).split('">')[-1].strip(),
                              price=num(g("price-normal") or g("price-new")), old=num(g("price-old")),
                              oos="out-of-stock" in cls, zero="has-zero-price" in cls))
        if len(parts) < 200:
            break
        page += 1
        time.sleep(1)
    return items


def find_nmc(items, code, rx=None):
    pat = re.compile(rx, re.I) if rx else re.compile(r"\b" + re.escape(code) + r"\b")
    c = [it for it in items if pat.search(it["name"] if rx else it["name"].upper())
         and not re.match(r"(SET|ARCADA|BRAU)", it["name"].upper())]
    longs = [it for it in c if "2000" in it["name"] or "1000" in it["name"] or "X170" in it["name"].upper()]
    c = longs or c
    return c[0] if c else None


# ---------------- Dedeman ----------------
def parse_ded(s, out):
    for blk in s.split('<div class="item product product-item')[1:]:
        st = re.search(r'data-status="([^"]*)"', blk[:200])
        m = re.search(r'class="product-item-link" href="([^"]+)">([^<]+)</a>', blk)
        if not m:
            continue
        prices = re.findall(r'data-price-amount="([\d.]+)" data-price-type="(\w+)"', blk)
        out[m.group(1)] = dict(name=html.unescape(m.group(2)).strip(),
                               price=float(prices[0][0]) if prices else None,
                               status=st.group(1) if st else None)


def ded_search(q, out, pages=1):
    for p in range(1, pages + 1):
        s = get(f"https://www.dedeman.ro/ro/catalogsearch/result/v2?q={q}&per_page=72&order=score&p={p}")
        n = len(out)
        parse_ded(s, out)
        time.sleep(1)
        if len(out) == n:
            break


def find_ded(ded, code, rx=None):
    pat = re.compile(rx, re.I) if rx else re.compile(r"\b" + re.escape(code) + r"\b")
    for u, v in ded.items():
        if pat.search(v["name"] if rx else v["name"].upper()) and v["price"]:
            return u, v
    return None, None


# ---------------- main ----------------
def dim_from_name(name):
    m = re.search(r"(\d+(?:/\d+)?X\d+X\d+)\s*$", name, re.I)
    return m.group(1).upper().replace("X", "×") if m else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--prev")
    a = ap.parse_args()

    baza = json.load(open(os.path.join(HERE, "baza.json"), encoding="utf8"))
    rows = [dict(r) for r in baza["rows"]]
    known = {r["cod"] for r in rows}

    print("NMC…", file=sys.stderr)
    nmc = scrape_nmc()
    print(f"  {len(nmc)} produse", file=sys.stderr)
    if len(nmc) < 100:
        raise SystemExit("NMC: prea puține produse, opresc sincronizarea")

    # produse NMC adăugate automat: cornișe NC (2000 mm), colțare NCL, chei de boltă NCB
    extra = []
    for it in nmc:
        n = it["name"]
        if re.match(r"(SET|ARCADA|BRAU)", n.upper()):
            continue
        m = re.search(r"Cornisa decorativa exterior (NC\d{3})\b.*X2000", n, re.I)
        cat = "Cornișă" if m else None
        if not m:
            m = re.search(r"\b(NCL\d{3}D?)\b", n.upper()); cat = "Colțar" if m else None
        if not m:
            m = re.search(r"\b(NCB\d{3})\b", n.upper()); cat = "Cheie de boltă" if m else None
        if m and m.group(1) not in known:
            known.add(m.group(1))
            extra.append(dict(cat=cat, cod=m.group(1), dim=dim_from_name(n), nou=True))
    extra.sort(key=lambda r: (CAT_ORDER.index(r["cat"]), r["cod"]))
    rows += extra

    print("Dedeman…", file=sys.stderr)
    ded = {}
    for q in ["ancadrament+polistiren", "solbanc+polistiren", "cornisa+decorativa", "coltar+decorativ", "cheie+de+bolta"]:
        ded_search(q, ded, pages=3)
    for r in rows:
        c = r["cod"]
        if r.get("brico") is not None or c.startswith("H"):
            continue
        if find_ded(ded, c, r.get("ded_re"))[0] is None:
            ded_search(r.get("ded_q") or c.replace(" ", "+"), ded)
    print(f"  {len(ded)} produse", file=sys.stderr)

    prev = {}
    if a.prev and os.path.exists(a.prev):
        try:
            prev = {r["cod"]: r for r in json.load(open(a.prev, encoding="utf8")).get("rows", [])}
        except Exception:
            prev = {}

    for r in rows:
        c = r["cod"]
        is_brico = r.get("brico") is not None and not re.match(r"^N|^REMA|^REFA", c)
        notes = []
        r.update(nmc=None, nmc_name=None, nmc_url=None, nmc_stoc=None, ded=None, ded_name=None, ded_url=None, ded_status=None)
        if not is_brico:
            it = find_nmc(nmc, c, r.get("nmc_re"))
            if it and it["price"] and not it["zero"]:
                r.update(nmc=it["price"], nmc_name=it["name"], nmc_url=it["url"], nmc_stoc=not it["oos"])
            elif c.startswith("H") or c == "NAE147":
                notes.append("Cod listat doar de Hornbach")
            u, v = find_ded(ded, c, r.get("ded_re"))
            if u:
                r.update(ded=v["price"], ded_name=v["name"], ded_url=u, ded_status=v["status"])
        else:
            notes.append("Produs Brico fără cod NMC")
        if c == "NS110":
            notes.append("NMC 120×90 mm, Dedeman 120×80 mm")
        if c == "NA126":
            notes.append("NMC 200×45 mm, Dedeman 200×40 mm")
        r["nota"] = "; ".join(notes)
        p = prev.get(c)
        if p:
            for k in ("nmc", "ded"):
                if p.get(k) is not None and r[k] is not None and abs(p[k] - r[k]) > 0.005:
                    r[k + "_prev"] = p[k]
                elif p.get(k + "_prev") is not None and p.get(k) == r[k]:
                    r[k + "_prev"] = p[k + "_prev"]  # păstrăm ultima schimbare

    # statistici rapide
    def delta(x, y):
        return x / y - 1 if x and y else None

    d = [delta(r["nmc"], r["ded"]) for r in rows]
    d = [x for x in d if x is not None]
    stats = dict(comparabile_dedeman=len(d), nmc_mai_scump=sum(x > 0 for x in d),
                 diferenta_medie=round(sum(d) / len(d), 4) if d else None,
                 produse_nmc=len(nmc), produse=len(rows))
    tz = timezone(timedelta(hours=2))
    out = dict(synced_at=datetime.now(tz).isoformat(timespec="seconds"),
               data_hornbach_brico=baza["data_hornbach_brico"], stats=stats, rows=rows)
    json.dump(out, open(a.out, "w", encoding="utf8"), ensure_ascii=False)
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
