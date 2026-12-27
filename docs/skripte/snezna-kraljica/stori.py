"""Stori 1080x1920 iz img/cover-b2.png. Vazno je izmedju y 250 i 1580 (gore ime profila, dole polje za odgovor)."""
import glob, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920
F = next(p for p in (os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\Roboto-Black.ttf"), r"C:\Windows\Fonts\Roboto-Black.ttf",
     *glob.glob("../**/Roboto-Black.ttf", recursive=True), *glob.glob("../../**/Roboto-Black.ttf", recursive=True)) if os.path.exists(p))
s = np.asarray(Image.open("img/cover-b2.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
a = s
y = np.arange(H, dtype=np.float32)
m = np.clip((y - 1250) / 120, 0, 1) * .35 + np.clip((y - 1560) / 300, 0, 1) * .3
im = Image.fromarray((a * (1 - m)[:, None, None]).clip(0, 255).astype(np.uint8))
def red(t, dno, sirina, gore, dole):
    global im
    f = ImageFont.truetype(F, 100); f = ImageFont.truetype(F, int(100 * sirina / f.getlength(t)))
    k = Image.new("L", (W, H)); ImageDraw.Draw(k).text((W / 2, dno), t, font=f, fill=255, anchor="ms")
    sen = k.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(12))
    im = Image.composite(Image.new("RGB", (W, H), (3, 8, 20)), im, sen.point(lambda v: int(v * .85)))
    x0, y0, x1, y1 = k.getbbox(); print(t, "px", f.size, "okvir", (x0, y0, x1, y1))
    q = np.clip((y - y0) / (y1 - y0), 0, 1)[:, None]
    b = (np.array(gore) * (1 - q) + np.array(dole) * q)[:, None, :].repeat(W, 1).astype(np.uint8)
    im = Image.composite(Image.fromarray(b), im, k)
red("SVI SU BEŽALI OD NJE.", 1385, 940, (255, 255, 255), (222, 236, 250))
red("OSIM JEDNOG DEČAKA.", 1510, 940, (255, 233, 160), (240, 176, 60))
os.makedirs("out", exist_ok=True); im.save("out/stori-snezna-kraljica.png")
