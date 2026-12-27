"""Naslovna slika (cover) za verziju B, 1080x1920. Sve vazno je unutar 3:4 isecka profila (y 240..1680).
Pokretanje:  python naslovna.py [pozadina]   ->  out/naslovna-B-cvece.png  i  build/naslovna-pregled.jpg
"""
import json, pathlib, sys
from PIL import Image, ImageDraw
import film
from kolaz import resolve, render_frame

BG = sys.argv[1] if len(sys.argv) > 1 else "B01b"
OUT = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "out/naslovna-B-cvece.png")
X = lambda px: (px - 540) / 540
Y = lambda py: (960 - py) / 540

s = film.Scene("B", "koverat", cam=[(0, (0, 0, -10), "linear"), (film.T0[1], (0, 0, -10), "linear")])
still = lambda *a, **k: (lambda ly: (ly.pop("wiggle", None), ly)[1])(s.add(*a, **k))

# prostor i svetlo
bw = 1.16 if BG == "B01b" else 1.0
still(f"img/{BG}.png", 2 * film.HY * bw, (0, -.10 if BG == "B01b" else 0), 30, id="pozadina")
still("img/e/zrak.png", 3.2, (.10, .35), 6, opacity=.50)
still("img/e/sjaj-topli.png", 2.7, (0, Y(960)), 5, opacity=.70)
still("img/e/zavesa-gore-plum.png", 2.5, (0, Y(360)), 4, id="zavesa-gore", opacity=.80)
s.layers[-1].pop("screen_height"); s.layers[-1]["screen_width"] = 3.3

# latice iza nje
P = [(95, 700, .085, 20), (985, 760, .10, -35), (60, 1010, .075, 70), (1010, 1085, .07, 120)]
for i, (x, y, h, r) in enumerate(P): still(f"img/e/latica{i}.png", h, (X(x), Y(y)), 2 + i, rot_deg=r)

# Vera: vrh kose na y = 640, lice i ceo koverat u isecku
W = 1105 / 540; H = W * 1.5; top = film.box("V01b")[2]
still("img/V01b.png", H, (X(536), Y(655) - (.5 - top) * H), -1.6, id="vera")
still("img/e/zavesa-dole-plum.png", 2.5, (0, Y(1700)), -3.3, id="zavesa", opacity=.75)
s.layers[-1].pop("screen_height"); s.layers[-1]["screen_width"] = 3.3

# latice ispred
for i, (x, y, h, r) in enumerate([(105, 1440, .15, 35)]):
    still(f"img/e/latica{i + 5}.png", h, (X(x), Y(y)), -3.4, rot_deg=r)

# naslov
Q, F, tot = s.row([(0, w) for w in "PISMO JE KASNILO".split()], .40, 1.68)
for _, w, x in Q: s.put(w, x - tot / 2, Y(368), F, 0, film.CREAM, None, enter="cut", dur=0)
Q, F, tot = s.row([(0, w) for w in "5 GODINA".split()], .60, 1.50)
s.pill(Y(570), F, tot, [(0, "5 GODINA")], film.VIOLET, None); s.layers[-1]["enter"] = {"preset": "cut", "at": 0}
for _, w, x in Q: s.put(w, x - tot / 2, Y(570), F, 0, film.WHITE, None, enter="cut", dur=0, shadow=False)

sc = s.build()
doc = {"version": "1.0", "output": {"width": 1080, "height": 1920, "fps": 30, "path": "build/x.mp4"},
       "style": {"grain": .02, "vignette": .22, "paper_edge": None, "background": "#0A0A10"}, "scenes": [sc]}
p = pathlib.Path("naslovna.tmp.json"); p.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
try: im = Image.fromarray(render_frame(resolve(str(p)), t=2.0))
finally: p.unlink()
im.save(OUT)

# pregled: cela slika, 3:4 isecak profila, i prava velicina na telefonu
crop = im.crop((0, 240, 1080, 1680)); S = Image.new("RGB", (1500, 960), "#202024")
S.paste(im.resize((540, 960), 3), (0, 0)); S.paste(crop.resize((600, 800), 3), (570, 80)); S.paste(crop.resize((250, 333), 3), (1210, 80)); S.paste(crop.resize((130, 173), 3), (1210, 460))
S.save("build/naslovna-pregled.jpg" if OUT.parent.name == "out" else OUT.with_suffix(".jpg"), quality=92)
