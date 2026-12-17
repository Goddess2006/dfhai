"""Aliniază fotografiile gardului pe același cadru, pentru înainte/după cu glisor.

Referința este gard-31 (profile montate, finisaj bej). Gardul de cărămidă (gard-32) și
gardul vopsit final (gard-28) sunt proiectate pe planul ei cu omografii fixe
(puncte alese manual pentru 32, potrivire SIFT + RANSAC pentru 28, apoi înghețate aici).
Zona validă comună e aproximativ x 150–1280, y 110–1830: camera din reel_e_gard.py rămâne în ea.

    python3 gard_aliniere.py
"""
from pathlib import Path

import cv2
import numpy as np

F = Path(__file__).resolve().parent / "assets" / "foto"
SIZE = (1500, 2000)

H32 = np.array([[0.9594887814607943, 0.030080039352765764, -95.05101589352999],
                [0.0532701357414815, 0.9480848461873143, 33.76400805473028],
                [3.315164726917656e-05, 8.515929083210621e-06, 1.0]])
H28 = np.array([[0.8707228510047338, 0.05114381602498091, 56.596802884492945],     # pentru 28 mărit la 1500 px
                [-0.12357760165760338, 0.9327332715606437, 102.20495030154608],
                [-0.00010542163964890254, 3.670677680218559e-05, 1.0]])


HOUSE_NUMBER = (365, 875, 475, 1040)     # pe gard-32: plăcuțele „1B", estompate pentru confidențialitate


def warp(name, Hm, scale=1.0, blur=None):
    im = cv2.imread(str(F / name))
    if blur:
        x0, y0, x1, y1 = blur
        im[y0:y1, x0:x1] = cv2.GaussianBlur(im[y0:y1, x0:x1], (0, 0), 14)
    if scale != 1.0:
        im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    out = cv2.warpPerspective(im, Hm, SIZE, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    h, w = im.shape[:2]
    corners = cv2.perspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]])[None], Hm)[0]
    print(name, "colțuri pe cadrul de referință:", np.round(corners).astype(int).tolist())
    return out


if __name__ == "__main__":
    cv2.imwrite(str(F / "gard-inainte-aliniat.jpg"), warp("gard-32.jpg", H32, blur=HOUSE_NUMBER), [cv2.IMWRITE_JPEG_QUALITY, 93])
    cv2.imwrite(str(F / "gard-final-aliniat.jpg"), warp("gard-28.jpg", H28, 1.25), [cv2.IMWRITE_JPEG_QUALITY, 93])
