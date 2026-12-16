"""Două reclame TikTok 9:16 pentru profilele decorative de exterior Deco&Flair.

A „transformare": înainte/după cu glisor, montaj accelerat, lista produselor, seara.
B „anatomie":     5 puncte interactive pe fațadă, fiecare deschide un produs în detaliu.

Ambele: 1080x1920, 30 fps, muzică originală, end card cu toate datele de contact.

    python3 reels_exterior.py --photos DIR_FOTO --video FILMARE.mp4 [--only a|b]
DIR_FOTO conține fotografiile 1.jpg ... 19.jpg primite pe 16.12.2026.
"""
import argparse
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "decoflair-reels-2027"))
from render import write_music  # noqa: E402

FONTS = ROOT.parent / "etichete-mostre" / "premium" / "assets"
W, H, FPS = 1080, 1920, 30
IVORY, GOLD, BURGUNDY, INK = (248, 241, 229), (221, 195, 145), (173, 62, 84), (24, 20, 18)
WHITE = (255, 255, 255)

CONTACT = {
    "site": "decoflair.ro",
    "tel": "0765 740 280",
    "mail": "office@decoflair.ro",
}

# ---------------------------------------------------------------- utilitare


_fonts = {}


def font(kind, size):
    name = {"serif": "font-0.ttf", "sans2": "font-1.ttf", "sans": "font-2.ttf", "bold": "font-3.ttf"}[kind]
    if (name, size) not in _fonts:
        _fonts[(name, size)] = ImageFont.truetype(str(FONTS / name), size)
    return _fonts[(name, size)]


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def inout(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def window(t, s, e, fade=0.3):
    return min(ease((t - s) / fade), ease((e - t) / fade))


def rgba(c, a):
    return tuple(c[:3]) + (int(clamp(a) * 255),)


def spaced(d, xy, text, size, fill, a=1.0, gap=4, kind="bold", anchor_center=False):
    f = font(kind, size)
    widths = [d.textlength(ch, font=f) + gap for ch in text]
    x, y = xy
    if anchor_center:
        x -= (sum(widths) - gap) / 2
    for ch, w in zip(text, widths):
        d.text((x, y), ch, font=f, fill=rgba(fill, a))
        x += w
    return x


def shadow_text(layer, xy, text, f, fill, a=1.0, anchor="la", blur=12, strength=0.75):
    if a <= 0:
        return
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 3, xy[1] + 5), text, font=f, fill=(0, 0, 0, int(255 * strength * a)), anchor=anchor)
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=rgba(fill, a), anchor=anchor)


def panel(layer, box, a=1.0, radius=28, color=INK, alpha=0.78, accent=True):
    p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    d.rounded_rectangle(box, radius=radius, fill=rgba(color, alpha * a))
    if accent:
        d.rectangle((box[0], box[1] + 30, box[0] + 8, box[3] - 30), fill=rgba(BURGUNDY, a))
    layer.alpha_composite(p)


def pill(layer, x, y, text, size=34, a=1.0, bg=INK, fg=IVORY, bg_alpha=0.8, kind="bold", center=False, pad=28):
    d = ImageDraw.Draw(layer)
    f = font(kind, size)
    tw = d.textlength(text, font=f)
    w, h = tw + 2 * pad, size + 30
    if center:
        x -= w / 2
    p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((x, y, x + w, y + h), radius=h / 2, fill=rgba(bg, bg_alpha * a))
    layer.alpha_composite(p)
    ImageDraw.Draw(layer).text((x + pad, y + h / 2), text, font=f, fill=rgba(fg, a), anchor="lm")
    return w


def brand(d, x, y, a=1.0, size=24, center=False):
    f = font("bold", size)
    label = "DECO & FLAIR"
    tw = sum(d.textlength(c, font=f) + 5 for c in label) - 5
    if center:
        x = x - (tw + 22) / 2
    d.rectangle((x, y, x + 7, y + size + 6), fill=rgba(BURGUNDY, a))
    spaced(d, (x + 22, y + 2), label, size, IVORY, a, gap=5)


_vig = None


def vignette():
    global _vig
    if _vig is None:
        g = Image.new("L", (W, H))
        d = ImageDraw.Draw(g)
        for y in range(H):
            top = clamp(1 - y / 820) ** 1.7 * 165
            bot = clamp((y - 1300) / 620) ** 1.8 * 150
            d.line((0, y, W, y), fill=int(min(210, top + bot)))
        _vig = Image.merge("RGBA", (Image.new("L", (W, H)),) * 3 + (g,))
    return _vig


def headline(layer, l1, l2, a, a2, size2=100, y=220):
    if a <= 0:
        return
    panel(layer, (40, y, 960, y + 270), a)
    d = ImageDraw.Draw(layer)
    d.text((82, y + 22), l1, font=font("serif", 100), fill=rgba(IVORY, a))
    d.text((82, y + 128), l2, font=font("serif", size2), fill=rgba(GOLD, a2 * a))


# ---------------------------------------------------------------- imagini


class Photo:
    def __init__(self, path):
        im = Image.open(path).convert("RGB")
        im = ImageEnhance.Contrast(im).enhance(1.07)
        im = ImageEnhance.Color(im).enhance(1.12)
        self.im = im
        self.w, self.h = im.size
        self.base = max(W / self.w, H / self.h)

    def box(self, cx, cy, z):
        cw, ch = W / (self.base * z), H / (self.base * z)
        x0 = clamp(cx * self.w - cw / 2, 0, self.w - cw)
        y0 = clamp(cy * self.h - ch / 2, 0, self.h - ch)
        return x0, y0, cw, ch

    def render(self, cx, cy, z):
        x0, y0, cw, ch = self.box(cx, cy, z)
        return self.im.resize((W, H), Image.Resampling.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))

    def to_screen(self, px, py, cx, cy, z):
        x0, y0, cw, ch = self.box(cx, cy, z)
        return (px - x0) / cw * W, (py - y0) / ch * H


def move(a, b, k):
    return tuple(lerp(x, y, k) for x, y in zip(a, b))


class Video:
    """Segment din filmare, gradat și mărit de ffmpeg, citit cadru cu cadru."""

    def __init__(self, src, start, end, speed):
        self.args = (src, start, end, speed)
        self.proc = None
        self.last = None

    def next(self):
        if self.proc is None:
            src, s, e, sp = self.args
            vf = (f"trim={s}:{e},setpts=(PTS-STARTPTS)/{sp},fps={FPS},"
                  f"scale={W}:-2:flags=lanczos,crop={W}:min(ih\\,{H}),pad={W}:{H}:0:(oh-ih)/2,"
                  "eq=contrast=1.08:saturation=1.14:gamma=0.98,"
                  "colorbalance=rs=0.03:bs=-0.03:rm=0.02:bm=-0.02,unsharp=5:5:0.8")
            self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", vf, "-an",
                                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        buf = self.proc.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), buf)
        return self.last


# ---------------------------------------------------------------- elemente interactive


def hotspot(layer, x, y, t, label=None, a=1.0, active=False):
    d = ImageDraw.Draw(layer)
    for k in range(2):
        ph = ((t * 1.1 + k * 0.5) % 1.0)
        r = 32 + 60 * ph
        d.ellipse((x - r, y - r, x + r, y + r), outline=rgba(WHITE, a * (1 - ph) * 0.9), width=4)
    r = 34 if not active else 42
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(BURGUNDY if active else WHITE, a))
    if label:
        d.text((x, y + 1), label, font=font("bold", 30), fill=rgba(WHITE if active else INK, a), anchor="mm")


def finger(layer, x, y, press, a=1.0):
    """Indicator de atingere: cerc care se micșorează la apăsare."""
    d = ImageDraw.Draw(layer)
    r = 40 - 12 * press
    d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(WHITE, a * 0.55), outline=rgba(WHITE, a), width=3)
    if press > 0.6:
        rr = 40 + 60 * (press - 0.6) / 0.4
        d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=rgba(WHITE, a * (1 - (press - 0.6) / 0.4)), width=3)


def slider(before, after, split):
    sx = int(clamp(split, 0, 1) * W)
    img = after.copy()
    if sx > 0:
        img.paste(before.crop((0, 0, sx, H)), (0, 0))
    return img, sx


def slider_ui(layer, sx, a=1.0, y=1080):
    d = ImageDraw.Draw(layer)
    d.rectangle((sx - 3, 0, sx + 3, H), fill=rgba(WHITE, a))
    d.ellipse((sx - 46, y - 46, sx + 46, y + 46), fill=rgba(WHITE, a))
    d.polygon([(sx - 12, y - 16), (sx - 30, y), (sx - 12, y + 16)], fill=rgba(INK, a))
    d.polygon([(sx + 12, y - 16), (sx + 30, y), (sx + 12, y + 16)], fill=rgba(INK, a))


def flash(img, t, cuts, dur=0.14, strength=0.55):
    for c in cuts:
        if 0 <= t - c < dur:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * strength * (1 - (t - c) / dur)))))


def punch(t, cuts, amount=0.08, dur=0.4):
    for c in cuts:
        if 0 <= t - c < dur:
            return amount * (1 - ease((t - c) / dur))
    return 0


# ---------------------------------------------------------------- end card comun


def end_card(bg, local, title=("Profile decorative", "de exterior"),
             cta=("Consultanță gratuită", "Trimite-ne o poză cu fațada ta pe WhatsApp")):
    k = ease(local / 0.6)
    img = bg.filter(ImageFilter.GaussianBlur(22 * k)).convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), rgba(INK, 0.84 * k)))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    def f(delay, dur=0.45):
        return ease((local - delay) / dur)

    d.rectangle((W / 2 - 4, 250, W / 2 + 4, 250 + 80 * f(0.1)), fill=rgba(BURGUNDY, f(0.1)))
    brand(d, W / 2, 360, f(0.2), 40, center=True)
    d.text((W / 2, 450), title[0], font=font("serif", 88), fill=rgba(IVORY, f(0.4)), anchor="ma")
    d.text((W / 2, 548), title[1], font=font("serif", 88), fill=rgba(GOLD, f(0.55)), anchor="ma")
    d.text((W / 2, 680), "Cornișe · Ancadramente · Bosaje · Brâuri", font=font("sans", 34), fill=rgba(IVORY, f(0.8)), anchor="ma")
    d.text((W / 2, 728), "Solbancuri · Arcade · Termosistem decorativ", font=font("sans", 34), fill=rgba(IVORY, f(0.9)), anchor="ma")

    rows = [("ONLINE", CONTACT["site"]), ("TELEFON / WHATSAPP", CONTACT["tel"]), ("EMAIL", CONTACT["mail"])]
    for i, (lab, val) in enumerate(rows):
        a = f(1.15 + i * 0.25)
        y = 820 + i * 150
        dx = 40 * (1 - a)
        p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        ImageDraw.Draw(p).rounded_rectangle((150 + dx, y, 930 + dx, y + 126), radius=24,
                                            fill=rgba(BURGUNDY if i == 1 else (52, 44, 40), a * 0.95))
        layer.alpha_composite(p)
        spaced(d, (190 + dx, y + 22), lab, 22, GOLD if i != 1 else IVORY, a, gap=4)
        d.text((190 + dx, y + 56), val, font=font("bold", 46), fill=rgba(IVORY, a))
    a = f(2.0)
    pulse = 1 + 0.04 * math.sin(max(0, local - 2.0) * 6)
    d.text((W / 2, 1300), cta[0], font=font("bold", int(44 * pulse)), fill=rgba(GOLD, a), anchor="ma")
    d.text((W / 2, 1362), cta[1], font=font("sans", 34), fill=rgba(IVORY, f(2.3)), anchor="ma")
    img.alpha_composite(layer)
    return img


# ---------------------------------------------------------------- clip A: transformarea


def clip_a(P, video_src):
    vid = Video(video_src, 26.0, 55.0, 5.8)          # schele → fațadă finită, ~5 s
    S = [0, 1.5, 3.6, 8.6, 13.6, 18.6, 23.0, 25.4]    # începuturi de scenă
    TOTAL = 31.0
    cuts = S[1:]

    def frame(t):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        pz = punch(t, cuts)
        if t < S[1]:                                  # hook 1: gri
            l = t / S[1]
            img = P[6].render(0.5, 0.55, 1.25 + 0.12 * l + 0.03 * math.sin(t * 40) * (1 - l))
            img = ImageEnhance.Color(img).enhance(0.35)
            img = img.convert("RGBA"); img.alpha_composite(vignette())
            panel(layer, (40, 220, 960, 620), ease(t / 0.2))
            pill(layer, 70, 250, "ÎNAINTE", 28, ease(t / 0.2), bg=(90, 90, 90))
            shadow_text(layer, (66, 330), "Fațada asta", font("serif", 112), IVORY, ease(t / 0.25))
            shadow_text(layer, (66, 450), "era gri.", font("serif", 112), IVORY, ease((t - 0.35) / 0.25))
        elif t < S[2]:                                # hook 2: seara
            l = (t - S[1]) / (S[2] - S[1])
            img = P[7].render(0.62, 0.5, 1.55 - 0.3 * ease(l) + pz).convert("RGBA")
            img.alpha_composite(vignette())
            panel(layer, (40, 220, 960, 720), 1)
            pill(layer, 70, 250, "DUPĂ", 28, 1, bg=BURGUNDY)
            shadow_text(layer, (66, 330), "Acum arată", font("serif", 112), IVORY, ease(l / 0.15))
            shadow_text(layer, (66, 450), "așa.", font("serif", 150), GOLD, ease((l - 0.12) / 0.15))
            a = ease((l - 0.55) / 0.2)
            shadow_text(layer, (70, 640), "Glisează să vezi cum ↓", font("bold", 40), IVORY, a)
        elif t < S[4]:                                # două glisoare înainte / după
            i = 0 if t < S[3] else 1
            s0 = S[3 + i - 1] if i else S[2]
            l = (t - s0) / 5.0
            pair = [(P[17], P[4], (0.5, 0.42, 1.05), (0.52, 0.45, 1.05)), (P[12], P[18], (0.48, 0.5, 1.0), (0.48, 0.5, 1.0))][i]
            bz = 1 + 0.05 * l + pz
            b = pair[0].render(pair[2][0], pair[2][1], pair[2][2] * bz)
            a_ = pair[1].render(pair[3][0], pair[3][1], pair[3][2] * bz)
            # glisorul: intră, merge stânga, revine la mijloc, termină pe „după”
            if l < 0.12:
                sp = 1.0 - 0.1 * ease(l / 0.12)
            elif l < 0.45:
                sp = lerp(0.9, 0.12, inout((l - 0.12) / 0.33))
            elif l < 0.7:
                sp = lerp(0.12, 0.55, inout((l - 0.45) / 0.25))
            else:
                sp = lerp(0.55, 0.0, inout((l - 0.7) / 0.25))
            img, sx = slider(b, a_, sp)
            img = img.convert("RGBA"); img.alpha_composite(vignette())
            slider_ui(layer, sx, ease(l / 0.08) * (1 - ease((l - 0.93) / 0.07)))
            finger(layer, sx, 1080, 0.6 if 0.12 < l < 0.93 else 0, ease(l / 0.08) * (1 - ease((l - 0.9) / 0.08)))
            pill(layer, 60, 1500, "ÎNAINTE", 28, 1 if sx > 200 else 0, bg=(80, 80, 80))
            pill(layer, W - 300, 1500, "DUPĂ", 28, 1 if sx < W - 200 else 0, bg=BURGUNDY)
            heads = [("Același colț.", "Cornișă · ancadramente · brâu"), ("Aceeași intrare.", "Bosaje · arcadă · ancadrament rotund")][i]
            panel(layer, (40, 220, 900, 470), ease((t - s0) / 0.35))
            spaced(ImageDraw.Draw(layer), (84, 250), f"TRANSFORMARE 0{i + 1}/02", 24, GOLD, ease((t - s0) / 0.35))
            ImageDraw.Draw(layer).text((82, 290), heads[0], font=font("serif", 88), fill=rgba(IVORY, ease((t - s0) / 0.35)))
            ImageDraw.Draw(layer).text((84, 398), heads[1], font=font("sans", 38), fill=rgba(IVORY, ease((t - s0 - 0.25) / 0.35)))
        elif t < S[5]:                                # montaj accelerat
            l = (t - S[4]) / 5.0
            img = vid.next()
            z = 1.04 + 0.05 * l + pz
            img = img.resize((W, H), Image.Resampling.BILINEAR,
                             box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W * (1 + 1 / z) / 2, H * (1 + 1 / z) / 2)).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S[4], S[5] + 0.2)
            panel(layer, (40, 220, 900, 470), a)
            spaced(ImageDraw.Draw(layer), (84, 250), "PE ȘANTIER", 24, GOLD, a)
            ImageDraw.Draw(layer).text((82, 290), "Montaj direct", font=font("serif", 88), fill=rgba(IVORY, a))
            ImageDraw.Draw(layer).text((84, 398), "pe fațadă, fără piatră grea", font=font("sans", 38), fill=rgba(IVORY, a))
            pill(layer, 60, 1500, "x6  TIMELAPSE", 28, a, bg=BURGUNDY)
        elif t < S[6]:                                # produsele
            l = (t - S[5]) / (S[6] - S[5])
            img = P[14].render(lerp(0.35, 0.6, inout(l)), 0.5, 1.12 + pz).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S[5], S[6] + 0.2)
            headline(layer, "Tot ce vezi", "pe fațadă:", a, 1)
            items = ["Cornișe", "Ancadramente ferestre", "Bosaje & termosistem", "Brâu de soclu", "Ancadrament rotund", "Arcade & stâlpi"]
            for k, it in enumerate(items):
                ak = ease((t - S[5] - 0.4 - k * 0.38) / 0.3) * a
                if ak > 0:
                    x = 66 - 40 * (1 - ak)
                    w = pill(layer, x, 510 + k * 86, "      " + it, 36, ak)
                    dd = ImageDraw.Draw(layer)
                    dd.ellipse((x + 26, 510 + k * 86 + 22, x + 48, 510 + k * 86 + 44), fill=rgba(GOLD, ak))
        elif t < S[7]:                                # lumina pe relief
            l = (t - S[6]) / (S[7] - S[6])
            img = P[9].render(0.6, 0.55, 1.18 - 0.08 * l + pz).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S[6], S[7] + 0.2)
            headline(layer, "Detalii de vilă.", "Fără piatră grea.", a, ease((t - S[6] - 0.5) / 0.3), 88)
        else:
            if not hasattr(frame, "bg"):
                frame.bg = P[7].render(0.62, 0.5, 1.25)
            img = end_card(frame.bg, t - S[7])
            return img.convert("RGB")
        img.alpha_composite(layer)
        flash(img, t, cuts)
        return img.convert("RGB")

    return frame, TOTAL, S


# ---------------------------------------------------------------- clip B: anatomia fațadei


SPOTS = [  # pe fotografia 18 (1600x1200)
    ("01", 1000, 222, "Cornișe", "umbră elegantă sub streașină", 16, (0.55, 0.32, 1.25), (0.6, 0.25, 1.4)),
    ("02", 760, 330, "Ancadramente", "ferestre cu ramă de vilă", 4, (0.25, 0.55, 1.1), (0.3, 0.5, 1.25)),
    ("03", 860, 600, "Bosaje", "relief de piatră, termosistem", 15, (0.45, 0.6, 1.1), (0.4, 0.55, 1.25)),
    ("04", 1150, 420, "Ancadrament rotund", "fereastra-medalion a fațadei", 13, (0.32, 0.38, 1.6), (0.4, 0.45, 1.3)),
    ("05", 1090, 1088, "Brâu de soclu", "linie curată la bază", 10, (0.5, 0.8, 1.3), (0.42, 0.88, 1.5)),
]


def clip_b(P, video_src):
    vid = Video(video_src, 38.0, 54.0, 4.0)           # măturare finală pe fațadă, ~4 s
    HOOK, MAP, DET = 2.8, 3.4, 3.3
    S_DET = [HOOK + MAP + k * DET for k in range(5)]
    S_VID = S_DET[-1] + DET
    S_NIGHT = S_VID + 3.6
    S_END = S_NIGHT + 2.6
    TOTAL = S_END + 5.6
    cuts = [HOOK, *S_DET, S_VID, S_NIGHT, S_END]
    front = P[18]

    def frame(t):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pz = punch(t, cuts)
        if t < HOOK:                                       # hook: zoom-out din detaliu
            l = t / HOOK
            z = lerp(3.2, 1.05, ease(l * 1.15))
            cx, cy = lerp(1040 / 1600, 0.5, ease(l * 1.15)), lerp(240 / 1200, 0.5, ease(l * 1.15))
            img = front.render(cx, cy, z).convert("RGBA")
            img.alpha_composite(vignette())
            a = ease((t - 0.1) / 0.3)
            panel(layer, (40, 200, 960, 780), a)
            sc = 1 + 0.25 * (1 - ease((t - 0.1) / 0.35))
            d.text((80, 215), "5", font=font("bold", int(260 * sc)), fill=rgba(GOLD, a))
            d.text((300, 262), "detalii care", font=font("serif", 84), fill=rgba(IVORY, a))
            d.text((300, 360), "fac o casă", font=font("serif", 84), fill=rgba(IVORY, ease((t - 0.35) / 0.3)))
            d.text((82, 540), "să arate ca o VILĂ", font=font("bold", 64), fill=rgba(IVORY, ease((t - 0.6) / 0.3)))
            pill(layer, 82, 660, "Rămâi până la #5", 32, ease((t - 1.3) / 0.3), bg=BURGUNDY)
        elif t < S_DET[0]:                                 # harta cu puncte
            l = (t - HOOK) / MAP
            cam = (0.55, 0.5, 1.0 + 0.03 * l + pz)
            img = front.render(*cam).convert("RGBA")
            img.alpha_composite(vignette())
            for k, sp in enumerate(SPOTS):
                x, y = front.to_screen(sp[1], sp[2], *cam)
                a = ease((t - HOOK - 0.2 - k * 0.25) / 0.25)
                x = clamp(x, 70, W - 170)
                hotspot(layer, x, y, t, sp[0], a, active=(k == 0 and l > 0.75))
            x1, y1 = front.to_screen(SPOTS[0][1], SPOTS[0][2], *cam)
            fa = ease((l - 0.55) / 0.12)
            finger(layer, clamp(x1, 70, W - 170) + 40 * (1 - fa), y1 + 60 * (1 - fa), clamp((l - 0.72) / 0.2), fa)
            panel(layer, (40, 1260, 900, 1420), ease((t - HOOK) / 0.3))
            d.text((84, 1290), "Atinge un punct", font=font("serif", 64), fill=rgba(IVORY, ease((t - HOOK) / 0.3)))
            d.text((84, 1366), "și vezi produsul în detaliu", font=font("sans", 34), fill=rgba(IVORY, ease((t - HOOK) / 0.3)))
        elif t < S_VID:                                    # cele 5 detalii
            k = int((t - S_DET[0]) // DET)
            s0 = S_DET[k]
            l = (t - s0) / DET
            num, _, _, name, sub, pidx, c0, c1 = SPOTS[k]
            cam = move(c0, c1, inout(l))
            img = P[pidx].render(cam[0], cam[1], cam[2] + pz).convert("RGBA")
            # deschidere circulară din punct
            if l < 0.14:
                r = int(lerp(60, 1400, ease(l / 0.14)))
                prev = front.render(0.5, 0.5, 1.09).convert("RGBA")
                mask = Image.new("L", (W, H), 0)
                ImageDraw.Draw(mask).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=255)
                prev.paste(img, (0, 0), mask)
                img = prev
            img.alpha_composite(vignette())
            a = window(t, s0 + 0.15, s0 + DET + 0.15)
            panel(layer, (40, 220, 940, 500), a)
            spaced(d, (84, 250), f"DETALIUL {num} / 05", 24, GOLD, a)
            d.text((82, 290), name, font=font("serif", 88 if len(name) < 14 else 74), fill=rgba(IVORY, a))
            d.text((84, 400), sub, font=font("sans", 38), fill=rgba(IVORY, ease((t - s0 - 0.35) / 0.3) * a))
            for j in range(5):
                x = 84 + j * 70
                d.rounded_rectangle((x, 466, x + 54, 472), radius=3, fill=rgba(GOLD if j <= k else (110, 100, 92), a))
            d.text((900, 254), "decoflair.ro", font=font("bold", 24), fill=rgba(GOLD, a), anchor="ra")
        elif t < S_NIGHT:                                  # filmare reală
            l = (t - S_VID) / (S_NIGHT - S_VID)
            img = vid.next()
            z = 1.03 + 0.05 * l + pz
            img = img.resize((W, H), Image.Resampling.BILINEAR,
                             box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W * (1 + 1 / z) / 2, H * (1 + 1 / z) / 2)).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S_VID, S_NIGHT + 0.2)
            headline(layer, "Toate cinci,", "pe o casă reală.", a, ease((t - S_VID - 0.3) / 0.3), 92)
        elif t < S_END:                                    # seara
            l = (t - S_NIGHT) / (S_END - S_NIGHT)
            img = P[7].render(0.62, 0.5, 1.4 - 0.15 * l + pz).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S_NIGHT, S_END + 0.2)
            headline(layer, "Iar seara,", "lumina le desenează.", a, ease((t - S_NIGHT - 0.4) / 0.3), 78)
        else:
            if not hasattr(frame, "bg"):
                frame.bg = P[7].render(0.62, 0.5, 1.25)
            img = end_card(frame.bg, t - S_END, ("Fațada ta,", "cu detalii de vilă"))
            return img.convert("RGB")
        img.alpha_composite(layer)
        flash(img, t, cuts)
        return img.convert("RGB")

    return frame, TOTAL, cuts


# ---------------------------------------------------------------- export


def export(frame, total, cuts, out, stills):
    out.parent.mkdir(parents=True, exist_ok=True)
    n_frames = round(total * FPS)
    with tempfile.TemporaryDirectory() as tmp:
        music = Path(tmp) / "m.wav"
        write_music(music, "exterior", n_frames, accents=[round(c * FPS) for c in cuts if c > 0])
        enc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
             "-i", "-", "-i", str(music), "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-af", f"afade=t=out:st={total - 1.2:.2f}:d=1.2", "-shortest",
             "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
        marks = {round(s * FPS) for s in stills}
        for n in range(n_frames):
            img = frame(n / FPS)
            enc.stdin.write(img.tobytes())
            if n in marks:
                img.save(out.parent / f"{out.stem}-{n:04d}.jpg", quality=88)
        enc.stdin.close()
        enc.wait()
    print("gata:", out, f"{total:.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photos", default=str(ROOT / "assets" / "foto"))
    ap.add_argument("--video", required=True)
    ap.add_argument("--only", choices=["a", "b"])
    args = ap.parse_args()
    P = {n: Photo(Path(args.photos) / f"{n}.jpg") for n in (4, 6, 7, 9, 10, 12, 13, 14, 15, 16, 17, 18)}
    if args.only in (None, "a"):
        f, total, s = clip_a(P, args.video)
        export(f, total, s[1:], ROOT / "reel" / "reel-a-transformarea.mp4", [0.7, 2.6, 5.4, 10.4, 15.5, 21.0, 24.2, 29.5])
    if args.only in (None, "b"):
        f, total, cuts = clip_b(P, args.video)
        export(f, total, cuts, ROOT / "reel" / "reel-b-anatomia-fatadei.mp4",
               [1.9, 5.8, 7.4, 10.8, 14.0, 17.4, 20.7, 24.0, 27.5, total - 1.0])


if __name__ == "__main__":
    main()
