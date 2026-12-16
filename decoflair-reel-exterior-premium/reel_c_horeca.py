"""Reclama C: „Asta e piatră? NU." Fațade decorative pentru afaceri (HoReCa).

Filmările din 18.11.2024 (hotel-restaurant, plăci cu bosaje care imită piatra) și
fotografia aceluiași proiect. Stil diferit de A/B: tipografie cinetică, cuvânt cu cuvânt.

    python3 reel_c_horeca.py --v1 FILMARE_13.23.51.mp4 --v2 FILMARE_13.23.52.mp4
"""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw

from reels_exterior import (BURGUNDY, GOLD, H, INK, IVORY, ROOT, W, Photo, Video, clamp, ease, end_card, export,
                            flash, font, hotspot, inout, panel, pill, punch, rgba, spaced, vignette, window)

# (sursă, start, end, viteză) → scene consecutive
SHOTS = [("v1", 46.0, 51.0, 2.0), ("v1", 13.0, 21.0, 2.0), ("v1", 21.0, 33.0, 2.7),
         ("v2", 24.0, 33.0, 2.0), None, ("v1", 54.0, 64.0, 2.5), ("v1", 33.5, 38.0, 2.0)]
DUR = [2.5, 4.0, 4.44, 4.5, 4.0, 4.0, 2.25]
STARTS = [sum(DUR[:i]) for i in range(len(DUR))]
S_END = sum(DUR)
TOTAL = S_END + 6.0
CUTS = STARTS[1:] + [S_END]

# pe fotografia 20 (1500x2000)
SPOTS = [(762, 548, "Cornișă"), (818, 760, "Ancadrament"), (588, 929, "Plăci cu bosaje"), (960, 912, "Solbanc")]


def kinetic(layer, words, t0, t, x, y, size, color=IVORY, step=0.12, kind="bold", line_h=None):
    """Cuvinte care sar pe rând, cu umbră, pe mai multe rânduri (listă de rânduri)."""
    d = ImageDraw.Draw(layer)
    line_h = line_h or int(size * 1.12)
    k = 0
    for row, line in enumerate(words):
        cx = x
        for w in line.split():
            a = ease((t - t0 - k * step) / 0.18)
            if a > 0:
                s = int(size * (1.35 - 0.35 * a))
                f = font(kind, s)
                yy = y + row * line_h + (size - s) * 0.8
                d.text((cx + 4, yy + 6), w, font=f, fill=(0, 0, 0, int(140 * a)))
                d.text((cx, yy), w, font=f, fill=rgba(color if w.upper() != w or len(w) < 3 else color, a))
            cx += d.textlength(w + " ", font=font(kind, size))
            k += 1


def stamp(layer, t, t0, text, x, y, size=210):
    a = ease((t - t0) / 0.15)
    if a <= 0:
        return
    s = 1 + 0.9 * (1 - ease((t - t0) / 0.22))
    tile = Image.new("RGBA", (int(size * 2.6), int(size * 1.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(tile)
    d.rounded_rectangle((6, 6, tile.width - 6, tile.height - 6), radius=26, outline=rgba(BURGUNDY, a), width=14,
                        fill=rgba(BURGUNDY, 0.85 * a))
    d.text((tile.width / 2, tile.height / 2), text, font=font("bold", size), fill=rgba(IVORY, a), anchor="mm")
    tile = tile.rotate(-8, expand=True, resample=Image.Resampling.BICUBIC)
    tile = tile.resize((int(tile.width * s * 0.55), int(tile.height * s * 0.55)), Image.Resampling.BICUBIC)
    layer.alpha_composite(tile, (int(x - tile.width / 2), int(y - tile.height / 2)))


def build(v1, v2, photo):
    vids = [Video({"v1": v1, "v2": v2}[s[0]], s[1], s[2], s[3]) if s else None for s in SHOTS]

    def frame(t):
        if t >= S_END:
            if not hasattr(frame, "bg"):
                frame.bg = vids[5].last or photo.render(0.5, 0.45, 1.1)
            return end_card(frame.bg, t - S_END, ("Fațade pentru afaceri", "care impresionează"),
                            ("Ofertă pentru proiecte comerciale", "Hoteluri · restaurante · pensiuni · birouri")).convert("RGB")
        i = max(k for k, s in enumerate(STARTS) if t >= s)
        l = (t - STARTS[i]) / DUR[i]
        pz = punch(t, CUTS)
        if vids[i]:
            img = vids[i].next()
            z = 1.03 + 0.06 * l + pz
            img = img.resize((W, H), Image.Resampling.BILINEAR,
                             box=(W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2, W * (1 + 1 / z) / 2, H * (1 + 1 / z) / 2))
            cam = None
        else:
            cam = (0.55, lerp_(0.42, 0.4, l), 1.25 + 0.12 * inout(l) + pz)
            img = photo.render(*cam)
        img = img.convert("RGBA")
        img.alpha_composite(vignette())
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        s0 = STARTS[i]
        if i == 0:                                   # hook
            kinetic(layer, ["Asta e", "piatră?"], 0.05, t, 70, 260, 150)
            stamp(layer, t, 1.25, "NU.", 760, 560)
        elif i == 1:
            a = window(t, s0, s0 + DUR[i] + 0.2)
            kinetic(layer, ["E fațadă", "decorativă"], s0, t, 70, 250, 118)
            kinetic(layer, ["cu aspect de piatră."], s0 + 0.45, t, 74, 520, 54, GOLD, step=0.08)
            for k, chip in enumerate(["Plăci cu bosaje", "Ancadramente", "Cornișă", "Solbancuri"]):
                ak = ease((t - s0 - 1.2 - k * 0.3) / 0.25) * a
                if ak > 0:
                    pill(layer, 70 - 40 * (1 - ak), 640 + k * 84, chip, 34, ak, bg=INK)
        elif i == 2:
            kinetic(layer, ["O fațadă care", "vinde înainte"], s0, t, 70, 250, 100)
            kinetic(layer, ["să intre clientul."], s0 + 0.5, t, 70, 476, 100, GOLD)
        elif i == 3:                                 # beneficii
            a = window(t, s0, s0 + DUR[i] + 0.2)
            kinetic(layer, ["De ce o aleg", "afacerile:"], s0, t, 70, 250, 96)
            items = ["Aspect de piatră naturală", "Mult mai ușoară decât piatra", "Se montează direct pe fațadă",
                     "Se integrează în termosistem"]
            for k, it in enumerate(items):
                ak = ease((t - s0 - 0.7 - k * 0.55) / 0.3) * a
                if ak <= 0:
                    continue
                y = 520 + k * 104
                x = 70 - 50 * (1 - ak)
                p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
                pd = ImageDraw.Draw(p)
                pd.rounded_rectangle((x, y, x + 860, y + 86), radius=22, fill=rgba(INK, 0.82 * ak))
                pd.text((x + 34, y + 43), f"0{k + 1}", font=font("bold", 34), fill=rgba(GOLD, ak), anchor="lm")
                pd.text((x + 110, y + 43), it, font=font("bold", 36), fill=rgba(IVORY, ak), anchor="lm")
                layer.alpha_composite(p)
        elif i == 4:                                 # fotografia cu puncte
            a = window(t, s0, s0 + DUR[i] + 0.2)
            panel(layer, (40, 220, 940, 440), a)
            spaced(d, (84, 250), "PROIECT REAL · HORECA", 24, GOLD, a)
            d.text((82, 290), "Fiecare detaliu,", font=font("serif", 76), fill=rgba(IVORY, a))
            d.text((84, 372), "profil decorativ Deco&Flair", font=font("sans", 36), fill=rgba(IVORY, a))
            for k, (px, py, name) in enumerate(SPOTS):
                x, y = photo.to_screen(px, py, *cam)
                ak = ease((t - s0 - 0.4 - k * 0.5) / 0.25) * a
                if ak <= 0:
                    continue
                hotspot(layer, x, y, t, None, ak)
                side = -1 if x > W * 0.8 else 1
                lx = x + side * 60
                d.line((x + side * 30, y, lx, y), fill=rgba(IVORY, ak), width=3)
                f = font("bold", 30)
                tw = d.textlength(name, font=f)
                bx = lx if side > 0 else lx - tw - 36
                p = Image.new("RGBA", layer.size, (0, 0, 0, 0))
                ImageDraw.Draw(p).rounded_rectangle((bx, y - 26, bx + tw + 36, y + 26), radius=26, fill=rgba(BURGUNDY, ak))
                layer.alpha_composite(p)
                d.text((bx + 18, y), name, font=f, fill=rgba(IVORY, ak), anchor="lm")
        elif i == 5:                                 # pentru cine
            a = window(t, s0, s0 + DUR[i] + 0.2)
            kinetic(layer, ["Ideală pentru:"], s0, t, 70, 250, 100)
            for k, it in enumerate(["Hoteluri", "Restaurante", "Pensiuni", "Clădiri de birouri", "Showroom-uri"]):
                ak = ease((t - s0 - 0.5 - k * 0.35) / 0.25) * a
                if ak > 0:
                    pill(layer, 70 - 40 * (1 - ak), 410 + k * 90, it, 40, ak, bg=BURGUNDY if k % 2 == 0 else INK)
        elif i == 6:
            kinetic(layer, ["Proiectul tău", "poate fi"], s0, t, 70, 250, 104)
            kinetic(layer, ["următorul."], s0 + 0.4, t, 70, 482, 120, GOLD)
        img.alpha_composite(layer)
        flash(img, t, CUTS)
        return img.convert("RGB")

    return frame


def lerp_(a, b, k):
    return a + (b - a) * k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--v1", required=True)
    ap.add_argument("--v2", required=True)
    ap.add_argument("--photo", default=str(ROOT / "assets" / "foto" / "horeca-20.jpg"))
    args = ap.parse_args()
    frame = build(args.v1, args.v2, Photo(args.photo))
    stills = [1.6, 4.9, 9.0, 13.5, 17.5, 22.0, 24.6, TOTAL - 1.0]
    export(frame, TOTAL, CUTS, ROOT / "reel" / "reel-c-horeca-piatra.mp4", stills)


if __name__ == "__main__":
    main()
