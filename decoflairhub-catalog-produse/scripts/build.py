#!/usr/bin/env python3
"""Catalogul de produse Deco&Flair Hub: volum Interior, volum Exterior și ediția completă.

    python3 decoflairhub-catalog-produse/scripts/build.py [--calitate print|digital|toate] [--fara-pdf]

Pornește de la date/produse.json și imaginile din cache/ (scripts/date.py).
Scrie build/<calitate>/*.html și livrare/*.pdf (A4, prin Chromium/Playwright).
"""
import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import continut as C  # noqa: E402
from imagini import Imagini  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent
CACHE = HERE / "cache"
ASSETS = HERE / "assets"
LIVRARE = HERE / "livrare"

E = html.escape

# ── Date ─────────────────────────────────────────────────────────────────────

def nums(dim):
    return [float(x.replace(",", ".")) for x in re.findall(r"\d+(?:[.,]\d+)?", dim or "")]


def fmt_dim(dim):
    d = (dim or "").replace(" x ", " × ").replace("x", "×").strip()
    return d


def features(p):
    """Pictogramele unui produs de interior, din avantajele declarate."""
    nm = p.get("nm") or {}
    av = " ".join(nm.get("avantaje_en") or [])
    f = []
    if "Pre-primed" in av:
        f.append("amorsat")
    if "Impact-resistant" in av:
        f.append("impact")
    if "Water-resistant" in av:
        f.append("apa")
    elif "Humidity-resistant" in av:
        f.append("umiditate")
    if "Flexible" in av or "FLEX" in p["name"].upper():
        f.append("flexibil")
    if "LED" in (nm.get("descriere_en") or "") or p["category"] == "Profile pentru bandă LED":
        f.append("led")
    if "B-s2,d0" in av:
        f.append("foc")
    return f


ICON_LABEL = {
    "amorsat": "Amorsat, gata de vopsit",
    "impact": "Rezistent la impact",
    "umiditate": "Rezistent la umiditate",
    "apa": "Rezistent la apă",
    "flexibil": "Flexibil, pentru pereți curbi",
    "led": "Compatibil cu bandă LED",
    "foc": "Clasă de reacție la foc B-s2,d0*",
    "inghet": "Rezistent la îngheț-dezgheț",
    "uv": "Rezistent la UV",
    "vopsibil": "Se vopsește în orice culoare",
}

ICONS = {
    "amorsat": '<path d="M4 15.5h8.5M5.5 15.5V12h5.5v3.5M8.2 12V4.6c0-1 .7-1.6 1.6-1.6h3.4c.9 0 1.6.7 1.6 1.6v2.3H9"/>',
    "impact": '<path d="M10 2.5l6 2.3v4.6c0 3.8-2.6 6.6-6 8.1-3.4-1.5-6-4.3-6-8.1V4.8z"/>',
    "umiditate": '<path d="M10 2.8c2.6 3.4 5 6.2 5 9a5 5 0 0 1-10 0c0-2.8 2.4-5.6 5-9z"/>',
    "apa": '<path d="M10 2.8c2.6 3.4 5 6.2 5 9a5 5 0 0 1-10 0c0-2.8 2.4-5.6 5-9z"/><path d="M7.4 12.4a2.7 2.7 0 0 0 2.6 2.4"/>',
    "flexibil": '<path d="M3 15c3.5 0 4-10 7-10s3.5 10 7 10"/>',
    "led": '<path d="M7.3 13.2a5 5 0 1 1 5.4 0V15H7.3z"/><path d="M7.8 17.3h4.4"/>',
    "foc": '<path d="M10 17.5c-3 0-5-2-5-4.8 0-3 2.6-4.4 3-7.7 2.2 1.4 3 3.3 3 4.9.8-.4 1.4-1.4 1.5-2.4 1.5 1.3 2.5 3.1 2.5 5.2 0 2.8-2 4.8-5 4.8z"/>',
    "inghet": '<path d="M10 2.5v15M3.5 6.2l13 7.6M3.5 13.8l13-7.6M8 3.8l2 1.6 2-1.6M8 16.2l2-1.6 2 1.6"/>',
    "uv": '<circle cx="10" cy="10" r="3.2"/><path d="M10 2.5v2M10 15.5v2M2.5 10h2M15.5 10h2M4.7 4.7l1.4 1.4M13.9 13.9l1.4 1.4M4.7 15.3l1.4-1.4M13.9 6.1l1.4-1.4"/>',
    "vopsibil": '<rect x="3.5" y="3" width="11" height="5" rx="1"/><path d="M14.5 5.5h2v4.2H10v2.3M9 12h2v5.5H9z"/>',
    "sageata": '<path d="M4 10h12M11.5 5.5L16 10l-4.5 4.5"/>',
}


def brand(dark=False):
    """Sigla Deco&Flair Hub, ca pe decoflairhub.ro: simbolul și numele în Roboto."""
    sym = "img/simbol-deschis.svg" if dark else "img/simbol.svg"
    return (f'<span class="brand{" dark" if dark else ""}"><img src="{sym}" alt="">'
            f'<span class="bt">Deco<span>&amp;</span>Flair<small>HUB</small></span></span>')


def icon(k, cls="i"):
    return (f'<svg class="{cls}" viewBox="0 0 20 20" aria-hidden="true">{ICONS[k]}</svg>')


def load():
    P = json.loads((HERE / "date" / "produse.json").read_text())
    for p in P:
        p["dims"] = nums(p.get("dimensions"))
    return P


def shown_code(p):
    s = p.get("sku") or ""
    if s.upper().startswith("DF") and len(s) > 3 and s != "DFA":
        return s
    if p.get("source") == "DecoFlair" or p["zone"] == "Exterior":
        return s or p["code"]
    return None


def split_name(p):
    """«Z16 ARSTYL®» → («Z16», «ARSTYL®»)."""
    if p["code"] in C.NUME_RO:
        return C.NUME_RO[p["code"]], ""
    name = p["name"]
    fam = p.get("family") or ""
    m = re.search(r"\s+(" + re.escape(fam) + r"®?)", name) if fam and fam != "DecoFlair" else None
    if m:
        return (name[:m.start()] + name[m.end():]).strip(), m.group(1)
    return name, ""


# ── Imagini pe produs ────────────────────────────────────────────────────────

def nm_gallery(code_k):
    return CACHE / "nm" / f"{code_k}.jpg"


def amb_src(key):
    if key.startswith("bib:"):
        return REPO / "biblioteca-comuna/decoflair-inspiratie-50/imagini/exterior" / f"{key[4:]}.png"
    if key.startswith("repo:"):
        return REPO / key[5:]
    if key.startswith("fat:"):
        return REPO / "catalog-fatade/imagini" / f"{key[4:]}.webp"
    return nm_gallery(key)


def ext_images(p):
    loc = [REPO / f for f in p.get("local") or []]
    prod = [f for f in loc if "-produs" in f.name]
    sec = [f for f in loc if "-sectiune" in f.name]
    app = [f for f in loc if "-aplicare" in f.name]
    site = sorted((CACHE / "site").glob(f"{p['sku']}-*.jpg"))
    if not prod and site:
        prod = [site[0]]
    if not prod and app:
        prod = [app.pop(0)]
    if p["sku"] in C.ADRO_IMG:
        prod = [REPO / C.ADRO_IMG[p["sku"]]]
    return (prod[0] if prod else None, sec[0] if sec else None, app[0] if app else None)


# ── Pagini ───────────────────────────────────────────────────────────────────

class Vol:
    def __init__(self, cfg, IM, P, start=1, complet=False):
        self.cfg, self.IM, self.P = cfg, IM, P
        self.pages = []
        self.n0 = start
        self.toc = []
        self.complet = complet
        self.caption = {}
        for p in P:
            self.caption[p["code"]] = p

    # utilitare
    @property
    def n(self):
        return self.n0 + len(self.pages)

    def add(self, body, cls="", folio=True, dark=False):
        n = self.n
        foot = ""
        if folio:
            foot = (f'<footer class="folio{" on-dark" if dark else ""}"><span>Deco&amp;Flair Hub · {E(self.cfg["titlu"])}</span>'
                    f'<span class="pn">{n:02d}</span></footer>')
        self.pages.append(f'<section class="page {cls}" data-n="{n}">{body}{foot}</section>')
        return n

    def amb(self, key, half=False):
        return self.IM.ambient(amb_src(key), re.sub(r"[:/]", "-", key), half=half)

    def cap(self, key):
        if ":" in key:
            return "Imagine de ambianță"
        code = key.split("-")[0]
        p = self.caption.get(code)
        if not p:
            return ""
        model, fam = split_name(p)
        sc = shown_code(p)
        return f"În imagine: {E(model)}{' · ' + E(sc) if sc else ''}"

    # pagini speciale
    def cover(self):
        c = self.cfg
        img = self.amb(c["coperta"])
        body = (f'<img class="bleed" src="{img}" alt="">'
                f'<div class="cover-shade"></div>'
                f'<div class="cover-top">{brand(True)}</div>'
                f'<div class="cover-txt"><p class="kicker">Catalog de produse · {C.EDITIE}</p>'
                f'<h1>{E(c["titlu"])}</h1><p class="sub">{E(c["subtitlu"])}</p></div>'
                f'<div class="cover-foot">{C.SITE}</div>')
        self.add(body, "cover", folio=False)

    def welcome(self):
        w = self.cfg["bun_venit"]
        img = self.amb(w["img"], half=True)
        rep = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in w["repere"])
        txt = "".join(f"<p>{E(t)}</p>" for t in w["text"])
        body = (f'<div class="welcome"><div class="w-img"><img src="{img}" alt=""><figcaption>{self.cap(w["img"])}</figcaption></div>'
                f'<div class="w-txt"><p class="kicker">{E(self.cfg["titlu"])} · {C.EDITIE}</p><h2>{E(w["titlu"])}</h2>{txt}'
                f'<ul class="repere">{rep}</ul></div></div>')
        self.add(body, "plain wel")

    def toc_page(self):
        self.toc_idx = len(self.pages)
        self.add("@@TOC@@", "plain")

    def fill_toc(self):
        rows = []
        for i, (num, title, scurt, page, thumb) in enumerate(self.toc):
            rows.append(f'<li><span class="t-num">{num}</span><span class="t-img"><img src="{thumb}" alt=""></span>'
                        f'<span class="t-title">{E(title)}<em>{E(scurt)}</em></span><span class="t-dots"></span>'
                        f'<span class="t-page">{page:02d}</span></li>')
        body = (f'<div class="toc"><p class="kicker">{E(self.cfg["titlu"])}</p><h2>Cuprins</h2>'
                f'<ol>{"".join(rows)}</ol><p class="toc-note">Prețurile, stocul și noutățile gamei le găsiți pe '
                f'<strong>{C.SITE}</strong>.</p></div>')
        n = self.n0 + self.toc_idx
        self.pages[self.toc_idx] = (f'<section class="page plain" data-n="{n}">{body}'
                                    f'<footer class="folio"><span>Deco&amp;Flair Hub · {E(self.cfg["titlu"])}</span>'
                                    f'<span class="pn">{n:02d}</span></footer></section>')

    def legend(self, sample, ext=False):
        keys = ["inghet", "uv", "umiditate", "impact", "vopsibil"] if ext else \
            ["amorsat", "impact", "umiditate", "apa", "flexibil", "led", "foc"]
        li = "".join(f"<li>{icon(k)}<span>{E(ICON_LABEL[k])}</span></li>" for k in keys)
        card = self.card(sample, big=True) if not ext else self.ext_card(sample)
        dims = ("Dimensiunile sunt nominale, în milimetri: <strong>înălțime × adâncime × lungime</strong>. "
                "La panouri: grosime × lățime × lungime; la rozete: grosime × diametru.") if not ext else \
            ("Dimensiunile sunt nominale, în milimetri: <strong>lățime × grosime × lungime</strong> "
             "pentru profilele liniare; la piesele individuale, lățime × adâncime × înălțime.")
        note = ("* Pentru anumite aplicații; certificatul se obține la cerere." if not ext else
                "Toate profilele de exterior au aceste proprietăți; pictogramele nu se mai repetă pe fișe.")
        body = (f'<div class="legend"><p class="kicker">{E(self.cfg["titlu"])}</p><h2>Cum citiți catalogul</h2>'
                f'<div class="lg-grid"><div class="lg-card{" ext" if ext else ""}">{card}'
                f'<ol class="lg-marks"><li>Imaginea produsului</li><li>Secțiunea tehnică</li><li>Codul de comandă</li>'
                f'<li>Denumirea</li><li>Dimensiunile</li></ol></div>'
                f'<div class="lg-txt"><h3>Proprietăți</h3><ul class="lg-icons">{li}</ul><p class="small">{note}</p>'
                f'<h3>Dimensiuni</h3><p>{dims}</p>'
                f'<h3>Coduri</h3><p>Codul de comandă este cel folosit pe <strong>{C.SITE}</strong>. '
                f'Căutați-l direct pe site pentru preț, stoc și fișa tehnică completă.</p>'
                f'<h3>Culori</h3><p>{"Profilele se livrează albe și amorsate (cu excepția celor din linia neagră) și se vopsesc după montaj." if not ext else "Profilele se livrează cu stratul protector de rășină și se vopsesc după montaj, în culoarea fațadei."}</p>'
                f'</div></div></div>')
        self.add(body, "plain")

    def opener(self, num, ch):
        key = ch["deschidere"]
        img = self.amb(key)
        pos = ch.get("deschidere_pos", "50% 50%")
        body = (f'<img class="bleed" src="{img}" style="object-position:{pos}" alt="">'
                f'<div class="op-shade"></div>'
                f'<div class="op-txt"><span class="op-num">{num}</span><h2>{E(ch["titlu"])}</h2>'
                f'<p>{E(ch["scurt"])}</p></div><p class="op-cap">{self.cap(key)}</p>')
        return self.add(body, "opener", folio=False)

    def intro(self, num, ch, items):
        txt = "".join(f"<p>{E(t)}</p>" for t in ch["intro"])
        side = ""
        if ch.get("intro_img"):
            side = (f'<figure class="in-img"><img src="{self.amb(ch["intro_img"], half=True)}" alt="">'
                    f'<figcaption>{self.cap(ch["intro_img"])}</figcaption></figure>')
        g = ""
        if ch.get("ghid"):
            t, rows = ch["ghid"]
            g = (f'<div class="ghid"><h3>{E(t)}</h3><dl>' +
                 "".join(f"<dt>{E(a)}</dt><dd>{E(b)}</dd>" for a, b in rows) + "</dl></div>")
        pasi = ""
        if ch.get("pasi"):
            pasi = '<ol class="pasi">' + "".join(
                f'<li><span class="p-n">{i:02d}</span><strong>{E(a)}</strong><span>{E(b)}</span></li>'
                for i, (a, b) in enumerate(ch["pasi"], 1)) + "</ol>"
        nota = f'<p class="nota">{E(ch["nota"])}</p>' if ch.get("nota") else ""
        stat = ""
        if side:
            body = (f'<div class="intro"><div class="in-txt"><span class="in-num">{num}</span>'
                    f'<h2>{E(ch["titlu"])}</h2><p class="lead">{E(ch["scurt"])}</p>{txt}{stat}{nota}{g}</div>{side}</div>')
        else:
            body = (f'<div class="intro no-img"><div class="in-txt"><span class="in-num">{num}</span>'
                    f'<h2>{E(ch["titlu"])}</h2><p class="lead">{E(ch["scurt"])}</p>{txt}{stat}{nota}</div>{g}{pasi}</div>')
        self.add(body, "plain")

    def gallery(self, keys):
        keys = [k for k in keys if amb_src(k).exists()]
        if not keys:
            return
        figs = []
        for i, k in enumerate(keys[:3]):
            figs.append(f'<figure class="g{i}"><img src="{self.amb(k, half=i > 0)}" alt=""><figcaption>{self.cap(k)}</figcaption></figure>')
        self.add(f'<div class="gallery{" two" if len(figs) == 2 else ""}">{"".join(figs)}</div>', "plain")

    # fișe produs
    def card(self, p, big=False):
        pk = p.get("packshot")
        img = self.IM.packshot(HERE / pk, p["code"], ratio=4 / 3) if pk and (HERE / pk).exists() else None
        drw = p.get("drawing") if p["category"] != "Rozete de tavan" else None
        sec = self.IM.svg(HERE / drw, p["code"]) if drw and (HERE / drw).exists() else None
        model, fam = split_name(p)
        sc = shown_code(p)
        ic = "".join(icon(k) for k in features(p))
        code = f'<div class="code">{E(sc)}</div>' if sc else f'<div class="code muted">Cod {E(p["code"])}</div>'
        return (f'<article class="card{" big" if big else ""}"><div class="ph">'
                + (f'<img src="{img}" alt="">' if img else '<div class="noimg"></div>') + '</div>'
                f'<div class="meta"><div class="sec">' + (f'<img src="{sec}" alt="">' if sec else "") + '</div>'
                f'<div class="txt">{code}<div class="nm">{E(model)}{f" <span>{E(fam)}</span>" if fam else ""}</div>'
                f'<div class="dim">{E(fmt_dim(p.get("dimensions")))}</div><div class="ic">{ic}</div></div></div></article>')

    def ext_card(self, p):
        prod, sec, app = ext_images(p)
        a = self.IM.packshot(prod, "x-" + p["code"], ratio=1.0, pad=0.06) if prod else None
        b = self.IM.packshot(app, "xa-" + p["code"], ratio=0.75, pad=0.0, tint=False) if app else None
        s = self.IM.section(sec, p["code"]) if sec else None
        name = re.sub(r"\s*" + re.escape(p["sku"]) + r"\s*$", "", p["name"]).strip()
        name = C.ADRO_ROL.get(p["sku"], "") and p["name"] or name
        role = C.ADRO_ROL.get(p["sku"])
        noimg = f'<div class="noimg">{icon("sageata") if False else ""}<span>{E(p["sku"])}</span></div>'
        return (f'<article class="xcard"><div class="xph{" solo" if not b else ""}">'
                + (f'<img class="xa" src="{a}" alt="">' if a else noimg)
                + (f'<img class="xb" src="{b}" alt="">' if b else "") + '</div>'
                f'<div class="meta"><div class="sec">' + (f'<img src="{s}" alt="">' if s else "") + '</div>'
                f'<div class="txt"><div class="code">{E(p["sku"])}</div><div class="nm">{E(name)}</div>'
                + (f'<div class="role">{E(role)}</div>' if role else "")
                + f'<div class="dim">{E(fmt_dim(p.get("dimensions")))}</div></div></div></article>')

    def grid_pages(self, num, ch, groups, ext=False):
        """Paginare în funcție de înălțimea rândurilor (mm)."""
        CAP, HEAD, ROW = 248, 15, (81 if ext else 74)
        cols = 2 if ext else 3
        blocks = []
        for gtitle, gsub, items in groups:
            if gtitle:
                blocks.append(("h", gtitle, gsub, len(items)))
            for i in range(0, len(items), cols):
                blocks.append(("r", items[i:i + cols]))
        pages, cur, used = [], [], 0
        for b in blocks:
            h = HEAD if b[0] == "h" else ROW
            # un titlu de grup nu rămâne singur la baza paginii
            if b[0] == "h" and used + HEAD + ROW > CAP and cur:
                pages.append(cur); cur, used = [], 0
            if used + h > CAP and cur:
                pages.append(cur); cur, used = [], 0
            cur.append(b); used += h
        if cur:
            pages.append(cur)
        made = 0
        gal = list(ch.get("galerii") or [])
        for pi, pg in enumerate(pages):
            out = []
            for b in pg:
                if b[0] == "h":
                    out.append(f'<div class="ghead"><h3>{E(b[1])}</h3><span>{E(b[2] or "")}</span></div>')
                else:
                    cards = "".join(self.ext_card(p) if ext else self.card(p) for p in b[1])
                    out.append(f'<div class="row c{cols}">{cards}</div>')
            head = (f'<header class="rh"><span class="rh-num">{num}</span><span class="rh-t">{E(ch["titlu"])}</span>'
                    f'<span class="rh-r">{E(self.cfg["titlu"])}</span></header>')
            self.add(head + f'<div class="grid">{"".join(out)}</div>', "pgrid")
            made += 1
            if gal and made % 3 == 0 and pi < len(pages) - 1:
                self.gallery(gal.pop(0))
        for g in gal[:1]:
            self.gallery(g)

    def back(self):
        img = self.amb(self.cfg["spate"])
        body = (f'<img class="bleed" src="{img}" alt=""><div class="back-shade"></div>'
                f'<div class="back-box">{brand()}'
                f'<p class="b-line">Profile decorative pentru interioare și fațade.</p>'
                f'<div class="b-qr"><img src="{self.qr}" alt=""><span>Catalogul complet, prețuri și stoc<br><strong>{C.SITE}</strong></span></div>'
                f'<p class="b-small">{C.EDITIE}. Imaginile de ambianță au rol de prezentare. Dimensiunile sunt nominale, în milimetri. '
                f'Gama, specificațiile și disponibilitatea se pot modifica; informația la zi se află pe {C.SITE}.</p></div>')
        self.add(body, "back", folio=False)


def groups_for(ch, items):
    g = ch.get("grupare")
    if not g:
        return [(None, None, items)]
    kind, spec = g
    if kind == "dim0":
        out = []
        lo = 0
        for hi, t, s in spec:
            sel = [p for p in items if lo < (p["dims"][0] if p["dims"] else 0) <= hi or (lo == 0 and not p["dims"])]
            if sel:
                out.append((t, s, sel))
            lo = hi
        return out
    if kind == "cat":
        spec = spec or {}
        order, by = [], {}
        for cat in ch["categorii"]:
            label = spec.get(cat, cat)
            if label not in by:
                by[label] = []
                order.append(label)
            by[label] += [p for p in items if p["category"] == cat]
        return [(lab, None, by[lab]) for lab in order if by[lab]]
    return [(None, None, items)]


def sort_items(ch, items):
    if ch.get("sort") == "dim1":
        return sorted(items, key=lambda p: (p["dims"][1] if len(p["dims"]) > 1 else 0, p["name"]))
    if ch.get("grupare", (None,))[0] == "dim0" or ch.get("sort") == "dim0":
        return sorted(items, key=lambda p: (p["dims"][0] if p["dims"] else 0, p["name"]))
    return sorted(items, key=lambda p: (ch["categorii"].index(p["category"]), p["dims"][0] if p["dims"] else 0, p["name"]))


def build_volume(cfg, P, IM, logo, qr, start=1, complet=False, ch0=1):
    v = Vol(cfg, IM, P, start, complet)
    v.logo, v.qr = logo, qr
    ext = cfg["id"] == "exterior"
    if ext:
        pool = [p for p in P if p["zone"] == "Exterior" or (p["zone"] == "Montaj" and p["source"] == "DecoFlair")]
    else:
        pool = [p for p in P if p["zone"] == "Interior" or (p["zone"] == "Montaj" and p["source"] != "DecoFlair")]
    v.cover()
    v.welcome()
    v.toc_page()
    sample = next(p for p in pool if p["code"] == ("DFA131" if ext else "3000624"))
    v.legend(sample, ext=ext)
    used = set()
    v.ranges = []
    for i, ch in enumerate(cfg["capitole"], ch0):
        num = f"{i:02d}"
        first = len(v.pages)
        items = [p for p in pool if p["category"] in ch["categorii"] and p["code"] not in used]
        used |= {p["code"] for p in items}
        items = sort_items(ch, items)
        page = v.opener(num, ch)
        v.toc.append((num, ch["titlu"], ch["scurt"], page, v.amb(ch["deschidere"], half=True)))
        v.intro(num, ch, items)
        v.grid_pages(num, ch, groups_for(ch, items), ext=ext)
        v.ranges.append((num, ch, first, len(v.pages)))
    left = [p["code"] for p in pool if p["code"] not in used]
    if left:
        print("  ! produse neplasate:", left)
    v.fill_toc()
    v.back()
    return v, len(used)


def general_cover(IM, logo):
    a = IM.ambient(amb_src("3038575-2"), "3038575-2", half=True)
    b = IM.ambient(amb_src("bib:11-vila-clasica"), "bib-11-vila-clasica", half=True)
    return (f'<section class="page gcover"><div class="gc-a"><img src="{a}" alt=""></div><div class="gc-b"><img src="{b}" alt=""></div>'
            f'<div class="gc-band"><div class="gc-logo">{brand()}</div>'
            f'<div class="gc-t"><p class="kicker">Catalog de produse · {C.EDITIE}</p><h1>Interior <em>&amp;</em> Exterior</h1>'
            f'<p class="sub">Două volume, o singură idee: detaliul care face diferența.</p></div><div class="gc-site">{C.SITE}</div></div></section>')


def ed_page(n_int, n_ext, n_int_p, n_ext_p, img_i, img_e):
    return (f'<section class="page plain"><div class="toc two"><p class="kicker">Ediția completă</p><h2>Două volume</h2>'
            f'<p class="lead2">Gamele de interior și de exterior sunt prezentate separat, fiecare cu propria copertă, '
            f'cuprins și ghid de montaj.</p><ol>'
            f'<li><span class="t-num">I</span><span class="t-title">Interior<em>cornișe, lumină indirectă, chenare, panouri, plinte, rozete, montaj</em></span><span class="t-dots"></span><span class="t-page">{n_int_p:02d}</span></li>'
            f'<li><span class="t-num">II</span><span class="t-title">Exterior<em>ancadramente, solbancuri, cornișe, brâuri, pilaștri, montaj</em></span><span class="t-dots"></span><span class="t-page">{n_ext_p:02d}</span></li>'
            f'</ol><div class="vols"><figure><img src="{img_i}" alt=""><figcaption>Volumul I · Interior</figcaption></figure>'
            f'<figure><img src="{img_e}" alt=""><figcaption>Volumul II · Exterior</figcaption></figure></div></div>'
            f'<footer class="folio"><span>Deco&amp;Flair Hub</span><span class="pn">02</span></footer></section>')


# ── Document ─────────────────────────────────────────────────────────────────

# ---------- tipar: bleed 3 mm și semne de tăiere ----------
BLEED, SLUG = 3, 13  # mm: bleed în jurul formatului finit; câmp alb pentru semnele de tăiere
TRIM_W, TRIM_H = 210, 297
SHEET_W, SHEET_H = TRIM_W + 2 * SLUG, TRIM_H + 2 * SLUG

PRINT_CSS = f"""
@page{{size:{SHEET_W}mm {SHEET_H}mm;margin:0}}
body{{background:#fff}}
.sheet{{position:relative;width:{SHEET_W}mm;height:{SHEET_H}mm;overflow:hidden;background:#fff;break-after:page;page-break-after:always}}
.sheet .page{{position:absolute;left:{SLUG}mm;top:{SLUG}mm;margin:0;box-shadow:none;overflow:visible;break-after:auto;page-break-after:auto}}
.bleedbox{{position:absolute;left:{SLUG - BLEED}mm;top:{SLUG - BLEED}mm;width:{TRIM_W + 2 * BLEED}mm;height:{TRIM_H + 2 * BLEED}mm;background:var(--paper)}}
.sheet .bleed{{left:-{BLEED}mm;top:-{BLEED}mm;width:calc(100% + {2 * BLEED}mm);height:calc(100% + {2 * BLEED}mm)}}
.sheet .cover-shade,.sheet .op-shade,.sheet .back-shade{{inset:-{BLEED}mm}}
.sheet .gc-a{{top:-{BLEED}mm;left:-{BLEED}mm;right:-{BLEED}mm;height:{118 + BLEED}mm}}
.sheet .gc-b{{bottom:-{BLEED}mm;left:-{BLEED}mm;right:-{BLEED}mm;height:{118 + BLEED}mm}}
.sheet .gc-band{{left:-{BLEED}mm;right:-{BLEED}mm;padding:0 {16 + BLEED}mm}}
.sheet .w-img img{{position:absolute;left:-{BLEED}mm;top:-{BLEED}mm;width:calc(100% + {BLEED}mm);height:calc(100% + {2 * BLEED}mm)}}
.cm{{position:absolute;background:#000}}
.cm.h{{height:.09mm;width:8mm}}.cm.v{{width:.09mm;height:8mm}}
"""


def crop_marks():
    o, L = BLEED + 1, 8  # semnele încep la 1 mm în afara bleed-ului
    x0, x1, y0, y1 = SLUG, SLUG + TRIM_W, SLUG, SLUG + TRIM_H
    m = []
    for x, sx in ((x0, -1), (x1, 1)):
        for y, sy in ((y0, -1), (y1, 1)):
            hx = x - o - L if sx < 0 else x + o
            vy = y - o - L if sy < 0 else y + o
            m.append(f'<i class="cm h" style="left:{hx}mm;top:{y}mm"></i>')
            m.append(f'<i class="cm v" style="left:{x}mm;top:{vy}mm"></i>')
    return "".join(m)


def sheet(page):
    return f'<div class="sheet"><div class="bleedbox"></div>{page}{crop_marks()}</div>'


def set_print_boxes(pdf):
    """TrimBox (A4) și BleedBox (+3 mm) pe fiecare pagină, pentru tipografie."""
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import RectangleObject
    pt = 72 / 25.4
    R = PdfReader(str(pdf))
    w = PdfWriter(clone_from=R)
    trim = RectangleObject([SLUG * pt, SLUG * pt, (SLUG + TRIM_W) * pt, (SLUG + TRIM_H) * pt])
    bleed = RectangleObject([(SLUG - BLEED) * pt, (SLUG - BLEED) * pt, (SLUG + TRIM_W + BLEED) * pt, (SLUG + TRIM_H + BLEED) * pt])
    for p in w.pages:
        p.trimbox = trim
        p.bleedbox = bleed
    with open(pdf, "wb") as fh:
        w.write(fh)


def document(title, pages, css):
    return (f'<!DOCTYPE html><html lang="ro"><head><meta charset="utf-8"><title>{E(title)}</title>'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<style>{css}</style></head><body>{"".join(pages)}</body></html>')


def fonts_css(rel):
    """Roboto, fontul site-ului decoflairhub.ro, în instanțe statice TrueType (încorporare curată în PDF)."""
    f = [("Light", 300), ("Regular", 400), ("Medium", 500), ("SemiBold", 600), ("Bold", 700)]
    return "".join(f'@font-face{{font-family:"Roboto";src:url("{rel}/Roboto-{n}.ttf");font-weight:{w};font-style:normal}}'
                   for n, w in f)


def assets(out):
    """Logo, simbol și cod QR copiate în build."""
    a = out / "img"
    a.mkdir(parents=True, exist_ok=True)
    for f in ("simbol.svg", "simbol-deschis.svg"):
        shutil.copy(ASSETS / f, a / f)
    shutil.copy(ASSETS / "qr-decoflairhub.svg", a / "qr.svg")
    return "img/simbol.svg", "img/qr.svg"


def ensure_assets():
    ASSETS.mkdir(exist_ok=True)
    if not (ASSETS / "qr-decoflairhub.svg").exists():
        import segno
        segno.make("https://decoflairhub.ro", error="m").save(
            str(ASSETS / "qr-decoflairhub.svg"), scale=4, border=0, dark="#1d2328", xmldecl=False)


def render_pdf(jobs):
    js = HERE / "scripts" / "pdf.cjs"
    subprocess.run(["node", str(js), json.dumps(jobs)], check=True)


def slug(t):
    t = t.lower()
    for a, b_ in (("ă", "a"), ("â", "a"), ("î", "i"), ("ș", "s"), ("ț", "t")):
        t = t.replace(a, b_)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def guide_pages(vol, num, ch, p_from, p_to, qr):
    """Coperta și ultima pagină ale unui ghid (extras dintr-un capitol)."""
    key = ch.get("intro_img") or ch["deschidere"]
    img = vol.amb(key)
    cover = (f'<section class="page cover guide"><img class="bleed" src="{img}" alt=""><div class="cover-shade"></div>'
             f'<div class="cover-top">{brand(True)}</div>'
             f'<div class="cover-txt"><p class="kicker">Ghid {num} · {E(vol.cfg["titlu"])} · {C.EDITIE}</p>'
             f'<h1 class="g-h1">{E(ch["titlu"])}</h1><p class="sub">{E(ch["scurt"])}. Repere de alegere, montaj și produse.</p></div>'
             f'<div class="cover-foot">{C.SITE}</div></section>')
    back = (f'<section class="page plain gback"><div class="gb">{brand()}'
            f'<h2>Găsiți toate produsele pe {C.SITE}</h2>'
            f'<p>Acest ghid este un extras din Catalogul de produse Deco&amp;Flair Hub 2027 '
            f'(paginile {p_from:02d}–{p_to:02d}). Catalogul complet, prețurile și stocul se află pe site.</p>'
            f'<div class="b-qr"><img src="{qr}" alt=""><span>Scanați pentru catalogul complet<br><strong>{C.SITE}</strong></span></div>'
            f'</div></section>')
    return cover, back


def split_pdfs(complet_pdf, n_int, guides_pdf, guides, suf, only_volumes=False):
    from pypdf import PdfReader, PdfWriter

    def write(parts, dst, title):
        w = PdfWriter()
        for rd, a, z in parts:
            w.append(rd, pages=(a, z))
        w.add_metadata({"/Title": title, "/Author": "Deco&Flair Hub", "/Subject": f"decoflairhub.ro · {C.EDITIE}"})
        w.compress_identical_objects(remove_duplicates=True, remove_unreferenced=True)
        dst.parent.mkdir(parents=True, exist_ok=True)
        with open(dst, "wb") as fh:
            w.write(fh)
        print(f"  {dst.relative_to(HERE)}: {dst.stat().st_size / 1e6:.1f} MB")

    R = PdfReader(str(complet_pdf))
    n = len(R.pages)
    write([(R, 2, 2 + n_int)], LIVRARE / f"DecoFlairHub-Catalog-Interior-2027{suf}.pdf", "Deco&Flair Hub · Catalog Interior 2027")
    write([(R, 2 + n_int, n)], LIVRARE / f"DecoFlairHub-Catalog-Exterior-2027{suf}.pdf", "Deco&Flair Hub · Catalog Exterior 2027")
    if only_volumes:
        return
    G = PdfReader(str(guides_pdf))
    for k, (name, title, a, z) in enumerate(guides):
        write([(G, 2 * k, 2 * k + 1), (R, a, z), (G, 2 * k + 1, 2 * k + 2)], LIVRARE / "ghiduri" / name,
              f"Deco&Flair Hub · Ghid {title} · {C.EDITIE}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calitate", default="toate", choices=["print", "digital", "toate"])
    ap.add_argument("--fara-pdf", action="store_true")
    a = ap.parse_args()
    ensure_assets()
    P = load()
    css_src = (HERE / "src" / "catalog.css").read_text()
    LIVRARE.mkdir(exist_ok=True)
    for q in (["digital", "print"] if a.calitate == "toate" else [a.calitate]):
        out = HERE / "build" / q
        out.mkdir(parents=True, exist_ok=True)
        IM = Imagini(out / "img", q)
        logo, qr = assets(out)
        css = fonts_css("../../fonturi") + css_src
        # Catalogul complet este sursa: numerotare continuă a paginilor și a capitolelor.
        nci = len(C.INTERIOR["capitole"])
        vi, _ = build_volume(C.INTERIOR, P, IM, logo, qr, start=3, complet=True, ch0=1)
        ve, _ = build_volume(C.EXTERIOR, P, IM, logo, qr, start=3 + len(vi.pages), complet=True, ch0=1 + nci)
        pages = [general_cover(IM, logo),
                 ed_page(0, 0, 3, 3 + len(vi.pages), vi.amb(C.INTERIOR["coperta"], half=True),
                         ve.amb(C.EXTERIOR["coperta"], half=True))] + vi.pages + ve.pages
        if q == "print":
            (out / "complet.html").write_text(document("Deco&Flair Hub · Catalog de produse 2027",
                                                       [sheet(p) for p in pages], css + PRINT_CSS))
        else:
            (out / "complet.html").write_text(document("Deco&Flair Hub · Catalog de produse 2027", pages, css))
        # Ghiduri: câte un capitol, cu copertă și pagină finală proprii.
        gp, guides = [], []
        for vol, off in ((vi, 2), (ve, 2 + len(vi.pages))):
            for num, ch, f0, f1 in vol.ranges:
                cov, bk = guide_pages(vol, num, ch, vol.n0 + f0, vol.n0 + f1 - 1, qr)
                gp += [cov, bk]
                guides.append((f"Ghid-{num}-{slug(ch['titlu'])}.pdf", ch["titlu"], off + f0, off + f1))
        (out / "ghiduri.html").write_text(document("Deco&Flair Hub · Ghiduri 2027", gp, css))
        print(f"{q}: complet {len(pages)} pagini · interior {len(vi.pages)} · exterior {len(ve.pages)} · {len(guides)} ghiduri")
        if a.fara_pdf:
            continue
        suf = "" if q == "digital" else "-print"
        cpdf = LIVRARE / f"DecoFlairHub-Catalog-Complet-2027{suf}.pdf"
        gpdf = out / "ghiduri.pdf"
        jobs = [{"html": str(out / "complet.html"), "pdf": str(cpdf)}]
        if q == "digital":
            jobs.append({"html": str(out / "ghiduri.html"), "pdf": str(gpdf)})
        render_pdf(jobs)
        if q == "print":
            set_print_boxes(cpdf)
        print(f"  {cpdf.relative_to(HERE)}: {cpdf.stat().st_size / 1e6:.1f} MB")
        split_pdfs(cpdf, len(vi.pages), gpdf, guides, suf, only_volumes=(q != "digital"))


if __name__ == "__main__":
    main()
