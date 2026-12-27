"""Builds scenario.json for "Koliko predaka" (about 106 s, 1080x1920).

The captions are the approved narration (naracija.txt). Their times come from the word timings of
audio/v2.words.json, aligned to the text; words after the 2.5 s silence at 92.9 s are moved by 2.5 s.
Every caption token is checked against the narration, so a wrong word or index stops the build.

Run from this folder, after elementi.py:
    ../../.venv/Scripts/python.exe -X utf8 film.py
"""
import difflib
import json
import pathlib
import re
import wave

from PIL import ImageFont

ROOT = pathlib.Path(__file__).parent
FONT = "assets/fonts/Roboto-Black.ttf"
M = 400
PIL_FONT = ImageFont.truetype(str(ROOT / FONT), M)
D = 10.0
HY = 1920 / 1080
SILENCE_AT, SILENCE_LEN = 92.9, 2.5
WHITE, YELLOW, RED, NAVY, CYAN, OCHRE = "#FFFFFF", "#FFD21F", "#FF3B30", "#101B3A", "#39D0FF", "#D9A23A"
LIGHT_SHADOW = {"opacity": 0.65, "offset": 0.012, "softness": 0.02, "distance": 0.05}
EASE = "inOutSine"
DRIFT = {"amp": 0.006, "hz": 0.25}
# caption styles: text colour, chip colour
STYLES = {"": (WHITE, None), "y": (YELLOW, None), "r": (WHITE, RED), "Y": (NAVY, YELLOW), "c": (NAVY, CYAN)}
SEEDS = {}


def bbox(text):
    l, t, r, b = PIL_FONT.getbbox(text, anchor="ls")
    return l / M, t / M, r / M, b / M, PIL_FONT.getlength(text) / M


def key(text):
    return re.sub(r"[\W_]", "", text.lower())


# ---------------------------------------------------------------- narration timing

def narration_times():
    nar = (ROOT / "naracija.txt").read_text(encoding="utf-8").split()
    wh = json.loads((ROOT / "audio/v2.words.json").read_text(encoding="utf-8"))
    a, b = [key(w) for w in nar], [key(x["word"]) for x in wh]
    st = [0.0] * len(nar)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            for k in range(i2 - i1):
                st[i1 + k] = wh[j1 + k]["start"]
        elif j2 > j1:  # the recogniser wrote a different number of words: share the span evenly
            s0, e0, n = wh[j1]["start"], wh[j2 - 1]["end"], i2 - i1
            for k in range(n):
                st[i1 + k] = s0 + (e0 - s0) * k / n
        else:
            for k in range(i1, i2):
                st[k] = wh[min(j1, len(wh) - 1)]["start"]
    return nar, [round(s + (SILENCE_LEN if s >= SILENCE_AT else 0.0), 3) for s in st]


def audio_length(path):
    with wave.open(str(path)) as w:
        return w.getnframes() / w.getframerate()


# ---------------------------------------------------------------- scene builder (same model as lazni-glas)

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
        """items: (word, time, colour[, chip colour]). Words sit on one baseline, centred on cx."""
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
                          wiggle={"scale": breathe, "hz": hz, "phase": (len(self.layers) * 0.37) % 1})

    def ring(self, color, pos, at, size=0.5, grow=3.2, dur=0.9, z=-1.0, thick=0.035, opacity=0.85):
        a = self.L(at)
        return self.shape("ring", color, size, size, pos, z, radius=thick, keyframes=[
            {"t": a, "scale": 0.4, "opacity": opacity, "ease": "linear"},
            {"t": round(a + dur, 3), "scale": grow, "opacity": 0.0, "ease": "outCubic"}],
            enter={"preset": "cut", "at": a}, exit={"preset": "cut", "at": round(a + dur, 3)})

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
        out = {"id": self.id, "end": round(self.end, 3), "camera": cam, "layers": self.layers}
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


# ---------------------------------------------------------------- captions

def parse(tok):
    """'TEXT|n#style': n narration words are consumed by the token (default 1)."""
    style = ""
    if "#" in tok:
        tok, style = tok.rsplit("#", 1)
    n = 1
    if "|" in tok:
        tok, count = tok.rsplit("|", 1)
        n = int(count)
    return tok, style, n


def stripe(s, y, rot, color, at, end, dx=0.35, w=2.8, h=0.06):
    """A thin tilted bar that slides across while the caption is on screen."""
    return s.color(color, w, h, (0, y), -2.4, rot_deg=rot,
                   enter={"preset": "fade", "at": s.L(at), "duration": 0.3},
                   exit={"preset": "fade", "at": s.L(end), "duration": 0.2},
                   keyframes=[{"t": s.L(at), "offset": [-dx, 0], "ease": "linear"},
                              {"t": s.L(end), "offset": [dx, 0], "ease": "linear"}])


def fade_keys(s, at, dur=1.2):
    """Opacity keys: invisible until `at`, fully visible `dur` seconds later."""
    keys = [{"t": 0, "opacity": 0.0, "ease": "linear"}]
    if s.L(at) > 0:
        keys.append({"t": s.L(at), "opacity": 0.0, "ease": "linear"})
    keys.append({"t": s.L(at + dur), "opacity": 1.0, "ease": "linear"})
    return keys


def counter(s, value, at, y, F, exit_at):
    """A number on the ochre oval (the approved counter look); the words beside it are normal captions."""
    adv = bbox(value)[4]
    oval = {"id": s.uid("o"), "src": "img/oval.png", "z": -3.6, "pos": [0, y],
            "screen_width": round(adv * F + 0.5 * F, 4), "edge": False, "shadow": False,
            "enter": {"preset": "pop", "at": s.L(at), "duration": 0.3},
            "exit": {"preset": "fade", "at": s.L(exit_at), "duration": 0.14}}
    s.pin(oval)
    s.add(oval)
    s.text(value, -adv * F / 2, y - 0.355 * F, F, NAVY, at, exit_at=exit_at, enter="pop", dur=0.3, z=-4)
    s.ring(YELLOW, (0, y), at, size=0.9, grow=2.6, dur=0.9, z=-2.5)
    s.punch(at, zoom=1.05, roll=0.8)


def phrases(s, items, T, nar, end, yc=0.35):
    """Each phrase is shown from its first word until the next phrase begins. Words appear when spoken."""
    for k, ph in enumerate(items):
        # the old phrase is gone (fade 0.14 s) before the next one starts: no overlapping captions
        stop = T[items[k + 1]["idx"]] - 0.16 if k + 1 < len(items) else end
        cur = ph["idx"] + ph.get("counter", {}).get("skip", 0)  # words that the counter itself says
        F0 = ph.get("F", 0.26)
        lines = [ln if isinstance(ln, tuple) else (ln, F0) for ln in ph["lines"]]
        heights = [F * 1.12 + 0.06 for _, F in lines]
        y = ph.get("yc", yc) + sum(heights) / 2
        for (toks, F), h in zip(lines, heights):
            row_items, chip = [], False
            for tok in toks:
                text, style, n = parse(tok)
                if not re.search(r"\d", text):
                    want, got = key("".join(nar[cur:cur + n])), key(text)
                    if want != got:
                        raise SystemExit(f"caption {text!r} does not match narration word {cur} "
                                         f"{' '.join(nar[cur:cur + n])!r}")
                color, bg = STYLES[style]
                chip = chip or bg is not None
                row_items.append((text, T[cur], color, bg) if bg else (text, T[cur], color))
                cur += n
            s.row(row_items, y - h / 2 - 0.355 * F, F, exit_at=stop, enter="pop" if chip else "drop_in")
            y -= h
        if "counter" in ph:
            c = ph["counter"]
            counter(s, c["v"], T[c["idx"]], c["y"], c["F"], stop)
        if k + 1 < len(items):
            assert cur == items[k + 1]["idx"], f"phrase at word {ph['idx']} ends at {cur}, next starts at " \
                                               f"{items[k + 1]['idx']}"


# Caption data: word index into naracija.txt, lines of tokens (see parse()).
HOOK = [
    {"idx": 0, "lines": [["DA", "BI", "TI", "POSTOJAO,"]], "F": 0.26},
    {"idx": 4, "lines": [["MORALI", "SU", "DA"], (["PREŽIVE#y"], 0.40)]},
    {"idx": 8, "lines": [["SVI", "TVOJI", "PRECI.#r"]], "F": 0.30},
    {"idx": 11, "lines": [(["NE", "NEKI.#y"], 0.46)]},
    {"idx": 13, "lines": [(["SVI.#y"], 0.80)]},
]
STABLO = [
    {"idx": 14, "lines": [["KOLIKO", "IH", "JE", "BILO?"]], "F": 0.24},
    {"idx": 18, "lines": [["TVOJI", "RODITELJI:"]], "F": 0.24},
    {"idx": 20, "yc": -0.25, "counter": {"v": "2", "idx": 20, "y": 0.72, "F": 0.9},
     "lines": [["DVOJE.#y"]], "F": 0.30},
    {"idx": 21, "lines": [["NJIHOVI", "RODITELJI:"]], "F": 0.24},
    {"idx": 23, "yc": -0.25, "counter": {"v": "4", "idx": 23, "y": 0.72, "F": 0.9},
     "lines": [["ČETVORO.#y"]], "F": 0.30},
    {"idx": 24, "lines": [["PRE", "DESET", "GENERACIJA:"]], "F": 0.24},
    {"idx": 27, "yc": -0.25, "counter": {"v": "1024", "idx": 27, "y": 0.72, "F": 0.5},
     "lines": [["HILJADU", "DVADESET", "ČETIRI."]], "F": 0.26},
]
DNA = [
    {"idx": 30, "lines": [["ALI", "TI", "NE", "NOSIŠ"], ["DNK#y", "SVIH", "NJIH."]], "F": 0.26},
    {"idx": 37, "lines": [["GENI", "SE", "NASLEĐUJU"], ["NASUMIČNO,"], ["U", "PROSEKU", "PO", "POLA#y"],
                          ["OD", "SVAKOG", "RODITELJA."]], "F": 0.22},
    {"idx": 48, "yc": -0.2, "counter": {"v": "7–8", "idx": 49, "y": 0.78, "F": 0.6},
     "lines": [["POSLE", "SEDAM,", "OSAM"], ["GENERACIJA,"]], "F": 0.24},
    {"idx": 52, "lines": [["MOŽE", "DA", "SE", "DESI", "DA"], ["OD", "NEKOG", "PRETKA"],
                          ["NEMAŠ", "NIJEDAN#r", "DEO", "DNK."]], "F": 0.26},
]
MREZA = [
    {"idx": 64, "lines": [["PRE", "TRIDESET", "GENERACIJA:"]], "F": 0.26},
    {"idx": 67, "lines": [["VIŠE", "OD", "MILIJARDU#Y"], ["MESTA", "ZA", "PRETKE."]], "F": 0.32},
]
LJUDI = [
    {"idx": 73, "lines": [["A", "TADA", "JE", "NA"], ["CELOJ", "PLANETI"]], "F": 0.24},
    {"idx": 79, "lines": [["ŽIVELO", "OKO"]], "F": 0.26},
    {"idx": 81, "yc": -0.2, "counter": {"v": "400", "idx": 81, "skip": 1, "y": 0.66, "F": 0.9},
     "lines": [["STOTINE", "MILIONA#y", "LJUDI."]], "F": 0.28},
]
NITI = [
    {"idx": 85, "lines": [["ZNAČI,", "MNOGI", "SU", "SE"], ["U", "DRVETU", "PONOVILI.#y"]], "F": 0.26},
]
MITO = [
    {"idx": 92, "lines": [["SVI", "ŽIVI", "LJUDI", "NOSE"]], "F": 0.26},
    {"idx": 96, "lines": [["MITOHONDRIJSKU#r", "DNK,"]], "F": 0.30},
    {"idx": 98, "lines": [["KOJA", "SE", "PRENOSI"], ["SAMO", "SA", "MAJKE.#y"]], "F": 0.26},
    {"idx": 104, "lines": [["TA", "LINIJA", "VODI", "DO"], ["JEDNE", "ŽENE"]], "F": 0.26},
    {"idx": 110, "lines": [["KOJA", "JE", "VEROVATNO", "ŽIVELA"]], "F": 0.24},
    {"idx": 114, "lines": [["PRE", "100 000|1#y", "DO"], ["200 000|3#y", "GODINA."]], "F": 0.26},
]
ADAM = [
    {"idx": 121, "lines": [["SLIČNO", "TOME,", "SVI", "MUŠKARCI"]], "F": 0.24},
    {"idx": 125, "lines": [["NOSE", "Y-HROMOZOM#c"], ["KOJI", "VODI", "DO", "JEDNOG", "MUŠKARCA."]], "F": 0.24},
    {"idx": 132, "lines": [["POPULARNO", "IH", "ZOVU"], (["ADAM#c", "I", "EVA#r"], 0.40)], "F": 0.26},
    {"idx": 138, "lines": [["IAKO", "NISU", "BILI", "JEDINI"], ["LJUDI", "TOG", "DOBA."]], "F": 0.24},
]
PREZIME = [
    {"idx": 145, "lines": [["PRE", "NEKIH", "DVESTA#y", "GODINA,"], ["U", "MNOGIM", "KRAJEVIMA"], ["BALKANA,"]],
     "F": 0.24},
    {"idx": 153, "lines": [["LJUDI", "NISU", "IMALI", "STALNO"], (["PREZIME.#r"], 0.34)], "F": 0.26},
    {"idx": 158, "lines": [["AKO", "SI", "PITAO", "NEKOG"], ["PRETKA", "ZA", "PREZIME,"]], "F": 0.24},
    {"idx": 165, "lines": [["MOGAO", "JE", "DA", "TI", "KAŽE"], ["IME OCA,|2#Y", "ZANIMANJE#c"], ["ILI", "NADIMAK."]],
     "F": 0.24},
]
SVECE = [
    {"idx": 175, "lines": [["ALI", "SVAKI", "OD", "NJIH"], ["MORAO", "JE", "DA", "PREŽIVI#y"]], "F": 0.24},
    {"idx": 183, "lines": [["BOLEST#r"], ["RAT#r"], ["GLAD#r"], ["I", "ZIMU.#r"]], "F": 0.30},
    {"idx": 188, "lines": [["I", "DA", "NEKOGA", "ZAVOLI.#y"]], "F": 0.30},
    {"idx": 192, "lines": [["NIJEDAN", "NIJE", "ZNAO"], ["ZA", "TEBE.#y"]], "F": 0.26},
    {"idx": 197, "lines": [["SVAKI", "JE", "SAMO"], ["HTEO", "DA", "ŽIVI.#y"]], "F": 0.26},
]
CTA = [
    {"idx": 203, "lines": [(["A", "TI#y", "SI"], 0.42), (["TU."], 0.60)]},
    {"idx": 207, "lines": [["POKRENI", "TEMU", "SA", "SVOJOM"], ["PORODICOM,#y"]], "F": 0.24},
    {"idx": 212, "lines": [["ALI", "I", "PRIJATELJIMA!#r"]], "F": 0.26},
    {"idx": 215, "lines": [["TO", "JE", "UVEK"], ["ZANIMLJIVA#y", "TEMA."]], "F": 0.26},
    {"idx": 220, "lines": [["AKO", "ŽELIŠ", "JOŠ"], ["OVAKVIH", "VIDEA,"]], "F": 0.26},
    {"idx": 225, "lines": [(["ZAPRATI#Y", "NAS.#Y"], 0.50)]},
]


# ---------------------------------------------------------------- the film

def main():
    nar, T = narration_times()
    length = audio_length(ROOT / "audio/mix-48k.wav")
    assert abs(length - (T[-1] + 0.5)) < 4, "the audio does not match the narration"
    start = lambda idx: round(T[idx] - 0.05, 3)
    scenes = []

    def new(sid, a, b, **kw):
        SEEDS[sid] = len(scenes) + 1
        sc = Scene(sid, a, b, **kw)
        scenes.append(sc)
        return sc

    # 1. hook: hatched red paper, the first claim, then the punch word
    s = new("hook", 0.0, start(14), cam_end=(0, 0, -9.0), drift=DRIFT)
    s.bg("img/srafura.png")
    s.color("#000000", 4.0, 7.0, (0, 0), -2.0, opacity=0.15)
    s.glow("#FF3B30", 2.4, (0, 0.2), opacity=0.35)
    stripe(s, 1.3, -7, YELLOW, 0.0, s.end)
    stripe(s, -0.7, 4, WHITE, 2.0, s.end)
    phrases(s, HOOK, T, nar, s.end)
    s.ring(YELLOW, (0, 0.3), T[13], size=1.0, grow=3.2, dur=1.0)
    s.punch(T[13], zoom=1.06, roll=1.4)

    # 2. the tree: the counters 2, 4, 1024
    s = new("stablo", start(14), start(30), cam_end=(0, -0.02, -9.1),
            transition={"type": "push", "duration": 0.4, "dir": "left"}, drift=DRIFT)
    s.bg("img/k1-drvo.png")
    s.color("#000000", 4.0, 7.0, (0, 0), -2.0, opacity=0.35)
    s.glow("#FFD21F", 2.0, (0, 0.3), opacity=0.25)
    phrases(s, STABLO, T, nar, s.end)

    # 3. DNA: the helix turns while the inheritance is explained
    s = new("dna", start(30), start(64), cam_end=(0, 0, -9.3),
            transition={"type": "crossfade", "duration": 0.5}, drift=DRIFT)
    s.flat_bg("#0B0F22")
    s.glow(CYAN, 2.2, (-0.6, 0.5), opacity=0.30)
    s.glow(RED, 2.0, (0.6, -0.6), opacity=0.25)
    dur = s.end - s.start
    s.image("img/dna.png", 3.56, (0, 0), -0.6, keyframes=[
        {"t": 0, "offset": [0, -0.04], "ease": EASE},
        {"t": round(dur / 2, 3), "offset": [0, 0.04], "ease": EASE},
        {"t": "scene.end", "offset": [0, -0.04], "ease": EASE}])
    phrases(s, DNA, T, nar, s.end)
    s.ring(RED, (0, -0.15), T[49], size=0.9, grow=2.6, dur=0.9)
    s.punch(T[49], zoom=1.05, roll=0.8)

    # 4. the grid: more than a billion places for ancestors
    s = new("mreza", start(64), start(73), cam_end=(0, 0, -9.2),
            transition={"type": "dip", "duration": 0.35, "color": "#000000"}, drift=DRIFT)
    s.flat_bg("#120508")
    s.glow("#5C0F16", 2.2, (0, 0.2), opacity=0.5)  # dark red behind the dots: the yellow text needs contrast
    s.image("img/mreza.png", 3.56, (0, 0), -0.5, keyframes=fade_keys(s, T[64], 1.0))
    stripe(s, -0.85, -5, RED, T[69], s.end)
    phrases(s, MREZA, T, nar, s.end)
    s.ring(WHITE, (0, 0.5), T[72], size=0.8, grow=3.0, dur=1.0)

    # 5. the crowd: about 400 million people
    s = new("ljudi", start(73), start(85), cam_end=(0.02, 0, -9.2),
            transition={"type": "push", "duration": 0.4, "dir": "left"}, drift=DRIFT)
    s.bg("img/ljudi-odozgo.png")
    s.color(NAVY, 4.0, 7.0, (0, 0), -2.0, opacity=0.5)
    phrases(s, LJUDI, T, nar, s.end)
    s.ring(YELLOW, (0, 0.66), T[81], size=0.9, grow=3.0, dur=1.0)

    # 6. the same person in two branches of the tree
    s = new("niti-ponovili", start(85), start(92), cam_end=(0, 0, -9.3),
            transition={"type": "crossfade", "duration": 0.5}, drift=DRIFT)
    s.flat_bg("#0A1224")
    s.image("img/niti-plave.png", 3.56, (0, 0), -0.5, keyframes=fade_keys(s, T[85], 1.2))
    phrases(s, NITI, T, nar, s.end)
    s.ring(CYAN, (0, 0.815), T[91], size=0.9, grow=3.0, dur=0.9)

    # 7. the mother line: mitochondrial DNA
    s = new("mito", start(92), start(121), cam_end=(0, 0, -9.0),
            transition={"type": "push", "duration": 0.4, "dir": "left"}, drift=DRIFT)
    s.flat_bg("#1A0508")
    s.image("img/niti-crvene.png", 3.56, (0, 0), -0.5, keyframes=fade_keys(s, T[92], 1.2))
    phrases(s, MITO, T, nar, s.end)
    s.ring(RED, (0, 0.815), T[96], size=0.9, grow=3.0, dur=0.9)
    s.punch(T[96], zoom=1.05, roll=0.8)

    # 8. the father line, and Adam and Eva
    s = new("adam", start(121), start(145), cam_end=(0, 0, -9.3),
            transition={"type": "crossfade", "duration": 0.5}, drift=DRIFT)
    s.flat_bg("#0A1224")
    s.image("img/niti-plave.png", 3.56, (0, 0), -0.5, keyframes=fade_keys(s, T[125], 1.2))
    phrases(s, ADAM, T, nar, s.end)
    s.ring(CYAN, (0, 0.815), T[135], size=0.9, grow=3.0, dur=0.9)
    s.ring(RED, (0, 0.815), T[137], size=0.9, grow=3.0, dur=0.9)

    # 9. the register: surnames only from the 19th century
    s = new("prezime", start(145), start(175), cam_end=(-0.02, 0, -9.2),
            transition={"type": "dip", "duration": 0.35, "color": "#000000"}, drift=DRIFT)
    s.bg("img/register-prezime.png")
    s.color("#000000", 4.0, 7.0, (0, 0), -2.0, opacity=0.45)
    stripe(s, -0.25, -6, RED, T[157], s.end, dx=0.3)
    phrases(s, PREZIME, T, nar, s.end)
    s.ring(RED, (0, 0.2), T[157], size=0.9, grow=2.6, dur=0.9)

    # 10. the candles go out, one word for each danger
    s = new("svece", start(175), SILENCE_AT, cam_end=(0, 0, -9.1),
            transition={"type": "crossfade", "duration": 0.5}, drift=DRIFT)
    s.bg("img/k2-plamenovi.png")
    s.color("#000000", 4.0, 7.0, (0, 0), -2.0,
            keyframes=[{"t": 0, "opacity": 0.0, "ease": "linear"},
                       {"t": "scene.end", "opacity": 0.85, "ease": "linear"}])
    phrases(s, SVECE, T, nar, s.end)
    for idx in (183, 184, 185, 187):
        s.ring(RED, (0, 0.2), T[idx], size=0.7, grow=2.2, dur=0.7)

    # 11. the silence after "živi": a single flame lights up slowly
    s = new("tisina", SILENCE_AT, start(203), cam_end=(0, 0, -9.5),
            transition={"type": "dip", "duration": 0.3, "color": "#000000"}, drift=None)
    s.flat_bg("#000000")
    s.glow("#FFB347", 0.9, (0, -0.1), z=10.0, opacity=0.35, blur=0.3, breathe=0.15, hz=0.4)
    s.shape("ellipse", "#FFE2A8", 0.05, 0.05, (0, -0.1), -1.0, opacity=0.9,
            keyframes=[{"t": 0, "opacity": 0.0, "ease": "linear"},
                       {"t": "scene.end", "opacity": 0.9, "ease": "linear"}])

    # 12. "a ti si tu" and the call to action
    s = new("cta", start(203), length, cam_end=(0, 0.03, -9.3),
            transition={"type": "crossfade", "duration": 0.4}, drift=DRIFT)
    s.flat_bg("#0B1640")
    s.glow(RED, 2.0, (0.6, -0.4), opacity=0.25)
    s.glow(CYAN, 1.8, (-0.6, 0.9), opacity=0.2)
    # bars sit above and below the text block, never across yellow words
    stripe(s, 1.35, -6, YELLOW, T[203], s.end)
    stripe(s, -1.1, 5, RED, T[207], s.end)
    phrases(s, CTA, T, nar, s.end)
    s.ring(WHITE, (0, 0.5), T[204], size=1.0, grow=3.2, dur=1.0)
    s.punch(T[204], zoom=1.06, roll=1.2)
    s.ring(WHITE, (0, 0.35), T[225], size=1.0, grow=3.0, dur=0.9)
    s.punch(T[225], zoom=1.05, roll=0.8)

    doc = {
        "version": "1.0",
        "output": {"width": 1080, "height": 1920, "fps": 30, "path": "out/koliko-predaka-1080x1920.mp4"},
        "audio": {"tracks": [{"id": "vo", "src": "audio/mix-48k.wav", "role": "voiceover"}]},
        "style": {"grain": 0.04, "vignette": 0.28, "paper_edge": None, "palette": "night", "background": "#000000"},
        "scenes": [sc.build() for sc in scenes],
    }
    (ROOT / "scenario.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("scenes", len(scenes), "layers", sum(len(sc.layers) for sc in scenes), "length", length)


if __name__ == "__main__":
    main()
