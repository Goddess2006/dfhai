"""Reclama D: „Asta va fi casa asta." De la profilele montate la fațada finală (vizualizare).

Fotografiile casei cu balcon (în lucru, profile montate, pereți netencuiți) + vizualizarea
digitală din fatada_finala.py (zi și seară).

    python3 fatada_finala.py && python3 reel_d_casa.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance

from reels_exterior import (BURGUNDY, GOLD, H, INK, IVORY, ROOT, W, Photo, clamp, ease, end_card, export, finger,
                            flash, font, hotspot, inout, panel, pill, punch, rgba, slider, slider_ui, spaced,
                            vignette, window)

F = ROOT / "assets" / "foto"
CAM = (0.5, 0.41, 1.22)                     # același cadru pentru „azi" și pentru vizualizare

TOUR = [  # foto, titlu, cameră start/final, puncte (x, y, eticheta) în pixeli 1500x2000
    ("casa-22.jpg", "Colțare și brâu", (0.42, 0.5, 1.0), (0.45, 0.48, 1.1),
     [(450, 1000, "Colțare cu bosaje"), (740, 715, "Solbanc"), (960, 1150, "Ancadrament ușă"), (250, 1585, "Brâu de soclu")]),
    ("casa-23.jpg", "Intrarea", (0.5, 0.5, 1.05), (0.5, 0.52, 1.15),
     [(735, 1150, "Ancadrament ușă"), (300, 505, "Solbanc"), (330, 1610, "Brâu de soclu")]),
    ("casa-24.jpg", "Ferestrele", (0.42, 0.5, 1.0), (0.4, 0.52, 1.1),
     [(570, 880, "Ancadrament"), (330, 1235, "Solbanc"), (420, 1540, "Brâu de soclu"), (1190, 1000, "Portal intrare")]),
    ("casa-21.jpg", "Frontonul", (0.55, 0.45, 1.0), (0.58, 0.42, 1.1),
     [(1200, 1250, "Colțare cu bosaje"), (480, 445, "Ancadrament"), (395, 880, "Solbanc")]),
]
HOOK, TODAY, STEP = 1.9, 2.0, 3.1
S_TOUR = HOOK + TODAY
S_SCAN = S_TOUR + STEP * len(TOUR)
S_SLIDE = S_SCAN + 3.2
S_NIGHT = S_SLIDE + 4.6
S_END = S_NIGHT + 4.2
TOTAL = S_END + 6.0
CUTS = [HOOK, S_TOUR + 0.0] + [S_TOUR + k * STEP for k in range(1, len(TOUR))] + [S_SCAN, S_SLIDE, S_NIGHT, S_END]


def label_spot(layer, x, y, t, name, a):
    d = ImageDraw.Draw(layer)
    hotspot(layer, x, y, t, None, a)
    side = -1 if x > W * 0.6 else 1
    lx = x + side * 58
    d.line((x + side * 34, y, lx, y), fill=rgba(IVORY, a), width=3)
    f = font("bold", 31)
    tw = d.textlength(name, font=f)
    bx = lx if side > 0 else lx - tw - 36
    p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(p).rounded_rectangle((bx, y - 27, bx + tw + 36, y + 27), radius=27, fill=rgba(BURGUNDY, a))
    layer.alpha_composite(p)
    d.text((bx + 18, y), name, font=f, fill=rgba(IVORY, a), anchor="lm")


def tag_viz(layer, a):
    pill(layer, 60, 1440, "Vizualizare digitală · finisaj propus", 26, a, bg=INK, bg_alpha=0.7, kind="sans")


def build():
    today = Photo(F / "casa-25.jpg")
    day = Photo(F / "fatada-finala-zi.jpg")
    night = Photo(F / "fatada-finala-seara.jpg")
    tour = [Photo(F / t[0]) for t in TOUR]

    def frame(t):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        pz = punch(t, CUTS)
        if t < HOOK:                                         # hook: viitorul
            l = t / HOOK
            img = night.render(CAM[0], CAM[1], CAM[2] * (1.18 - 0.12 * ease(l))).convert("RGBA")
            img.alpha_composite(vignette())
            a = ease((t - 0.1) / 0.3)
            panel(layer, (40, 220, 960, 560), a)
            spaced(d, (84, 252), "ÎN CURÂND", 26, GOLD, a, gap=6)
            d.text((82, 292), "Asta va fi", font=font("serif", 108), fill=rgba(IVORY, a))
            d.text((82, 410), "casa asta.", font=font("serif", 108), fill=rgba(GOLD, ease((t - 0.45) / 0.3)))
            tag_viz(layer, a)
        elif t < S_TOUR:                                     # azi, același cadru
            l = (t - HOOK) / TODAY
            img = today.render(CAM[0], CAM[1], CAM[2] * (1.06 - 0.03 * l) + pz)
            img = ImageEnhance.Color(img).enhance(0.6).convert("RGBA")
            img.alpha_composite(vignette())
            panel(layer, (40, 220, 960, 520), 1)
            pill(layer, 84, 250, "AZI · ÎN LUCRU", 26, 1, bg=(90, 86, 82))
            d.text((82, 330), "Asta e acum.", font=font("serif", 108), fill=rgba(IVORY, ease(l / 0.15)))
            d.text((84, 450), "Hai să vedem ce urmează ↓", font=font("bold", 36), fill=rgba(GOLD, ease((l - 0.45) / 0.2)))
        elif t < S_SCAN:                                     # etapa 1: profilele montate
            k = int((t - S_TOUR) // STEP)
            s0 = S_TOUR + k * STEP
            l = (t - s0) / STEP
            name, title, c0, c1, spots = TOUR[k]
            cam = tuple(a + (b - a) * inout(l) for a, b in zip(c0, c1))
            cam = (cam[0], cam[1], cam[2] + pz)
            img = tour[k].render(*cam).convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, s0, s0 + STEP + 0.2, 0.25)
            panel(layer, (40, 220, 940, 470), 1)
            spaced(d, (84, 250), f"ETAPA 1 · PROFILE MONTATE · 0{k + 1}/04", 23, GOLD, 1)
            d.text((82, 290), title, font=font("serif", 92), fill=rgba(IVORY, a))
            d.text((84, 402), "Deco&Flair, gata pentru finisaj", font=font("sans", 34), fill=rgba(IVORY, a))
            for j, (px, py, lab) in enumerate(spots):
                x, y = tour[k].to_screen(px, py, *cam)
                if not (90 < x < W - 90 and 520 < y < 1420):
                    continue
                aj = ease((t - s0 - 0.3 - j * 0.38) / 0.22) * a
                if aj > 0:
                    label_spot(layer, x, y, t, lab, aj)
        elif t < S_SLIDE:                                    # etapa 2: scanare → fațada finală
            l = (t - S_SCAN) / (S_SLIDE - S_SCAN)
            z = CAM[2] * (1.04 - 0.04 * l)
            before = today.render(CAM[0], CAM[1], z)
            after = day.render(CAM[0], CAM[1], z)
            p = inout(clamp((l - 0.12) / 0.7))
            yline = int(p * H)
            img = before.copy()
            if yline > 0:
                img.paste(after.crop((0, 0, W, yline)), (0, 0))
            img = img.convert("RGBA")
            img.alpha_composite(vignette())
            if 0 < p < 1:
                glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                gd = ImageDraw.Draw(glow)
                for r in range(28, 0, -4):
                    gd.rectangle((0, yline - r, W, yline + r), fill=rgba(GOLD, 0.05))
                gd.rectangle((0, yline - 2, W, yline + 2), fill=rgba(IVORY, 1))
                img.alpha_composite(glow)
            panel(layer, (40, 220, 960, 470), 1)
            spaced(d, (84, 250), "ETAPA 2 · TENCUIALA DECORATIVĂ", 23, GOLD, 1)
            d.text((82, 290), "Fațada finală", font=font("serif", 104), fill=rgba(IVORY, ease((l - 0.1) / 0.2)))
            d.text((84, 404), "profile alb-fildeș · pereți greige", font=font("sans", 34), fill=rgba(IVORY, ease((l - 0.3) / 0.2)))
            tag_viz(layer, ease((l - 0.5) / 0.2))
        elif t < S_NIGHT:                                    # glisor înainte / după
            l = (t - S_SLIDE) / (S_NIGHT - S_SLIDE)
            z = CAM[2] * (1.0 + 0.04 * l)
            if l < 0.15:
                sp = lerp(0.0, 0.5, ease(l / 0.15))
            elif l < 0.45:
                sp = lerp(0.5, 0.85, inout((l - 0.15) / 0.3))
            elif l < 0.75:
                sp = lerp(0.85, 0.2, inout((l - 0.45) / 0.3))
            else:
                sp = lerp(0.2, 0.0, inout((l - 0.75) / 0.2))
            img, sx = slider(today.render(CAM[0], CAM[1], z), day.render(CAM[0], CAM[1], z), sp)
            img = img.convert("RGBA")
            img.alpha_composite(vignette())
            ui = ease(l / 0.08) * (1 - ease((l - 0.92) / 0.08))
            slider_ui(layer, sx, ui, y=1180)
            finger(layer, sx, 1180, 0.6, ui)
            pill(layer, 60, 1520, "AZI", 28, 1 if sx > 160 else 0, bg=(80, 80, 80))
            pill(layer, W - 330, 1520, "FINAL", 28, 1 if sx < W - 160 else 0, bg=BURGUNDY)
            panel(layer, (40, 220, 960, 470), 1)
            spaced(d, (84, 250), "GLISEAZĂ", 24, GOLD, 1, gap=6)
            d.text((82, 290), "Aceeași casă.", font=font("serif", 100), fill=rgba(IVORY, 1))
            d.text((84, 402), "Altă poveste.", font=font("bold", 38), fill=rgba(GOLD, 1))
            tag_viz(layer, 1)
        elif t < S_END:                                      # seara
            l = (t - S_NIGHT) / (S_END - S_NIGHT)
            z = CAM[2] * (1.04 + 0.08 * l)
            k = inout(clamp(l / 0.45))
            img = Image.blend(day.render(CAM[0], CAM[1], z), night.render(CAM[0], CAM[1], z), k)
            if 0.45 < l < 0.55:                                 # licărire la aprindere
                img = ImageEnhance.Brightness(img).enhance(1 + 0.06 * math.sin((l - 0.45) * 120))
            img = img.convert("RGBA")
            img.alpha_composite(vignette())
            a = window(t, S_NIGHT + 0.3, S_END + 0.2)
            panel(layer, (40, 220, 960, 470), a)
            d.text((82, 250), "Iar seara,", font=font("serif", 100), fill=rgba(IVORY, a))
            d.text((84, 362), "devine casa pe care o visai.", font=font("serif", 62), fill=rgba(GOLD, a * ease((l - 0.35) / 0.2)))
            tag_viz(layer, a)
        else:
            if not hasattr(frame, "bg"):
                frame.bg = night.render(CAM[0], CAM[1], CAM[2] * 1.1)
            return end_card(frame.bg, t - S_END, ("De la profil", "la fațada finală")).convert("RGB")
        img.alpha_composite(layer)
        flash(img, t, CUTS)
        return img.convert("RGB")

    return frame


def lerp(a, b, k):
    return a + (b - a) * k


if __name__ == "__main__":
    stills = [1.2, 3.2, 5.4, 8.6, 11.6, 14.8, 17.6, 19.6, 22.4, 25.0, 28.6, TOTAL - 1.0]
    export(build(), TOTAL, CUTS, ROOT / "reel" / "reel-d-fatada-finala.mp4", stills)
