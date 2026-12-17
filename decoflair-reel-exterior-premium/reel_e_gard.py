"""Reclama E: „Nu l-am demolat. L-am îmbrăcat." Gardul de cărămidă → gard cu profile Deco&Flair.

Înainte/după pe același cadru (fotografiile aliniate de gard_aliniere.py), tipografie 2027:
Inter Display Black + ExtraLight Italic, etichete mono, pastile „sticlă", text în spatele gardului.

    python3 gard_aliniere.py && python3 reel_e_gard.py
"""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

from reels_exterior import (BURGUNDY, CONTACT, GOLD, H, INK, IVORY, ROOT, W, WHITE, Photo, clamp, ease, export,
                            finger, flash, hotspot, inout, lerp, punch, rgba, slider, slider_ui, vignette, window)

F = ROOT / "assets" / "foto"
FD = ROOT / "assets" / "fonts"
LILAC = (196, 190, 236)
CAM = (0.477, 0.485, 1.2)        # cadrul comun al fotografiilor aliniate (zona validă x 150–1280, y 110–1830)

_tf = {}


def tf(kind, size):
    name = {"black": "InterDisplay-Black.otf", "thin": "InterDisplay-ExtraLight.otf", "ital": "InterDisplay-LightItalic.otf",
            "med": "InterDisplay-Medium.otf", "semi": "InterDisplay-SemiBold.otf", "mono": "JetBrainsMono-Medium.ttf"}[kind]
    if (name, size) not in _tf:
        _tf[(name, size)] = ImageFont.truetype(str(FD / name), size)
    return _tf[(name, size)]


# ---------------------------------------------------------------- tipografie 2027


def rise(layer, text, f, x, y, p, fill, a=1.0):
    """Rândul urcă din spatele propriei linii (mască), ca în titlurile editoriale."""
    if p <= 0 or a <= 0:
        return
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    lh = int(f.size * 1.18)
    tmp = Image.new("RGBA", (int(x1) + 60, lh + 30), (0, 0, 0, 0))
    dy = (1 - ease(p)) * lh
    ImageDraw.Draw(tmp).text((30, 10 + dy), text, font=f, fill=rgba(fill, a * clamp(p * 3)))
    layer.alpha_composite(tmp, (int(x) - 30, int(y) - 10))


def meta(layer, x, y, text, a=1.0, color=GOLD, size=24):
    """Etichetă mono, majuscule, cu pătrățel de accent."""
    if a <= 0:
        return
    d = ImageDraw.Draw(layer)
    d.rectangle((x, y + 7, x + 12, y + 19), fill=rgba(color, a))
    f = tf("mono", size)
    cx = x + 26
    for ch in text:
        d.text((cx, y), ch, font=f, fill=rgba(IVORY, a))
        cx += d.textlength(ch, font=f) + 3


def glass(img, layer, box, a=1.0, radius=None):
    """Pastilă „sticlă lichidă": fundal estompat, luminat, cu muchie fină."""
    if a <= 0:
        return
    x0, y0, x1, y1 = [int(v) for v in box]
    radius = radius or (y1 - y0) // 2
    region = img.crop((x0, y0, x1, y1)).convert("RGB").filter(ImageFilter.GaussianBlur(16))
    region = ImageEnhance.Brightness(region).enhance(0.72)
    m = Image.new("L", region.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, x1 - x0 - 1, y1 - y0 - 1), radius=radius, fill=int(255 * a))
    layer.paste(region.convert("RGBA"), (x0, y0), m)
    p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((x0, y0, x1, y1), radius=radius, fill=(255, 255, 255, int(26 * a)),
                                        outline=(255, 255, 255, int(110 * a)), width=2)
    layer.alpha_composite(p)


def glass_pill(img, layer, x, y, text, a=1.0, size=26, dot=None, right=False):
    d = ImageDraw.Draw(layer)
    f = tf("mono", size)
    tw = sum(d.textlength(c, font=f) + 3 for c in text) - 3
    w = tw + 56 + (26 if dot else 0)
    h = size + 34
    if right:
        x -= w
    glass(img, layer, (x, y, x + w, y + h), a)
    cx = x + 28
    if dot:
        d.ellipse((cx, y + h / 2 - 8, cx + 16, y + h / 2 + 8), fill=rgba(dot, a))
        cx += 26
    for ch in text:
        d.text((cx, y + h / 2), ch, font=f, fill=rgba(IVORY, a), anchor="lm")
        cx += d.textlength(ch, font=f) + 3
    return w


def outline_num(layer, x, y, text, size, a=1.0, color=IVORY):
    ImageDraw.Draw(layer).text((x, y), text, font=tf("black", size), fill=(0, 0, 0, 0),
                               stroke_width=3, stroke_fill=rgba(color, a))


def with_shadow(img, txt, strength=0.6, blur=18):
    al = txt.getchannel("A").filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new("RGBA", txt.size, (0, 0, 0, 0))
    sh.putalpha(al.point(lambda v: int(v * strength)))
    img.alpha_composite(sh)
    img.alpha_composite(txt)


_scrim = None


def scrim():
    """Degrade sus pentru lizibilitate, fără panouri grele."""
    global _scrim
    if _scrim is None:
        g = np.zeros((H, 1), np.float32)
        y = np.arange(H)[:, None]
        g = np.clip(1 - y / 900, 0, 1) ** 1.4 * 150
        a = np.repeat(g, W, axis=1).astype(np.uint8)
        _scrim = Image.merge("RGBA", (Image.new("L", (W, H)),) * 3 + (Image.fromarray(a),))
    return _scrim


# ---------------------------------------------------------------- cer: text în spatele gardului


class SkyPhoto(Photo):
    """Fotografie cu masca cerului, pentru text așezat în spatele copacilor și al acoperișurilor."""

    def __init__(self, path, kind):
        super().__init__(path)
        a = np.asarray(self.im)
        hsv = cv2.cvtColor(a, cv2.COLOR_RGB2HSV)
        r, g, b = [a[..., i].astype(int) for i in range(3)]
        if kind == "blue":
            m = (hsv[..., 0] > 95) & (hsv[..., 0] < 130) & (hsv[..., 1] > 70) & (hsv[..., 2] > 90)
        else:                                                # cer înnorat, gri-albăstrui
            m = (hsv[..., 2] > 160) & (hsv[..., 1] < 80) & (b >= r - 4)
        m = m.astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab = cv2.connectedComponents(m)
        top = set(np.unique(lab[: int(self.h * 0.05)])) - {0}
        m = np.isin(lab, list(top)).astype(np.uint8) * 255
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
        self.sky = Image.fromarray(cv2.GaussianBlur(m, (0, 0), 1.5))

    def render_sky(self, cx, cy, z):
        x0, y0, cw, ch = self.box(cx, cy, z)
        return self.sky.resize((W, H), Image.Resampling.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))


def behind(img, txt, sky, strength=0.55):
    """Textul apare doar pe cer: copacii, acoperișurile și stâlpii trec prin fața lui."""
    al = ImageChops_multiply(txt.getchannel("A"), sky)
    t2 = txt.copy()
    t2.putalpha(al)
    with_shadow(img, t2, strength, 14)


def ImageChops_multiply(a, b):
    return Image.fromarray((np.asarray(a, np.float32) * np.asarray(b, np.float32) / 255).astype(np.uint8))


# ---------------------------------------------------------------- scene

HOOK1, HOOK2 = 1.4, 1.5
S_SLIDE = HOOK1 + HOOK2
S_STEPS = S_SLIDE + 5.0
STEP = 1.45
S_DET = S_STEPS + 3 * STEP
S_STREET = S_DET + 3.6
S_HERO = S_STREET + 3.0
S_COLOR = S_HERO + 4.2
S_END = S_COLOR + 3.8
TOTAL = S_END + 6.0
CUTS = [HOOK1, S_SLIDE, S_STEPS, S_STEPS + STEP, S_STEPS + 2 * STEP, S_DET, S_STREET, S_HERO, S_COLOR, S_END]

STEPS = [("01", "Înainte", "cărămidă aparentă, capace de țiglă"),
         ("02", "Montaj profile", "stâlpi îmbrăcați, plăci cu bosaje"),
         ("03", "Finisaj final", "vopsit, panouri accentuate în alb")]
SPOTS = [(610, 640, "Capac stâlp gard"), (460, 792, "Capac de gard"), (540, 1090, "Plăci cu bosaje"),
         (250, 960, "Panou decorativ")]
PRODUCTS = "Capace stâlp  ·  Capace gard  ·  Plăci cu bosaje  ·  Panouri"


def end_2027(bg, local):
    k = ease(local / 0.6)
    img = bg.filter(ImageFilter.GaussianBlur(24 * k)).convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), rgba(INK, 0.82 * k)))
    txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(txt)

    def f(delay, dur=0.45):
        return ease((local - delay) / dur)

    meta(txt, 84, 250, "DECO & FLAIR  ·  EXTERIOR 2027", f(0.15))
    rise(txt, "Garduri care", tf("black", 104), 80, 300, f(0.3, 0.5), IVORY)
    rise(txt, "fac impresie.", tf("ital", 104), 80, 420, f(0.45, 0.5), GOLD)
    d.text((84, 580), PRODUCTS, font=tf("med", 29), fill=rgba(IVORY, 0.85 * f(0.8)))
    d.line((84, 640, 84 + 912 * f(0.9, 0.6), 640), fill=rgba(IVORY, 0.35), width=2)

    rows = [("ONLINE", CONTACT["site"]), ("TELEFON / WHATSAPP", CONTACT["tel"]), ("EMAIL", CONTACT["mail"])]
    for i, (lab, val) in enumerate(rows):
        a = f(1.1 + i * 0.25)
        y = 700 + i * 160
        dx = 40 * (1 - a)
        if i == 1:
            p = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(p).rounded_rectangle((60 + dx, y - 8, 1020 + dx, y + 132), radius=34, fill=rgba(BURGUNDY, 0.95 * a))
            txt.alpha_composite(p)
        else:
            glass(img, txt, (60 + dx, y - 8, 1020 + dx, y + 132), a, radius=34)
        meta(txt, 100 + dx, y + 18, lab, a, color=IVORY if i == 1 else GOLD, size=22)
        d.text((100 + dx, y + 52), val, font=tf("black", 54), fill=rgba(IVORY, a))
    a = f(2.0)
    pulse = 1 + 0.035 * math.sin(max(0, local - 2.0) * 6)
    d.text((W / 2, 1240), "Consultanță gratuită", font=tf("black", int(50 * pulse)), fill=rgba(GOLD, a), anchor="ma")
    d.text((W / 2, 1310), "Trimite-ne o poză cu gardul tău pe WhatsApp", font=tf("ital", 36),
           fill=rgba(IVORY, f(2.3)), anchor="ma")
    with_shadow(img, txt, 0.4, 12)
    return img


def build():
    before = Photo(F / "gard-inainte-aliniat.jpg")
    beige = Photo(F / "gard-31.jpg")
    final = Photo(F / "gard-final-aliniat.jpg")
    det = Photo(F / "gard-28.jpg")
    street = Photo(F / "gard-27.jpg")
    hero = SkyPhoto(F / "gard-29.jpg", "grey")
    front_beige = Photo(F / "gard-30.jpg")
    aligned = [before, beige, final]

    def frame(t):
        txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))       # text (primește umbră)
        ui = Image.new("RGBA", (W, H), (0, 0, 0, 0))        # elemente interactive
        d = ImageDraw.Draw(txt)
        pz = punch(t, CUTS)
        sky_txt = None
        if t < HOOK1:                                        # hook 1: gardul vechi
            l = t / HOOK1
            img = before.render(CAM[0], CAM[1], CAM[2] * (1.12 - 0.07 * ease(l)))
            img = ImageEnhance.Color(img).enhance(0.8).convert("RGBA")
            img.alpha_composite(scrim())
            meta(txt, 84, 250, "ÎNAINTE  ·  GARD DIN CĂRĂMIDĂ", ease(t / 0.25))
            rise(txt, "Nu l-am", tf("black", 150), 76, 300, t / 0.4, IVORY)
            rise(txt, "demolat.", tf("black", 150), 76, 470, (t - 0.25) / 0.4, IVORY)
        elif t < S_SLIDE:                                    # hook 2: același gard, îmbrăcat
            l = (t - HOOK1) / HOOK2
            z = CAM[2] * (1.05 - 0.03 * l)
            k = inout(clamp(l / 0.3))
            sx = int(k * W)
            a_img = beige.render(CAM[0], CAM[1], z + pz)
            b_img = before.render(CAM[0], CAM[1], z + pz)
            img = a_img.copy()
            if sx < W:
                img.paste(b_img.crop((sx, 0, W, H)), (sx, 0))
            img = img.convert("RGBA")
            img.alpha_composite(scrim())
            if 0 < k < 1:
                ImageDraw.Draw(ui).rectangle((sx - 3, 0, sx + 3, H), fill=rgba(WHITE, 0.9))
            meta(txt, 84, 250, "DUPĂ  ·  PROFILE DECO&FLAIR", ease((l - 0.25) / 0.15))
            rise(txt, "L-am", tf("black", 150), 76, 300, (l - 0.2) / 0.25, IVORY)
            rise(txt, "îmbrăcat.", tf("ital", 150), 72, 466, (l - 0.32) / 0.25, GOLD)
        elif t < S_STEPS:                                    # glisor înainte / după
            l = (t - S_SLIDE) / (S_STEPS - S_SLIDE)
            z = CAM[2] * (1.0 + 0.04 * l)
            if l < 0.15:
                sp = lerp(1.0, 0.5, ease(l / 0.15))
            elif l < 0.45:
                sp = lerp(0.5, 0.86, inout((l - 0.15) / 0.3))
            elif l < 0.75:
                sp = lerp(0.86, 0.18, inout((l - 0.45) / 0.3))
            else:
                sp = lerp(0.18, 0.0, inout((l - 0.75) / 0.2))
            img, sx = slider(before.render(CAM[0], CAM[1], z), final.render(CAM[0], CAM[1], z), sp)
            img = img.convert("RGBA")
            img.alpha_composite(scrim())
            img.alpha_composite(vignette())
            uia = ease(l / 0.08) * (1 - ease((l - 0.93) / 0.07))
            slider_ui(ui, sx, uia, y=1180)
            finger(ui, sx, 1180, 0.6, uia)
            glass_pill(img, ui, 60, 1480, "ÎNAINTE", 1 if sx > 200 else 0, dot=(150, 80, 70))
            glass_pill(img, ui, W - 60, 1480, "DUPĂ", 1 if sx < W - 200 else 0, dot=LILAC, right=True)
            meta(txt, 84, 250, "GLISEAZĂ  ←  →", 1)
            rise(txt, "Același gard.", tf("black", 112), 76, 296, 1, IVORY)
            rise(txt, "Altă clasă.", tf("ital", 112), 76, 424, (l - 0.05) / 0.12, GOLD)
        elif t < S_DET:                                      # procesul în 3 etape, același cadru
            k = min(2, int((t - S_STEPS) // STEP))
            s0 = S_STEPS + k * STEP
            l = (t - s0) / STEP
            z = CAM[2] * (1.02 + 0.03 * ((t - S_STEPS) / (3 * STEP))) + pz
            img = aligned[k].render(CAM[0], CAM[1], z)
            if k > 0 and l < 0.22:
                img = Image.blend(aligned[k - 1].render(CAM[0], CAM[1], z), img, inout(l / 0.22))
            img = img.convert("RGBA")
            img.alpha_composite(scrim())
            num, title, sub = STEPS[k]
            meta(txt, 84, 250, f"PROCESUL  ·  ETAPA {num} / 03", 1)
            outline_num(txt, 70, 290, num, 230, ease(l / 0.25))
            rise(txt, title, tf("black", 84), 400, 318, l / 0.25, IVORY)
            rise(txt, sub, tf("ital", 34), 404, 432, (l - 0.1) / 0.25, IVORY)
            for j in range(3):                               # bara de progres
                x0 = 84 + j * 310
                ImageDraw.Draw(ui).rounded_rectangle((x0, 560, x0 + 290, 566), radius=3, fill=rgba(WHITE, 0.3))
                fill = 1 if j < k else (ease(l / 0.9) if j == k else 0)
                if fill > 0:
                    ImageDraw.Draw(ui).rounded_rectangle((x0, 560, x0 + 290 * fill, 566), radius=3, fill=rgba(IVORY, 1))
        elif t < S_STREET:                                   # detaliile
            l = (t - S_DET) / (S_STREET - S_DET)
            cam = (lerp(0.40, 0.42, inout(l)), lerp(0.56, 0.54, inout(l)), lerp(1.0, 1.08, inout(l)) + pz)
            img = det.render(*cam).convert("RGBA")
            img.alpha_composite(scrim())
            img.alpha_composite(vignette())
            meta(txt, 84, 250, "DETALII  ·  ATINGE PUNCTELE", 1)
            rise(txt, "Fiecare piesă", tf("black", 100), 76, 296, l / 0.12, IVORY)
            rise(txt, "contează.", tf("ital", 100), 76, 410, (l - 0.06) / 0.12, GOLD)
            for j, (px, py, lab) in enumerate(SPOTS):
                x, y = det.to_screen(px, py, *cam)
                aj = ease((t - S_DET - 0.35 - j * 0.45) / 0.25)
                if aj <= 0 or not (60 < x < W - 60 and 600 < y < 1440):
                    continue
                hotspot(ui, x, y, t, None, aj)
                side = -1 if x > W * 0.6 else 1
                lx = x + side * 52
                ImageDraw.Draw(ui).line((x + side * 34, y, lx, y), fill=rgba(WHITE, aj), width=3)
                fm = tf("mono", 26)
                tw = ImageDraw.Draw(ui).textlength(lab.upper(), font=fm)
                bx = lx if side > 0 else lx - tw - 52
                glass(img, ui, (bx, y - 28, bx + tw + 52, y + 28), aj)
                ImageDraw.Draw(ui).text((bx + 26, y), lab.upper(), font=fm, fill=rgba(IVORY, aj), anchor="lm")
        elif t < S_HERO:                                     # beneficii, perspectivă de stradă
            l = (t - S_STREET) / (S_HERO - S_STREET)
            cam = (lerp(0.5, 0.56, inout(l)), 0.56, lerp(1.04, 1.14, inout(l)) + pz)
            img = street.render(*cam).convert("RGBA")
            img.alpha_composite(scrim())
            meta(txt, 84, 250, "DE CE PROFILE DECORATIVE", 1)
            for j, line in enumerate(["Fără demolare.", "Fără moloz.", "Montaj rapid."]):
                p = (l - 0.08 - j * 0.16) / 0.14
                rise(txt, line, tf("black" if j == 0 else "thin", 96), 76, 296 + j * 112, p, IVORY if j else GOLD)
        elif t < S_COLOR:                                    # prima impresie, text în spatele gardului
            l = (t - S_HERO) / (S_COLOR - S_HERO)
            cam = (0.5, lerp(0.5, 0.52, l), lerp(1.0, 1.07, inout(l)) + pz)
            img = hero.render(*cam).convert("RGBA")
            sky = hero.render_sky(*cam)
            meta(txt, 84, 420, "GARDUL ESTE", ease(l / 0.1), color=BURGUNDY)
            sky_txt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            rise(sky_txt, "PRIMA", tf("black", 300), 40, 470, (l - 0.05) / 0.18, WHITE)
            rise(txt, "impresie despre", tf("ital", 66), 80, 1290, (l - 0.3) / 0.15, IVORY)
            rise(txt, "casa ta.", tf("black", 66), 80, 1366, (l - 0.38) / 0.15, IVORY)
        elif t < S_END:                                      # culoarea o alegi tu
            l = (t - S_COLOR) / (S_END - S_COLOR)
            z = 1.02 + 0.04 * l
            a_img = front_beige.render(0.5, 0.555, z)
            b_img = hero.render(0.5, 0.52, z)
            k = inout(clamp((l - 0.35) / 0.3))
            sx = int(k * W)
            img = b_img.copy()
            if sx < W:
                img.paste(a_img.crop((sx, 0, W, H)), (sx, 0))
            img = img.convert("RGBA")
            img.alpha_composite(scrim())
            if 0 < k < 1:
                ImageDraw.Draw(ui).rectangle((sx - 3, 0, sx + 3, H), fill=rgba(WHITE, 0.9))
            meta(txt, 84, 250, "FINISAJ  ·  LA ALEGERE", 1)
            rise(txt, "Culoarea?", tf("black", 120), 76, 296, l / 0.12, IVORY)
            rise(txt, "O alegi tu.", tf("ital", 120), 76, 430, (l - 0.08) / 0.12, GOLD)
            act = k > 0.5
            glass_pill(img, ui, 60, 1480, "GREIGE", 1 if not act else 0.45, dot=(200, 190, 175))
            glass_pill(img, ui, W - 60, 1480, "LAVANDĂ + ALB", 1 if act else 0.45, dot=LILAC, right=True)
        else:
            if not hasattr(frame, "bg"):
                frame.bg = hero.render(0.5, 0.52, 1.06)
            return end_2027(frame.bg, t - S_END).convert("RGB")
        if sky_txt is not None:
            behind(img, sky_txt, sky)
        with_shadow(img, txt)
        img.alpha_composite(ui)
        flash(img, t, CUTS, strength=0.4)
        return img.convert("RGB")

    return frame


def cover(out):
    """Coperta TikTok: jumătate înainte, jumătate după, pe același cadru."""
    before, final = Photo(F / "gard-inainte-aliniat.jpg"), Photo(F / "gard-final-aliniat.jpg")
    img, sx = slider(before.render(*CAM), final.render(*CAM), 0.5)
    img = img.convert("RGBA")
    img.alpha_composite(scrim())
    txt, ui = Image.new("RGBA", (W, H), (0, 0, 0, 0)), Image.new("RGBA", (W, H), (0, 0, 0, 0))
    slider_ui(ui, sx, 1, y=1180)
    meta(txt, 84, 250, "ÎNAINTE / DUPĂ  ·  GARD", 1)
    rise(txt, "Nu l-am", tf("black", 150), 76, 300, 1, IVORY)
    rise(txt, "demolat.", tf("ital", 150), 76, 470, 1, GOLD)
    glass_pill(img, ui, 60, 1480, "ÎNAINTE", 1, dot=(150, 80, 70))
    glass_pill(img, ui, W - 60, 1480, "DUPĂ", 1, dot=LILAC, right=True)
    with_shadow(img, txt)
    img.alpha_composite(ui)
    img.convert("RGB").save(out, quality=90)


if __name__ == "__main__":
    cover(ROOT / "reel" / "coperta-e.jpg")
    stills = [0.9, 2.5, 5.0, 8.4, 9.9, 11.4, 14.3, 17.0, 19.6, 21.8, 23.4, 25.8, TOTAL - 1.0]
    export(build(), TOTAL, CUTS, ROOT / "reel" / "reel-e-gard.mp4", stills)
