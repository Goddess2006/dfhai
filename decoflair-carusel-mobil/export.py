"""Exportă JPEG-urile cu numele exacte din catalog/home/SLIDE/MOBILE/."""
from pathlib import Path
from PIL import Image
D = Path(__file__).parent; O = D/"incarcare"; O.mkdir(exist_ok=True)
NUME = {"sarbatori": "program-sarbatori-mobil", "interior": "interior-lumina-mobil-900x1200", "exterior": "profile-exterior-modern-mobil-900x1200",
        "led": "iluminat-plinta-mobil-900x1200", "tapet": "tapet-nude-mobil-900x1200", "riflaje": "riflaje-ambient-mobil-900x1200"}
for k, n in NUME.items():
    im = Image.open(D/f"tmp/{k}.out.png").convert("RGB"); assert im.size == (1882, 3344)
    f = O/f"decoflair-{n}.jpg"; im.save(f, quality=82, optimize=True, progressive=True)
    print(f.name, im.size, f.stat().st_size//1024, "KB")
