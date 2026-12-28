"""Pregătirea imaginilor pentru catalog: ambient, packshot pe fond cald, secțiuni.

Fiecare imagine se scrie o singură dată în build/<calitate>/img/ și se refolosește.
Două calități: «print» (rezoluție mare) și «digital» (fișier ușor de trimis).
"""
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageOps

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent

TINT = (242, 239, 233)          # fondul cald al fișelor de produs

Q = {
    "print":   {"amb": 2400, "amb_q": 84, "half": 1800, "pack": 1000, "pack_q": 86, "sec": 600},
    "digital": {"amb": 1500, "amb_q": 72, "half": 1100, "pack": 640, "pack_q": 76, "sec": 420},
}


def _open(src):
    im = Image.open(src)
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[-1])
        return bg
    return im.convert("RGB")


def _save(im, dst, q):
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, "JPEG", quality=q, optimize=True, progressive=True, subsampling="4:2:0")


def _trim(im, thr=14):
    """Taie marginile albe (packshot pe fundal alb)."""
    g = ImageOps.invert(im.convert("L"))
    g = g.point(lambda v: 255 if v > thr else 0)
    box = g.getbbox()
    return im.crop(box) if box else im


def _multiply(im, tint=TINT):
    layer = Image.new("RGB", im.size, tint)
    return ImageChops.multiply(im, layer)


class Imagini:
    def __init__(self, out_dir, calitate):
        self.out = Path(out_dir)
        self.q = Q[calitate]

    def _rel(self, dst):
        return dst.relative_to(self.out.parent).as_posix()

    def ambient(self, src, name, half=False):
        """Fotografie de ambianță, redimensionată (latura mare)."""
        dst = self.out / "amb" / f"{name}{'-h' if half else ''}.jpg"
        if not dst.exists():
            im = _open(src)
            lim = self.q["half"] if half else self.q["amb"]
            im.thumbnail((lim, lim), Image.LANCZOS)
            _save(im, dst, self.q["amb_q"])
        return self._rel(dst)

    def packshot(self, src, name, ratio=1.5, pad=0.10, tint=True):
        """Produs decupat, centrat pe fond cald, raport fix."""
        dst = self.out / "pk" / f"{name}.jpg"
        if not dst.exists():
            im = _trim(_open(src))
            w, h = im.size
            cw = max(w, int(h * ratio))
            ch = max(h, int(w / ratio))
            cw, ch = int(cw * (1 + pad * 2)), int(ch * (1 + pad * 2))
            canvas = Image.new("RGB", (cw, ch), "white")
            canvas.paste(im, ((cw - w) // 2, (ch - h) // 2))
            W = self.q["pack"]
            canvas = canvas.resize((W, int(W / ratio)), Image.LANCZOS)
            if tint:
                canvas = _multiply(canvas)
            _save(canvas, dst, self.q["pack_q"])
        return self._rel(dst)

    def section(self, src, name):
        """Secțiune tehnică raster (exterior): decupată, pe fond alb."""
        dst = self.out / "sec" / f"{name}.jpg"
        if not dst.exists():
            im = _trim(_open(src), thr=10)
            w, h = im.size
            s = max(w, h)
            canvas = Image.new("RGB", (int(s * 1.12), int(s * 1.12)), "white")
            canvas.paste(im, ((canvas.width - w) // 2, (canvas.height - h) // 2))
            canvas.thumbnail((self.q["sec"], self.q["sec"]), Image.LANCZOS)
            _save(canvas, dst, 88)
        return self._rel(dst)

    def svg(self, src, name):
        """Desenul tehnic SVG, cu cotele într-un font fără serife disponibil oriunde."""
        dst = self.out / "svg" / f"{name}.svg"
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            txt = Path(src).read_text(encoding="utf-8", errors="ignore")
            txt = re.sub(r"font-family:\s*'?[^;'}]+'?", "font-family:'Inter','Helvetica Neue',Arial,sans-serif", txt)
            txt = re.sub(r'font-family="[^"]*"', "font-family=\"Inter, Helvetica, Arial, sans-serif\"", txt)
            dst.write_text(txt, encoding="utf-8")
        return self._rel(dst)

    def copy(self, src, sub, name):
        dst = self.out / sub / name
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(Path(src).read_bytes())
        return self._rel(dst)
