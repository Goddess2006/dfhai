"""Vizualizare digitală a fațadei finale pe fotografia frontală 25 (casa cu balcon, în lucru).

Pereții primesc o tencuială decorativă uniformă greige, profilele montate devin alb-fildeș (relieful
din fotografie se păstrează), soclul devine piatră închisă. Varianta de seară aprinde felinarele
și ferestrele. Nu este o fotografie: în clip apare eticheta „Vizualizare digitală”.

    python3 fatada_finala.py FOTO_25.jpg   → assets/foto/fatada-finala-zi.jpg, -seara.jpg
"""
from pathlib import Path
import sys

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent

WALL = np.array([206, 194, 179], np.float32)     # greige cald
PROFILE = np.array([247, 243, 235], np.float32)  # alb-fildeș
SOCLU = np.array([92, 88, 84], np.float32)       # piatră antracit

# dreptunghiuri (x0, y0, x1, y1) în pixelii fotografiei 1500x2000
GLASS = [(300, 315, 530, 400), (585, 300, 1080, 722), (1110, 282, 1370, 372),
         (82, 985, 492, 1385), (1198, 975, 1500, 1385), (618, 1095, 1072, 1690)]
FRAMES = [  # (exterior, interior): profilul este diferența
    ((268, 290, 562, 412), (300, 315, 530, 400)),
    ((545, 255, 1112, 732), (585, 300, 1080, 722)),
    ((1088, 260, 1382, 382), (1110, 282, 1370, 372)),
    ((58, 950, 522, 1400), (82, 985, 492, 1385)),
    ((1160, 945, 1500, 1400), (1198, 975, 1500, 1385)),
    ((545, 945, 1132, 1705), (600, 990, 1082, 1705)),
]
BANDS = [(0, 1385, 525, 1442), (1162, 1385, 1500, 1452),   # solbancuri
         (0, 1688, 585, 1732)]                             # brâu de soclu
KEEP = [(1012, 1545, 1092, 1745), (575, 1700, 1010, 2000)]    # mătură, trepte
LANTERN_BOX = [(468, 1035, 562, 1258), (1122, 1035, 1218, 1255), (515, 355, 585, 435), (1115, 292, 1185, 372)]
RAIL = (0, 360, 1500, 735)
LANTERNS = [(515, 1175), (1170, 1170), (548, 395), (1150, 335)]


def rect_mask(shape, rects, val=1.0):
    m = np.zeros(shape[:2], np.float32)
    for x0, y0, x1, y1 in rects:
        m[y0:y1, x0:x1] = val
    return m


def soft(m, k=5):
    return cv2.GaussianBlur(m, (0, 0), k)


def render(path):
    bgr = cv2.imread(str(path))
    img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32)
    h, w = img.shape[:2]
    L = img.mean(axis=2)

    # zona de fațadă: tot de sub streașină, plus triunghiul frontonului
    facade = np.zeros((h, w), np.float32)
    poly = np.array([[0, 392], [300, 262], [800, 22], [1340, 262], [1500, 342], [1500, 2000], [0, 2000]], np.int32)
    cv2.fillPoly(facade, [poly], 1)

    glass = rect_mask(img.shape, GLASS)
    keep = rect_mask(img.shape, KEEP)
    profile = np.zeros((h, w), np.float32)
    for outer, inner in FRAMES:
        profile = np.maximum(profile, rect_mask(img.shape, [outer]) - rect_mask(img.shape, [inner]))
    profile = np.maximum(profile, rect_mask(img.shape, BANDS))
    socl = np.zeros((h, w), np.float32)
    socl[1732:2000, 0:585] = 1
    # negru doar unde e balustrada, felinarele sau cablurile, nu și umbrele maro
    sat = img.max(axis=2) - img.min(axis=2)
    dark = ((L < 62) & (sat < 38)).astype(np.float32) * rect_mask(img.shape, LANTERN_BOX)
    rail = ((L < 100) & (sat < 48)).astype(np.float32) * rect_mask(img.shape, [RAIL])
    dark = cv2.dilate(np.maximum(dark, rail), np.ones((3, 3), np.uint8))
    cable = ((L < 70) & (sat < 30)).astype(np.float32) * rect_mask(img.shape, [(800, 820, 860, 900)])
    dark = np.maximum(dark, cable)

    protect = np.clip(glass + keep + dark, 0, 1)
    wall = np.clip(facade - profile - socl - protect, 0, 1)
    profile = np.clip(profile - glass - keep - dark, 0, 1)
    socl = np.clip(socl - keep - dark, 0, 1)

    # lumina mare a scenei, fără pete: blur foarte larg al luminozității
    shade = cv2.GaussianBlur(L, (0, 0), 70)
    ref = np.median(shade[wall > 0.5])
    shade = np.clip(1 + 0.75 * (shade / ref - 1), 0.55, 1.2)[..., None]

    rng = np.random.default_rng(7)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 1.1)[..., None] * 9

    wall_rgb = WALL * shade + grain
    relief = (L / (cv2.GaussianBlur(L, (0, 0), 14) + 1))[..., None]          # relieful profilului
    prof_rgb = PROFILE * shade * np.clip(relief, 0.6, 1.25) ** 0.85
    socl_rgb = SOCLU * shade * np.clip(relief, 0.7, 1.2) + grain * 1.6

    # umbra fină pe care o aruncă profilele pe perete (relief)
    sh = np.roll(np.roll(profile, 12, axis=0), 5, axis=1)
    sh = soft(sh, 7) * (1 - soft(profile, 1.5))
    wall_rgb = wall_rgb * (1 - 0.28 * sh[..., None])
    # cantul balconului: alb, fără petele betonului
    slab = np.clip(rect_mask(img.shape, [(0, 727, 1500, 800)]) - dark - glass, 0, 1)
    wall = np.clip(wall - slab, 0, 1)
    grad = np.ones((h, 1, 1), np.float32)
    grad[725:800, 0, 0] = np.linspace(1.03, 0.86, 75)
    slab_rgb = PROFILE * shade * grad + grain * 0.5
    out = img.copy()
    for m, col in ((soft(wall, 2.5), wall_rgb), (soft(profile, 1.5), prof_rgb), (soft(slab, 1.5), slab_rgb),
                   (soft(socl, 2), socl_rgb)):
        out = out * (1 - m[..., None]) + col * m[..., None]
    # streașina din lemn: puțin mai curată și mai caldă
    eaves = np.clip(1 - facade, 0, 1)[..., None]
    out = out * (1 - eaves) + (out * np.array([1.05, 1.02, 0.97]) + 6) * eaves
    day = np.clip(out, 0, 255)

    # seara: albastru adânc + felinare + ferestre calde
    night = day * np.array([0.15, 0.17, 0.29], np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    warm = np.array([255, 178, 105], np.float32)
    glow = np.zeros((h, w), np.float32)
    for x, y in LANTERNS:
        d2 = (xx - x) ** 2 + ((yy - y) * 0.8) ** 2
        glow += 1.15 * np.exp(-d2 / (2 * 230 ** 2)) + 2.2 * np.exp(-d2 / (2 * 28 ** 2))
    night += (day / 255.0) * warm * np.clip(glow, 0, 2.5)[..., None] * 0.85
    gl = soft(glass, 3)[..., None]
    li = (L / 255.0)[..., None]
    interior = np.array([255, 196, 132], np.float32) * (0.35 + 0.55 * li ** 1.4)
    door = rect_mask(img.shape, [(618, 1095, 1072, 1690)])[..., None]
    gl = gl * (1 - door) + door * 0.12                  # ușa e opacă: doar reflex
    night = night * (1 - gl) + interior * gl
    for x, y in LANTERNS:                               # flacăra
        d2 = (xx - x) ** 2 + (yy - y) ** 2
        night += np.exp(-d2 / (2 * 9 ** 2))[..., None] * np.array([255, 230, 180]) * 1.2
    night = np.clip(night, 0, 255)
    return day.astype(np.uint8), night.astype(np.uint8)


def main():
    src = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "assets" / "foto" / "casa-25.jpg")
    day, night = render(src)
    out = ROOT / "assets" / "foto"
    cv2.imwrite(str(out / "fatada-finala-zi.jpg"), cv2.cvtColor(day, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(str(out / "fatada-finala-seara.jpg"), cv2.cvtColor(night, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("gata")


if __name__ == "__main__":
    main()
