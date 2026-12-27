"""Pismo koje je kasnilo pet godina: jedna prica, pet verzija. Pise scenario-A.json ... scenario-E.json.

A  klasik       odobreni stil: reci pri vrhu, naglasak na crvenoj ili ljubicastoj podlozi
B  cvece        toplo i nezno: likovi veci, tekst dole, reci isplivavaju, latice
C  velike reci  dzinovske reci stoje IZA likova, slova dolecu iz kamere
D  razglednica  papir i mastilo: pozadina je stara razglednica, a likovi izlaze iz nje
E  crno-belo    jedine boje su crvena i ljubicasta; tekst slozen u blok; boja se vraca na "DA"
Pokretanje:  python film.py [A B ...]
"""
import hashlib, json, math, pathlib, random, re, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = pathlib.Path(__file__).resolve().parent
FONT = "assets/fonts/Roboto-Black.ttf"; M = 400
PF = ImageFont.truetype(str(R / FONT), M)
D, HY, CAP, EARLY = 10.0, 16 / 9, .711, .07
DIA = "ŠĐČĆŽ"
WHITE, CREAM, LILAC, VIOLET, RED, INK = "#FFFFFF", "#FFF4E0", "#D3C2FF", "#6A45D6", "#C8142B", "#1D2A4A"
REC = json.loads((R / "build/reci.json").read_text(encoding="utf-8")); VO = 95.03; END = 97.0
SH = {"opacity": .75, "offset": .012, "softness": .025, "distance": .05}

# rows before "|" are the lead, after it the punch. Phrases change only where the voice pauses.
STORY = [
    ("koverat", ["RADILA JE | U POŠTI.", "I JEDNOG JUTRA / PRONAŠLA JE | PISMO ZA SEBE."]),
    ("godine", ["KASNILO JE | PET GODINA."]),
    ("beograd", ["BEOGRAD, | APRIL 1946."]),
    ("dzak", ["IZ DŽAKA KOJI JE | PREŽIVEO RAT,", "VERA VADI KOVERAT / I ODMAH PREPOZNAJE | RUKOPIS."]),
    ("pavle", ["| PAVLE.", "STUDENT KOJI JOJ JE / PRED RAT SVAKE SUBOTE | DONOSIO CVEĆE."]),
    ("nestao", ["A ONDA JE | NESTAO,", "BEZ | REČI."]),
    ("ostavio", ["PET GODINA JE VEROVALA / DA JU JE | OSTAVIO."]),
    ("ruke", ["DRHTAVIM RUKAMA / OTVARA | KOVERAT."]),
    ("pismo", ["ČEKAM TE / U NEDELJU / U PODNE, | KOD KONJA.", "AKO DOĐEŠ, / ZNAĆU DA JE / ODGOVOR | DA."]),
    ("zig", ["GLEDA | ŽIG.", "PETAK, | 4. APRIL 1941."]),
    ("sesti", ["A TA | NEDELJA...", "BILA JE | 6. APRIL."]),
    ("bombe", ["TOG JUTRA BOMBE / SU PALE NA | BEOGRAD."]),
    ("rusevine", ["PISMO JE OSTALO | POD RUŠEVINAMA.", "NIKADA NIJE STIGLO | DO NJE."]),
    ("kasno", ["VERA ZNA DA JE | KASNO."]),
    ("hod", ["ALI U NEDELJU, U PODNE, / IPAK ODLAZI | KOD KONJA."]),
    ("nikoga", ["NEMA | NIKOGA."]),
    ("cvece", ["SAMO NA POSTOLJU LEŽI / SVEŽ BUKETIĆ | CVEĆA."]),
    ("glas", ["A ONDA, IZA NJE, | TIH GLAS:"]),
    ("mrak", ["ČEKAO SAM TE | DO MRAKA."]),
    ("logor", ["POSLE SU ME ODVELI U | ZAROBLJENIŠTVO."]),
    ("ne", ["MISLIO SAM DA JE / ODGOVOR BIO | NE."]),
    ("stiglo", ["VERA PODIŽE | KOVERAT.", "STIGLO JE | TEK SAD."]),
    ("da", ["ODGOVOR JE | DA."]),
    ("kraj", ["NEKA PISMA | NE KASNE.", "SAMO ČEKAJU / DA RAT | PROĐE."]),
]
IDS = [k for k, _ in STORY]


def align():
    """Give every word on screen the time at which it is spoken."""
    n = lambda s: re.sub(r"\W+", "", s.lower()); same = {"4": "četvrti", "6": "šesti"}; j = 0; out = {}
    for sid, ph in STORY:
        P = []
        for p in ph:
            lead, pun = p.split("|"); rows = [r.split() for r in lead.split("/") if r.strip()] + [pun.split()]; Q = []
            for r in rows:
                q = []
                for w in r:
                    k = same.get(n(w), n(w))
                    while n(REC[j][0]) != k:
                        assert n(REC[j][0]) == "kaže", (w, REC[j]); j += 1
                    q.append((REC[j][1] - EARLY, w)); j += 1
                Q.append(q)
            P.append((Q[:-1], Q[-1]))
        out[sid] = P
    assert j == len(REC); return out


PH = align()
T0 = [0.0] + [round(((PH[s][0][0] or [PH[s][0][1]])[0][0][0] - .30) * 30) / 30 for s in IDS[1:]] + [END]

# face centre (u, v) of every person in a picture
FACE = {"V01a": [(.48, .39)], "V01b": [(.49, .32)], "V01c": [(.42, .32)], "V04a": [(.49, .31)], "V04b": [(.47, .29)], "V07a": [], "V07b": [(.385, .264)], "V07b-o": [(.615, .264)],
        "V14a": [(.48, .477)], "V14b": [(.41, .496)], "V14b-o": [(.59, .496)], "V15a": [(.488, .111)], "V15b": [(.545, .087)], "V18a": [(.405, .34)], "V18a-o": [(.595, .34)], "V18b": [(.492, .496)],
        "V22a": [(.61, .33)], "V22b": [(.397, .31)], "V05a": [(.496, .28)], "V06a": [(.508, .15)], "V06b": [(.52, .32)], "P05a": [(.54, .25)], "P05b": [(.488, .12)], "P05c": [(.574, .313)],
        "P19a": [(.512, .10)], "P19b": [(.512, .37)], "P20a": [(.512, .332)], "P20b": [(.512, .21)], "P18a": [(.49, .114)], "P18b": [(.49, .147)], "P21a": [(.52, .523)], "P21b": [(.45, .48)],
        "Z23a": [(.385, .32), (.61, .27)], "Z23b": [(.426, .47), (.512, .237)], "Z23c": [(.324, .155), (.58, .11)], "Z05a": [(.336, .168), (.56, .10)], "R08a": [], "R08b": []}
WIDE = {"V04a", "V14a", "V14b", "V14b-o", "V18b", "R08a", "R08b", "P19b", "P20a", "P21a", "Z23a"}      # cut at the sides: must be wider than the frame
_box = {}


def box(name):
    """aspect, and the alpha bounding box as fractions: left, top, right, bottom"""
    if name not in _box:
        im = Image.open(R / f"img/{name}.png"); a = im.size[0] / im.size[1]; im.thumbnail((700, 700)); A = np.asarray(im.convert("RGBA"))[..., 3] > 60; ys, xs = np.where(A)
        _box[name] = (a, xs.min() / A.shape[1], ys.min() / A.shape[0], (xs.max() + 1) / A.shape[1], (ys.max() + 1) / A.shape[0])
    return _box[name]


def bb(t):
    l, a, r, b = PF.getbbox(t, anchor="ls"); return l / M, a / M, r / M, b / M, PF.getlength(t) / M


def capt(t): return CAP + (.2 if any(c in DIA for c in t) else 0)      # height of a word above its baseline


def foil(txt, F, kind):
    pad = .12; px = min(620, max(60, int(F * 540 * 1.5))); key = hashlib.md5(f"{txt}|{px}|{kind}|2".encode()).hexdigest()[:14]; p = R / f"img/t/{key}.png"
    if not p.exists():
        p.parent.mkdir(exist_ok=True); f = ImageFont.truetype(str(R / FONT), px); l, a, r, b = f.getbbox(txt, anchor="ls"); q = int(pad * px); S = (r - l + 2 * q, b - a + 2 * q)
        m = Image.new("L", S, 0); ImageDraw.Draw(m).text((q - l, q - a), txt, font=f, fill=255, anchor="ls"); ma = np.asarray(m).astype(np.float32) / 255; yy = (np.arange(S[1])[:, None] - (q - a - CAP * px)) / (CAP * px)
        st = {"krem": [(-.3, (255, 255, 255)), (.35, (255, 251, 242)), (1.1, (226, 214, 200))], "ljub": [(-.3, (250, 245, 255)), (.35, (216, 198, 255)), (1.1, (150, 114, 246))], "crv": [(-.3, (255, 116, 104)), (.4, (232, 34, 52)), (1.1, (150, 8, 30))],
              "zlato": [(-.3, (255, 246, 214)), (.4, (255, 220, 150)), (1.1, (238, 168, 82))]}[kind]
        c = np.dstack([np.interp(yy, [s[0] for s in st], [s[1][k] for s in st]).repeat(S[0], 1) for k in range(3)]); h = np.asarray(m.filter(ImageFilter.GaussianBlur(px * .012))).astype(np.float32) / 255
        c = c * (1 + np.clip((np.gradient(h, axis=0) + .5 * np.gradient(h, axis=1)) * px * .03, -.3, .3))[..., None]
        Image.fromarray(np.dstack([np.clip(c, 0, 255), ma * 255]).astype(np.uint8)).save(p, compress_level=3)
    return f"img/t/{key}.png", pad


EASES = {"linear": lambda p: p, "inOutSine": lambda p: .5 - .5 * math.cos(math.pi * p), "outCubic": lambda p: 1 - (1 - p) ** 3}
TOP = {"A": .57, "B": 1.20, "C": .72, "D": .60, "E": .46}      # where the top of the hair ends up


class Scene:
    def __init__(s, V, sid, side=1, push=.6, tr=None, texty=None, zc=-1.6, cam=None):
        s.V, s.id, s.i = V, sid, IDS.index(sid); s.a, s.b = T0[s.i], T0[s.i + 1]; s.len = round(s.b - s.a, 3); s.zc = zc; s.layers = []; s.n = 0; s.extra = []; s.rnd = random.Random(sid + V)
        s.low = V == "B" if texty is None else texty == "low"; s.cy = .42 if s.low else -.46; s.top = TOP[V] if not (V == "B" and not s.low) else .57; s.tr = tr; s.drift = None
        if V == "D": side, push = side * .5, push * .5
        s.cam = cam or [(0, (.12 * side, 0, -10), "linear"), (s.len, (-.12 * side, 0, -10 + push), "inOutSine")]
        s.kmax = max((D + zc) / (zc - p[2]) for _, p, _ in s.cam)

    # ---- camera
    def at_cam(s, t):
        k = s.cam
        if t <= k[0][0]: return k[0][1]
        for (t0, p0, _), (t1, p1, e) in zip(k, k[1:]):
            if t <= t1: q = EASES[e]((t - t0) / (t1 - t0)); return tuple(a + (b - a) * q for a, b in zip(p0, p1))
        return k[-1][1]

    def pin(s, ly, a=0.0, b=None, fly=None):
        """Hold a layer still on screen while the camera moves. fly: [(dt, scale, dx, dy, rot, opacity, ease)] on top."""
        b = s.len + .5 if b is None else b; z, pos = ly.get("z", 0), ly["pos"]; ks = []
        def key(t, ease, sc=1, dx=0, dy=0, rot=None, op=None):
            cx, cy, cz = s.at_cam(t); k = (z - cz) / (D + z); d = {"t": round(t, 3), "scale": round(k * sc, 5), "offset": [round(pos[0] * (k - 1) + cx * D / (D + z) + dx * k, 5), round(pos[1] * (k - 1) + cy * D / (D + z) + dy * k, 5)], "ease": ease}
            if rot is not None: d["rot_deg"] = round(rot, 2)
            if op is not None: d["opacity"] = op
            ks.append(d)
        t = max(0, a)
        if fly:
            for dt, sc, dx, dy, rot, op, e in fly: key(max(0, a) + dt, e, sc, dx, dy, rot, op)
            t = max(0, a) + fly[-1][0]
        else: key(t, "linear")
        while t + .4 < min(b, s.len): t += .4; key(t, "linear")
        if s.len > t + .02: key(s.len, "linear")
        ly["keyframes"] = ks; return ly

    def L(s, t): return round(max(0.0, t - s.a), 3)

    # ---- layers
    def add(s, src, h, pos, z=0.0, **kw):
        s.n += 1; ly = {"id": kw.pop("id", f"i{s.n}"), "src": src, "z": round(z, 3), "pos": [round(pos[0], 4), round(pos[1], 4)], "screen_height": round(h, 4), "edge": False, "shadow": False}
        ly.update(kw); s.layers.append(ly); return ly

    def col(s): return s.V != "E" or s.i >= IDS.index("da")

    def pic(s, name): return f"img/{'' if s.col() else 'cb/'}{name}.png"

    def bg(s, name, color=None, zoom=1.0):
        """Fills the frame for the whole camera path. Returns a function: picture (u, v) -> screen position."""
        m = 1.0
        for q in np.linspace(0, s.len, 25):
            cx, cy, cz = s.at_cam(q); sc = (D + 30) / (30 - cz); u = D / (30 - cz); m = max(m, (1.045 + abs(cx) * u) / sc, (HY * 1.03 + abs(cy) * u) / HY / sc)
        m *= zoom
        if color: s.flat(color, 30); return lambda u, v: ((u - .5) * 2 * m, (.5 - v) * 2 * HY * m)
        if s.V == "D":
            s.add("img/B09a.png", 2 * HY * m, (0, 0), 30, id="papir"); return s.card(name)
        s.add(s.pic(name), 2 * HY * m, (0, 0), 30, id="pozadina"); return lambda u, v: ((u - .5) * 2 * m, (.5 - v) * 2 * HY * m)

    def card(s, name, top=None, w=None):
        full = s.id in ("beograd", "nikoga", "cvece", "hod"); w = w or (1.60 if full else 1.80); im = Image.open(R / f"img/r/{name}.png"); h = w * im.size[1] / im.size[0]; top = top or (.58 if full else .47); r = (1.1, -1.3, .8, -.9)[s.i % 4]; y = top - h / 2
        ly = s.add(f"img/r/{name}.png", h, (0, y), 8, id="razglednica", rot_deg=r, shadow={"opacity": .45, "offset": .03, "softness": .05, "distance": .3},
              keyframes=[{"t": 0, "scale": 1.06, "rot_deg": 2.2 * (1 if r > 0 else -1), "ease": "linear"}, {"t": .7, "scale": 1.0, "rot_deg": 0, "ease": "outCubic"}, {"t": s.len, "scale": 1.025, "ease": "inOutSine"}])
        s.cardbox = (w, h, y); return lambda u, v: ((u - .5) * w * .92, y + (.5 - v) * h * .95)

    def flat(s, color, z=30.0, **kw):
        s.n += 1; ly = {"id": f"c{s.n}", "color": color, "z": z, "pos": [0, 0], "screen_width": 3.2, "screen_height": 5.0, "edge": False, "shadow": False}; ly.update(kw); s.layers.append(ly); return ly

    def fig(s, name, x=0.0, top=None, h=None, feet=None, at=None, frm=(0, -.12), dur=.7, grow=1.02, z=None, shade=True, out=None, scale=1.0, **kw):
        """A cut-out placed by its face (x) and by where the top of the hair is when the scene ends."""
        a, x0, vt, x1, vb = box(name); z = s.zc if z is None else z; top = s.top if top is None else top; F = FACE[name]; u = F[0][0] if len(F) == 1 else (F[0][0] + F[1][0]) / 2 if F else .5
        k1 = (D + z) / (z - s.cam[-1][1][2]); cy1 = s.cam[-1][1][1] * D / (z - s.cam[-1][1][2]); t0 = top
        for _ in range(6):
            H = (t0 - feet) / (vb - vt) if feet is not None else max(h or 0, (t0 + 1.96) / (1 - vt), ((2.36 if name != "V04a" else 2.13) / a if name in WIDE else 0)) * scale; py = t0 - (.5 - vt) * H; t0 += top - ((((t0 - py) * grow + py) * k1) - cy1)
        w = H * a; px = x - (u - .5) * w
        if name in WIDE: m = 1.12 if name != "V04a" else 1.05; px = max(-(w / 2 - m), min(w / 2 - m, px))
        t = s.L(at) if at else 0.0; ks = [{"t": t, "offset": list(frm), "opacity": 0.0 if at else 1.0, "scale": 1.0, "ease": "linear"}]
        if at: ks.append({"t": round(t + .28, 3), "opacity": 1.0, "ease": "linear"})
        ks.append({"t": round(t + dur, 3), "offset": [0, 0], "ease": "outCubic"})
        if out: o = s.L(out); ks += [{"t": o, "opacity": 1.0, "ease": "linear"}, {"t": round(o + .8, 3), "opacity": 0.0, "ease": "linear"}]
        ks.append({"t": s.len, "scale": grow, "ease": "inOutSine"}); ks.sort(key=lambda q: q["t"])
        if feet is not None and shade: s.add("img/e/senka.png", .16 * H * .55, (px + ((x0 + x1) / 2 - .5) * w, feet + .015), z + .05, opacity=.75) ; s.layers[-1].pop("screen_height"); s.layers[-1].update(screen_width=round((x1 - x0) * w * 1.5, 3)); s.layers.pop()
        ly = s.add(s.pic(name), H, (px, py), z, id=f"{name}_{s.n}", keyframes=ks, wiggle={"rot_deg": .22, "scale": .003, "hz": .17, "phase": round(s.rnd.random(), 2)})
        if at: ly["enter"] = {"preset": "cut", "at": t}
        ly.update(kw); s.lastbox = (px, py, w, H); return ly

    def prop(s, name, pos, h=None, w=None, z=-2.0, rot=0.0, at=None, frm=(0, -.5), r0=0.0, dur=.6, sway=.6, grow=1.03, shadow=True, **kw):
        """A thing placed by the centre of its visible part."""
        a, x0, v0, x1, v1 = box(name); H = h / (v1 - v0) if h else w / (x1 - x0) / a; W = H * a; t = s.L(at) if at else 0.0
        ks = [{"t": t, "offset": list(frm), "opacity": 0.0, "rot_deg": r0, "scale": 1.0, "ease": "linear"}, {"t": round(t + .2, 3), "opacity": 1.0, "ease": "linear"}, {"t": round(t + dur, 3), "offset": [0, 0], "rot_deg": 0, "ease": "outCubic"}, {"t": max(s.len, round(t + dur + .1, 3)), "scale": grow, "ease": "inOutSine"}]
        ly = s.add(s.pic(name), H, (pos[0] - ((x0 + x1) / 2 - .5) * W, pos[1] + ((v0 + v1) / 2 - .5) * H), z, id=f"{name}_{s.n}", rot_deg=rot, keyframes=ks, wiggle={"rot_deg": sway, "pos": [0, .006], "hz": .23, "phase": round(s.rnd.random(), 2)}, shadow={"opacity": .5, "offset": .03, "softness": .05, "distance": .3} if shadow else False)
        if t > 0: ly["enter"] = {"preset": "cut", "at": t}
        ly.update(kw); return ly

    # ---- light and air
    def glow(s, c, size, pos, z=6, op=.6, at=None, hz=.3, amp=.08):
        kw = {"enter": {"preset": "fade", "at": s.L(at), "duration": .6}} if at else {}
        if not s.col() and c in ("topli", "vatra", "plavi"): op *= .6 if c != "vatra" else 1; c = "crveni" if c == "vatra" else "beli"
        return s.add(f"img/e/sjaj-{c}.png", size, pos, z, opacity=op, wiggle={"scale": amp, "hz": hz, "phase": round(s.rnd.random(), 2)}, **kw)

    def flash(s, c, pos, at, size=2.6, z=-3.2, op=.8, dur=.8):
        if not s.col() and c in ("topli", "vatra"): c = "crveni" if c == "vatra" else "beli"
        a = s.L(at); s.add(f"img/e/sjaj-{c}.png", size, pos, z, enter={"preset": "cut", "at": a}, exit={"preset": "cut", "at": round(a + dur, 3)}, keyframes=[{"t": a, "scale": .35, "opacity": 0, "ease": "linear"}, {"t": round(a + .1, 3), "scale": .8, "opacity": op, "ease": "outCubic"}, {"t": round(a + dur, 3), "scale": 1.5, "opacity": 0, "ease": "linear"}])

    def ring(s, pos, at, size=.6, grow=3.4, dur=1.0, z=-1.2, col=None, op=.8):
        a = s.L(at); s.n += 1; col = col or (RED if s.V == "D" else CREAM)
        s.layers.append({"id": f"prsten{s.n}", "art": {"kind": "shape", "shape": "ring", "color": col, "radius": .02, "seed": s.i, "texture": 0, "jitter": 0}, "z": z, "pos": [round(q, 3) for q in pos], "screen_width": size, "screen_height": size, "edge": False, "shadow": False,
                         "enter": {"preset": "cut", "at": a}, "exit": {"preset": "cut", "at": round(a + dur, 3)}, "keyframes": [{"t": a, "scale": .35, "opacity": op, "ease": "linear"}, {"t": round(a + dur, 3), "scale": grow, "opacity": 0.0, "ease": "outCubic"}]})

    def fall(s, kind, n, a=0.0, size=(.05, .10), up=False, z=(-3.2, 9), dur=(4, 8), op=1.0, sway=.5):
        """Petals, ash or embers drifting through all depths; the closest ones keep to the edges."""
        r = s.rnd; src = {"latica": [f"latica{i}" for i in range(12)], "pepeo": ["pepeo0", "pepeo1"], "iskra": ["pepeo2"], "prah": ["prah"]}[kind]
        for k in range(n):
            zz = r.uniform(*z); x = r.choice((-1, 1)) * r.uniform(.70, 1.02) if zz < s.zc + .2 else r.uniform(-1.05, 1.05); T = r.uniform(*dur); t0 = r.uniform(a - T * .7, max(a, s.len - 1.2)); y0, y1 = (-2, 1.95) if up else (1.98, -2.0); ta, tb = max(a, t0), min(s.len, t0 + T)
            if tb - ta < .5: continue
            sw = r.uniform(-sway, sway) * (.25 if zz < s.zc + .2 else 1); rt = r.uniform(-300, 300) if kind != "prah" else 0; ks = []
            for t in np.linspace(ta, tb, 5): p = (t - t0) / T; ks.append({"t": round(float(t), 3), "offset": [round(sw * p + .06 * math.sin(p * 9 + k), 3), round((y1 - y0) * p, 3)], "rot_deg": round(rt * p, 1), "ease": "linear"})
            s.add(f"img/e/{r.choice(src)}.png", r.uniform(*size) * (1.3 if zz < s.zc else 1), (x, y0), zz, opacity=round(op * r.uniform(.7, 1), 2), keyframes=ks, wiggle={"scale": .25, "hz": round(r.uniform(.3, .8), 2), "phase": round(r.random(), 2)}, enter={"preset": "cut" if t0 >= 0 and t0 >= a else "fade", "at": round(ta, 3), "duration": .4})

    def dust(s, n=14):
        if s.V != "D": s.fall("prah", n, size=(.018, .05), up=True, z=(-1, 12), dur=(9, 16), op=.8, sway=.3)

    def fog(s, n=3, y=-.7, c="magla", op=.55, z=(4, 14), h=1.0):
        if s.V == "D": op *= .5
        for k in range(n):
            d = s.rnd.choice((-1, 1)); s.add(f"img/e/{c}.png", h * s.rnd.uniform(.8, 1.3), (-.35 * d + s.rnd.uniform(-.3, .3), y + s.rnd.uniform(-.3, .3)), z[0] + (z[1] - z[0]) * k / max(1, n - 1), opacity=round(op * s.rnd.uniform(.7, 1), 2), keyframes=[{"t": 0, "offset": [0, 0], "ease": "linear"}, {"t": s.len, "offset": [round(.10 * d * s.len, 3), .02], "ease": "linear"}])

    def beam(s, x=0.0, op=.55, z=5.0, flip=1):
        if s.V != "D": s.add("img/e/zrak.png", 3.2, (x, .35), z, opacity=op, wiggle={"rot_deg": 1.4, "scale": .03, "hz": .16}, rot_deg=0 if flip > 0 else 24)

    def rain(s, op=.55, z=3.0, H=4.8, T=1.5):
        if s.V == "D": return
        for j in (0, 1):
            ks = []; t = 0.0
            while t < s.len: ks += [{"t": round(t, 3), "offset": [0, 0], "ease": "hold"}, {"t": round(min(t + T, s.len + T) - .002, 3), "offset": [-.10 * H, -H], "ease": "linear"}]; t += T
            s.add("img/e/kisa.png", H, (.1 + j * .10 * H, j * H), z, opacity=op, keyframes=ks)

    def birds(s, n, at, pos=(0, -.5), spread=.8, size=(.10, .2), z=(4, 12), away=(1.2, 2.4)):
        r = s.rnd
        for k in range(n):
            a = s.L(at) + .07 * k; d = r.choice((-1, 1)); h = r.uniform(*size); x = pos[0] + r.uniform(-spread, spread); T = r.uniform(1.6, 2.6); nm = r.randrange(6)
            s.add(f"img/{'' if s.col() else 'cb/'}O-golub-{1 + k % 2}.png" if d > 0 else f"img/e/golub{nm}.png", h, (x, pos[1] + r.uniform(-.1, .1)), r.uniform(*z), enter={"preset": "fade", "at": round(a, 3), "duration": .15}, wiggle={"scale": .14, "rot_deg": 9, "hz": round(r.uniform(3, 4.5), 1), "phase": round(r.random(), 2)},
                  keyframes=[{"t": round(a, 3), "offset": [0, 0], "ease": "linear"}, {"t": round(a + T, 3), "offset": [round(abs(d) * r.uniform(.5, 1.3), 2), round(r.uniform(*away), 2)], "ease": "inQuad"}])

    def letters(s, n=6, at=None):
        """Envelopes flying past the camera, kept off the middle of the picture."""
        r = s.rnd; t0 = s.L(at) if at else 0
        for k in range(n):
            nm = ("O-koverat-kos", "O-koverat-nazad", "O-koverat-napred-cist")[k % 3]; d = r.choice((-1, 1)); a = t0 + r.uniform(0, max(.1, s.len - t0 - 1.4)); T = r.uniform(1.3, 2.2); x = d * r.uniform(.62, .95); h = r.uniform(.14, .26); y = r.uniform(-1.5, -.2)
            s.add(s.pic(nm), h / (box(nm)[4] - box(nm)[2]), (x, y), r.uniform(-2.8, 6), enter={"preset": "cut", "at": round(a, 3)}, keyframes=[{"t": round(a, 3), "offset": [d * .7, -1.3], "rot_deg": r.uniform(-60, 60), "ease": "linear"}, {"t": round(a + T, 3), "offset": [d * .15, 3.6], "rot_deg": r.uniform(-180, 180), "ease": "linear"}], shadow={"opacity": .4, "offset": .02, "softness": .04, "distance": .3})

    def punch(s, at, zoom=1.05, roll=.7):
        a = s.L(at); s.extra += [{"t": round(max(0, a - .02), 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "linear"}, {"t": round(a + .08, 3), "zoom": zoom, "roll_deg": roll, "ease": "outExpo"}, {"t": round(a + .6, 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "inOutSine"}]

    def scrim(s, op=.85, c="crna", z=None, low=None):
        """A soft dark edge under the text."""
        if s.V == "D": return
        low = s.low if low is None else low; c = "plum" if s.V == "B" and c == "crna" else c; z = (-3.3 if low else s.zc + .45) if z is None else z
        s.n += 1; ly = {"id": f"zavesa{s.n}", "src": f"img/e/zavesa-{'dole' if low else 'gore'}-{c}.png", "z": z, "pos": [0, -.98 if low else .92], "screen_width": 3.3, "edge": False, "shadow": False, "opacity": op}; s.layers.append(s.pin(ly))

    # ---- text
    def put(s, txt, x, y, F, t0, color, end, z=-4.4, enter="drop_in", dur=.28, shadow=SH, fly=None, kind=None):
        """One word with its left edge at x and its baseline at y."""
        l, t, r, b, _ = bb(txt); s.n += 1; a = s.L(t0); ly = {"id": f"t{s.n}", "z": z, "pos": [round(x + F * (l + r) / 2, 4), round(y - F * (t + b) / 2, 4)], "edge": False, "shadow": shadow, "enter": {"preset": "cut" if fly else enter, "at": a, "duration": dur}}
        if kind: f, pad = foil(txt, F, kind); ly.update(src=f, screen_height=round(F * (b - t + 2 * pad), 4))
        else: ly.update(text={"content": txt, "font": FONT, "color": color}, screen_height=round(F * (b - t + .12), 4))
        if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .16}
        s.pin(ly, a if fly else 0, fly=fly); s.layers.append(ly); return ly

    def row(s, items, F, maxw):
        sp = (bb("N N")[4] - 2 * bb("N")[4]) * 1.3; tot = sum(bb(w)[4] for _, w in items) + sp * (len(items) - 1); F = min(F, maxw / tot); x = 0; out = []
        for t, w in items: out.append((t, w, x * F)); x += bb(w)[4] + sp
        return out, F, tot * F

    def pill(s, y, F, tot, items, color, end, z=-4.36, rot=0.0):
        p = .17 * F; hd = max(capt(w) for _, w in items) * F; s.n += 1; a = s.L(items[0][0])
        ly = {"id": f"traka{s.n}", "art": {"kind": "shape", "shape": "rounded", "color": color, "radius": .2, "seed": s.i, "texture": 0, "jitter": 0}, "z": z, "pos": [0, round(y + hd / 2 - .01 * F, 4)], "screen_width": round(tot + 3.4 * p, 4), "screen_height": round(hd + 2.3 * p, 4), "rot_deg": rot, "edge": False,
              "shadow": {"opacity": .4, "offset": .014, "softness": .025, "distance": .05}, "enter": {"preset": "pop", "at": a, "duration": .3}}
        if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .16}
        s.pin(ly); s.layers.append(ly)

    def text(s, mood="ljub", hy=None, y0=None, lines=None):
        """All phrases of the scene in the look of this version. mood: ljub | crv | krem"""
        P = PH[s.id]; first = [(l[0] if l else p)[0][0] for l, p in P]; accent = {"ljub": VIOLET, "crv": RED, "krem": VIOLET}[mood]
        for i, (lead, pun) in enumerate(P):
            end = first[i + 1] - .20 if i + 1 < len(P) else (s.b - .06 if s.id != "kraj" else None); last = i + 1 == len(P); n = sum(len(w) for _, w in pun)
            if s.V == "E": s.block(lead + [pun], end, mood if last else "krem", y0 or 1.36); continue
            rise = lambda dy: [(0, 1, 0, dy, 0, 0.0, "linear"), (.34, 1, 0, 0, 0, 1.0, "outCubic")]
            if s.V == "C":
                lf = .155 if len(lead) < 3 else .135; H = s.top - .01 if hy is None else hy; Q, F, tot = s.row(pun, .62, 1.70); room = 1.36 - H - len(lead) * lf * 1.06 - .04
                if capt(pun[0][1]) * F > room: F0 = F; F = max(.24, room / max(capt(w) for _, w in pun)); Q = [(t, w, x * F / F0) for t, w, x in Q]; tot *= F / F0
                cap = CAP * F; base = H + .06 if cap < .24 else H - .10 * cap; kind = {"ljub": "ljub", "crv": "crv", "krem": "krem"}[mood] if last else "krem"
                for t, w, x in Q:
                    st = min(.03, .22 / len(w))
                    for j, ch in enumerate(w):
                        q = s.rnd; px = x - tot / 2 + bb(w[:j + 1])[4] * F - bb(ch)[4] * F; s.put(ch, px, base, F, t - .10 + st * j, None, end, z=s.zc + .25, kind=kind, shadow={"opacity": .85, "offset": .014, "softness": .04, "distance": .05}, fly=[(0, 3.2, px * 1.5 + q.uniform(-.2, .2), .25 + q.uniform(-.1, .2), q.uniform(-25, 25), 0.0, "linear"), (.32, 1, 0, 0, 0, 1.0, "outCubic")])
                y = base + max(capt(w) for _, w in pun) * F + .075
                for r in lead[::-1]:
                    Q, f, tot = s.row(r, lf, 1.72)
                    for t, w, x in Q: s.put(w, x - tot / 2, y, f, t, CREAM, end)
                    y += lf * 1.06
                continue
            chip = last or i % 2 == 1; lf = .152 if len(lead) < 3 else .138; low = s.V == "B" and s.low; pf = {"A": .36, "B": .36, "D": .34}[s.V]; Q, F, tot = s.row(pun, pf if n < 9 else pf * .88, 1.58 if chip else 1.70)
            base = y0 if y0 is not None else (-1.06 if low else .73); hd = max(capt(w) for _, w in pun) * F
            if s.V == "D": tc, ln = (CREAM if chip else (RED if mood == "crv" else VIOLET)), INK; sh, lsh = False, False; ent = "drop_in"
            elif s.V == "B": tc, ln = (WHITE if chip else LILAC), CREAM; sh, lsh = (False if chip else SH), SH; ent = None
            else: tc, ln = (WHITE if chip else LILAC), WHITE; sh, lsh = (False if chip else SH), SH; ent = "drop_in"
            if chip: s.pill(base, F, tot, pun, accent, end)
            for t, w, x in Q: s.put(w, x - tot / 2, base, F, t, tc, end, shadow=sh, enter=ent or "fade", fly=None if ent else rise(-.10))
            y = base + hd + (.115 if chip else .06) + .02
            for r in lead[::-1]:
                Q, f, tot = s.row(r, lf, 1.72)
                for t, w, x in Q: s.put(w, x - tot / 2, y, f, t, ln, end, shadow=lsh, enter=ent or "fade", fly=None if ent else rise(-.08))
                y += lf * 1.05

    def block(s, rows, end, mood, y0, W=1.50, x0=-.84, maxh=.98, colors=None, shadow=SH, fmax=.44, center=False, bar=True, z=-4.4):
        """Typographic block: every row is stretched to the same width; a bar grows above it."""
        dark = colors or (WHITE, WHITE); acc = {"ljub": "#A98BFF", "crv": "#FF2A3F", "krem": dark[1]}[mood]
        while True:
            Fs = [min(fmax * W / 1.5, s.row(r, 9, W)[1]) for r in rows]; H = sum(capt("".join(w for _, w in r)) * F for r, F in zip(rows, Fs)) + .055 * (len(rows) - 1)
            if H <= maxh: break
            W *= .97
        a = s.L(rows[0][0][0]); y = y0
        if bar:
            s.n += 1; ly = {"id": f"linija{s.n}", "color": acc if mood != "krem" else "#FF2A3F", "z": z, "pos": [round(x0 + .15, 4), round(y0 + .055, 4)], "screen_width": .30, "screen_height": .026, "edge": False, "shadow": False, "enter": {"preset": "slide_from", "dir": "left", "at": a, "duration": .35}}
            if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .16}
            s.pin(ly); s.layers.append(ly)
        for k, (r, F) in enumerate(zip(rows, Fs)):
            y -= capt("".join(w for _, w in r)) * F; Q, F, tot = s.row(r, F, W); xl = -tot / 2 if center else x0
            for t, w, x in Q: s.put(w, xl + x, y, F, t, acc if k == len(rows) - 1 else dark[0], end, shadow=shadow, z=z, fly=[(0, 1.0, -.16, 0, 0, 0.0, "linear"), (.24, 1, 0, 0, 0, 1.0, "outCubic")])
            y -= .055
        return y

    def build(s):
        cam = [{"t": round(t, 3), "pos": [round(q, 4) for q in p], "ease": e} for t, p, e in s.cam] + s.extra; cam.sort(key=lambda k: k["t"])
        for ly in s.layers:
            m = re.fullmatch(r"img/e/(magla|zrak|prah|kisa|golub\d)\.png", ly.get("src", ""))
            if m and not s.col(): ly["src"] = f"img/e/{m[1]}-s.png"
            if "keyframes" in ly: ly["keyframes"].sort(key=lambda k: k["t"])
            if isinstance(ly.get("shadow"), dict) and ly["shadow"] is SH: ly["shadow"] = dict(SH)
        out = {"id": s.id, "end": s.b, "camera": {"dof": {"aperture": 0}, "keyframes": cam}, "layers": s.layers}
        if s.drift: out["camera"]["drift"] = s.drift
        if s.tr and s.i: out["transition_in"] = s.tr
        return out


# which drawing and which background every version uses
CAST = {  # scene: (figure, background) for A, B, C, D, E
    "koverat": ("V01a B01a", "V01b B01b", "V01c B01a", "V01a B01b", "V01b B01a"), "godine": ("- B08a", "- B08b", "- B08a", "- B08b", "- B08a"), "beograd": ("- B03a", "- B03b", "- B03b", "- B03a", "- B03b"),
    "dzak": ("V04a B04a", "V04b B04b", "V04b B04a", "V04a B04b", "V04a B04a"), "pavle": ("P05a B05a", "Z05a B05b", "P05c B05b", "P05a B05a", "P05c B05a"), "nestao": ("V06b B06a", "V06a B06b", "V06b B06b", "V06a B06a", "V06a B06b"),
    "ostavio": ("V07b B07b", "V07b-o B07a", "V07a B07b", "V07b B07a", "V07a B07b"), "ruke": ("R08a B08b", "R08b B08a", "R08b B08b", "R08a B08a", "R08b B08b"), "bombe": ("- B12a", "- B12b", "- B12a", "- B12b", "- B12b"),
    "rusevine": ("- B13a", "- B13b", "- B13b", "- B13a", "- B13b"), "kasno": ("V14a B14a", "V14b B14b", "V14b B14a", "V14a B14b", "V14a B14a"), "hod": ("V15a B15a", "V15b B15b", "V15a B15b", "V15b B15a", "V15b B15b"),
    "nikoga": ("- B16a", "- B16b", "- B16a", "- B16b", "- B16a"), "cvece": ("- B17a", "- B17a", "- B17b", "- B17a", "- B17b"), "glas": ("V18a B18a", "V18a-o B18b", "V18a B18b", "V18a-o B18a", "V18a B18a"), "mrak": ("P19a B19a", "P19b B19b", "P19b B19a", "P19a B19b", "P19a B19a"),
    "logor": ("P20a B20a", "P20b B20b", "P20a B20b", "P20b B20a", "P20a B20b"), "ne": ("P21a B21a", "P21b B21b", "P21b B21a", "P21a B21b", "P21a B21a"), "stiglo": ("V22a B22a", "V22b B22b", "V22a B22b", "V22b B22a", "V22a B22b"),
    "da": ("Z23a B23a", "Z23b B23b", "Z23b B23a", "Z23a B23b", "Z23b B23b"), "kraj": ("- B24a", "- B24b", "- B24b", "- B24a", "- B24a"),
}


def make(V):
    out = []; vi = "ABCDE".index(V)
    TR = {"A": [{"type": "crossfade", "duration": .4}, {"type": "push", "duration": .45, "dir": "left"}, {"type": "crossfade", "duration": .4}, {"type": "push", "duration": .45, "dir": "up"}], "B": [{"type": "crossfade", "duration": .55}], "C": [{"type": "crossfade", "duration": .4}, {"type": "wipe", "duration": .5, "dir": "left"}],
          "D": [{"type": "push", "duration": .5, "dir": "left"}, {"type": "push", "duration": .5, "dir": "up"}], "E": [{"type": "cut", "duration": 0}, {"type": "dip", "duration": .3, "color": "#000000"}]}[V]

    def S(sid, **kw):
        i = IDS.index(sid); kw.setdefault("side", 1 if i % 2 else -1); kw.setdefault("tr", TR[i % len(TR)]); s = Scene(V, sid, **kw); out.append(s); s.f, s.g = (CAST[sid][vi].split() if sid in CAST else (None, None)); return s

    t = lambda sid, ph, part, k=0: (lambda P: (P[1] if part == "p" else P[0][part])[k][0])(PH[sid][ph])      # time of a word
    B, C_, DD, E_ = V == "B", V == "C", V == "D", V == "E"

    # 1 ---- she finds a letter addressed to herself
    s = S("koverat", push=.8); s.bg(s.g); s.beam(.15, .6); s.glow("topli", 2.0, (.5, .5), 14, .35); s.fig(s.f, -.02 if s.f != "V01c" else -.12); s.scrim(); s.dust(16)
    s.letters(5, at=1.6); s.flash("topli", (0, s.cy + .1), t("koverat", 1, "p"), 2.4, z=s.zc + .2, op=.7); s.ring((0, s.cy - .1), t("koverat", 1, "p"), z=s.zc + .15); s.punch(t("koverat", 1, "p"), 1.04, .5); s.text("ljub")

    # 2 ---- five years late
    s = S("godine", push=.9); s.bg(s.g); tp = t("godine", 0, "p"); s.glow("topli", 2.6, (0, s.cy), 8, .55); s.scrim(.9)
    s.prop("O-koverat-napred-cist", (0, s.cy + (-.14 if B else .10)), w=1.62, rot=-5, frm=(.3, -1.5), r0=-50, dur=.75, sway=1.2); s.ring((0, s.cy), tp, z=-1.4); s.flash("topli", (0, s.cy), tp, 2.8, z=-1.5, op=.6)
    for k, y in enumerate(range(1941, 1947)):      # the years flip by, one per beat
        a = PH["godine"][0][0][0][0][0] + .10 + .24 * k; F = .40; w = bb(str(y))[4] * F; s.put(str(y), -w / 2, s.cy - (.86 if not B else -.70), F, a, ("#FF2A3F" if E_ else LILAC) if y == 1946 else CREAM, a + .20 if y < 1946 else s.b - .06, z=-3.4, shadow=SH, enter="cut", dur=0)
        if y < 1946: s.layers[-1]["exit"] = {"preset": "cut", "at": s.L(a + .24)}
    s.dust(12); s.punch(tp, 1.06, 1.0); s.text("crv" if V in "AE" else "ljub")

    # 3 ---- Belgrade, April 1946
    s = S("beograd", push=2.4 if not DD else .8); s.bg(s.g); s.fog(3, -.95, op=.5, h=.9); s.scrim(.75); s.birds(7, s.a + .3, (-.7, -.6), .7, (.07, .17), away=(.8, 1.8)); s.dust(8)
    s.flash("beli", (0, s.cy + .5), t("beograd", 0, "p"), 3.0, z=12, op=.5); s.text("ljub")

    # 4 ---- a sack that survived the war
    s = S("dzak", push=.7, side=.05); s.bg(s.g); s.beam(-.2, .7); s.glow("topli", 1.8, (.4, .6), 14, .4); s.fig(s.f, 0); s.scrim()
    if s.f == "V04b": s.prop("O-dzak-cist", (.62 if not E_ else .66, -1.42), h=1.25, z=-2.4, frm=(.5, -.4), at=s.a + .15)
    s.letters(7); s.dust(20); a = t("dzak", 1, "p"); s.flash("topli", (.1, s.cy - .05), t("dzak", 1, 0, 2), 1.7, z=s.zc - .1, op=.55); s.ring((.0, .1 if not B else .5), a, z=s.zc + .2, size=.9); s.punch(a, 1.04, -.6); s.text("ljub")

    # 5 ---- Pavle
    s = S("pavle", push=.9); s.bg(s.g); tp = t("pavle", 1, "p"); s.glow("topli", 3.0, (.6, .6), 16, .75, hz=.2); s.beam(.35, .5, z=9)
    if s.f == "Z05a": s.fig(s.f, 0, top=1.10, feet=-2.35 if not B else -2.5)
    else: s.fig(s.f, 0 if s.f == "P05a" else -.05)
    s.scrim(.8, "toplo"); s.flash("topli", (0, .1), t("pavle", 0, "p"), 3.0, z=s.zc + .2, op=.9); s.punch(t("pavle", 0, "p"), 1.05, .6)
    if not DD: s.prop("O-grana", (-.78, 1.52) if not s.low else (.0, 1.75), w=.95, z=-3.2, frm=(-.4, .3), sway=1.6, shadow=False) if B is False and V == "C" else None
    s.fall("latica", 9, 0); s.fall("latica", 26, s.L(tp) - .05, dur=(2.2, 4.5)); s.flash("ljub", (0, .1), tp, 3.6, z=s.zc + .15, op=.8)
    s.prop("O-ljubicice-uspravno", (.66 if s.f != "Z05a" else -.66, -1.28 if not B else .0), h=1.05 if not B else .8, z=-3.0, rot=-12 if s.f != "Z05a" else 12, at=tp - .05, frm=(.6 if s.f != "Z05a" else -.6, -.8), r0=40, dur=.55) if V != "B" else None
    s.text("ljub")

    # 6 ---- and then he was gone
    s = S("nestao", push=-.5 if not DD else .4, cam=None if DD else [(0, (0, 0, -9.3), "linear"), (T0[6] - T0[5], (0, 0, -10), "inOutSine")]); s.bg(s.g); tn = t("nestao", 0, "p"); s.fog(3, -.8, op=.7)
    if s.f == "V06b": s.fig(s.f, -.08)
    else:
        f = -1.62 if not B else -2.2; s.fig(s.f, -.34, feet=f); s.fig("P05b", .42, top=s.top + .10 * (1 if not B else .6), feet=f + .02, out=tn, z=s.zc + .1)
        for k in range(16): r = s.rnd; a = s.L(tn) + r.uniform(0, .6); s.add("img/e/pepeo0.png", r.uniform(.02, .06), (.42 + r.uniform(-.25, .25), r.uniform(-1.3, .4)), s.zc - .1, enter={"preset": "fade", "at": round(a, 3), "duration": .2}, exit={"preset": "fade", "at": round(a + 1, 3), "duration": .5}, keyframes=[{"t": round(a, 3), "offset": [0, 0], "rot_deg": 0, "ease": "linear"}, {"t": round(a + 1.6, 3), "offset": [round(r.uniform(.2, .8), 2), round(r.uniform(.2, .9), 2)], "rot_deg": 200, "ease": "linear"}])
    s.scrim(.88); s.fall("latica", 6, dur=(4, 7)); s.text("crv")

    # 7 ---- she believed he had left her
    s = S("ostavio", push=.6); s.bg(s.g); s.glow("plavi", 2.4, (.3, .3), 14, .35); s.fig(s.f, -.04 if s.f != "V07a" else 0); s.scrim(.88); s.rain(.7, 3.5); s.rain(.35, -2.6, H=5.4, T=1.1); s.fog(2, -1.1, op=.4); s.text("crv")

    # 8 ---- trembling hands
    s = S("ruke", push=.8); s.bg(s.g); top = (.38 if not B else .95) if not E_ else .30; j = {"rot_deg": .55, "pos": [.005, .004], "hz": 6.5}; to = t("ruke", 0, 1); s.glow("topli", 2.2, (0, s.cy), 6, .5)
    if s.f == "R08a": s.fig("R08a", 0, top=top, wiggle=j, frm=(0, -.8), exit={"preset": "cut", "at": s.L(to)}); s.fig("R08b", 0, top=top + .12, wiggle=j, at=to, frm=(0, -.04), dur=.3); s.layers[-1]["keyframes"][0]["opacity"] = 1.0
    else: s.fig("R08b", 0, top=top + .1, wiggle=j, frm=(0, -.9))
    s.flash("topli", (0, s.cy), to, 2.8, z=s.zc - .2, op=.9, dur=1.1); s.glow("topli", 1.5, (0, s.cy + .1), s.zc - .1, .5, at=to, hz=1.2, amp=.12); s.scrim(.9); s.dust(18); s.text("ljub")

    # 9 ---- the letter itself: the words are written on the sheet
    s = S("pismo", side=.25, push=.35, zc=-.5); m = "ljub"
    if C_: s.add("img/B09a.png", 4.1, (0, 0), 30, id="papir")
    else:
        s.add(f"img/{'cb/' if E_ else ''}{'B10a' if E_ else 'B08a' if V != 'A' else 'B08b'}.png", 4.0, (0, 0), 30, id="pozadina"); a, x0, v0, x1, v1 = box("O-pismo"); H = 1.86 / (x1 - x0) / a
        s.add(s.pic("O-pismo"), H, (0, -.05), 0, id="list", rot_deg=-1.2, shadow={"opacity": .6, "offset": .04, "softness": .07, "distance": .4}, keyframes=[{"t": 0, "offset": [0, -2.6], "rot_deg": -14, "ease": "linear"}, {"t": .6, "offset": [0, 0], "rot_deg": 0, "ease": "outCubic"}, {"t": s.len, "scale": 1.015, "ease": "linear"}])
    P = PH["pismo"]; e1 = P[1][0][0][0][0] - .2; ty = 1.02 if not B else 1.02
    s.block(P[0][0] + [P[0][1]], e1, "krem", ty, W=1.42, maxh=1.42, colors=(INK, RED if V in "ADE" else VIOLET), shadow=False, center=True, bar=False, fmax=.40)
    s.block(P[1][0], s.b - .06, "krem", ty, W=1.42, maxh=.86, colors=(INK, INK), shadow=False, center=True, bar=False)
    da = P[1][1]; F = .66; Q, F, tot = s.row(da, F, 1.5); by = -.62; s.pill(by, F, tot, da, RED if V in "ADE" else VIOLET, s.b - .06, rot=-2); s.put(da[0][1], -tot / 2, by, F, da[0][0], CREAM, s.b - .06, shadow=False); s.ring((0, by + .22), da[0][0], z=-1, col=RED if V in "ADE" else VIOLET, size=1.0, grow=2.6); s.punch(da[0][0], 1.05, .6)
    s.prop("O-ljubicice", (.42, -1.36), w=1.0, z=-2.6, rot=8, at=s.a + .5, frm=(.8, -.6), r0=30); s.fall("latica", 12, s.L(da[0][0]) - .1, dur=(2.2, 4)); s.glow("topli", 2.4, (-.6, 1.4), -.6, .35)

    # 10 --- the postmark
    s = S("zig", push=.5, side=0); th, tp = t("zig", 0, "p"), t("zig", 1, 0); s.bg("B10a"); cy = s.cy + (.0 if B else -.02); s.glow("topli", 3.0, (.2, cy), 8, .5)
    zx, zy = (.02, cy + .16); ox = [{"t": s.L(tp) + .0, "scale": 1.0, "offset": [0, 0], "ease": "linear"}, {"t": round(s.L(tp) + 1.0, 3), "scale": 1.16, "offset": [round(-(zx) * .16, 3), round(-(zy - cy) * .16, 3)], "ease": "inOutSine"}]
    e = s.prop("O-koverat-napred-cist", (0, cy), w=1.72, z=0, rot=0, frm=(0, -1.4), r0=25, dur=.45, sway=0, grow=1.0); e["keyframes"] = e["keyframes"][:3] + ox; e["wiggle"] = None; e.pop("wiggle")
    w0, h0 = 1.72, 1.72 * .64; ks = [{"t": s.L(th), "scale": 1.12, "opacity": 0.0, "ease": "linear"}, {"t": round(s.L(th) + .05, 3), "scale": 1.0, "opacity": .96, "ease": "linear"}, {"t": s.L(tp), "scale": 1.0, "offset": [0, 0], "ease": "linear"}, {"t": round(s.L(tp) + 1.0, 3), "scale": 1.16, "offset": [round(zx * .16 - zx * .16, 3), round((zy - cy) * .16 - (zy - cy) * .16, 3)], "ease": "inOutSine"}]
    s.add(f"img/e/zig-{'s' if E_ else 'k'}.png", .80, (zx, zy), -.01, id="zig", rot_deg=-9, enter={"preset": "cut", "at": s.L(th)}, keyframes=ks)
    a = s.L(th); s.add(s.pic("O-zig"), .95, (zx + .22, zy + .24), -1.0, id="pecat", enter={"preset": "cut", "at": max(0, round(a - .35, 3))}, exit={"preset": "cut", "at": round(a + .55, 3)}, shadow={"opacity": .5, "offset": .06, "softness": .08, "distance": .5}, keyframes=[{"t": max(0, round(a - .35, 3)), "offset": [.7, 1.3], "scale": 1.3, "opacity": 1.0, "ease": "linear"}, {"t": round(a, 3), "offset": [0, 0], "scale": 1.0, "ease": "inCubic"}, {"t": round(a + .13, 3), "offset": [0, 0], "ease": "linear"}, {"t": round(a + .5, 3), "offset": [.9, 1.0], "scale": 1.25, "opacity": 0.0, "ease": "inQuad"}])
    s.ring((zx, zy), th, z=-.6, col=RED, size=.8); s.punch(th, 1.07, 1.2); s.ring((zx, zy), t("zig", 1, "p"), z=-.6, col=RED, size=.9); s.flash("crveni", (zx, zy), t("zig", 1, "p"), 2.2, z=-.5, op=.5); s.scrim(.9, z=.6 if not B else -3.3); s.dust(14); s.text("crv")

    # 11 --- that Sunday was the sixth of April
    s = S("sesti", push=.7, side=0, zc=-.5); t6 = t("sesti", 1, "p"); tn = t("sesti", 0, "p"); cy = s.cy + (.02 if B else -.16)
    if DD: s.bg("B10a")
    else: s.flat("#14060A" if V != "E" else "#0B0B0D"); s.add(s.pic("B10a"), 4.1, (0, 0), 29, opacity=.55, id="sto")
    s.glow("crveni", 3.0, (0, cy), 9, .35 if not DD else .15, hz=.8, amp=.10); s.glow("crveni", 4.2, (0, cy), 8, .8 if not DD else .35, at=t6, hz=1.3, amp=.10); H = 1.62; a, x0, v0, x1, v1 = box("O-kalendar"); kh = H / (v1 - v0); s.add(f"img/O-kalendar.png", kh, (0, cy), 0, id="kalendar", shadow={"opacity": .6, "offset": .05, "softness": .08, "distance": .4}, keyframes=[{"t": 0, "offset": [0, -1.8], "ease": "linear"}, {"t": .4, "offset": [0, 0], "ease": "outCubic"}])
    pc = cy - .11
    for k, (num, day) in enumerate((("4", "PETAK"), ("5", "SUBOTA"), ("6", "NEDELJA"))):
        a = [0.0, max(.42, s.L(tn) - .06), s.L(t6) - .02][k]; e = [max(.42, s.L(tn) - .06), s.L(t6) - .02, None][k]; c = "#B3122A" if k == 2 else INK
        for txt, F, y in ((num, .92, pc - .34), (day, .17, pc - .58), ("APRIL 1941", .125, pc + .46)):
            l, tt, r, b, adv = bb(txt); s.n += 1; ly = {"id": f"dan{s.n}", "text": {"content": txt, "font": FONT, "color": c}, "z": -.02, "pos": [round(F * (l + r) / 2 - adv * F / 2, 4), round(y - F * (tt + b) / 2, 4)], "screen_height": round(F * (b - tt + .12), 4), "edge": False, "shadow": False, "enter": {"preset": "cut", "at": round(a, 3)}}
            if k == 0: ly["keyframes"] = [{"t": 0, "offset": [0, -1.8], "ease": "linear"}, {"t": .4, "offset": [0, 0], "ease": "outCubic"}]
            if e: ly["exit"] = {"preset": "cut", "at": round(e, 3)}
            s.layers.append(ly)
        if e: s.add("img/O-kalendar-list.png", 1.15, (0, pc - .05), -.5, enter={"preset": "cut", "at": round(e - .02, 3)}, shadow={"opacity": .4, "offset": .04, "softness": .06, "distance": .3}, keyframes=[{"t": round(e - .02, 3), "offset": [0, 0], "rot_deg": 12, "opacity": 1, "ease": "linear"}, {"t": round(e + .75, 3), "offset": [.9 * (-1) ** k, -2.6], "rot_deg": 12 + 130 * (-1) ** k, "opacity": 1, "ease": "inQuad"}])
    for k in range(3): s.ring((0, pc), t6 + .28 * k, z=-.8, col="#FF2A3F", size=1.0, grow=2.8)
    s.flash("crveni", (0, pc), t6, 4.0, z=-1.2, op=.75, dur=.9); s.punch(t6, 1.08, -1.2); s.scrim(.6, z=.6 if not B else -3.3); s.fall("pepeo", 10, size=(.015, .035)); s.text("crv")

    # 12 --- the bombs
    s = S("bombe", push=1.4); s.bg(s.g); s.drift = {"amp": .014, "hz": 3.2}; tb = t("bombe", 0, 0, 2); tp = t("bombe", 0, "p"); gy = -.45
    for k, (x, y, h, z, dx, dy) in enumerate(((-.30, -.10, .42, 6, .35, 1.0), (.55, -.35, .28, 12, .15, .9), (.0, .35, .85, -1.2, .25, 1.7))[:2 if DD else 3]):
        if DD: y, dy, h = -.75, .5, h * .9
        s.add("img/O-avioni.png", h * 1.5, (x, y), z, id=f"avioni{k}", opacity=.95, keyframes=[{"t": 0, "offset": [-dx, -dy * .5], "scale": .8, "ease": "linear"}, {"t": s.len, "offset": [dx, dy * .55], "scale": 1.25, "ease": "linear"}], wiggle={"rot_deg": .8, "hz": .5})
    s.fog(3, -.7, "dim", .85, h=1.5); s.glow("vatra", 2.4, (-.4, gy), 14, .7, hz=2.6, amp=.2); s.glow("vatra", 1.8, (.6, gy - .1), 13, .6, hz=3.4, amp=.25)
    for k, (dt, x) in enumerate(((0, -.5), (.32, .45), (.75, -.1), (1.15, .7))): s.flash("vatra", (x, gy - .15), tb + dt, 2.4, z=5, op=.95, dur=.6)
    s.punch(tb, 1.06, 1.4); s.punch(tp, 1.07, -1.6); s.scrim(.8); s.fall("iskra", 22, up=True, size=(.012, .035), dur=(2, 4.5)); s.fall("pepeo", 12, size=(.02, .05)); s.text("crv")

    # 13 --- the letter stayed under the ruins
    s = S("rusevine", push=1.0, side=.6); s.bg(s.g); s.beam(.1, .75, z=7); s.fog(3, -.9, op=.5); gy = -1.02 if not B else -.10
    s.prop("O-dzak-rusevine-cist", (-.10, gy), w=1.85, z=-.6, frm=(0, -.35), sway=0, shadow=False); s.prop("O-koverat-pepeo", (.30, gy - .32 if not B else gy - .30), w=.95, z=-1.8, rot=-11, frm=(.5, 1.6), r0=70, at=s.a + .3, dur=.9, sway=.5); s.glow("topli", 1.5, (.3, gy - .2), -1.0, .55, hz=.5)
    s.fall("pepeo", 34, size=(.02, .055), dur=(4, 8)); s.dust(16); s.scrim(1.0); s.text("crv")

    # 14 --- it is too late
    s = S("kasno", push=.55); s.bg(s.g); s.glow("plavi", 2.2, (0, .2), 12, .35); s.beam(-.2, .45); s.fig(s.f, 0); s.scrim(.85); s.dust(14); s.text("crv" if V in "ACE" else "ljub")

    # 15 --- she goes anyway
    s = S("hod", push=1.3); s.bg(s.g); f = -1.55 if not B else -2.05; r = s.fig(s.f, 0 if s.f == "V15a" else -.10, feet=f, grow=1.05); s.fog(2, -1.3, op=.35)
    st = .46; n = int(s.len / st) + 1; r["keyframes"] = [{"t": round(min(s.len, k * st / 2), 3), "offset": [round((-.16 + .32 * k * st / 2 / s.len) if s.f == "V15b" else .012 * (-1) ** (k // 2), 3), .018 if k % 2 else 0.0], "scale": round(.93 + .10 * k * st / 2 / s.len, 4), "ease": "inOutSine"} for k in range(2 * n) if k * st / 2 <= s.len]
    s.birds(6, t("hod", 0, 1), (.5, -.9), .5, (.10, .2)); s.scrim(.85); s.dust(10); s.fall("latica", 6); s.text("ljub")

    # 16 --- nobody there
    s = S("nikoga", side=.3, cam=[(0, (.05, 0, -8.6), "linear"), (T0[16] - T0[15], (-.05, 0, -10), "inOutSine")] if not DD else None); s.bg(s.g); s.fog(3, -1.15, op=.42, h=.9); s.scrim(.8); s.birds(12, t("nikoga", 0, "p") - .25, (0, -.75), .7, (.08, .2), z=(3, 14)); s.text("crv" if V in "AE" else "ljub")

    # 17 --- fresh violets on the pedestal
    s = S("cvece", push=2.2 if not DD else .6, texty="top", side=.3); q = s.bg(s.g); tp = t("cvece", 0, "p"); u, v = {"B17a": (.45, .765), "B17b": (.52, .83)}[s.g]; bx, by = q(u, v); zb = 29.5 if not DD else 7.5; a, x0, v0, x1, v1 = box("O-ljubicice"); w = .95 if not DD else .80; hh = w / (x1 - x0) / a * (v1 - v0)
    s.add("img/e/senka.png", .34, (bx, by - .01), zb + .1, opacity=.85); s.layers[-1].update(screen_height=.40)
    s.prop("O-ljubicice", (bx, by + hh * .40), w=w, z=zb, frm=(0, 0), sway=0, grow=1.0, shadow=False); s.glow("ljub", 2.3, (bx, by + .25), zb + .2, .8, at=s.a + .4, hz=.5); s.glow("topli", 1.5, (bx, by + .3), zb + .15, .45, at=s.a + .2); s.flash("beli", (bx * 1.05, by * 1.02 + .2), tp, 1.8, z=-1.5, op=.35, dur=.5); s.ring((bx, by * 1.03 + .2), tp, z=-1.4, col="#B79BFF"); s.beam(.1, .5); s.fall("latica", 18, s.L(tp) - .1, dur=(2.4, 5)); s.dust(10); s.scrim(.85, "crna"); s.text("ljub", y0=.60 if V in "AB" else None)

    # 18 --- a voice behind her
    d = -1 if CAST["glas"][vi].startswith("V18a ") else 1; s = S("glas", side=(-1.2 if d > 0 else 1.2), push=.5); s.bg(s.g); feet, tt = ((-1.02, .12) if not B else (-.75, .45)); tp = t("glas", 0, "p")
    s.glow("beli", 1.5, (-.64 * d, (feet + tt) / 2), 6.5, .5, at=t("glas", 0, 0, 2)); s.fig("P18a" if V in "ACE" else "P18b", -.62 * d, top=tt, feet=feet, z=5.5, at=t("glas", 0, 0, 2), frm=(0, 0), dur=.9, grow=1.0); s.fog(2, -1.3, op=.3, z=(3, 5)); s.fig(s.f, (.52 if not B else .56) * d, z=-2.0, top=1.05 if B else None); s.ring((-.64 * d, tt - .15), tp, z=5.3, size=.35); s.ring((-.64 * d, tt - .15), tp + .3, z=5.3, size=.35); s.scrim(.88); s.dust(8); s.text("ljub")

    # 19 --- he waited until dark
    s = S("mrak", push=.7); s.bg(s.g); s.glow("vatra", 2.4, (.6, -.2), 14, .5, hz=1.8, amp=.15)
    s.fig(s.f, 0, feet=-1.60) if s.f == "P19a" else s.fig(s.f, 0)
    s.fog(2, -.9, "dim", .7); s.fall("iskra", 16, up=True, size=(.012, .03), dur=(2.5, 5)); s.fall("pepeo", 14, size=(.02, .045)); a = s.L(t("mrak", 0, "p")); s.flat("#02040A", s.zc + .6, enter={"preset": "fade", "at": a, "duration": 1.2}, opacity=.45) if not DD else None; s.scrim(.85); s.text("crv" if V in "AE" else "ljub")

    # 20 --- the camp
    s = S("logor", push=.6); s.bg(s.g); s.fig(s.f, 0, feet=(-1.60 if not B else -1.95) if s.f == "P20b" else None, top=None if s.f != "P20b" else (s.top - .12 if not B else .95)); s.fall("prah", 26, size=(.02, .05), dur=(3, 6), z=(-2.5, 9)); s.fog(2, -1.0, op=.4)
    y = -1.93; s.add(s.pic("O-zica"), 1.35, (0, y), -2.8, id="zica", keyframes=[{"t": 0, "offset": [.35, 0], "ease": "linear"}, {"t": s.len, "offset": [-.25, 0], "ease": "linear"}]); s.layers[-1].pop("screen_height"); s.layers[-1]["screen_width"] = 3.3; s.scrim(.88); s.punch(t("logor", 0, "p"), 1.05, .8); s.text("crv")

    # 21 --- he thought the answer was no
    s = S("ne", push=.6); s.bg(s.g); s.fig(s.f, 0, top=1.42 if B else None); s.scrim(.85); s.fog(2, -1.0, op=.35); s.dust(8); s.punch(t("ne", 0, "p"), 1.05, -.7); s.flash("crveni", (0, .3), t("ne", 0, "p"), 3.0, z=s.zc + .3, op=.45); s.text("crv", y0=-1.16 if B else None)

    # 22 --- she lifts the envelope
    s = S("stiglo", push=.8); s.bg(s.g); s.glow("topli", 3.2, (.6, .7), 15, .7, hz=.2); s.beam(.3, .6, z=9); s.fig(s.f, .10 if s.f == "V22a" else -.16); a = t("stiglo", 0, "p"); ex = (-.55, s.cy + .25) if s.f == "V22a" else (.45, s.cy - .25); s.flash("topli", ex, a, 1.6, z=s.zc - .2, op=.8); s.ring(ex, a, z=s.zc - .15); s.ring(ex, t("stiglo", 1, "p"), z=s.zc - .15); s.fall("latica", 10); s.dust(14); s.scrim(.78, "toplo"); s.text("ljub")

    # 23 --- yes
    s = S("da", push=.9, tr={"type": "dip", "duration": .35, "color": "#FFFFFF"} if E_ else None if V == "x" else TR[0] if V != "A" else {"type": "crossfade", "duration": .5}); s.bg(s.g); tp = t("da", 0, "p"); s.glow("topli", 3.6, (0, .4), 16, .85, hz=.25); s.beam(.0, .7, z=9)
    s.fig(s.f, 0, top=1.36 if B else None); s.flash("topli", (0, .2), tp, 4.0, z=s.zc + .3, op=1.0, dur=1.3)
    for k in range(3): s.ring((0, s.cy + .35), tp + .2 * k, z=s.zc + .25, col="#FFE2A8" if not DD else VIOLET, size=.8, grow=4)
    s.fall("latica", 40, max(0, s.L(tp) - .1), dur=(1.8, 4), size=(.06, .13)); s.scrim(.75, "toplo"); s.punch(tp, 1.06, .6); s.text("ljub")

    # 24 --- some letters are not late
    s = S("kraj", push=1.0 if not DD else .4, texty="top", side=.2); q = s.bg(s.g); s.glow("topli", 3.0, (.5, .4), 16, .7, hz=.18); s.beam(.2, .55, z=9); base = {"B24a": .80, "B24b": .90}[s.g]; x, y = q(.5, base)
    y = max(y, -1.30); s.add("img/e/senka.png", .5, (0, y - .16), .6, opacity=.8); s.layers[-1].update(screen_height=.9)
    s.prop("O-koverat-otvoren", (-.10, y + .20), w=1.15, z=.4, rot=4, frm=(0, -.25), sway=0, dur=.9); s.prop("O-ljubicice", (.36, y - .04), w=.95, z=-.2, rot=-6, at=s.a + .35, frm=(.6, -.1), r0=18, dur=.8, sway=.3); s.glow("ljub", 1.6, (.3, y + .1), .2, .35, hz=.3); s.fall("latica", 16, dur=(5, 9)); s.dust(16); s.scrim(.80, "toplo"); a = t("kraj", 1, "p"); s.flash("topli", (0, y + .3), a, 3.4, z=1, op=.7, dur=1.8); s.text("ljub", y0=.62 if V in "ABD" else None)

    names = {"A": "klasik", "B": "cvece", "C": "velike-reci", "D": "razglednica", "E": "crno-belo"}
    doc = {"version": "1.0", "output": {"width": 1080, "height": 1920, "fps": 30, "path": f"out/pismo-{V}-{names[V]}.mp4"},
           "audio": {"tracks": [{"id": "vo", "src": "audio/naracija.wav", "role": "voiceover", "transcript": "audio/naracija.words.json"}]},
           "style": {"grain": .035 if V != "E" else .07, "vignette": .28 if V != "D" else .10, "paper_edge": None, "background": "#0A0A10"}, "scenes": [q.build() for q in out]}
    (R / f"scenario-{V}.json").write_text(json.dumps(doc, ensure_ascii=False) + "\n", encoding="utf-8"); print(V, "scena", len(out), "slojeva", sum(len(q.layers) for q in out))


if __name__ == "__main__":
    for V in sys.argv[1:] or "ABCDE": make(V)
