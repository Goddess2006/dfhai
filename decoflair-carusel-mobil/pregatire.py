"""Pregătește fotografiile (3:4, 1882 px lățime) și curăță fundalul slide-ului de sărbători de textul vechi."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter, ImageOps
D = Path(__file__).parent; S = D/"surse"; T = D/"tmp"; T.mkdir(exist_ok=True)
W, H, HF = 1882, 3344, 2510
SLIDE = {  # sursa, decupaj 3:4 (x, y, lățime) sau None pentru cadrul întreg
    "led": (D.parent/"decoflair-slider-iluminat-foto/decoflair-iluminat-plinta-mobil-900x1200.jpg", (32, 0, 703)),
    "interior": (S/"interior.jpg", None),
    "exterior": (D.parent/"decoflair-slider-exterior-modern/decoflair-profile-exterior-modern-mobil-900x1200-fara-text.jpg", None),
    "riflaje": (D.parent/"decoflair-slider-riflaje-ambient/decoflair-riflaje-ambient-fara-text-mobil-900x1200.jpg", None),
    "tapet": (S/"tapet.jpg", (1030, 0, 1498)),
}
def mareste(im, w, h):
    sus = im.width < w
    im = im.resize((w, h), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(2.2, 70, 2)) if sus else im
for n, (f, c) in SLIDE.items():
    im = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
    if c: im = im.crop((c[0], c[1], c[0]+c[2], c[1]+min(round(c[2]*HF/W), im.height)))
    mareste(im, W, HF).save(T/f"{n}.png", compress_level=1)

def blur(a, r):
    k = np.exp(-np.arange(-3*r, 3*r+1)**2/(2*r*r)); k /= k.sum(); p = len(k)//2
    for ax in (0, 1):
        q = np.pad(a, [(p, p) if i == ax else (0, 0) for i in range(a.ndim)], mode="reflect")
        a = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), ax, q)
    return a
im = Image.open(S/"sarbatori.jpg").convert("RGB"); a = np.asarray(im, float).copy()
z = a[60:740, 40:640]                       # zona textului vechi
g = z.mean(2); fund = np.asarray(Image.fromarray(g.astype("uint8")).filter(ImageFilter.MaxFilter(31)).filter(ImageFilter.GaussianBlur(15)), float)
m = Image.fromarray(((fund-g > 16)*255).astype("uint8")).filter(ImageFilter.MaxFilter(13))
m = np.asarray(m, float)/255; ok = 1-m
umplut = blur(z*ok[..., None], 14)/np.maximum(blur(ok, 14), 1e-4)[..., None]
p = a[60:740, 640:940]; t = p-blur(p, 14); t = np.concatenate([t, t[:, ::-1]], 1)  # textura peretelui
t[640:, :] = t[600:640, :][::-1]             # fără vârful crengii
mm = blur(m, 2)[..., None]
a[60:740, 40:640] = z*(1-mm)+(umplut+t)*mm
mareste(Image.fromarray(a.clip(0, 255).astype("uint8")), W, H).save(T/"sarbatori.png", compress_level=1)
