"""Lazar i Milica: one story, three directions. Writes scenario-A.json, scenario-B.json, scenario-C.json.

A  kinetic captions (the approved lazni-glas look) inside depth-layered sets
B  golden fresco: every scene is seen through a braided gold portal, saints' haloes, engraved gold inscriptions
C  cinema: giant words standing BEHIND the people, letters fly in from the camera, flights between scenes
"""
import hashlib, json, math, pathlib, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = pathlib.Path(__file__).parent
FONT = "assets/fonts/Roboto-Black.ttf"
M = 400
PF = ImageFont.truetype(str(R / FONT), M)
D, HY = 10.0, 16 / 9
CAP = 0.711
META = json.loads((R / "build/meta.json").read_text())
EARLY, GIANT_EARLY = .08, .20      # seconds a caption word / a giant word starts before it is spoken
DIA = "ŠĐČĆŽ"
CREAM, GOLD, WINE, DEEP = "#FFF6E3", "#FFCF4A", "#8E1230", "#3B0714"
(R / "img/t").mkdir(exist_ok=True)

W = [x["start"] for x in json.loads((R / "audio/naracija.words.json").read_text(encoding="utf-8"))]
# word starts that the recogniser put inside a pause: moved to the measured end of the silence
W[0], W[12], W[61], W[110], W[186], W[228] = 2.0, 7.86, 28.65, 49.85, 78.2, 100.7
EXTRA = {"36b": 18.55, "44b": 22.2, "65b": 29.95, "112b": 50.5, "191b": 82.28, "193b": 83.95, "112a": 50.23}


def when(k):
    return EXTRA[k] if k in EXTRA else W[int(k)]


# lead rows separated by "/", then "|", then the punch row. idx:WORD
STORY = {
    "casa": ["0:KAŽU 1:DA 2:JE | 3:NAJLEPŠA", "4:SRPSKA 5:LJUBAVNA | 6:PRIČA", "7:POČELA 8:JEDNOM 9:PRELIVENOM | 10:ČAŠOM"],
    "pogled": ["11:I 12:JEDNIM | 13:POGLEDOM", "14:KOJI 15:JE 16:PROMENIO | 17:ISTORIJU."],
    "dvor": ["18:MLADI | 19:LAZAR", "20:SLUŽIO 21:JE 22:VINO / 23:NA 24:DVORU 25:CARA | 26:DUŠANA."],
    "vino": ["27:JEDNE | 28:VEČERI,", "29:DOK 30:JE 31:MISLIO 32:NA 33:SVOJU | 34:TAJNU 35:LJUBAV,",
             "36:RUKA 36b:MU 37:JE | 38:ZADRHTALA", "39:I 40:VINO 41:SE | 42:PRELILO."],
    "car": ["43:MUDRI 44:CAR 44b:GA | 45:UPITA", "46:ŠTA 47:MU 48:JE 49:NA | 50:SRCU,", "51:A 52:LAZAR 53:HRABRO | 54:PRIZNADE",
            "55:DA 56:JE 57:VREME | 58:DA 59:SE 60:ŽENI."],
    "milica": ["61:CAR 62:JE 63:ODMAH | 64:ZNAO", "65:KO 65b:JE 66:DOSTOJNA 68:TAKVOG | 69:JUNAKA:", "70:PRELEPA 71:I 72:MUDRA | 73:MILICA,"],
    "loza": ["74:KĆER 75:STAROG | 76:JUG 77:BOGDANA", "78:I 79:SESTRA 80:DEVET | 81:JUGOVIĆA,", "82:IZ 83:SLAVNE 84:LOZE | 85:NEMANJIĆA."],
    "prosidba": ["86:KADA 87:JE 88:CAR 89:DOŠAO | 90:DA 91:JE 92:ZAPROSI,"],
    "braca": ["93:NJENA | 94:BRAĆA,", "95:PONOSNA 96:I 97:ZAŠTITNIČKI | 98:NASTROJENA,", "99:MAŠILA 100:SU 101:SE 102:ZA | 103:MAČEVE,",
              "104:NE 104:ŽELEĆI 105:DA 106:DAJU | 107:SESTRU 108:TEK 109:TAKO."],
    "jug": ["110:TADA 111:JE 112a:STARI | 112b:JUG 113:BOGDAN", "114:OTVORIO 115:KNJIGE | 116:STAROSTAVNE."],
    "knjiga": ["117:U 118:NJIMA 119:JE | 120:PISALO", "121:ONO 122:ŠTO 123:SU 124:NJIHOVA 125:SRCA | 126:VEĆ 127:ZNALA:",
               "128:DA 129:JE 129:MILICA | 130:SUĐENA 132:LAZARU", "133:I 134:DA 135:ĆE 136:BAŠ / 137:NA 138:NJEMU 139:OSTATI | 140:SLAVA 141:I 142:CARSTVO."],
    "sabor": ["143:DRUGO 144:PREDANJE | 145:KAŽE", "146:DA 147:SU 148:SE 149:PRVI 150:PUT | 151:SRELI", "152:NA 153:CRKVENOM | 154:SABORU",
              "155:I 156:ZAVOLELI 157:NA | 158:PRVI 159:POGLED."],
    "ruze": ["160:TOLIKO 161:JE 162:TA | 163:LJUBAV", "164:BILA 165:ČISTA 166:I | 167:SNAŽNA,", "168:DA 169:JE 169:MILICA 170:KASNIJE | 171:BAŠ 172:NA 173:TOM 174:MESTU"],
    "ljubostinja": ["175:PODIGLA | 176:ZADUŽBINU", "177:I 178:DALA 179:JOJ 180:IME / 181:KOJE 182:I 183:DANAS | 184:GREJE 185:DUŠU:",
                    "| 186:LJUBOSTINJA,", "187:VEČNI 188:STAN | 189:LJUBAVI."],
    "vladari": ["190:ZAJEDNO 191:SU 191b:GRADILI | 192:SRBIJU,", "193:PODIGLI | 194:SEDMORO 195:DECE", "196:I 197:POSTALI 198:PRIMER | 199:SKLADA,",
                "| 200:POŠTOVANJA", "201:I 202:NERASKIDIVE | 203:ODANOSTI."],
    "cast": ["204:ČAK 205:I 206:U 207:NAJTEŽIM | 208:TRENUCIMA,", "209:KADA 210:JE 211:LAZAR 212:BRANIO | 213:ČAST 214:OTADŽBINE,",
             "215:MILICA 216:JE 217:STAJALA | 218:UZ 219:NJEGA", "220:KAO 221:STUB | 222:MUDROSTI,", "| 223:DOSTOJANSTVA", "224:I 225:TIHE | 227:SNAGE."],
    "knjige": ["228:ISTORIJSKE 229:KNJIGE 230:MOŽDA | 231:NE 231:BELEŽE", "232:SVAKU 233:OD 234:OVIH | 235:REČI."],
    "kraj": ["236:ALI 237:NAROD 238:JE 239:ZAUVEK | 241:ZAPAMTIO", "242:ONO | 243:NAJVAŽNIJE:", "244:DA 245:SE 246:PRAVA | 247:LJUBAV 248:I 249:ČAST",
             "250:NE | 251:ZABORAVLJAJU,", "252:VEĆ 253:POSTAJU | 254:VEČNOST."],
}
CUTTIME = {"casa": 0, "pogled": 7.3, "dvor": 10.75, "vino": 14.6, "car": 21.15, "milica": 28.15, "loza": 33.95, "prosidba": 39.5,
           "braca": 41.95, "jug": 49.4, "knjiga": 52.95, "sabor": 62.2, "ruze": 68.65, "ljubostinja": 73.47, "vladari": 81.25,
           "cast": 89.7, "knjige": 100.25, "kraj": 104.1, "_": 114.56}
CUTTIME = {k: round(v * 30) / 30 for k, v in CUTTIME.items()}
IDS = [k for k in CUTTIME if k != "_"]
LIGHT = {"prosidba", "sabor", "ruze", "ljubostinja", "vladari", "kraj"}

# file, face centre u, v (one per person)
FACE = {"L01": ("img/L01-lazar-pehar.png", [(.505, .32)]), "L01f": ("img/e/L01-lazar-pehar-okrenut.png", [(.495, .32)]),
        "L02": ("img/L02-car-dusan.png", [(.505, .42)]), "L03": ("img/L03-milica-portret.png", [(.53, .37)]),
        "L04": ("img/L04-braca.png", [(.18, .36), (.34, .37), (.50, .37), (.66, .37), (.83, .36)]),
        "L05": ("img/L05-jug-bogdan.png", [(.54, .36)]), "L06": ("img/e/L06-lazar-susret-obris.png", [(.535, .35)]),
        "L07": ("img/L07-milica-susret.png", [(.45, .37)]), "L08": ("img/L08-par-vladari.png", [(.37, .33), (.66, .365)]),
        "L09": ("img/e/L09-lazar-oklop-obris.png", [(.49, .31)]), "L10": ("img/L10-milica-stub.png", [(.50, .305)]),
        "L11": ("img/L11-par-s-ledja.png", []), "L12": ("img/L12-deca.png", [(.2, .18), (.372, .265), (.56, .31), (.712, .37), (.883, .46), (.4, .63), (.656, .74)]),
        "L13": ("img/L13-milica-ktitorka.png", [(.5, .245)]), "L14": ("img/L14-dusan-prosidba.png", [(.42, .31)])}
HEAD = {"L01": .466, "L01f": .534, "L02": .492, "L03": .487, "L05": .475, "L06": .43, "L07": .56, "L09": .45, "L10": .5, "L13": .48, "L14": .345}
ASPECT = {}
EASES = {"linear": lambda p: p, "inOutSine": lambda p: .5 - .5 * math.cos(math.pi * p), "outCubic": lambda p: 1 - (1 - p) ** 3, "inCubic": lambda p: p ** 3}


def bb(t):
    l, a, r, b = PF.getbbox(t, anchor="ls")
    return l / M, a / M, r / M, b / M, PF.getlength(t) / M


def foil(txt, F, kind):
    """Engraved gold word as a picture. Returns path and padding in units of F."""
    pad = .12; px = max(60, int(F * 540 * 1.7))
    key = hashlib.md5(f"{txt}|{px}|{kind}|3".encode()).hexdigest()[:14]; p = R / f"img/t/{key}.png"
    if not p.exists():
        f = ImageFont.truetype(str(R / FONT), px); l, a, r, b = f.getbbox(txt, anchor="ls"); q = int(pad * px)
        S = (r - l + 2 * q, b - a + 2 * q); m = Image.new("L", S, 0); ImageDraw.Draw(m).text((q - l, q - a), txt, font=f, fill=255, anchor="ls")
        ma = np.asarray(m).astype(np.float32) / 255
        base = q - a; yy = (np.arange(S[1])[:, None] - (base - CAP * px)) / (CAP * px)     # 0 top of capitals, 1 baseline
        if kind == "zlato": stops = [(-.3, (255, 236, 170)), (0, (255, 240, 184)), (.46, (244, 190, 84)), (.54, (214, 148, 48)), (.80, (250, 208, 112)), (1.2, (255, 236, 176))]
        elif kind == "krem": stops = [(-.3, (255, 255, 255)), (0, (255, 253, 246)), (.6, (255, 244, 222)), (1.2, (246, 218, 170))]
        else: stops = [(0, (255, 255, 255)), (1, (255, 255, 255))]
        xs = [s[0] for s in stops]; c = np.dstack([np.interp(yy, xs, [s[1][k] for s in stops]).repeat(S[0], 1) for k in range(3)])
        if kind != "blesak":
            h = np.asarray(m.filter(ImageFilter.GaussianBlur(px * .012))).astype(np.float32) / 255
            gy = np.gradient(h, axis=0) + .5 * np.gradient(h, axis=1); c = c * (1 + np.clip(gy * px * .035, -.35, .35))[..., None]
        Image.fromarray(np.dstack([np.clip(c, 0, 255), ma * 255]).astype(np.uint8)).save(p, compress_level=3)
    return f"img/t/{key}.png", pad


class Scene:
    def __init__(s, V, sid, cam=None, tr=None, bg=None, zc=-2.8):
        s.V, s.id = V, sid; i = IDS.index(sid)
        s.a = CUTTIME[sid]; s.b = CUTTIME[IDS[i + 1]] if i + 1 < len(IDS) else CUTTIME["_"]
        s.len = math.floor((s.b - s.a) * 1000) / 1000; s.n = 0; s.layers = []; s.tr = tr; s.zc = zc; s.extra = []; s.rnd = random.Random(sid + V)
        s.fade_text = False; s.cam = cam or [(0, (0, 0, -10), "linear"), (s.len, (0, 0, -9.2), "inOutSine")]
        if bg: s.set(bg)

    # ---------------------------------------------------------------- camera
    def at_cam(s, t):
        k = s.cam
        if t <= k[0][0]: return k[0][1]
        for (t0, p0, _), (t1, p1, e) in zip(k, k[1:]):
            if t <= t1:
                q = EASES[e]((t - t0) / (t1 - t0)); return tuple(a + (b - a) * q for a, b in zip(p0, p1))
        return k[-1][1]

    def pinst(s, z, pos, t):
        cx, cy, cz = s.at_cam(t); k = (z - cz) / (D + z)
        return k, [pos[0] * (k - 1) + cx * D / (D + z), pos[1] * (k - 1) + cy * D / (D + z)]

    def pin(s, ly, a=0.0, b=None, fly=None):
        """Hold a layer still on screen while the camera moves. fly: [(dt, scale, dx, dy, rot, opacity, ease)] on top."""
        b = s.len if b is None else b; z, pos = ly.get("z", 0), ly["pos"]; ks = []
        def key(t, ease, sc=1, dx=0, dy=0, rot=None, op=None):
            k, o = s.pinst(z, pos, t); d = {"t": round(t, 3), "scale": round(k * sc, 5), "offset": [round(o[0] + dx * k, 5), round(o[1] + dy * k, 5)], "ease": ease}
            if rot is not None: d["rot_deg"] = rot
            if op is not None: d["opacity"] = op
            ks.append(d)
        t = max(0, a)
        if fly:
            for dt, sc, dx, dy, rot, op, e in fly: key(max(0, a) + dt, e, sc, dx, dy, rot, op)
            t = max(0, a) + fly[-1][0]
        else: key(t, "linear")
        while t + .3 < b: t += .3; key(t, "linear")
        if b > t + .02: key(b, "linear")
        ly["keyframes"] = ks; return ly

    # ---------------------------------------------------------------- layers
    def L(s, t): return round(max(0.0, t - s.a), 3)

    def add(s, src, h, pos, z=0.0, **kw):
        s.n += 1; ly = {"id": kw.pop("id", f"i{s.n}"), "src": src, "z": z, "pos": [round(pos[0], 4), round(pos[1], 4)], "screen_height": round(h, 4), "edge": False, "shadow": False}
        ly.update(kw); s.layers.append(ly); return ly

    def set(s, bg):
        """All depth planes of one background, large enough for the whole camera path."""
        pl = [{"src": f"img/e/{bg}.png", "z": 30}] if bg.startswith("P-") else META["planes"][bg]
        m = 1.0
        for p in pl:
            for q in np.linspace(0, s.len, 25):
                cx, cy, cz = s.at_cam(q); z = p["z"]; sc = (D + z) / (z - cz); u = D / (z - cz)
                m = max(m, (1.05 + abs(cx) * u) / sc, (HY * 1.04 + abs(cy) * u) / HY / sc)
        for k, p in enumerate(pl): s.add(p["src"], 2 * HY * m, (0, 0), p["z"], id=f"ravan{k}")

    def person(s, who, x, y, h=None, face=0, at=None, z=None, frm=(0, -.22), dur=.75, out=None, bot=None, grow=1.035, halo=None, hz=None, **kw):
        """Places a cut-out by its face. Default height puts the cut lower edge below the frame."""
        f, faces = FACE[who]; u, v = faces[face] if faces else (.5, .5); bot = bot or s.V_["bot"]
        h = h or (y - bot) / (1 - v); w = h * ASPECT[who]; z = s.zc if z is None else z
        pos = (x - (u - .5) * w, y + (v - .5) * h); a = s.L(at) if at is not None else 0.0
        ks = []
        if at is not None: ks = [{"t": a, "offset": list(frm), "opacity": 0.0, "scale": 1.0, "ease": "linear"}, {"t": round(a + .26, 3), "opacity": 1.0, "ease": "linear"}, {"t": round(a + dur, 3), "offset": [0, 0], "ease": "outCubic"}]
        else: ks = [{"t": 0, "offset": [0, 0], "scale": 1.0, "ease": "linear"}]
        if out is not None:
            o = s.L(out); ks += [{"t": o, "opacity": 1.0, "ease": "linear"}, {"t": round(o + .4, 3), "opacity": 0.0, "ease": "linear"}]
        ks.append({"t": round(s.len, 3), "scale": grow, "ease": "inOutSine"}); ks.sort(key=lambda q: q["t"])
        if halo and s.V == "B":
            hh = halo * h; s.halo((x + (HEAD[who] - u) * w, y + .035 * h), hh, (at or s.a) + .1, hz or z + .02)
        s.n += 1
        ly = s.add(f, h, pos, z, id=f"{who}_{s.n}", keyframes=ks, wiggle={"rot_deg": .25, "scale": .004, "hz": .16, "phase": round(s.rnd.random(), 2)})
        if at is not None: ly["enter"] = {"preset": "cut", "at": a}
        ly.update(kw); return ly

    def halo(s, c, size, at, z):
        a = s.L(at)
        s.add("img/e/sjaj.png", size * 1.9, c, z + .01, opacity=.75, enter={"preset": "fade", "at": a, "duration": .8}, wiggle={"scale": .06, "hz": .3})
        s.add("img/e/oreol.png", size, c, z, keyframes=[{"t": a, "scale": .3, "rot_deg": -50, "opacity": 0, "ease": "linear"}, {"t": round(a + .9, 3), "scale": 1, "rot_deg": 0, "opacity": 1, "ease": "outCubic"},
              {"t": round(max(a + 1, s.len), 3), "scale": 1.03, "rot_deg": 28, "ease": "linear"}], enter={"preset": "cut", "at": a})

    def glow(s, c, size, z=6, op=.6, img="sjaj", at=None, hz=.3, amp=.08):
        kw = {"enter": {"preset": "fade", "at": s.L(at), "duration": .6}} if at else {}
        return s.add(f"img/e/{img}.png", size, c, z, opacity=op, wiggle={"scale": amp, "hz": hz, "phase": round(s.rnd.random(), 2)}, **kw)

    def rays(s, c, size, z=8, op=.7, at=None, spin=30):
        a = s.L(at) if at else 0.0
        for k, sg in enumerate((1, -1)):
            s.add("img/e/zraci.png", size * (1 - .18 * k), c, z - .1 * k, opacity=op, enter={"preset": "fade", "at": a, "duration": .8},
                  keyframes=[{"t": 0, "rot_deg": 90 * k, "ease": "linear"}, {"t": round(s.len, 3), "rot_deg": 90 * k + sg * spin, "ease": "linear"}])

    def flash(s, c, at, size=2.2, z=-3.4, op=.8, dur=.9, img="sjaj-beli"):
        a = s.L(at); s.add(f"img/e/{img}.png", size, c, z, enter={"preset": "cut", "at": a}, exit={"preset": "cut", "at": round(a + dur, 3)},
            keyframes=[{"t": a, "scale": .35, "opacity": 0, "ease": "linear"}, {"t": round(a + .12, 3), "scale": .8, "opacity": op, "ease": "outCubic"}, {"t": round(a + dur, 3), "scale": 1.5, "opacity": 0, "ease": "linear"}])

    def ring(s, c, at, size=.6, grow=3.4, dur=1.1, z=-1.0, col="#FFD98A", op=.8):
        a = s.L(at); s.n += 1
        s.layers.append({"id": f"prsten{s.n}", "art": {"kind": "shape", "shape": "ring", "color": col, "radius": .022, "seed": IDS.index(s.id), "texture": 0, "jitter": 0}, "z": z, "pos": list(c),
            "screen_width": size, "screen_height": size, "edge": False, "shadow": False, "enter": {"preset": "cut", "at": a}, "exit": {"preset": "cut", "at": round(a + dur, 3)},
            "keyframes": [{"t": a, "scale": .35, "opacity": op, "ease": "linear"}, {"t": round(a + dur, 3), "scale": grow, "opacity": 0.0, "ease": "outCubic"}]})

    def petals(s, n=9, a=0.0, front=3, zback=(1.5, 9), size=(.07, .13)):
        r = s.rnd
        for k in range(n + front):
            fr = k >= n; z = (r.uniform(-5.1, -4.6) if s.V == "B" else r.uniform(-4.5, -3.6)) if fr else r.uniform(*zback)
            x = r.choice((-1, 1)) * r.uniform(.72, 1.0) if fr else r.uniform(-1.05, 1.05)
            dur = r.uniform(4.5, 8); t0 = r.uniform(a - dur * .7, max(a, s.len - 2)); sway = r.uniform(-.5, .5) * (.25 if fr else 1); rt = r.uniform(-260, 260); h = r.uniform(*size) * (1.35 if fr else 1)
            y0, y1 = 2.05, -2.05; ta, tb = max(a, t0), min(s.len, t0 + dur)
            if tb - ta < .6: continue
            q = lambda t: (t - t0) / dur
            ks = []
            for t in np.linspace(ta, tb, 5):
                p = q(t); ks.append({"t": round(float(t), 3), "offset": [round(sway * p + .06 * math.sin(p * 9 + k), 3), round((y1 - y0) * p, 3)], "rot_deg": round(rt * p, 1), "ease": "linear"})
            s.add(f"img/e/latica{r.randrange(3)}.png", h, (x, y0), z, keyframes=ks, wiggle={"scale": .22, "hz": round(r.uniform(.3, .7), 2), "phase": round(r.random(), 2)},
                  enter={"preset": "cut" if t0 >= 0 else "fade", "at": round(ta, 3), "duration": .3})

    def dust(s, n=16, y=(-1.6, 1.3)):
        r = s.rnd
        for k in range(n):
            x, yy = r.uniform(-1, 1), r.uniform(*y); s.add("img/e/prah.png", r.uniform(.02, .055), (x, yy), r.uniform(1.5, 10), opacity=round(r.uniform(.45, .95), 2),
                keyframes=[{"t": 0, "offset": [0, 0], "ease": "linear"}, {"t": round(s.len, 3), "offset": [round(r.uniform(-.25, .25), 3), round(r.uniform(.15, .55), 3)], "ease": "linear"}],
                wiggle={"scale": .55, "pos": [.02, .02], "hz": round(r.uniform(.25, .8), 2), "phase": round(r.random(), 2)})

    def splash(s, c, at, n=14, h=1.0):
        """Wine drops thrown up from the rim, falling back under gravity."""
        r = s.rnd; a = s.L(at)
        for k in range(n):
            vx, vy = r.uniform(-1.0, .35) * h, r.uniform(.5, 1.5) * h; g = 2.6 * h; T = r.uniform(.9, 1.35); d = r.uniform(0, .16)
            ks = [{"t": round(a + d + T * p, 3), "offset": [round(vx * T * p, 3), round(vy * T * p - g * (T * p) ** 2 / 2, 3)], "rot_deg": round(200 * p), "ease": "linear"} for p in np.linspace(0, 1, 8)]
            s.add(f"img/e/kap{r.randrange(3)}.png", r.uniform(.035, .095) * h, c, s.zc - r.uniform(.2, .8), keyframes=ks, enter={"preset": "cut", "at": round(a + d, 3)}, exit={"preset": "fade", "at": round(a + d + T * .75, 3), "duration": round(T * .25, 3)})

    def punch(s, at, zoom=1.05, roll=.8):
        a = s.L(at); s.extra += [{"t": round(max(0, a - .02), 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "linear"}, {"t": round(a + .08, 3), "zoom": zoom, "roll_deg": roll, "ease": "outExpo"},
                                 {"t": round(a + .6, 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "inOutSine"}]

    # ---------------------------------------------------------------- text
    def layout(s, items, F, maxw):
        sp = (bb("N N")[4] - 2 * bb("N")[4]) * 1.35
        tot = sum(bb(t)[4] for _, t in items) + sp * (len(items) - 1); F = min(F, maxw / tot); x = -tot * F / 2; out = []
        for k, t in items: out.append((when(k) - EARLY, t, x)); x += (bb(t)[4] + sp) * F
        return out, F, tot * F

    def words(s, items, y, F, style, end, maxw=1.74, z=-4.6):
        if not items: return F
        row, F, tot = s.layout(items, F, maxw); chip = style.get("chip")
        if chip:   # one long label behind the whole row, drawn as text label of the first word would clip: use a rounded shape
            p = .16 * F; s.n += 1; a = s.L(row[0][0]); h = CAP * F + 2.3 * p + (.2 * F if any(c in "ŠĐČĆŽ" for _, t, _ in row for c in t) else 0); cy = y + (CAP * F + (.2 * F if any(c in "ŠČĆŽ" for _, t, _ in row for c in t) else 0)) / 2
            ly = {"id": f"traka{s.n}", "art": {"kind": "shape", "shape": "rounded", "color": chip, "radius": .22, "seed": IDS.index(s.id), "texture": 0, "jitter": 0}, "z": z + .02, "pos": [0, round(cy, 4)], "screen_width": round(tot + 3.2 * p, 4), "screen_height": round(h, 4),
                  "edge": False, "shadow": {"opacity": .35, "offset": .012, "softness": .02, "distance": .05}, "enter": {"preset": "pop", "at": a, "duration": .3}}
            if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .14}
            s.pin(ly, 0); s.layers.append(ly)
        for t0, txt, x in row:
            l, t, r, b, adv = bb(txt); s.n += 1; a = s.L(t0); pos = [round(x + F * (l + r) / 2, 4), round(y - F * (t + b) / 2, 4)]
            ly = {"id": f"t{s.n}", "z": z, "pos": pos, "enter": {"preset": style.get("enter", "drop_in"), "at": a, "duration": style.get("dur", .28)}, "shadow": style.get("shadow", False), "edge": False}
            if "foil" in style:
                f, pad = foil(txt, F, style["foil"]); ly.update(src=f, screen_height=round(F * (b - t + 2 * pad), 4))
            else: ly.update(text={"content": txt, "font": FONT, "color": style["color"]}, screen_height=round(F * (b - t + .12), 4))
            if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .14}
            s.pin(ly, 0); s.layers.append(ly)
            if "foil" in style:   # light glint as the word lands
                f, pad = foil(txt, F, "blesak"); s.n += 1
                g = {"id": f"g{s.n}", "src": f, "z": z - .01, "pos": pos, "screen_height": round(F * (b - t + 2 * pad), 4), "edge": False, "shadow": False, "opacity": .75,
                     "enter": {"preset": "fade", "at": round(a + .05, 3), "duration": .12}, "exit": {"preset": "fade", "at": round(a + .18, 3), "duration": .32}}
                s.pin(g, 0); s.layers.append(g)
        return F

    def giant(s, items, base, F, end, z, maxw=1.86):
        row, F, tot = s.layout(items, F, maxw)
        for t0, txt, x in row:
            pen = x
            step = min(.028, .20 / len(txt))
            for i, ch in enumerate(txt):
                l, t, r, b, adv = bb(ch); adv = bb(txt[:i + 1])[4] - bb(txt[:i])[4]; f, pad = foil(ch, F, "zlato"); s.n += 1
                pos = [round(pen + F * (l + r) / 2, 4), round(base - F * (t + b) / 2, 4)]; pen += adv * F; a = s.L(t0 - GIANT_EARLY + EARLY) + step * i
                q = s.rnd; ly = {"id": f"s{s.n}", "src": f, "z": z, "pos": pos, "screen_height": round(F * (b - t + 2 * pad), 4), "edge": False, "shadow": {"opacity": .6, "offset": .012, "softness": .03, "distance": .05}, "enter": {"preset": "cut", "at": round(a, 3)}}
                s.pin(ly, a, fly=[(0, 3.4, pos[0] * 1.6 + q.uniform(-.2, .2), .25 + q.uniform(-.1, .2), q.uniform(-25, 25), 0.0, "linear"), (.32, 1, 0, 0, 0, 1.0, "outCubic")])
                if end is not None: ly["exit"] = {"preset": "fade", "at": s.L(end), "duration": .16}
                s.layers.append(ly)
        return F

    def story(s, hy=.78):
        """Lead rows on top, the punch row below. A punch word stays readable (about .5 s after it is spoken)
        while the next lead row is already being written above it, so nothing important only flashes by."""
        light = s.id in LIGHT; parsed = []
        for p in STORY[s.id]:
            lead, pun = p.split("|"); it = lambda q: [tuple(w.split(":", 1)) for w in q.split()]
            parsed.append(([it(r) for r in lead.split("/") if r.strip()], it(pun)))
        first = [when((l[0] if l else p)[0][0]) for l, p in parsed]; pt = [when(p[0][0]) for _, p in parsed]; last = [when(p[-1][0]) for _, p in parsed]
        come = GIANT_EARLY if s.V == "C" else EARLY; above = None; stays = False
        for i, (lead, pun) in enumerate(parsed):
            if i + 1 < len(parsed):
                end = first[i + 1] - (EARLY + .17 if parsed[i + 1][0] else come + .17); pend = max(end, min(last[i] + .46, pt[i + 1] - come - .14))
            elif s.fade_text:      # gone before the first word of the next scene, but never a flash
                nxt = STORY[IDS[IDS.index(s.id) + 1]][0].replace("|", " ").split()[0].split(":")[0]
                end = pend = max(last[i] + .40, min(max(s.b, last[i] + .50), when(nxt) - EARLY - .17))
            else: end = pend = None
            n = sum(len(t) for _, t in pun); dia = .2 if any(c in DIA for _, t in pun for c in t) else 0
            if s.V == "A":
                chip = i % 2 == 1 or i == len(parsed) - 1; base, lf, ls = .80, .165, {"color": DEEP if light else CREAM, "shadow": False if light else SH}
                st = {"color": GOLD if chip else (WINE if light else GOLD), "shadow": False if (chip or light) else SH}
                if chip: st.update(chip=WINE, enter="pop")
                F = s.layout(pun, .36 if n < 9 else .31, 1.6)[1]; top = base + F * (CAP + dia + (.184 if chip else 0)); y = base + CAP * F + (.13 if chip else .08) + .16 * F
                put = lambda: s.words(pun, base, F, st, pend, 1.6)
            elif s.V == "B":
                base, lf, ls = .86, .158, {"foil": "krem", "shadow": SH, "enter": "fade", "dur": .22}
                F = s.layout(pun, .32 if n < 9 else .28, 1.62)[1]; top = base + F * (CAP + dia); y = base + CAP * F + .1 + .1 * F
                put = lambda: s.words(pun, base, F, {"foil": "zlato", "shadow": SH, "enter": "fade", "dur": .25}, pend, 1.62, z=-5.2)
            else:
                lf, ls = .162, {"color": CREAM, "shadow": SH}
                F = s.layout(pun, min(.62, (1.205 - .165 * max(0, len(lead) - 1) - hy) / .757), 1.86)[1]; cap = CAP * F; base = hy + .05 if cap < .26 else hy - .16 * cap
                top = base + F * (CAP + dia); y = base + cap + .10 + .16 * F
                put = lambda: s.giant(pun, base, F, pend, s.zc + .25)
            if stays: y = max(y, above + .045)      # clear of the punch word that is still there
            put()
            for r in lead[::-1]: s.words(r, y, lf, ls, end, 1.70 if s.V != "B" else 1.62, z=-5.2 if s.V == "B" else -4.6); y += lf * 1.04
            above, stays = top, pend is not None and i + 1 < len(parsed) and pend > first[i + 1] - EARLY
        return s

    def build(s):
        cam = [{"t": round(t, 3), "pos": [round(q, 4) for q in p], "ease": e} for t, p, e in s.cam] + s.extra; cam.sort(key=lambda k: k["t"])
        for ly in s.layers:
            if "keyframes" in ly: ly["keyframes"].sort(key=lambda k: k["t"])
        out = {"id": s.id, "end": s.b, "camera": {"dof": {"aperture": 0}, "keyframes": cam}, "layers": s.layers}
        if s.tr: out["transition_in"] = s.tr
        return out


SH = {"opacity": .7, "offset": .012, "softness": .025, "distance": .05}
CFG = {"A": {"bot": -2.0, "fy": -.10}, "B": {"bot": -2.0, "fy": -.34}, "C": {"bot": -2.25, "fy": .02}}


def make(V):
    ASPECT.update({k: (lambda q: q[0] / q[1])(Image.open(R / f).size) for k, (f, _) in FACE.items()})
    c = CFG[V]; Scene.V_ = c; fy = c["fy"]; B, C = V == "B", V == "C"; out = []
    x2 = .315 if B else .385; x3 = .25 if B else .355; fy2 = -.42 if B else -.32; b2 = -2.1 if C else -2.0

    def S(sid, bg, zc=-2.8, side=1, push=.85, back=.9, rush=True):
        i = IDS.index(sid); n = CUTTIME[IDS[i + 1]] - CUTTIME[sid] if i + 1 < len(IDS) else CUTTIME["_"] - CUTTIME[sid]
        if C:
            last = sid == "kraj" or not rush
            cam = [(0, (.22 * side, 0, -10 - back), "linear"), (.9, (.10 * side, 0, -9.95), "outCubic"), (n - (.01 if last else .45), (-.12 * side, 0, -9.95 + push * .8), "inOutSine")]
            if not last: cam.append((n + .42, (-.12 * side, .02, -6.9), "inCubic"))
            tr = {"type": "crossfade", "duration": .42}; s0 = back
        elif B: cam = [(0, (.14 * side, 0, -10), "linear"), (n, (-.14 * side, 0, -10 + push), "inOutSine")]; tr = {"type": "crossfade", "duration": .4}
        else:
            cam = [(0, (.13 * side, 0, -10), "linear"), (n, (-.13 * side, 0, -10 + push), "inOutSine")]
            tr = [{"type": "crossfade", "duration": .5}, {"type": "push", "duration": .55, "dir": "left" if i % 4 < 2 else "up"}][i % 2]
        s = Scene(V, sid, cam, tr if i else None, bg, zc); out.append(s); s.fade_text = sid != "kraj" and (V != "A" or i % 2 == 1)
        if C:   # warm dark sky so the golden words always read
            q = s.add("img/e/sen-gore.png", 1.75, (0, 1.78 - .84), z=zc + .4, id="sen"); q["screen_width"] = q.pop("screen_height") * 0 + 0.0 or None; s.layers.remove(q)
            s.layers.append(s.pin({"id": "sen", "src": "img/e/sen-gore-vino.png" if sid in LIGHT else "img/e/sen-gore.png", "z": zc + .4, "pos": [0, .86 if sid in LIGHT else .98], "screen_width": 3.2 if sid in LIGHT else 2.9, "edge": False, "shadow": False, "opacity": .92 if sid in LIGHT else .62}, 0))
        return s

    def wall(s, i):
        """B: the portal grows out of the previous one, stands still, then opens past the camera."""
        if not B: return
        col = ["bordo", "plavi", "zeleni"][i % 3]; n = s.len
        ly = {"id": "portal", "src": f"img/e/portal-{col}.png", "z": -4.5, "pos": [0, -.35], "screen_width": 2.72, "edge": False, "shadow": False}
        s.pin(ly, 0)
        ks = [k for k in ly["keyframes"]]
        def sc(t):
            a = 1 + (.75 * (1 - min(1, t / .8)) ** 3 if i and s.id not in ("braca", "vladari") else 0); e = max(0, (t - (n - .12)) / .52); return a * (1 + (1.6 * e ** 3 if s.id not in ("kraj", "braca", "vladari") else 0))
        out_k = []
        for t in sorted(set([k["t"] for k in ks] + [round(q, 3) for q in np.linspace(0, .8, 9)] + [round(n - .12 + q, 3) for q in np.linspace(0, .52, 11)])):
            k, o = s.pinst(-4.5, ly["pos"], t); out_k.append({"t": t, "scale": round(k * sc(t), 5), "offset": [round(q, 5) for q in o], "ease": "linear"})
        ly["keyframes"] = out_k; s.layers.append(ly)

    def done(s, **kw):
        s.story(**kw); wall(s, IDS.index(s.id))

    # 1 -------------------------------------------------- the goblet
    s = S("casa", "B01", side=.35, push=1.0); cy = -.62 if B else -.45; ch = 1.55 if B else 1.95; gx = 0.0
    s.glow((0, cy + .2), 2.6, z=3, op=.55); s.rays((0, cy + .2), 3.0, z=4, op=.4)
    s.add("img/e/P01-zlatna-casa-bez-delova.png", ch, (gx, cy), s.zc, id="casa", keyframes=[{"t": 0, "offset": [.35, -.5], "rot_deg": -38, "scale": .8, "ease": "linear"}, {"t": .75, "offset": [0, 0], "rot_deg": 3, "scale": 1, "ease": "outCubic"},
          {"t": 1.1, "rot_deg": 0, "ease": "inOutSine"}, {"t": s.L(W[9]), "rot_deg": 0, "ease": "linear"}, {"t": s.L(W[10]), "rot_deg": 13, "ease": "inOutSine"}, {"t": s.len, "rot_deg": 9, "scale": 1.05, "ease": "inOutSine"}], wiggle={"rot_deg": .8, "pos": [0, .012], "hz": .3})
    lip = (gx - .10 - .06 * ch, cy + .22 * ch)
    for t in (.62, W[9], W[10]): s.splash(lip, t, 16, ch * .62)
    s.flash((0, cy + .3), .6, 2.4, z=1); s.ring((0, cy + .1), W[10], z=0); s.dust(18); s.petals(4, front=2)
    t0 = {"A": .15, "B": .15, "C": .1}[V]
    EXTRA.update({"n1": t0, "n2": t0 + .28, "n3": t0 + .42})
    STORY["casa"] = ["n1:LAZAR n2:I n3:MILICA |"] + [p for p in STORY["casa"] if not p.startswith("n1")]
    title = STORY["casa"].pop(0)
    it = [("n1", "LAZAR"), ("n2", "I"), ("n3", "MILICA")]
    if C: s.giant(it, .80, .5, 1.86, s.zc + .25)
    elif B: s.words(it, .95, .30, {"foil": "zlato", "shadow": SH, "enter": "fade"}, 1.86, 1.62, z=-5.2)
    else: s.words(it, .92, .30, {"color": GOLD, "shadow": SH}, 1.86)
    done(s, hy=.66)

    # 2 -------------------------------------------------- the glance
    s = S("pogled", "P-zlato", side=.15, push=.4, back=.35); s.rays((0, fy2), 3.6, z=9, op=.55); s.glow((0, fy2), 2.2, z=5, op=.7)
    s.person("L06", -x3, fy2, at=s.a, frm=(-.4, 0), halo=.36, bot=b2); s.person("L07", x3, fy2 - .04, at=s.a, frm=(.4, 0), z=s.zc - .05, halo=.36, bot=b2)
    s.flash((0, fy2), W[13] + .15, 1.7, z=s.zc + .15, op=.9); s.ring((0, fy2), W[13] + .15, z=s.zc + .12); s.petals(7); s.dust(12); done(s, hy=.44)

    # 3 -------------------------------------------------- the court
    s = S("dvor", "B02", side=-1, push=1.0); s.glow((0, .1), 1.7, z=12, op=.5); s.person("L01", 0, fy + (.05 if not C else -.11), at=s.a, halo=.42); s.dust(18); s.petals(3, front=0)
    s.glow((-.02, fy - .75), .7, z=s.zc - .1, op=.45, img="sjaj-beli", at=W[22]); done(s, hy=.72)

    # 4 -------------------------------------------------- the secret love, the spilled wine
    s = S("vino", "B01", side=.3, push=.8); ch = 1.35 if B else 1.6; cy = -1.02 if B else -.98; my = -.02 if B else (.12 if C else .16); mr = .86 if B else (.94 if C else 1.0)
    s.glow((0, my), 1.9, z=2.5, op=.6, at=W[33]); s.rays((0, my), 2.9, z=3.5, op=.6, at=W[33])
    a = s.L(W[33]); o = s.L(W[39])
    s.add("img/e/M-milica.png", mr, (0, my), s.zc + .1, id="M-milica", enter={"preset": "cut", "at": a}, keyframes=[{"t": a, "scale": .25, "offset": [0, -.6], "opacity": 0, "ease": "linear"}, {"t": round(a + .9, 3), "scale": 1, "offset": [0, 0], "opacity": 1, "ease": "outCubic"},
          {"t": o, "scale": 1.04, "opacity": 1, "ease": "linear"}, {"t": round(s.len, 3), "scale": 1.1, "opacity": 1, "ease": "linear"}], wiggle={"rot_deg": 1.2, "pos": [0, .012], "hz": .25})
    z38, z42 = s.L(W[38]), s.L(W[42])
    s.add("img/e/P01-zlatna-casa-bez-delova.png", ch, (.08, cy), s.zc, id="casa", keyframes=[{"t": 0, "rot_deg": 0, "ease": "linear"}, {"t": z38, "rot_deg": 0, "ease": "linear"}] +
          [{"t": round(z38 + .07 * k, 3), "rot_deg": (5 if k % 2 else -5) * (1 + k * .08), "ease": "inOutSine"} for k in range(1, 14)] + [{"t": round(z42, 3), "rot_deg": 24, "offset": [.02, .02], "ease": "outCubic"}, {"t": s.len, "rot_deg": 17, "ease": "inOutSine"}])
    lip = (-.06 * ch, cy + .22 * ch); s.splash(lip, W[38] + .3, 10, ch * .55); s.splash(lip, W[42] - .1, 26, ch * .75); s.splash(lip, W[42] + .2, 16, ch * .6)
    s.punch(W[42], 1.05, 1.0); s.dust(14); done(s, hy=.76)

    # 5 -------------------------------------------------- the tsar asks, Lazar confesses
    s = S("car", "B02", push=.9); s.person("L02", 0, fy - (.10 if not C else .22), at=s.a, out=W[51] - .02, halo=.40); s.glow((0, .1), 1.7, z=12, op=.5)
    s.person("L01f", 0, fy + (.03 if not C else -.11), at=W[51] - .02, frm=(.05, -.02), halo=.42, z=s.zc - .05); s.dust(16)
    s.flash((0, fy), W[51] - .16, 3.4, z=s.zc - .3, op=1.0, dur=.85, img="sjaj"); s.flash((0, fy), W[51] - .16, 2.4, z=s.zc - .32, op=1.0, dur=.75)
    s.ring((0, fy - .1), W[50], z=s.zc + .2, col="#FFD98A"); s.flash((0, fy), W[54], 2.2, z=s.zc + .2); s.ring((0, fy), W[60], z=s.zc + .2); s.petals(5, a=s.L(W[52])); done(s, hy=.70)

    # 6 -------------------------------------------------- Milica
    s = S("milica", "B03", side=-1, push=1.1); s.glow((-.75, .2), 1.8, z=9, op=.7, img="sjaj-beli")
    s.rays((0, fy), 3.2, z=3, op=.5, at=W[70]); s.person("L03", .02, fy - (.25 if C else .04), at=s.a + .1, halo=.42); s.flash((0, fy + .1), W[73], 2.4, z=s.zc + .2); s.ring((0, fy), W[73], z=s.zc + .2)
    s.petals(9); s.dust(14); done(s, hy=.76)

    # 7 -------------------------------------------------- the family
    s = S("loza", "P-bordo", side=.2, push=.55); s.rays((0, fy + .05), 3.4, z=10, op=.5, at=W[82]); s.glow((0, fy), 2.3, z=6, op=.55)
    s.person("L05", 0, fy - .08, at=s.a); rr = .52 if B else .71
    for k in range(9):
        t = math.radians(205 - k * 230 / 8); rx, ry = rr * math.cos(t) * (1 if B else 1.0), fy - .08 + rr * (.74 if B else .82) * math.sin(t); a = s.L(W[80]) + .085 * k
        s.add("img/e/rozeta.png", .20 if B else .25, (rx, ry), s.zc - .1, enter={"preset": "pop", "at": round(a, 3), "duration": .4}, keyframes=[{"t": 0, "rot_deg": 0, "ease": "linear"}, {"t": round(s.len, 3), "rot_deg": 60 * (-1) ** k, "ease": "linear"}])
        s.flash((rx, ry), W[80] + .085 * k, .5, z=s.zc - .2, dur=.6)
    s.petals(4); s.dust(12); done(s, hy=.68)

    # 8 -------------------------------------------------- the proposal
    s = S("prosidba", "B08", push=.7); s.glow((-.6, .5), 2.0, z=20, op=.5); s.person("L14", -.22 if not B else -.18, fy - (.16 if C else .06), at=s.a, frm=(-.35, 0), halo=.40); s.petals(5); done(s, hy=.74)

    # 9 -------------------------------------------------- the brothers
    s = S("braca", "B04", side=0, push=.45, back=0, rush=False); s.glow((-.85, -.05), 1.5, z=9, op=.8, hz=2.2, amp=.14); h = 1.24 if B else 1.44
    mm, my = (.86, .22) if not B else (.58, .02); s.glow((0, my), mm * 2.1, z=2.5, op=.7, at=s.a + .3); s.rays((0, my), mm * 3.2, z=2.8, op=.55, at=s.a + .3)
    s.add("img/e/M-milica.png", mm, (0, my), s.zc + .2, id="M-milica", enter={"preset": "pop", "at": .3, "duration": .5}, wiggle={"rot_deg": 1.0, "pos": [0, .010], "hz": .25})
    s.ring((0, my), W[107], z=s.zc + .3)
    s.person("L04", 0, -.60 if not B else -.62, h=h, face=2, at=s.a, frm=(0, -.3), grow=1.02)
    q = {"id": "dole", "src": "img/e/sen-dole.png", "z": s.zc - .1, "pos": [0, -1.62 if not B else -1.50], "screen_width": 3.2, "edge": False, "shadow": False}; s.layers.append(s.pin(q, 0))
    for k, x in enumerate((-.55, .1, .6)):
        a = s.L(W[103]) + .12 * k; s.add("img/e/sev.png", 1.5, (x, -1.25), s.zc - .2, rot_deg=-24 + 20 * k, enter={"preset": "cut", "at": round(a, 3)}, exit={"preset": "cut", "at": round(a + .5, 3)},
              keyframes=[{"t": round(a, 3), "offset": [-.2, -.5], "opacity": 0, "ease": "linear"}, {"t": round(a + .12, 3), "offset": [0, 0], "opacity": 1, "ease": "linear"}, {"t": round(a + .5, 3), "offset": [.25, .6], "opacity": 0, "ease": "outCubic"}])
    s.punch(W[103], 1.06, 1.1); s.dust(20); done(s, hy=.72)

    # 10 ------------------------------------------------- old Jug Bogdan opens the book
    s = S("jug", "B05", push=.9); s.person("L05", 0, fy + .02, at=s.a, halo=.40); s.glow((.02, fy - .78), 1.4, z=s.zc - .1, op=.75, at=W[114]); s.flash((0, fy - .7), W[114], 2.0, z=s.zc - .2); s.dust(22); done(s, hy=.76)

    # 11 ------------------------------------------------- the prophecy
    s = S("knjiga", "P-noc", side=0, push=.45); by = -1.12; my = .10 if not B else -.08; mr = .80 if not B else .60; mx = .425 if not B else .315
    s.glow((0, by + .3), 2.6, z=6, op=.7); q = s.add("img/e/snop.png", 2.5, (0, by + .22 + 1.25), 3, id="snop", opacity=.95, wiggle={"rot_deg": 1.6, "scale": .02, "hz": .22})
    s.rays((0, my), 3.4, z=5, op=.6, at=W[132]); s.add("img/P02-knjiga.png", 1.75 if not B else 1.5, (0, by), s.zc, id="knjiga", keyframes=[{"t": 0, "offset": [0, -.6], "opacity": 0, "ease": "linear"}, {"t": .8, "offset": [0, 0], "opacity": 1, "ease": "outCubic"}], wiggle={"pos": [0, .012], "hz": .25})
    for nm, sg, t in (("M-milica", -1, W[129]), ("M-lazar", 1, W[132])):
        a = s.L(t); j = s.L(W[136]); s.halo((sg * mx, my), mr * 1.22, t + .75, s.zc + .1) if B else None
        s.add(f"img/e/{nm}.png", mr, (sg * mx, my), s.zc - .05, id=nm, enter={"preset": "cut", "at": a}, keyframes=[{"t": a, "scale": .15, "offset": [-sg * mx, by - my + .3], "opacity": 0, "rot_deg": -40 * sg, "ease": "linear"}, {"t": round(a + .9, 3), "scale": 1, "offset": [0, 0], "opacity": 1, "rot_deg": 0, "ease": "outCubic"},
              {"t": round(j, 3), "offset": [0, 0], "ease": "linear"}, {"t": round(s.len, 3), "offset": [-sg * .015, 0], "scale": 1.03, "ease": "inOutSine"}], wiggle={"pos": [0, .014], "hz": .28, "phase": .5 if sg > 0 else 0})
    s.flash((0, my), W[132] + .5, 2.2, z=s.zc + .1); s.ring((0, my), W[132] + .5, z=s.zc + .1)
    s.add("img/e/rozeta.png", 2.0 if not B else 1.5, (0, my), 4, opacity=.55, enter={"preset": "fade", "at": s.L(W[140]), "duration": .9}, keyframes=[{"t": 0, "rot_deg": 0, "ease": "linear"}, {"t": s.len, "rot_deg": 70, "ease": "linear"}])
    s.flash((0, my), W[140], 3.0, z=3.5, op=1); s.rays((0, my), 4.2, z=5.5, op=.8, at=W[140])
    s.dust(34, y=(-1.0, 1.2)); done(s, hy=.70)

    # 12 ------------------------------------------------- the fair, love at first sight
    s = S("sabor", "B06", side=.15, push=.4, back=.35); s.glow((-.95, .3), 2.2, z=20, op=.7); s.person("L06", -x3, fy2, at=s.a + .1, frm=(-.5, 0), halo=.36, bot=b2); s.person("L07", x3, fy2 - .04, at=W[149] - .1, frm=(.5, 0), z=s.zc - .05, halo=.36, bot=b2)
    s.flash((0, fy2), W[158], 2.4, z=s.zc + .15, op=1); s.rays((0, fy2), 3.0, z=2, op=.6, at=W[156])
    for k in range(3): s.ring((0, fy2), W[158] + .22 * k, z=s.zc + .12, col="#FFF1C9")
    s.petals(12, a=s.L(W[151])); s.dust(10); done(s, hy=.44)

    # 13 ------------------------------------------------- the field of roses
    s = S("ruze", "B11", zc=1.1, side=-1, push=1.5); s.glow((-.7, 1.1), 2.6, z=25, op=.7)
    s.add(FACE["L11"][0], 1.75 if B else 2.05, (0, -.48 if B else -.36), 1.1, id="L11_p", keyframes=[{"t": 0, "scale": 1.05, "offset": [0, -.05], "ease": "linear"}, {"t": s.len, "scale": .93, "offset": [0, .06], "ease": "linear"}], wiggle={"rot_deg": .7, "pos": [.006, .010], "hz": .9})
    s.petals(18, front=6, zback=(-2.2, 7), size=(.08, .15)); s.dust(16); done(s, hy=.50 if C else .7)

    # 14 ------------------------------------------------- Ljubostinja
    s = S("ljubostinja", "B07", push=1.0); s.glow((-.8, .7), 2.4, z=22, op=.6); s.rays((-.55, .75), 3.6, z=21, op=.45)
    s.person("L13", -.34 if not B else -.30, -.46 if not B else -.66, at=s.a + .1, frm=(-.35, -.1), bot=c["bot"] - .02, halo=.42)
    s.flash((.25, .1), W[186], 2.8, z=4, op=.9); s.ring((.2, -.1), W[186], z=3, grow=4.2); s.petals(12, a=s.L(W[177])); s.dust(12); done(s, hy=.74)

    # 15 ------------------------------------------------- rulers, seven children
    s = S("vladari", "B08", side=0, push=.12, back=0, rush=False); s.glow((-.5, .5), 2.2, z=20, op=.55); fy8 = -.08 if not B else -.27
    s.person("L08", -.02 if not B else -.03, fy8, h=(fy8 - c["bot"]) / .665 if not B else 2.50, face=0, at=s.a, halo=None)
    s.layers[-1]["pos"][0] = round(-(.515 - .5) * s.layers[-1]["screen_height"] * ASPECT["L08"], 4)
    kw = 2.18 if not B else 1.80; kh = kw / ASPECT["L12"]; s.add(FACE["L12"][0], kh, (0, -1.86 + kh / 2), s.zc - .25, id="L12_deca", enter={"preset": "cut", "at": s.L(W[193]) - .05},
        keyframes=[{"t": round(s.L(W[193]) - .05, 3), "offset": [0, -1.0], "opacity": 1, "ease": "linear"}, {"t": round(s.L(W[193]) + .65, 3), "offset": [0, 0], "ease": "outCubic"}, {"t": round(s.len, 3), "offset": [0, 0], "scale": 1.02, "ease": "linear"}])
    s.rays((0, fy8), 3.4, z=6, op=.55, at=W[199]); s.flash((0, fy8), W[200], 2.6, z=s.zc + .2); s.ring((0, fy8), W[203], z=s.zc + .2); s.petals(12, a=s.L(W[196])); done(s, hy=.68 if C else .7)

    # 16 ------------------------------------------------- honour and quiet strength
    s = S("cast", "B09", zc=.6, side=.25, push=.9); s.glow((-.78, -.28), 1.8, z=20, op=.85); s.rays((-.78, -.28), 3.6, z=22, op=.5)
    s.person("L09", x2 - .02, fy + .02, at=s.a, z=.6, halo=.40, bot=c["bot"] - .1); s.person("L10", -x2, fy - .10, at=W[215] - .15, frm=(-.35, 0), z=.4, halo=.42, hz=.66, bot=c["bot"] - .1)
    s.flash((0, fy), W[219], 2.4, z=.8); s.ring((-x2, fy), W[222], z=.7); s.petals(12, front=4); s.dust(20); done(s, hy=.64)

    # 17 ------------------------------------------------- history books
    s = S("knjige", "B05", side=-.3, push=.5); by = -.75; s.add("img/P02-knjiga.png", 1.9 if not B else 1.6, (0, by), s.zc, id="knjiga", keyframes=[{"t": 0, "offset": [0, -.3], "opacity": 0, "ease": "linear"}, {"t": .7, "offset": [0, 0], "opacity": 1, "ease": "outCubic"}, {"t": s.len, "scale": 1.08, "ease": "linear"}], wiggle={"pos": [0, .012], "hz": .25})
    s.glow((0, by + .35), 1.8, z=1, op=.7); s.add("img/e/snop.png", 2.0, (0, by + .3 + 1.0), 1.5, opacity=.8, wiggle={"rot_deg": 2, "hz": .2}); s.petals(12, front=4); s.dust(26); done(s, hy=.62)

    # 18 ------------------------------------------------- eternity
    s = S("kraj", "B10", zc=1.0, push=1.2); s.glow((.08, -.05), 2.4, z=20, op=.8); s.rays((.08, -.05), 4.2, z=21, op=.55)
    h = 1.7 if B else 1.95; k0, k1 = (0, -.62 if B else -.55), .52; feet = lambda y, q: y - .472 * h * q
    s.add(FACE["L11"][0], h, (.02, k0[1]), 1.0, id="L11_p", keyframes=[{"t": 0, "scale": 1, "offset": [0, 0], "ease": "linear"}, {"t": s.len, "scale": k1, "offset": [.04, .10], "ease": "linear"}], wiggle={"rot_deg": .8, "pos": [.006, .012], "hz": .95})
    s.flash((.08, 0), W[254], 3.4, z=2, op=.9, dur=2.2); s.rays((.08, .0), 4.6, z=6, op=.7, at=W[254]); s.petals(26, front=8, zback=(-2, 8)); s.dust(24)
    for k in range(3): s.ring((.08, 0), W[254] + .3 * k, z=2, grow=5, dur=1.8)
    done(s, hy=.60 if C else .7)

    doc = {"version": "1.0", "output": {"width": 1080, "height": 1920, "fps": 30, "path": f"out/lazar-i-milica-{V}.mp4"},
           "audio": {"tracks": [{"id": "vo", "src": "audio/naracija.wav", "role": "voiceover", "transcript": "audio/naracija.words.json"}]},
           "style": {"grain": .035, "vignette": .30 if not B else .2, "paper_edge": None, "background": "#14060A"}, "scenes": [q.build() for q in out]}
    (R / f"scenario-{V}.json").write_text(json.dumps(doc, ensure_ascii=False) + "\n", encoding="utf-8")
    print(V, "scenes", len(out), "layers", sum(len(q.layers) for q in out))


def small_assets():
    g = np.asarray(Image.open(R / "img/e/sen-gore.png").convert("RGBA")).copy(); g[..., :3] = (74, 16, 34)
    Image.fromarray(g).save(R / "img/e/sen-gore-vino.png")
    n = 512; y = np.linspace(0, 1, n)[:, None].repeat(n * 2, 1); a = np.clip(y / .42, 0, 1); a = a * a * (3 - 2 * a); a = a + np.random.default_rng(1).uniform(-.5, .5, a.shape) / 255 * (a < .995); a = np.clip(a, 0, 1)
    Image.fromarray(np.dstack([np.full_like(y, 16), np.full_like(y, 7), np.full_like(y, 6), a * 255]).astype(np.uint8)).save(R / "img/e/sen-dole.png")
    y, x = np.mgrid[0:900, 0:80]; v = np.exp(-((x - 40) / 5) ** 2) * np.sin(np.pi * y / 900) ** 2 + .35 * np.exp(-((x - 40) / 16) ** 2) * np.sin(np.pi * y / 900) ** 3
    Image.fromarray(np.dstack([np.full_like(x, 255), np.full_like(x, 248), np.full_like(x, 225), np.clip(v, 0, 1) * 255]).astype(np.uint8)).save(R / "img/e/sev.png")


def silhouettes():
    """The generator cut Lazar's cloak along a straight line: give it the outline of a hanging sleeve."""
    for src, v0 in (("L06-lazar-susret", .66), ("L09-lazar-oklop", .60)):
        im = np.asarray(Image.open(R / f"img/{src}.png")).copy(); h, w = im.shape[:2]; v = np.arange(h) / h; q = np.clip((v - v0) / (1 - v0), 0, 1)
        edge = .945 - .030 * np.exp(-(q / .10) ** 2) * (v > v0) - .055 * q ** 1.7 + .004 * np.sin(q * 17) + .003 * np.sin(q * 41 + 1)
        x = np.arange(w)[None] / w; m = np.where(v[:, None] > v0, np.clip((edge[:, None] - x) * w / 2.5 + .5, 0, 1), 1)
        sh = np.where(v[:, None] > v0, np.clip((edge[:, None] - x) / .035, 0, 1) * .45 + .55, 1)      # soft shade that rounds the sleeve
        im[..., :3] = (im[..., :3] * sh[..., None]).astype(np.uint8); im[..., 3] = (im[..., 3] * m).astype(np.uint8)
        Image.fromarray(im).save(R / f"img/e/{src}-obris.png", compress_level=3)


if __name__ == "__main__":
    small_assets(); silhouettes()
    for V in sys.argv[1:] or "ABC": make(V)
