"""Naslovna 1080x1920 iz img/cover-a.png. Tekst je iznad broja pregleda (y < 1520), sve vazno u 3:4 isecku (y 240..1680)."""
import glob, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, GORE = 1080, 1920, 140
F = next(p for p in (os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Fonts\Roboto-Black.ttf"), r"C:\Windows\Fonts\Roboto-Black.ttf",
     *glob.glob("../**/Roboto-Black.ttf", recursive=True), *glob.glob("../../**/Roboto-Black.ttf", recursive=True)) if os.path.exists(p))
s = np.asarray(Image.open("img/cover-a.png").convert("RGB").resize((W, H), Image.LANCZOS)).astype(np.float32)
a = np.concatenate([s[GORE:], s[-GORE:][::-1]])            # podignuto; dno je ogledalo koje ionako tone u mrak
y = np.arange(H, dtype=np.float32)
m = np.clip((y - 1215) / 70, 0, 1) * .62 + np.clip((y - 1560) / 260, 0, 1) * .34
im = Image.fromarray((a * (1 - m)[:, None, None]).clip(0, 255).astype(np.uint8))
def red(t, dno, sirina, gore, dole):
    global im
    f = ImageFont.truetype(F, 100); f = ImageFont.truetype(F, int(100 * sirina / f.getlength(t)))
    k = Image.new("L", (W, H)); ImageDraw.Draw(k).text((W / 2, dno), t, font=f, fill=255, anchor="ms")
    sen = k.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(12))
    im = Image.composite(Image.new("RGB", (W, H), (14, 2, 4)), im, sen.point(lambda v: int(v * .85)))
    x0, y0, x1, y1 = k.getbbox(); print(t, "px", f.size, "okvir", (x0, y0, x1, y1))
    q = np.clip((y - y0) / (y1 - y0), 0, 1)[:, None]
    b = (np.array(gore) * (1 - q) + np.array(dole) * q)[:, None, :].repeat(W, 1).astype(np.uint8)
    im = Image.composite(Image.fromarray(b), im, k)
red("POKLON ZA", 1372, 610, (255, 255, 255), (222, 236, 250))
red("SNEŽNU KRALJICU", 1508, 960, (255, 233, 160), (240, 176, 60))
os.makedirs("out", exist_ok=True); im.save("out/naslovna-snezna-kraljica.png")
p = im.copy(); d = ImageDraw.Draw(p); d.rectangle((840, 270, W, 490), outline="lime", width=4); d.rectangle((0, 1520, 560, 1645), outline="lime", width=4)
S = Image.new("RGB", (1500, 960), "#202024"); S.paste(im.resize((540, 960)), (0, 0)); S.paste(p.crop((0, 240, W, 1680)).resize((720, 960)), (560, 0)); S.paste(im.crop((0, 240, W, 1680)).resize((180, 240)), (1300, 60)); S.save("build/naslovna.jpg", quality=92)
