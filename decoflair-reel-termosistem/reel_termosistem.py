"""Reclamă TikTok 9:16 pentru termosistemul decorativ Deco&Flair.

Pornește de la filmarea de montaj (WhatsApp, 480x848, 40 s) și produce
reel_termosistem.mp4: 1080x1920, 30 fps, ~31 s, cu color grading, ritm
accelerat, zoom lent, titluri animate pe pașii de montaj, end card și
muzică originală (generată de decoflair-reels-2027/render.py).

    python3 reel_termosistem.py SURSA.mp4 [--out reel/reel_termosistem.mp4] [--stills]
"""
import argparse
import math
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "decoflair-reels-2027"))
from render import write_music  # noqa: E402

FONTS = ROOT.parent / "etichete-mostre" / "premium" / "assets"
W, H, FPS = 1080, 1920, 30
IVORY, GOLD, BURGUNDY, INK = (248, 241, 229), (221, 195, 145), (173, 62, 84), (28, 23, 21)

# (start, end, viteză) în secunde din filmarea sursă
SEGMENTS = [(0.0, 3.6, 1.0), (3.6, 7.8, 1.25), (7.8, 13.5, 1.6),
            (13.5, 21.0, 1.7), (21.0, 30.0, 1.8), (30.0, 40.3, 1.7)]
CLIP = sum((b - a) / s for a, b, s in SEGMENTS)
END = 4.6
TOTAL = CLIP + END
NFRAMES = round(TOTAL * FPS)
CUTS = []
_t = 0
for a, b, s in SEGMENTS:
    _t += (b - a) / s
    CUTS.append(_t)

STEPS = [
    ("01", "Plăcile cu bosaje", "se lipesc direct pe fațadă"),
    ("02", "Rosturile se închid", "și se nivelează cu șpaclu"),
    ("03", "Strat de armare", "întins uniform cu gletiera"),
    ("04", "Colțuri și soclu", "finisate la milimetru"),
]
# intervalele de afișare ale pașilor (secunde în reclamă)
STEP_TIMES = [(CUTS[0], CUTS[1]), (CUTS[1], CUTS[2]), (CUTS[2], CUTS[3] - 0.4), (CUTS[3] - 0.4, CUTS[4])]
BENEFITS = ["Izolație termică", "Aspect de piatră naturală", "Ușor și rapid de montat", "Rezistent la intemperii"]


def font(kind, size):
    files = {"serif": "font-0.ttf", "serif2": "font-1.ttf", "sans": "font-2.ttf", "bold": "font-3.ttf"}
    return _font(files[kind], size)


_cache = {}


def _font(name, size):
    key = (name, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(FONTS / name), size)
    return _cache[key]


def ease(x):
    x = min(1, max(0, x))
    return 1 - (1 - x) ** 3


def window(t, start, end, fade=0.35):
    """0→1 la intrare, 1→0 la ieșire."""
    return min(ease((t - start) / fade), ease((end - t) / fade))


def spaced(draw, xy, text, size, fill, kind="bold", gap=4.0, alpha=255):
    x, y = xy
    f = font(kind, size)
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill + (alpha,))
        x += draw.textlength(ch, font=f) + gap
    return x


def brand(draw, x, y, alpha=255, size=26):
    draw.rectangle((x, y, x + 7, y + size + 6), fill=BURGUNDY + (alpha,))
    spaced(draw, (x + 20, y + 2), "DECO & FLAIR", size, IVORY, alpha=alpha)


def shadow_text(layer, xy, text, f, fill, alpha=255, blur=10, anchor="la"):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 4), text, font=f, fill=(0, 0, 0, int(170 * alpha / 255)), anchor=anchor)
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(layer).text(xy, text, font=f, fill=fill + (alpha,), anchor=anchor)


# ---------------------------------------------------------------- video


def video_frames(src):
    parts, labels = [], []
    for i, (a, b, s) in enumerate(SEGMENTS):
        parts.append(f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{s}[v{i}]")
        labels.append(f"[v{i}]")
    graph = ";".join(parts) + ";" + "".join(labels) + f"concat=n={len(SEGMENTS)}:v=1:a=0," \
        f"fps={FPS},scale={W + 120}:{round((W + 120) * 848 / 480)}:flags=lanczos," \
        "eq=contrast=1.08:saturation=1.12:brightness=0.01:gamma=0.98," \
        "colorbalance=rs=0.03:gs=0.01:bs=-0.04:rm=0.02:bm=-0.03," \
        "unsharp=5:5:0.7[out]"
    cmd = ["ffmpeg", "-v", "error", "-i", str(src), "-filter_complex", graph, "-map", "[out]",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    fw, fh = W + 120, round((W + 120) * 848 / 480)
    size = fw * fh * 3
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        yield Image.frombytes("RGB", (fw, fh), buf)
    proc.wait()


def place(frame, t):
    """Zoom lent (Ken Burns) + punch-in la fiecare tăietură."""
    seg = next((i for i, c in enumerate(CUTS) if t < c), len(CUTS) - 1)
    start = CUTS[seg - 1] if seg else 0
    local = (t - start) / (CUTS[seg] - start)
    punch = 0.06 * (1 - ease((t - start) / 0.35)) if seg else 0
    z = 1.0 + 0.07 * local + punch
    fw, fh = frame.size
    cw, ch = W / z, H / z
    drift = (-1 if seg % 2 else 1) * 40 * (local - 0.5)
    cx, cy = fw / 2 + drift, fh / 2
    box = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    return frame.resize((W, H), Image.Resampling.BILINEAR, box=box)


_vignette = None


def vignette():
    global _vignette
    if _vignette is None:
        g = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(g)
        for y in range(H):  # umbră sus (titluri) și jos (UI TikTok)
            top = max(0, 1 - y / 760) ** 1.6 * 150
            bot = max(0, (y - 1380) / 540) ** 1.8 * 120
            d.line((0, y, W, y), fill=int(min(200, top + bot)))
        _vignette = Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (g,))
    return _vignette


# ---------------------------------------------------------------- titluri


def hook(layer, t):
    a = window(t, 0.05, CUTS[0] + 0.05, 0.4)
    if a <= 0:
        return
    al = int(255 * a)
    panel = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((40, 200, 960, 640), radius=30, fill=INK + (int(185 * a),))
    layer.alpha_composite(panel)
    d = ImageDraw.Draw(layer)
    brand(d, 72, 236, al, 22)
    up = int(40 * (1 - ease(t / 0.6)))
    spaced(d, (72, 300 + up), "TERMOSISTEM DECORATIV", 30, GOLD, alpha=al, gap=5)
    shadow_text(layer, (66, 345 + up), "Fațadă cu bosaje,", font("serif", 104), IVORY, al)
    a2 = int(255 * ease((t - 0.5) / 0.5) * a)
    shadow_text(layer, (66, 455 + up), "fără piatră grea.", font("serif2", 104), IVORY, a2)
    d.line((72, 604, 72 + int(330 * ease((t - 0.8) / 0.8)), 604), fill=GOLD + (al,), width=4)


def step_card(layer, t):
    for i, ((num, l1, l2), (s, e)) in enumerate(zip(STEPS, STEP_TIMES)):
        a = window(t, s, e, 0.3)
        if a <= 0:
            continue
        al = int(255 * a)
        slide = int(-90 * (1 - ease((t - s) / 0.45)))
        x, y = 60 + slide, 300
        card = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((x, y, x + 860, y + 300), radius=26, fill=INK + (int(200 * a),))
        cd.rectangle((x, y + 36, x + 8, y + 264), fill=BURGUNDY + (al,))
        layer.alpha_composite(card)
        d = ImageDraw.Draw(layer)
        spaced(d, (x + 44, y + 36), f"MONTAJ · PASUL {num}", 24, GOLD, alpha=al, gap=4)
        d.text((x + 42, y + 82), l1, font=font("serif", 84), fill=IVORY + (al,))
        a2 = int(255 * ease((t - s - 0.2) / 0.4) * a)
        d.text((x + 44, y + 192), l2, font=font("sans", 40), fill=IVORY + (a2,))
        # progres pe 4 pași
        for k in range(4):
            px = x + 44 + k * 64
            d.rounded_rectangle((px, y + 262, px + 48, y + 268), radius=3,
                                fill=(GOLD if k <= i else (110, 100, 90)) + (al,))


def result(layer, t):
    s, e = CUTS[4], CLIP + 0.25
    a = window(t, s, e, 0.4)
    if a <= 0:
        return
    al = int(255 * a)
    panel = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(panel)
    pdraw.rounded_rectangle((40, 290, 940, 585), radius=30, fill=INK + (int(195 * a),))
    pdraw.rectangle((40, 326, 48, 549), fill=BURGUNDY + (al,))
    layer.alpha_composite(panel)
    d = ImageDraw.Draw(layer)
    spaced(d, (84, 322), "REZULTATUL", 28, GOLD, alpha=al, gap=6)
    shadow_text(layer, (80, 358), "Izolează și", font("serif", 100), IVORY, al)
    shadow_text(layer, (80, 448), "decorează.", font("serif2", 100), IVORY, al)
    for k, label in enumerate(BENEFITS):
        ak = ease((t - s - 0.5 - k * 0.45) / 0.4) * a
        if ak <= 0:
            continue
        y = 615 + k * 76
        pill = Image.new("RGBA", layer.size, (0, 0, 0, 0))
        pd = ImageDraw.Draw(pill)
        tw = pd.textlength(label, font=font("bold", 36))
        dx = int(-50 * (1 - ak))
        pd.rounded_rectangle((66 + dx, y, 66 + dx + tw + 100, y + 60), radius=30, fill=INK + (int(190 * ak),))
        pd.ellipse((84 + dx, y + 14, 116 + dx, y + 46), fill=GOLD + (int(255 * ak),))
        pd.line((92 + dx, y + 30, 98 + dx, y + 37, 109 + dx, y + 22), fill=INK + (int(255 * ak),), width=4)
        pd.text((134 + dx, y + 9), label, font=font("bold", 36), fill=IVORY + (int(255 * ak),))
        layer.alpha_composite(pill)


def watermark(layer, t):
    if t > CLIP - 0.3 or t < CUTS[0] - 0.2:
        return
    a = int(220 * min(1, (t - CUTS[0] + 0.2) / 0.4, (CLIP - 0.3 - t) / 0.3))
    d = ImageDraw.Draw(layer)
    brand(d, 72, 236, a, 22)
    d.text((W - 170, 236), "decoflair.ro", font=font("bold", 26), fill=IVORY + (a,), anchor="ra")


# ---------------------------------------------------------------- end card


def end_card(last, t):
    local = t - CLIP
    bg = last.filter(ImageFilter.GaussianBlur(18 * ease(local / 0.6)))
    shade = Image.new("RGBA", (W, H), INK + (int(205 * ease(local / 0.6)),))
    bg = bg.convert("RGBA")
    bg.alpha_composite(shade)
    d = ImageDraw.Draw(bg)

    def fade(delay, dur=0.5):
        return int(255 * ease((local - delay) / dur))

    a = fade(0.2)
    d.rectangle((W // 2 - 4, 360, W // 2 + 4, 360 + int(90 * ease((local - 0.1) / 0.5))), fill=BURGUNDY + (a,))
    f = font("bold", 44)
    label = "DECO & FLAIR"
    tw = sum(d.textlength(c, font=f) + 7 for c in label) - 7
    spaced(d, (W / 2 - tw / 2, 490), label, 44, IVORY, alpha=a, gap=7)
    d.text((W / 2, 600), "Termosistem decorativ", font=font("serif", 92), fill=IVORY + (fade(0.5),), anchor="ma")
    d.text((W / 2, 715), "pentru fațade cu caracter", font=font("serif2", 62), fill=GOLD + (fade(0.7),), anchor="ma")
    a = fade(1.1)
    d.line((W / 2 - 160, 850, W / 2 + 160, 850), fill=GOLD + (a,), width=2)
    d.text((W / 2, 890), "Plăci · profile · accesorii de montaj", font=font("sans", 38), fill=IVORY + (a,), anchor="ma")
    # buton CTA cu puls
    a = fade(1.5)
    pulse = 1 + 0.03 * math.sin(max(0, local - 1.5) * 5)
    bw, bh = 640 * pulse, 124 * pulse
    cx, cy = W / 2, 1090
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), radius=bh / 2, fill=BURGUNDY + (a,))
    d.text((cx, cy), "Comandă pe decoflair.ro", font=font("bold", 44), fill=IVORY + (a,), anchor="mm")
    d.text((W / 2, 1200), "Cere o ofertă pentru fațada ta", font=font("sans", 36), fill=IVORY + (fade(1.9),), anchor="ma")
    return bg.convert("RGB")


# ---------------------------------------------------------------- export


def compose(frame, t):
    img = place(frame, t).convert("RGBA")
    img.alpha_composite(vignette())
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hook(layer, t)
    watermark(layer, t)
    step_card(layer, t)
    result(layer, t)
    img.alpha_composite(layer)
    # flash scurt la tăieturi
    for c in CUTS[:-1]:
        if 0 <= t - c < 0.12:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - (t - c) / 0.12)))))
    return img.convert("RGB")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source")
    ap.add_argument("--out", default=str(ROOT / "reel" / "reel_termosistem.mp4"))
    ap.add_argument("--stills", action="store_true", help="doar cadre de control")
    args = ap.parse_args()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    print(f"durata: {TOTAL:.1f}s, tăieturi: {[round(c, 2) for c in CUTS]}")

    with tempfile.TemporaryDirectory() as tmp:
        music = Path(tmp) / "music.wav"
        beats = [round(c * FPS) for c in CUTS]
        write_music(music, "exterior", NFRAMES, accents=beats)
        enc = None
        if not args.stills:
            enc = subprocess.Popen(
                ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                 "-r", str(FPS), "-i", "-", "-i", str(music), "-c:v", "libx264", "-preset", "slow",
                 "-crf", "18", "-pix_fmt", "yuv420p", "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
                 "-af", "afade=t=out:st=%.2f:d=1.2" % (TOTAL - 1.2), "-shortest", "-movflags", "+faststart",
                 str(out)], stdin=subprocess.PIPE)
        stills = {round(x * FPS) for x in (1.8, 5.5, 9, 13, 17.5, 22.5, 25.5, CLIP + 3.5)}
        n, last = 0, None
        for frame in video_frames(args.source):
            if n >= round(CLIP * FPS):
                break
            t = n / FPS
            img = compose(frame, t)
            last = place(frame, t)
            if enc:
                enc.stdin.write(img.tobytes())
            if n in stills:
                img.save(out.parent / f"cadru-{n:04d}.jpg", quality=88)
            n += 1
        while n < NFRAMES:
            t = n / FPS
            img = end_card(last, t)
            if enc:
                enc.stdin.write(img.tobytes())
            if n in stills:
                img.save(out.parent / f"cadru-{n:04d}.jpg", quality=88)
            n += 1
        if enc:
            enc.stdin.close()
            enc.wait()
    print("gata:", out)


if __name__ == "__main__":
    main()
