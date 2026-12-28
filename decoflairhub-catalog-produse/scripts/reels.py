#!/usr/bin/env python3
"""Patru reels verticale (1080 × 1920, 30 fps, H.264) din Catalogul de produse 2027.

    python3 decoflairhub-catalog-produse/scripts/reels.py [--doar 1,2,3,4]

Folosește aceleași imagini și texte ca în catalog (scripts/continut.py) și, pentru reelul 4,
paginile catalogului complet din livrare/. Ieșire: livrare/reels/Reel-0N-*.mp4 și o copertă JPG.
Reelurile nu au sunet: muzica se alege direct în aplicația socială.
"""
import argparse
import math
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "scripts"))
from build import amb_src  # noqa: E402

W, H, FPS = 1080, 1920, 30
OUT = HERE / "livrare" / "reels"
FONT = HERE / "fonturi"
PAPER, INK, GOLD, GOLD2, MUTE = (252, 250, 246), (29, 27, 25), (136, 100, 58), (221, 188, 124), (141, 134, 123)


def font(w, size):
    return ImageFont.truetype(str(FONT / f"Roboto-{w}.ttf"), size)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def clamp(t):
    return max(0.0, min(1.0, t))


# ---------- sigla (simbolul de pe site + numele în Roboto) ----------
def brand(scale=1.0, dark=True):
    sym = Image.open(HERE / "assets" / "simbol-raster.png").convert("RGBA")
    h = int(64 * scale)
    sym = sym.resize((int(sym.width * h / sym.height), h), Image.LANCZOS)
    col = GOLD2 if dark else GOLD
    tint = Image.new("RGBA", sym.size, col + (255,))
    tint.putalpha(sym.split()[3])
    f = font("Regular", int(66 * scale))
    fs = font("Bold", int(17 * scale))
    tw = int(sum(f.getlength(x) for x in "Deco&Flair") - 3.6 * 9 * scale) + 10
    img = Image.new("RGBA", (tint.width + int(22 * scale) + tw, int(110 * scale)), (0, 0, 0, 0))
    img.alpha_composite(tint, (0, int(8 * scale)))
    d = ImageDraw.Draw(img)
    x = tint.width + int(22 * scale)
    fg = (255, 255, 255) if dark else INK
    for ch in "Deco&Flair":
        d.text((x, 0), ch, font=f, fill=(col if ch == "&" else fg))
        x += f.getlength(ch) - 3.6 * scale
    hx = tint.width + int(24 * scale)
    for ch in "HUB":
        d.text((hx, int(74 * scale)), ch, font=fs, fill=fg)
        hx += fs.getlength(ch) + 4.3 * scale
    return img


def make_symbol_raster():
    dst = HERE / "assets" / "simbol-raster.png"
    if dst.exists():
        return
    # simbolul SVG din assets/, rasterizat o singură dată cu Chromium
    svg = (HERE / "assets" / "simbol.svg").read_text()
    html = f'<html><body style="margin:0;background:transparent">{svg.replace("<svg ", "<svg style=\"height:400px\" ")}</body></html>'
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "s.html"
        p.write_text(html)
        js = (f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();"
              f"const pg=await b.newPage({{viewport:{{width:600,height:400}}}});await pg.goto('file://{p}');"
              f"const e=await pg.$('svg');await e.screenshot({{path:'{dst}',omitBackground:true}});await b.close();}})();")
        subprocess.run(["node", "-e", js], check=True)


# ---------- scene ----------
class Photo:
    """Imagine pe tot ecranul, cu zoom lent și deplasare."""

    def __init__(self, key, zoom=(1.0, 1.10), pan=(0.5, 0.5, 0.5, 0.5)):
        im = Image.open(amb_src(key)).convert("RGB")
        k = max(W * 1.16 / im.width, H * 1.16 / im.height)
        self.im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
        self.zoom, self.pan = zoom, pan

    def frame(self, t):
        z = self.zoom[0] + (self.zoom[1] - self.zoom[0]) * t
        cw, ch = W * 1.16 / z, H * 1.16 / z
        cw, ch = min(cw, self.im.width), min(ch, self.im.height)
        px = self.pan[0] + (self.pan[2] - self.pan[0]) * t
        py = self.pan[1] + (self.pan[3] - self.pan[1]) * t
        x = (self.im.width - cw) * px
        y = (self.im.height - ch) * py
        return self.im.resize((W, H), Image.BICUBIC, box=(x, y, x + cw, y + ch))


def shade(strength=0.92, top=0.45):
    g = Image.new("L", (1, H))
    for y in range(H):
        a = 0.0
        if y > H * 0.34:
            a = strength * ((y - H * 0.34) / (H * 0.66)) ** 0.9
        if y < H * 0.16:
            a = max(a, top * (1 - y / (H * 0.16)))
        g.putpixel((0, y), int(255 * min(a, 1)))
    m = g.resize((W, H))
    dark = Image.new("RGBA", (W, H), (14, 12, 10, 255))
    dark.putalpha(m)
    return dark


SHADE = None


def text_layer(lines, t, x=84, y=1180, color=(255, 255, 255), max_w=W - 168):
    """lines: (text, font, culoare | None, spațiere după, întârziere în secunde-relative 0..1)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    yy = y
    for txt, f, col, gap, delay, *opt in lines:
        a = ease((t - delay) / 0.18)
        track = opt[0] if opt else 0
        for ln in wrap(txt, f, max_w, track):
            dy = int((1 - a) * 36)
            c = (col or color) + (int(255 * a),)
            draw_tracked(d, (x, yy + dy), ln, f, c, track)
            yy += int(f.size * 1.12)
        yy += gap
    return lay


def draw_tracked(d, xy, s, f, fill, track):
    if not track:
        d.text(xy, s, font=f, fill=fill)
        return
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        x += f.getlength(ch) + track


def tw(s, f, track=0):
    return f.getlength(s) + track * len(s)


def wrap(s, f, mw, track=0):
    out, cur = [], ""
    for w in s.split():
        nxt = (cur + " " + w).strip()
        if tw(nxt, f, track) <= mw:
            cur = nxt
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


class Reel:
    def __init__(self, name):
        self.name, self.scenes = name, []

    def add(self, dur, fn):
        self.scenes.append((dur, fn))

    def render(self):
        OUT.mkdir(parents=True, exist_ok=True)
        dst = OUT / f"{self.name}.mp4"
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(dst)], stdin=subprocess.PIPE)
        xf = int(0.5 * FPS)  # fondu între scene
        tail, total, cover, last = [], 0, None, len(self.scenes) - 1
        for i, (dur, fn) in enumerate(self.scenes):
            n = int(dur * FPS)
            new_tail = []
            for k in range(n):
                img = fn(k / (n - 1), k / FPS).convert("RGB")
                if k < len(tail):
                    img = Image.blend(tail[k], img, (k + 1) / (len(tail) + 1))
                if i == 0 and k == int(n * 0.6):
                    cover = img
                if i < last and k >= n - xf:
                    new_tail.append(img)
                    continue
                proc.stdin.write(img.tobytes())
                total += 1
            tail = new_tail
        proc.stdin.close()
        proc.wait()
        cover.save(OUT / f"{self.name}-coperta.jpg", quality=90)
        print(f"  {dst.relative_to(HERE)}: {total / FPS:.1f} s, {dst.stat().st_size / 1e6:.1f} MB")


def photo_scene(key, lines, zoom=(1.0, 1.1), pan=(0.5, 0.5, 0.5, 0.5), y=1180, logo=True, num=None):
    ph = Photo(key, zoom, pan)
    lg = brand(0.62) if logo else None

    def fn(t, s):
        img = ph.frame(t).convert("RGBA")
        img.alpha_composite(SHADE)
        if lg:
            img.alpha_composite(lg, (84, 150))
        if num:
            a = ease(t / 0.16)
            f = font("Light", 150)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((78, y - 200 + int((1 - a) * 30)), num, font=f, fill=GOLD2 + (int(255 * a),))
            img.alpha_composite(lay)
        img.alpha_composite(text_layer(lines, t, y=y))
        # bară de progres discretă
        return img
    return fn


def end_card(title, sub, cta="decoflairhub.ro", qr=True):
    lg = brand(1.05, dark=False)
    q = None
    if qr:
        import segno
        tmp = Path(tempfile.mkdtemp()) / "qr.png"
        segno.make("https://decoflairhub.ro", error="m").save(str(tmp), scale=14, border=0, dark="#1d1b19", light="#fcfaf6")
        q = Image.open(tmp).convert("RGBA")
        q = q.resize((300, 300), Image.NEAREST)

    def fn(t, s):
        img = Image.new("RGBA", (W, H), PAPER + (255,))
        a = ease(t / 0.2)
        l2 = lg.copy()
        l2.putalpha(l2.split()[3].point(lambda v: int(v * a)))
        img.alpha_composite(l2, ((W - lg.width) // 2, 520))
        d = ImageDraw.Draw(img)
        lines = [(title, font("Light", 92), INK, 34, 0.12), (sub, font("Light", 40), MUTE, 0, 0.22)]
        lay = text_layer(lines, t, x=90, y=820, color=INK, max_w=W - 180)
        img.alpha_composite(lay)
        b = ease((t - 0.32) / 0.2)
        if q:
            qq = q.copy()
            qq.putalpha(int(255 * b))
            img.alpha_composite(qq, (90, 1340))
        f = font("Medium", 34)
        d.text((90 + (330 if q else 0), 1430), cta.upper(), font=f, fill=INK + (int(255 * b),))
        d.line((90 + (330 if q else 0), 1400, 90 + (330 if q else 0) + int(120 * b), 1400), fill=GOLD, width=3)
        d.text((90 + (330 if q else 0), 1490), "Catalog de produse · Ediția 2027", font=font("Light", 30), fill=MUTE + (int(255 * b),))
        return img
    return fn


def kicker(s):
    return (s.upper(), font("SemiBold", 26), GOLD2, 26, 0.0, 7)


# ---------- desen de perete (reel 2) ----------
def wall_scene(title, caption, layout, dur, span="4,00 m"):
    """layout: listă de dreptunghiuri (x, y, w, h) în coordonate 0..1 ale peretelui; 'brau' = linie orizontală."""
    def fn(t, s):
        img = Image.new("RGBA", (W, H), PAPER + (255,))
        img.alpha_composite(LOGO_LIGHT, (84, 150))
        d = ImageDraw.Draw(img)
        lay = text_layer([("COMPOZIȚIE", font("SemiBold", 26), GOLD, 26, 0.0, 7), (title, font("Light", 84), INK, 0, 0.05)],
                         t, x=90, y=330, color=INK)
        img.alpha_composite(lay)
        wx, wy, ww, wh = 90, 560, W - 180, 740
        d.rectangle((wx, wy, wx + ww, wy + wh), fill=(243, 238, 229))
        d.line((wx, wy + wh, wx + ww, wy + wh), fill=INK, width=4)
        d.line((wx, wy, wx + ww, wy), fill=INK, width=2)
        n = len(layout)
        for i, it in enumerate(layout):
            p = clamp((t - 0.15 - i * (0.5 / n)) / 0.16)
            if p <= 0:
                continue
            if it[0] == "brau":
                yy = wy + wh * it[1]
                d.line((wx, yy, wx + ww * ease(p), yy), fill=GOLD, width=8)
                continue
            x, y, w_, h_, wd = it
            x0, y0, x1, y1 = wx + ww * x, wy + wh * y, wx + ww * (x + w_), wy + wh * (y + h_)
            per = 2 * (x1 - x0) + 2 * (y1 - y0)
            L = per * ease(p)
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]
            for a_, b_ in zip(pts, pts[1:]):
                seg = math.dist(a_, b_)
                if L <= 0:
                    break
                r = min(1, L / seg)
                d.line((a_, (a_[0] + (b_[0] - a_[0]) * r, a_[1] + (b_[1] - a_[1]) * r)), fill=INK, width=wd)
                L -= seg
        # cotă sub perete
        q = ease((t - 0.1) / 0.2)
        dy = wy + wh + 44
        d.line((wx, dy, wx + ww, dy), fill=MUTE + (int(255 * q),), width=2)
        for xx in (wx, wx + ww):
            d.line((xx, dy - 14, xx, dy + 14), fill=MUTE + (int(255 * q),), width=2)
        fs = font("Regular", 30)
        lw = fs.getlength(span) + 30
        d.rectangle((W / 2 - lw / 2, dy - 20, W / 2 + lw / 2, dy + 20), fill=PAPER)
        d.text((W / 2 - fs.getlength(span) / 2, dy - 18), span, font=fs, fill=INK + (int(255 * q),))
        c = text_layer([(caption, font("Light", 54), INK, 0, 0.55)], t, x=90, y=1440, color=INK)
        img.alpha_composite(c)
        return img
    return dur, fn


# ---------- reels ----------
def reel1():
    r = Reel("Reel-01-detalii-interior")
    r.add(3.2, photo_scene("3004385-27", [kicker("Interior · 2027"), ("5 detalii care schimbă o cameră", font("Light", 96), None, 0, 0.08)],
                           zoom=(1.08, 1.0), y=1200))
    items = [("3000624-2", "01", "Cornișe decorative", "Linia dintre perete și tavan"),
             ("3050633-5", "02", "Lumină indirectă", "Profile pentru bandă LED"),
             ("3004385-37", "03", "Chenare de perete", "Ritm, proporție și umbră"),
             ("3055877-2", "04", "Panouri de perete", "Textură pe toată suprafața"),
             ("3000556-2", "05", "Rozete de tavan", "Centrul camerei")]
    for i, (k, n, t_, s) in enumerate(items):
        pan = (0.3, 0.5, 0.7, 0.5) if i % 2 == 0 else (0.6, 0.4, 0.4, 0.6)
        r.add(2.6, photo_scene(k, [(t_, font("Light", 86), None, 18, 0.06), (s, font("Light", 40), (235, 228, 214), 0, 0.14)],
                               pan=pan, y=1360, num=n))
    r.add(4.0, end_card("Toate profilele, într-un singur catalog", "Interior · Exterior · 14 ghiduri de alegere și montaj"))
    return r


def reel2():
    r = Reel("Reel-02-compozitie-chenare")
    r.add(3.0, photo_scene("3004386-16", [kicker("Ghid · Chenare de perete"), ("Câte chenare încap pe peretele tău?", font("Light", 92), None, 0, 0.08)],
                           zoom=(1.0, 1.08), y=1180))
    S = 6  # grosime linie chenar
    four = [(0.06, 0.08, 0.26, 0.38, S), (0.37, 0.08, 0.26, 0.38, S), (0.68, 0.08, 0.26, 0.38, S), ("brau", 0.55),
            (0.06, 0.63, 0.26, 0.28, S), (0.37, 0.63, 0.26, 0.28, S), (0.68, 0.63, 0.26, 0.28, S)]
    r.add(*wall_scene("Perete de 4 m", "Trei chenare sus, trei jos și un brâu la mijloc.", four, 4.2))
    two = [(0.08, 0.08, 0.38, 0.84, S), (0.54, 0.08, 0.38, 0.84, S),
           (0.13, 0.14, 0.28, 0.72, 3), (0.59, 0.14, 0.28, 0.72, 3)]
    r.add(*wall_scene("Perete de 2 m", "Două chenare lungi, dublate de un chenar interior subțire.", two, 4.2, "2,00 m"))
    r.add(3.6, photo_scene("3004385-12", [kicker("Reguli de compoziție"), ("8–12 cm între chenare și față de colțuri", font("Light", 70), None, 22, 0.06),
                                           ("+10% profil pentru tăieri la 45°", font("Light", 44), (235, 228, 214), 0, 0.2)],
                           pan=(0.5, 0.3, 0.5, 0.6), y=1200))
    r.add(4.0, end_card("Calculează compoziția pentru peretele tău", "Configuratorul de chenare și ghidul complet, pe site."))
    return r


def reel3():
    r = Reel("Reel-03-fatada-exterior")
    r.add(3.2, photo_scene("bib:11-vila-clasica", [kicker("Exterior · 2027"), ("Fațada începe cu ferestrele", font("Light", 96), None, 0, 0.08)],
                           zoom=(1.0, 1.1), y=1200))
    items = [("bib:13-terasa-ferestre", "Ancadramente", "Cadrul care dă proporție ferestrei"),
             ("bib:16-solbanc-detaliu", "Solbancuri și console", "Accentele ferestrei"),
             ("bib:15-cornisa-acoperis", "Cornișe și brâuri", "Liniile orizontale ale casei"),
             ("bib:14-intrare-pilastri", "Pilaștri și colțare", "Structură și volum")]
    for i, (k, t_, s) in enumerate(items):
        pan = (0.35, 0.5, 0.65, 0.5) if i % 2 == 0 else (0.6, 0.5, 0.4, 0.5)
        r.add(2.6, photo_scene(k, [(t_, font("Light", 86), None, 18, 0.06), (s, font("Light", 40), (235, 228, 214), 0, 0.14)],
                               pan=pan, y=1360, num=f"{i + 9:02d}"))
    r.add(2.6, photo_scene("bib:12-casa-contemporana", [kicker("Sistemul ADRo"), ("Ușoare, rezistente, gata de finisat", font("Light", 80), None, 0, 0.08)],
                           zoom=(1.08, 1.0), y=1300))
    r.add(4.0, end_card("Volumul Exterior", "Ancadramente, solbancuri, cornișe, pilaștri și montaj."))
    return r


def reel4():
    """Răsfoirea catalogului: pagini reale din ediția completă."""
    pdf = HERE / "livrare" / "DecoFlairHub-Catalog-Complet-2027.pdf"
    tmp = Path(tempfile.mkdtemp())
    pages = [1, 3, 9, 10, 4, 71, 75, 77]
    for p in pages:
        subprocess.run(["pdftoppm", "-r", "150", "-png", "-f", str(p), "-l", str(p), "-singlefile", str(pdf), str(tmp / f"p{p}")], check=True)
    imgs = [Image.open(tmp / f"p{p}.png").convert("RGB") for p in pages]
    pw = 760
    imgs = [im.resize((pw, int(im.height * pw / im.width)), Image.LANCZOS) for im in imgs]
    ph = imgs[0].height
    shadow = Image.new("RGBA", (pw + 120, ph + 120), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rectangle((60, 70, 60 + pw, 70 + ph), fill=(40, 30, 20, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    bg = (236, 230, 219)
    labels = ["Ediția completă", "Volumul Interior", "Fișe cu secțiune și dimensiuni", "Toate profilele, pe capitole",
              "Ghid de alegere pentru fiecare capitol", "Volumul Exterior", "Ancadramente pentru ferestre", "Fațada, de la fereastră la cornișă"]
    r = Reel("Reel-04-catalog-2027")
    lg = brand(0.62, dark=False)

    def intro(t, s):
        img = Image.new("RGBA", (W, H), bg + (255,))
        img.alpha_composite(lg, (84, 150))
        img.alpha_composite(text_layer([("CATALOG DE PRODUSE", font("SemiBold", 26), GOLD, 26, 0.0, 7),
                                        ("Noul catalog 2027", font("Light", 110), INK, 30, 0.08),
                                        ("Interior și Exterior. Gata de descărcat, de printat și de trimis.", font("Light", 42), MUTE, 0, 0.22)],
                                       t, x=84, y=720, color=INK))
        return img
    r.add(3.0, intro)
    per = 1.35
    n = len(imgs)

    def flip(t, s):
        img = Image.new("RGBA", (W, H), bg + (255,))
        img.alpha_composite(lg, (84, 150))
        pos = t * n
        i = min(int(pos), n - 1)
        f = pos - i
        x0 = (W - pw) // 2
        y0 = 330
        # pagina anterioară rămâne dedesubt
        if i > 0:
            img.alpha_composite(shadow, (x0 - 60, y0 - 60))
            img.paste(imgs[i - 1], (x0, y0))
        a = ease(f / 0.45)
        dx = int((1 - a) * (W * 0.9))
        img.alpha_composite(shadow, (x0 - 60 + dx, y0 - 60))
        img.paste(imgs[i], (x0 + dx, y0))
        d = ImageDraw.Draw(img)
        la = ease((f - 0.25) / 0.3)
        fnt = font("Light", 46)
        lab = labels[i]
        d.text(((W - fnt.getlength(lab)) / 2, y0 + ph + 70 + int((1 - la) * 20)), lab, font=fnt, fill=INK + (int(255 * la),))
        pn = f"{i + 1:02d} / {n:02d}"
        fs = font("Medium", 24)
        d.text(((W - fs.getlength(pn)) / 2, y0 + ph + 150), pn, font=fs, fill=MUTE)
        return img
    r.add(per * n, flip)
    r.add(4.2, end_card("Descarcă gratuit catalogul", "Ediția completă, volumele Interior și Exterior și 14 ghiduri."))
    return r


def main():
    global SHADE, LOGO_LIGHT
    ap = argparse.ArgumentParser()
    ap.add_argument("--doar", default="1,2,3,4")
    a = ap.parse_args()
    make_symbol_raster()
    SHADE = shade()
    LOGO_LIGHT = brand(0.62, dark=False)
    R = {"1": reel1, "2": reel2, "3": reel3, "4": reel4}
    for k in a.doar.split(","):
        R[k]().render()


if __name__ == "__main__":
    main()
