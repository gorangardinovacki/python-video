"""Naslovna 1080x1920: nova slika (img/naslovna-2.png) + naslov u dva reda.
Upotreba: python naslovna.py [ID_SLIKE] [Y_NASLOVA]   -> out/naslovna-ID_SLIKE.png
bez argumenata: naslovna-2 i naslov na y 860.
Naslov je u sredini kadra: ispod ikonice videa (y > 490) i iznad broja pregleda (y < 1520)."""
import pathlib, sys
from PIL import Image, ImageDraw, ImageFont

H = pathlib.Path(__file__).resolve().parent
ID = sys.argv[1] if len(sys.argv) > 1 else "naslovna-2"
RED1_Y = int(sys.argv[2]) if len(sys.argv) > 2 else 860
GRADE = "burgundy" in sys.argv[3:]
OPCIJE = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)  # traka=RRGGBB tekst=RRGGBB ime=naziv
def boja(hex_, podrazumevana):
    return tuple(int(hex_[i:i + 2], 16) for i in (0, 2, 4)) if hex_ else podrazumevana
W, HT = 1080, 1920
REDOVI = ["SVI SU MORALI", "DA PREŽIVE"]
SIRINA_MAX = 900          # najduži red, u pikselima
CRVENA = (255, 59, 48)    # traka za drugi red, boja iz kolaž stila
BELA = (255, 255, 255)
TRAKA = boja(OPCIJE.get("traka"), CRVENA)     # opciono: traka=RRGGBB
TEKST2 = boja(OPCIJE.get("tekst"), BELA)      # opciono: tekst=RRGGBB, za drugi red
FONT = str(H / "assets" / "fonts" / "Roboto-Black.ttf")

# Pozadina: nova slika, skalirana na visinu i isečena po sredini.
bg = Image.open(H / "img" / f"{ID}.png").convert("RGB")
s = HT / bg.height
bg = bg.resize((round(bg.width * s), HT), Image.LANCZOS)
x0 = (bg.width - W) // 2
bg = bg.crop((x0, 0, x0 + W, HT))

# Opciono: burgundy ton (tamnije, više vinsko), svetla flare ostaju kakva jesu.
if GRADE:
    import numpy as np
    a = np.asarray(bg).astype(np.float32)
    lum = a.mean(axis=2) / 255
    w = (1 - np.clip((lum - 0.6) / 0.3, 0, 1))[..., None] * 0.85
    burg = a * np.array([0.62, 0.32, 0.5], np.float32) + np.array([14, 0, 14], np.float32)
    a = a * (1 - w) + burg * w
    bg = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# Blago zatamnjenje sredine da beli tekst bude čitljiv.
shade = Image.new("L", (W, HT), 0)
d = ImageDraw.Draw(shade)
for y in range(RED1_Y - 160, RED1_Y + 440):
    a = int(90 * max(0, 1 - abs(y - (RED1_Y + 140)) / 300))
    d.line([(0, y), (W, y)], fill=max(a, 0))
bg = Image.composite(Image.new("RGB", (W, HT), (40, 6, 10)), bg, shade)

def velicina(tekst, sirina):
    """Najveći font čiji je tekst uži od zadate širine."""
    lo, hi = 40, 400
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if ImageFont.truetype(FONT, mid).getlength(tekst) <= sirina: lo = mid
        else: hi = mid - 1
    return lo

velicina_fonta = min(velicina(r, SIRINA_MAX) for r in REDOVI)
font = ImageFont.truetype(FONT, velicina_fonta)

# Prvi red: beli tekst direktno na pozadini.
ov = Image.new("RGBA", (W, HT), (0, 0, 0, 0))
d = ImageDraw.Draw(ov)
w1 = font.getlength(REDOVI[0])
d.text(((W - w1) / 2, RED1_Y), REDOVI[0], font=font, fill=BELA + (255,))
bg = Image.alpha_composite(bg.convert("RGBA"), ov)

# Drugi red: beli tekst na nagnutoj crvenoj traci, traka se rotira kao celina.
w2 = font.getlength(REDOVI[1])
tr_w, tr_h = int(w2 + 110), int(velicina_fonta * 1.25)
traka = Image.new("RGBA", (tr_w + 40, tr_h + 40), (0, 0, 0, 0))
dt = ImageDraw.Draw(traka)
dt.rounded_rectangle([20, 20, 20 + tr_w, 20 + tr_h], radius=18, fill=TRAKA + (255,))
dt.text((20 + (tr_w - w2) / 2, 20 + (tr_h - velicina_fonta) / 2 - velicina_fonta * 0.08),
        REDOVI[1], font=font, fill=TEKST2 + (255,))
traka = traka.rotate(-3, resample=Image.BICUBIC, expand=True)
ty = RED1_Y + velicina_fonta * 1.25 + 30
bg.alpha_composite(traka, (round((W - traka.width) / 2), round(ty)))

izlaz = H / "out"
izlaz.mkdir(exist_ok=True)
ime = OPCIJE.get("ime") or ((ID if ID.startswith("naslovna") else "naslovna-" + ID) + ("-burgundy" if GRADE else ""))
bg.convert("RGB").save(izlaz / f"{ime}.png")
print("ok", izlaz / f"{ime}.png", "font", velicina_fonta, "y", RED1_Y)
