"""Builds projekti/lazni-glas/scenario.json: kinetic captions timed to the narration, layered motion, no paper edges.

Run from the repository root:  .venv/Scripts/python.exe projekti/lazni-glas/make_scenario.py
"""
import json
import pathlib
import random

from PIL import Image, ImageFont

ROOT = pathlib.Path(__file__).parent
FONT = "assets/fonts/Roboto-Black.ttf"
M = 400
PIL_FONT = ImageFont.truetype(str(ROOT / FONT), M)
D = 10.0
HY = 1920 / 1080  # half height in screen units

WHITE, YELLOW, RED, NAVY, GREEN, CYAN = "#FFFFFF", "#FFD21F", "#FF3B30", "#101B3A", "#2FD158", "#39D0FF"
LIGHT_SHADOW = {"opacity": 0.65, "offset": 0.012, "softness": 0.02, "distance": 0.05}
EASE = "inOutSine"


def bbox(text):
    l, t, r, b = PIL_FONT.getbbox(text, anchor="ls")
    return l / M, t / M, r / M, b / M, PIL_FONT.getlength(text) / M


class Scene:
    def __init__(self, sid, start, end, cam_end=(0, 0, -9.2), transition=None, drift=None):
        self.id, self.start, self.end, self.cam_end = sid, start, end, cam_end
        self.layers, self.transition, self.drift = [], transition, drift
        self.cam_extra = []
        self.n = 0

    def L(self, t):
        return round(max(0.0, t - self.start), 3)

    def uid(self, prefix):
        self.n += 1
        return f"{prefix}-{self.n}"

    def add(self, layer):
        self.layers.append(layer)
        return layer

    def pin(self, layer):
        """Cancel the camera move so the layer keeps its rest position and size."""
        cx, cy, cz = self.cam_end
        z = layer.get("z", 0)
        px, py = layer.get("pos", [0, 0])
        k = (z - cz) / (D + z)
        off = [round(px * (k - 1) + cx * D / (D + z), 5), round(py * (k - 1) + cy * D / (D + z), 5)]
        layer.setdefault("keyframes", [])
        layer["keyframes"] += [{"t": 0, "scale": 1.0, "offset": [0, 0], "ease": EASE},
                               {"t": "scene.end", "scale": round(k, 5), "offset": off, "ease": EASE}]
        return layer

    def text(self, content, x_pen, y_base, F, color, at, exit_at=None, chip=None, enter="drop_in", dur=0.26,
             z=-4, pin=True, rot=0.0):
        l, t, r, b, adv = bbox(content)
        pad = 0.22 if chip else 0.06
        x0 = x_pen + (pad * F if chip else 0)
        spec = {"content": content, "font": FONT, "color": color}
        if chip:
            spec["label"] = {"color": chip, "pad": pad, "radius": 0.22}
        ly = {"id": self.uid("t"), "text": spec, "z": z,
              "pos": [round(x0 + F * (l + r) / 2, 4), round(y_base - F * (t + b) / 2, 4)],
              "screen_height": round(F * ((b - t) + 2 * pad), 4),
              "enter": {"preset": enter, "at": self.L(at), "duration": dur}}
        if rot:
            ly["rot_deg"] = rot
        if chip:
            ly["shadow"] = {"opacity": 0.35, "offset": 0.012, "softness": 0.02, "distance": 0.05}
        else:
            ly["shadow"] = LIGHT_SHADOW if color != NAVY else False
        if exit_at is not None:
            ly["exit"] = {"preset": "fade", "at": self.L(exit_at), "duration": 0.14}
        if pin:
            self.pin(ly)
        return self.add(ly)

    def row(self, items, y, F, exit_at=None, cx=0.0, maxw=1.72, **kw):
        """items: (word, time, colour[, chip colour]). Words are laid out on one baseline, centred on cx."""
        def widths(f):
            ws = []
            for it in items:
                l, t, r, b, adv = bbox(it[0])
                chip = it[3] if len(it) > 3 else None
                ws.append(((r - l) + 2 * 0.22) * f if chip else adv * f)
            return ws
        space = bbox("N N")[4] - 2 * bbox("N")[4]
        ws = widths(F)
        total = sum(ws) + space * F * 1.15 * (len(items) - 1)
        if total > maxw:
            F *= maxw / total
            ws = widths(F)
            total = sum(ws) + space * F * 1.15 * (len(items) - 1)
        pen = cx - total / 2
        out = []
        for it, w in zip(items, ws):
            chip = it[3] if len(it) > 3 else None
            l = bbox(it[0])[0]
            out.append(self.text(it[0], pen - (l * F if chip else 0), y, F, it[2], it[1], exit_at, chip, **kw))
            pen += w + space * F * 1.15
        return out, F, total

    def color(self, color, w, h, pos=(0, 0), z=0.0, **kw):
        ly = {"id": self.uid("c"), "color": color, "z": z, "pos": list(pos), "screen_width": w, "screen_height": h,
              "edge": False, "shadow": False}
        ly.update(kw)
        return self.add(ly)

    def shape(self, shape, color, w, h, pos=(0, 0), z=0.0, radius=None, **kw):
        art = {"kind": "shape", "shape": shape, "color": color, "texture": 0.0, "jitter": 0.0, "seed": SEEDS[self.id]}
        if radius is not None:
            art["radius"] = radius
        ly = {"id": self.uid("s"), "art": art, "z": z, "pos": list(pos), "screen_width": w, "screen_height": h,
              "edge": False, "shadow": False}
        ly.update(kw)
        return self.add(ly)

    def glow(self, color, size, pos, z=12.0, opacity=0.5, blur=0.22, breathe=0.06, hz=0.35):
        return self.shape("ellipse", color, size, size, pos, z, opacity=opacity, blur=blur,
                          wiggle={"scale": breathe, "hz": hz, "phase": random.random()})

    def ring(self, color, pos, at, size=0.5, grow=3.2, dur=0.9, z=-1.0, thick=0.035, opacity=0.85):
        a = self.L(at)
        return self.shape("ring", color, size, size, pos, z, radius=thick, keyframes=[
            {"t": a, "scale": 0.4, "opacity": opacity, "ease": "linear"},
            {"t": round(a + dur, 3), "scale": grow, "opacity": 0.0, "ease": "outCubic"}],
            enter={"preset": "cut", "at": a}, exit={"preset": "cut", "at": round(a + dur, 3)})

    def wave(self, cx, cy, width, height, n, color, at, exit_at=None, z=-0.5, seed=1):
        rnd = random.Random(seed)
        step = width / n
        for i in range(n):
            env = 0.35 + 0.65 * (1 - abs((i - (n - 1) / 2) / (n / 2)) ** 1.6)
            h = height * env * rnd.uniform(0.55, 1.0)
            ly = self.color(color, step * 0.52, round(h, 4), (round(cx - width / 2 + step * (i + 0.5), 4), cy), z,
                            wiggle={"scale": 0.38, "hz": round(rnd.uniform(1.6, 3.4), 2), "phase": round(rnd.random(), 3)},
                            enter={"preset": "pop", "at": round(self.L(at) + i * 0.018, 3), "duration": 0.25})
            if exit_at is not None:
                ly["exit"] = {"preset": "pop_out", "at": round(self.L(exit_at) + i * 0.01, 3), "duration": 0.2}

    def image(self, src, h, pos, z=0.0, **kw):
        ly = {"id": self.uid("i"), "src": src, "z": z, "pos": list(pos), "screen_height": h, "edge": False,
              "shadow": False}
        ly.update(kw)
        return self.add(ly)

    def bg(self, src):
        return self.add({"id": "pozadina", "src": src, "z": 30, "fit": "cover", "edge": False})

    def flat_bg(self, color):
        return self.color(color, 3.0, 5.0, (0, 0), 30.0)

    def build(self):
        cam = {"dof": {"aperture": 0}, "keyframes": [{"t": 0, "pos": [0, 0, -D], "ease": EASE},
                                                      {"t": "scene.end", "pos": list(self.cam_end), "ease": EASE}]}
        cam["keyframes"] += self.cam_extra
        length = self.end - self.start
        order = lambda k: length if k["t"] == "scene.end" else k["t"]
        cam["keyframes"].sort(key=order)
        for ly in self.layers:
            if "keyframes" in ly:
                ly["keyframes"].sort(key=order)
        if self.drift:
            cam["drift"] = self.drift
        out = {"id": self.id, "end": self.end, "camera": cam, "layers": self.layers}
        if self.transition:
            out["transition_in"] = self.transition
        return out

    def punch(self, at, zoom=1.06, roll=1.2):
        a = self.L(at)
        self.cam_extra += [
            {"t": round(max(0, a - 0.02), 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "linear"},
            {"t": round(a + 0.07, 3), "zoom": zoom, "roll_deg": roll, "ease": "outExpo"},
            {"t": round(a + 0.2, 3), "zoom": 1.0 + (zoom - 1) * 0.3, "roll_deg": -roll * 0.5, "ease": "inOutSine"},
            {"t": round(a + 0.42, 3), "zoom": 1.0, "roll_deg": 0.0, "ease": "inOutSine"}]


SEEDS = {}
W = {}


def make_assets():
    img = ROOT / "img"
    # family photo with a white print border (the border is part of the photo, not a cut-out edge)
    photo = Image.open(img / "M01-porodicni-snimak.jpg").convert("RGB")
    b = int(photo.width * 0.045)
    framed = Image.new("RGB", (photo.width + 2 * b, photo.height + 2 * b + int(b * 2.2)), (246, 243, 236))
    framed.paste(photo, (b, b))
    framed.save(img / "M01-porodicni-snimak-okvir.jpg", quality=93)
    # foreground table cut from the living room background, so people sit BEHIND the table
    room = Image.open(img / "B05-dnevna-soba.png").convert("RGBA")
    edge = int(room.height * 0.7208)
    alpha = Image.new("L", room.size, 0)
    px = alpha.load()
    feather = 10
    for y in range(edge - feather, room.height):
        v = 255 if y >= edge else int(255 * (y - (edge - feather)) / feather)
        for x in range(room.width):
            px[x, y] = v
    room.putalpha(alpha)
    room.resize((1080, 1920), Image.LANCZOS).save(img / "B05-sto-prednji-plan.png")
    return framed.width / framed.height


def main():
    random.seed(7)
    words = json.loads((ROOT / "audio" / "narracija-pauze.words.json").read_text(encoding="utf-8"))
    w = [x["start"] for x in words]
    photo_aspect = make_assets()
    scenes = []
    drift = {"amp": 0.006, "hz": 0.25}

    def new(sid, start, end, **kw):
        SEEDS[sid] = len(scenes) + 1
        s = Scene(sid, start, end, **kw)
        scenes.append(s)
        return s

    # ------------------------------------------------------------------ 1. the call, and the mask slipping
    s = new("poziv", 0.0, 3.2, cam_end=(0, 0, -9.0), drift=drift)
    s.bg("img/B01-spavaca-soba.png")
    s.glow("#2A55FF", 1.5, (0.1, -0.3), opacity=0.35)
    mom_pos, mom_h = (-0.2, -0.6), 2.4
    flick = [1.40, 1.46, 1.52, 1.60, 1.66]
    jit = [-0.03, 0.025, -0.015, 0.02, 0.0]
    s.image("img/L05-mama-telefon.png", mom_h, mom_pos, 0.0,
            enter={"preset": "slide_from", "dir": "left", "at": 0.40, "duration": 0.45, "distance": 0.4},
            keyframes=[{"t": 0.40, "opacity": 0.0, "ease": "linear"}, {"t": 0.62, "opacity": 1.0, "ease": "linear"},
                       {"t": 1.399, "opacity": 1.0, "ease": "hold"}] +
                      [{"t": t, "opacity": float(i % 2), "ease": "hold"} for i, t in enumerate(flick)])
    s.image("img/L06-robot-mama.png", mom_h, mom_pos, 0.01,
            enter={"preset": "cut", "at": 1.40},
            keyframes=[{"t": t, "opacity": float((i + 1) % 2), "offset": [jit[i], 0], "ease": "hold"}
                       for i, t in enumerate(flick)])
    # glitch bars and a red flash on the reveal
    for i, (y, h, col) in enumerate([(0.05, 0.05, CYAN), (-0.42, 0.09, RED), (-0.75, 0.035, CYAN), (-0.2, 0.02, WHITE)]):
        s.color(col, 2.4, h, (0, y), -1.2, opacity=0.75,
                enter={"preset": "cut", "at": round(1.40 + 0.05 * i, 3)},
                exit={"preset": "cut", "at": round(1.50 + 0.07 * i, 3)},
                keyframes=[{"t": 1.40, "offset": [-0.3 + 0.2 * i, 0], "ease": "linear"},
                           {"t": 1.75, "offset": [0.3 - 0.2 * i, 0], "ease": "linear"}])
    s.color("#FF1E1E", 2.6, 4.2, (0, 0), -3.0, enter={"preset": "cut", "at": 1.38}, exit={"preset": "cut", "at": 1.95},
            keyframes=[{"t": 1.38, "opacity": 0.0, "ease": "linear"}, {"t": 1.43, "opacity": 0.5, "ease": "linear"},
                       {"t": 1.62, "opacity": 0.14, "ease": "linear"}, {"t": 1.95, "opacity": 0.0, "ease": "linear"}])
    # the user's phone: rings in the centre, then moves aside for the caller
    s.ring(GREEN, (0, -0.3), 0.02, size=0.7, z=-1.5)
    s.ring(GREEN, (0, -0.3), 0.28, size=0.7, z=-1.5)
    s.image("img/P01-telefon-mama.png", 1.55, (0.63, -1.05), -2.0, shadow=True,
            wiggle={"rot_deg": 0.9, "hz": 8.0, "pos": [0.004, 0]},
            keyframes=[{"t": 0, "offset": [-0.454, 0.80], "scale": 1.35, "ease": "linear"},
                       {"t": 0.36, "offset": [-0.454, 0.80], "scale": 1.35, "ease": "linear"},
                       {"t": 0.85, "offset": [0, 0], "scale": 1.0, "ease": "inOutCubic"}])
    s.row([("ZOVE", w[0], WHITE), ("TE", w[0] + 0.2, WHITE)], 1.17, 0.21, exit_at=1.28)
    s.row([("MAMA.", w[1], YELLOW)], 0.86, 0.34, exit_at=1.28)
    s.row([("SAMO", w[2], WHITE), ("ŠTO", w[3], WHITE), ("TO", w[4], WHITE)], 1.17, 0.21)
    s.row([("NIJE", w[5], RED), ("MAMA.", w[6], WHITE)], 0.84, 0.34)
    s.punch(1.40, zoom=1.07, roll=1.6)

    # ------------------------------------------------------------------ 2. she cries, you panic
    s = new("plac", 3.2, 10.6, cam_end=(0.04, -0.02, -8.6), drift=drift,
            transition={"type": "dip", "duration": 0.3, "color": "#000000"})
    s.bg("img/B02-kuhinja-noc.png")
    s.image("img/L01-zena-slusa.png", 2.6, (0.0, -0.53), 0.0)
    s.wave(-0.62, -0.62, 0.5, 0.26, 9, RED, w[7], exit_at=7.6, z=-0.5, seed=3)
    s.row([("PLAČE.", w[7], WHITE)], 1.02, 0.36, exit_at=7.75)
    s.row([("IMALA", w[10], WHITE), ("UDES.", w[11], WHITE)], 0.72, 0.19, exit_at=7.75)
    s.row([("HITNO", w[14], YELLOW), ("TREBA", w[15], WHITE), ("NOVAC.", w[16], WHITE)], 0.50, 0.19, exit_at=7.75)
    s.row([("GLAS", w[17], WHITE), ("JE", w[18], WHITE), ("NJEN.", w[19], WHITE)], 1.06, 0.27)
    s.row([("PANIKA", w[20], WHITE, RED), ("JE", w[21], WHITE), ("TVOJA.", w[22], WHITE)], 0.70, 0.24)

    # ------------------------------------------------------------------ 3. how the voice is copied
    s = new("glas", 10.6, 21.8, cam_end=(0.05, 0, -9.0), drift=drift,
            transition={"type": "push", "duration": 0.4, "dir": "left"})
    s.bg("img/B03-nebo-noc.png")
    s.glow("#39D0FF", 1.6, (0, -0.1), opacity=0.22)
    ph = 1.12
    s.image("img/M01-porodicni-snimak-okvir.jpg", ph, (0.0, 0.0), 2.0, rot_deg=-3, shadow=True,
            enter={"preset": "drop_in", "at": 0.25, "duration": 0.4}, wiggle={"rot_deg": 0.5, "hz": 0.2},
            exit={"preset": "drop_out", "at": s.L(18.85), "duration": 0.4})
    scan_a, scan_b = s.L(w[27]), s.L(w[27]) + 0.9
    for hgt, op, blur in ((0.012, 1.0, 0.0), (0.07, 0.45, 0.03)):
        s.color(CYAN, ph * photo_aspect, hgt, (0, 0), 1.5, rot_deg=-3, blur=blur,
                enter={"preset": "cut", "at": scan_a}, exit={"preset": "cut", "at": scan_b},
                keyframes=[{"t": scan_a, "offset": [0.025, 0.5], "opacity": op, "ease": "linear"},
                           {"t": scan_b, "offset": [-0.025, -0.52], "opacity": op, "ease": "inOutSine"}])
    s.wave(0.0, -0.80, 1.5, 0.32, 23, CYAN, w[28], exit_at=18.9, z=1.0, seed=5)
    s.row([("VIDEO SA SLAVE", w[33], NAVY, YELLOW)], 0.47, 0.10, exit_at=18.9, cx=-0.36, enter="pop", rot=-5, z=-1.0)
    s.row([("GLASOVNA PORUKA", w[37], NAVY, YELLOW)], -0.50, 0.10, exit_at=18.9, cx=0.30, enter="pop", rot=4, z=-1.0)
    s.row([("VEŠTAČKA", w[23], WHITE), ("INTELIGENCIJA", w[24], WHITE)], 1.22, 0.13, exit_at=15.25)
    s.row([("KOPIRA", w[27], CYAN), ("GLAS", w[28], CYAN)], 0.86, 0.30, exit_at=15.25)
    s.row([("JEDAN", w[32], WHITE), ("KRATAK", w[33], WHITE), ("SNIMAK", w[35], WHITE)], 1.20, 0.17, exit_at=18.95)
    s.row([("JE", w[39], WHITE), ("DOVOLJAN.", w[42], WHITE, RED)], 0.86, 0.26, exit_at=18.95)
    # the number on the screen can be faked too
    s.image("img/P01-telefon-mama.png", 2.3, (0.19, -0.78), -2.0, shadow=True,
            enter={"preset": "slide_from", "dir": "down", "at": s.L(19.05), "duration": 0.5},
            wiggle={"rot_deg": 0.5, "hz": 7.0})
    s.ring(RED, (0.0, -0.1), w[51], size=0.9, z=-1.5)
    s.text("LAŽIRAN BROJ", -0.52, -0.52, 0.15, WHITE, w[51], chip=RED, enter="drop_in", rot=-7, z=-3.0)
    s.row([("I", w[44], WHITE), ("BROJ", w[45], WHITE), ("NA", w[46], WHITE), ("EKRANU", w[47], WHITE)], 1.20, 0.17)
    s.row([("MOŽE", w[48], WHITE), ("DA", w[49], WHITE), ("SE", w[50], WHITE), ("LAŽIRA.", w[51], RED)], 0.88, 0.22)
    s.punch(w[51], zoom=1.04, roll=0.8)

    # ------------------------------------------------------------------ 4. look for pressure, not for a flaw
    s = new("pritisak", 21.8, 33.6, cam_end=(0, 0, -9.3), transition={"type": "dip", "duration": 0.3, "color": "#5A0A12"})
    s.bg("img/B07-rotacija.png")
    s.shape("ellipse", "#2A6BFF", 2.2, 0.9, (0.1, -1.15), 12.0, opacity=0.35, blur=0.2, wiggle={"scale": 0.25, "hz": 2.2})
    for k in range(9):
        s.ring("#FF4A3A", (0, 0.1), 21.9 + 1.25 * k, size=1.0, z=6.0, grow=3.6, dur=1.6, thick=0.02, opacity=0.35)
    kw = dict(pin=False)
    s.row([("ZATO", w[52], YELLOW)], 0.76, 0.20, exit_at=24.66, **kw)
    s.row([("NE", w[54], WHITE), ("TRAŽI", w[55], WHITE)], 0.42, 0.24, exit_at=24.66, **kw)
    s.row([("GREŠKU", w[56], WHITE), ("U", w[57], WHITE), ("GLASU.", w[58], WHITE)], 0.08, 0.24, exit_at=24.66, **kw)
    s.row([("TRAŽI", w[59], WHITE)], 0.92, 0.22, exit_at=30.4, **kw)
    s.row([("PRITISAK.", w[60], WHITE, RED)], 0.55, 0.30, exit_at=30.4, enter="pop", **kw)
    s.ring(RED, (0, 0.62), w[60], size=1.0, z=1.0, grow=2.6)
    for txt, idx, y in ((("HITNO", "JE."), (61, 62), 0.12), (("TREBA", "NOVAC."), (63, 64), -0.16)):
        s.row([(txt[0], w[idx[0]], WHITE), (txt[1], w[idx[1]], WHITE)], y, 0.20, exit_at=30.4, cx=0.0, **kw)
    s.row([("NIKOME", w[67], WHITE), ("NI", w[68], WHITE), ("REČI.", w[69], WHITE)], -0.44, 0.20, exit_at=30.4, cx=0.0, **kw)
    for txt, idx, y, col in (("HITNO.", 70, 0.58, WHITE), ("NOVAC.", 71, 0.04, WHITE), ("TAJNA.", 72, -0.50, YELLOW)):
        s.row([(txt, w[idx], col)], y, 0.50, enter="drop_in", dur=0.2, maxw=1.6, **kw)
        s.ring(RED, (0, y + 0.17), w[idx], size=1.2, z=1.0, grow=2.4, dur=0.6)
        s.punch(w[idx], zoom=1.07, roll=1.4 if idx != 71 else -1.4)

    # ------------------------------------------------------------------ 5. hang up
    s = new("prekid", 33.6, 36.55, cam_end=(0, 0, -9.3))
    s.flat_bg("#060A18")
    s.glow("#1E4FD8", 2.0, (0, -0.5), opacity=0.45, breathe=0.08, hz=0.7)
    s.image("img/P01-telefon-mama.png", 2.4, (0.20, -0.68), -2.0, shadow=True,
            enter={"preset": "slide_from", "dir": "down", "at": 0.0, "duration": 0.45},
            wiggle={"rot_deg": 0.8, "hz": 8.0, "pos": [0.004, 0]},
            exit={"preset": "drop_out", "at": s.L(36.22), "duration": 0.33})
    s.ring(WHITE, (-0.18, -1.04), w[76], size=0.35, z=-3.0, grow=2.6, dur=0.45)
    s.ring(RED, (-0.18, -1.04), w[76] + 0.1, size=0.35, z=-3.0, grow=3.4, dur=0.45)
    s.row([("URADI", w[73], WHITE)], 1.20, 0.17, exit_at=35.9)
    s.row([("DVE", w[74], YELLOW), ("STVARI.", w[75], YELLOW)], 0.86, 0.28, exit_at=35.9)
    s.row([("1", w[76], NAVY, YELLOW), ("PREKINI.", w[76] + 0.05, WHITE)], 0.90, 0.34)
    s.punch(w[76], zoom=1.05, roll=1.0)

    # ------------------------------------------------------------------ 6. silence
    s = new("tisina", 36.55, 39.5, cam_end=(0, 0, -9.7))
    s.flat_bg("#000000")
    s.glow("#3B4A6B", 1.4, (0, 0), z=10.0, opacity=0.25, breathe=0.1, hz=0.4)
    for i in range(21):
        x = -0.8 + 1.6 * i / 20
        s.color(RED, 0.04, 0.12 + 0.3 * abs(((i * 7) % 11) / 11 - 0.4), (round(x, 3), 0), 0.0,
                exit={"preset": "cut", "at": 0.3},
                keyframes=[{"t": 0, "scale": 1.0, "ease": "linear"}, {"t": 0.28, "scale": 0.03, "ease": "outExpo"}])
    s.color(WHITE, 1.7, 0.008, (0, 0), 0.0, enter={"preset": "cut", "at": 0.22},
            keyframes=[{"t": 0.22, "opacity": 0.0, "ease": "linear"}, {"t": 0.5, "opacity": 0.9, "ease": "linear"}])
    dot = s.shape("ellipse", WHITE, 0.035, 0.035, (-0.85, 0), -0.5, enter={"preset": "fade", "at": 0.45, "duration": 0.2},
                  keyframes=[{"t": 0.45, "offset": [0, 0], "ease": "linear"}, {"t": 2.9, "offset": [1.7, 0], "ease": "linear"}])
    s.shape("ellipse", WHITE, 0.16, 0.16, (-0.85, 0), -0.4, blur=0.04, opacity=0.5,
            enter={"preset": "fade", "at": 0.45, "duration": 0.2}, keyframes=list(dot["keyframes"]))
    s.row([("POZIV", 37.05, "#9AA6BD"), ("PREKINUT", 37.25, "#9AA6BD")], -0.30, 0.10, enter="fade", dur=0.4)

    # ------------------------------------------------------------------ 7. the real mother answers
    s = new("prava-mama", 39.5, 43.5, cam_end=(-0.03, 0, -9.0), transition={"type": "crossfade", "duration": 0.7})
    s.bg("img/B04-zalazak.png")
    s.glow("#FFE3A3", 2.0, (0.2, 0.2), opacity=0.3, breathe=0.08, hz=0.3)
    s.image("img/L02-mama.png", 2.6, (-0.12, -0.53), 0.0)
    s.image("img/P01-telefon-mama.png", 1.5, (0.66, -1.08), -2.0, shadow=True,
            enter={"preset": "slide_from", "dir": "down", "at": 0.25, "duration": 0.5})
    s.ring(GREEN, (0.71, -1.33), w[79], size=0.3, z=-3.0, grow=3.0, dur=0.6)
    s.ring(GREEN, (0.71, -1.33), w[79] + 0.25, size=0.3, z=-3.0, grow=3.0, dur=0.6)
    s.row([("2", w[78], NAVY, YELLOW), ("SAM", w[78] + 0.05, NAVY), ("POZOVI", w[79], NAVY)], 1.18, 0.20, exit_at=41.5)
    s.row([("NJEN", w[80], NAVY), ("BROJ.", w[81], NAVY)], 0.84, 0.32, exit_at=41.5)
    s.row([("DOGOVORITE", w[83], NAVY)], 1.18, 0.20)
    s.row([("PORODIČNU", w[84], NAVY), ("ŠIFRU.", w[85], YELLOW, NAVY)], 0.86, 0.24)

    # ------------------------------------------------------------------ 8. the code word
    s = new("sifra", 43.5, 52.6, cam_end=(0.05, 0, -9.3), transition={"type": "crossfade", "duration": 0.5})
    m = 1.10
    s.add({"id": "pozadina", "src": "img/B05-dnevna-soba.png", "z": 30, "pos": [0, 0], "screen_height": round(2 * HY * m, 4),
           "edge": False, "shadow": False})
    s.image("img/L03-muskarac-saputa.png", 1.6, (-0.47, -0.15), 0.0)
    s.image("img/L04-zena-slusa.png", 1.6, (0.47, -0.15), 0.0)
    s.pin(s.image("img/B05-sto-prednji-plan.png", round(2 * HY * m, 4), (0, 0), -0.5))
    s.shape("rounded", NAVY, 0.66, 0.17, (0, 0.50), -1.0, radius=0.5, shadow=True,
            enter={"preset": "pop", "at": s.L(43.95), "duration": 0.3}, exit={"preset": "pop_out", "at": s.L(50.2), "duration": 0.2})
    for i in range(5):
        s.shape("ellipse", YELLOW, 0.055, 0.055, (round(-0.22 + 0.11 * i, 3), 0.50), -1.1,
                enter={"preset": "pop", "at": round(s.L(44.15) + 0.14 * i, 3), "duration": 0.2},
                exit={"preset": "pop_out", "at": s.L(50.2), "duration": 0.2})
    s.row([("REČ", w[86], NAVY), ("KOJU", w[86] + 0.25, NAVY), ("ZNATE", w[88], NAVY)], 1.20, 0.19, exit_at=45.6)
    s.row([("SAMO", w[89], YELLOW, NAVY), ("VI.", w[90], YELLOW, NAVY)], 0.86, 0.28, exit_at=45.6)
    s.row([("ŠIFRA", w[91], NAVY), ("NIJE:", w[92], RED)], 1.24, 0.15, exit_at=50.2)
    for txt, t, y in (("DATUM ROĐENJA", w[93], 1.02), ("IME LJUBIMCA", w[96], 0.82), ("ADRESA", w[99], 0.62)):
        _, F, total = s.row([(txt, t, NAVY)], y, 0.165, exit_at=50.2)
        a = s.L(t) + 0.3
        s.pin(s.color(RED, total + 0.08, 0.022, (0, y + 0.058), -5.0, enter={"preset": "cut", "at": round(a, 3)},
                      exit={"preset": "fade", "at": s.L(50.2), "duration": 0.14},
                      keyframes=[{"t": round(a, 3), "opacity": 0.0, "ease": "linear"},
                                 {"t": round(a + 0.12, 3), "opacity": 1.0, "ease": "linear"}]))
    s.row([("REČ", w[100], NAVY), ("KOJU", w[100] + 0.3, NAVY)], 1.18, 0.20)
    s.row([("NIGDE", w[102], YELLOW, NAVY), ("NE", w[103], NAVY), ("PIŠETE.", w[104], NAVY)], 0.84, 0.25)

    # ------------------------------------------------------------------ 9. if the money is already gone
    s = new("banka", 52.6, 61.9, cam_end=(0, 0, -9.5), transition={"type": "push", "duration": 0.4, "dir": "left"})
    s.flat_bg("#081030")
    s.glow("#2948D8", 2.0, (-0.5, 0.9), opacity=0.45, breathe=0.08, hz=0.3)
    s.glow("#14B8A6", 1.6, (0.6, -1.0), opacity=0.3, breathe=0.1, hz=0.25)
    s.row([("NOVAC", w[107], WHITE), ("JE", w[106], WHITE), ("VEĆ", w[108], WHITE)], 1.18, 0.20, pin=False)
    s.row([("POSLAT?", w[109], WHITE, RED)], 0.80, 0.30, enter="pop", pin=False)
    rows = [("1", "JAVI BANCI.", w[110], w[112] + 0.35, 0.28), ("2", "PRIJAVI POLICIJI.", w[113], w[116] + 0.5, -0.14),
            ("3", "SAČUVAJ PORUKE.", w[117], w[120] + 0.5, -0.56)]
    for num, txt, t, tcheck, y in rows:
        a = s.L(t)
        s.shape("rounded", "#17255C", 1.78, 0.34, (0, y), 1.0, radius=0.3, shadow=True,
                enter={"preset": "slide_from", "dir": "right", "at": a, "duration": 0.4},
                wiggle={"pos": [0, 0.006], "hz": 0.3, "phase": random.random()})
        s.text(num, -0.80, y - 0.06, 0.15, NAVY, t + 0.18, chip=YELLOW, enter="pop", pin=False)
        l, tt, r, b, adv = bbox(txt)
        F = min(0.15, 1.12 / adv)
        s.text(txt, -0.58, y - 0.045, F, WHITE, t + 0.22, enter="fade", dur=0.25, pin=False)
        s.add({"id": s.uid("k"), "art": {"kind": "icon", "name": "check", "color": WHITE, "badge": GREEN, "texture": 0.0,
                                         "jitter": 0.0}, "z": -1.0, "pos": [0.74, y], "screen_height": 0.19,
               "edge": False, "shadow": False, "enter": {"preset": "pop", "at": s.L(tcheck), "duration": 0.3}})

    # ------------------------------------------------------------------ 10. send this to your mother
    s = new("kraj", 61.9, 66.67, cam_end=(0, 0.03, -9.3), transition={"type": "crossfade", "duration": 0.6})
    s.bg("img/B06-pastelno-nebo.png")
    s.glow("#FFD9A0", 0.9, (0.52, -0.46), z=20.0, opacity=0.45, breathe=0.12, hz=0.35)
    s.add({"id": "avion", "art": {"kind": "plane", "seed": 3, "texture": 0.0, "jitter": 0.0}, "z": -1.0, "pos": [-1.3, -1.05],
           "screen_height": 0.34, "edge": False, "shadow": True, "rot_deg": 18,
           "enter": {"preset": "cut", "at": s.L(62.6)},
           "keyframes": [{"t": s.L(62.6), "offset": [0, 0], "ease": "linear"},
                         {"t": s.L(64.3), "offset": [2.7, 0.85], "ease": "inOutSine"}]})
    s.row([("POŠALJI", w[126], NAVY), ("OVO", w[127], NAVY)], 0.98, 0.25)
    s.row([("MAMI.", w[128], YELLOW, NAVY)], 0.46, 0.44, enter="pop", dur=0.35)
    s.row([("I", w[129], NAVY), ("ODMAH", w[130], RED)], 0.08, 0.19)
    s.row([("DOGOVORITE", w[131], NAVY), ("ŠIFRU.", w[132], NAVY)], -0.20, 0.21)
    s.punch(w[128], zoom=1.03, roll=0.0)

    doc = {
        "version": "1.0",
        "output": {"width": 1080, "height": 1920, "fps": 30, "path": "out/lazni-glas-66s-1080x1920.mp4"},
        "audio": {"tracks": [{"id": "vo", "src": "audio/narracija-pauze.wav", "role": "voiceover",
                              "transcript": "audio/narracija-pauze.words.json"}]},
        "style": {"grain": 0.04, "vignette": 0.28, "paper_edge": None, "palette": "night", "background": "#000000"},
        "scenes": [sc.build() for sc in scenes],
    }
    (ROOT / "scenario.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("scenes", len(scenes), "layers", sum(len(sc.layers) for sc in scenes))


if __name__ == "__main__":
    main()
