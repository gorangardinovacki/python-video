"""Pozadina sa šrafurom i ovalni brojač, pravljeno u kodu (bez AI-ja, bez kredita).
Upotreba: python pozadina.py   -> img/srafura.png (2160x3840) i img/oval.png"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw

H = pathlib.Path(__file__).resolve().parent
IMG = H / "img"
IMG.mkdir(exist_ok=True)

# Šrafirana tamnocrvena pozadina: osnova, linije pod 45 stepeni, blago tamnjenje ka ivicama, zrno.
W, HT = 2160, 3840
BAZA, LINIJA, TAMNO = np.array([92, 15, 22]), np.array([128, 28, 36]), np.array([46, 7, 11])
SPACING, DEBLJINA = 44, 7

img = Image.new("RGB", (W, HT), tuple(BAZA))
d = ImageDraw.Draw(img)
for k in range(-HT, W + HT, SPACING):
    d.line([(k, 0), (k + HT, HT)], fill=tuple(LINIJA), width=DEBLJINA)

arr = np.asarray(img).astype(np.float32)
y, x = np.mgrid[0:HT, 0:W].astype(np.float32)
# Vinjeta: ivice tamnije, sredina svetlija.
r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - HT / 2) / (HT / 2)) ** 2) / np.sqrt(2)
t = np.clip((r - 0.35) / 0.65, 0, 1)[..., None]
arr = arr * (1 - 0.55 * t) + TAMNO * (0.55 * t)
# Zrno: blago, da papir ne izgleda kao digitalna boja.
rng = np.random.default_rng(7)
arr += rng.normal(0, 3.5, arr.shape[:2])[..., None]
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(IMG / "srafura.png")

# Ovalni brojač: oker, nacrtan u 4x pa smanjen radi glatkih ivica.
S = 4
ov = Image.new("RGBA", (1200 * S, 800 * S), (0, 0, 0, 0))
ImageDraw.Draw(ov).ellipse([40 * S, 40 * S, 1160 * S, 760 * S], fill=(217, 162, 58, 255))
ov.resize((1200, 800), Image.LANCZOS).save(IMG / "oval.png")
print("ok", IMG / "srafura.png", IMG / "oval.png")
