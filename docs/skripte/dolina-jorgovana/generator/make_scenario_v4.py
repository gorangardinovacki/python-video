"""Builds dolina-jorgovana/scenario.json (720x1280), version 4.

Scene cuts are at sentence ends in the narration (audio/narracija.words.json), or at a comma inside a sentence
longer than ~6 s, so no scene is longer than about 6 s. Sentences shorter than 3 s keep their own scene.
Adjacent scenes always differ in both character and background (production rule VARIETY_ADJACENT).
Characters and backgrounds are shown without the paper edge and shadow (a white frame around the cut-outs).
"""
import json
from pathlib import Path

ROOT = Path("C:/Users/Goran/Documents/AI Video Python/dolina-jorgovana")

CH = {
    "J01": "J01-jelena-ispravljene-sake.png", "J02": "J02-jelena-blagi-osmeh.png",
    "J03": "J03-jelena-zamisljena.png", "J04": "J04-jelena-odlucna.png",
    "J05": "J05-jelena-zabrinuta.png", "J06": "J06-jelena-dobrodoslica.png",
    "J07": "J07-jelena-zrela-vladarka.png", "J08": "J08-jelena-ktitorka.png",
    "J09": "J09-jelena-stara-smirena.png", "U01": "U01-uros-osnovni-portret.png",
    "U03": "U03-uros-zamisljen.png", "U04": "U04-uros-objasnjava.png",
    "DR01": "DR01-stefan-dragutin.png", "MI01": "MI01-stefan-milutin.png",
}
BG = {
    "P01": "P01-jorgovani-uvod.png", "P02": "P02-ibarska-dolina-prolece.png",
    "P03": "P03-put-dolazak-neveste.png", "P04": "P04-zapadnoevropski-dvor.png",
    "P05": "P05-srpska-dvorska-dvorana.png", "P06": "P06-planinski-put.png",
    "P07": "P07-ibar-mladi-jorgovani.png", "P08": "P08-vrt-secanje-na-dom.png",
    "P09": "P09-dolina-u-cvatu.png", "P10": "P10-dvorana-sinovi-kraljevi.png",
    "P11": "P11-zeta-primorski-dvor.png", "P12": "P12-manastir-gradac.png",
    "P13": "P13-gradac-drugi-ugao.png", "P14": "P14-knjiga-zitije.png",
    "P15": "P15-jorgovani-predvece.png", "P16": "P16-jorgovani-zavrsni-kadar.png",
}

# (scene id, end in narration seconds, character or None, background, caption or None, pan)
# pan: (start, end) of the background offset in screen units (positive = right). Total travel is at most 0.5,
# so the pan stays slow and gentle; it does not try to show the whole picture.
SCENES = [
    ("uvod", 2.9, "J01", "P01", "Dolina jorgovana\nJelene Anžujske", (-0.2, 0.1)),
    ("kralj-sadi", 6.8, "U04", "P02", "Jedan kralj. Čitava dolina.", (-0.5, 0.1)),
    ("ime", 12.8, "J03", "P03", "Jelena Anžujska", (0.3, 0.0)),
    ("rodjena", 18.4, "J02", "P04", "Po nekim izvorima: Francuska", (-0.15, 0.15)),
    ("kraljica", 24.0, "U01", "P05", "Kralj Stefan Uroš I", (0.2, -0.2)),
    ("daleko", 27.2, "J05", "P06", "Daleko od doma", (-0.4, 0.2)),
    ("predanje", 32.2, "U03", "P07", "Prema predanju", (-0.4, 0.4)),
    ("miris", 36.8, "J06", "P08", "Miris doma", (-0.2, 0.2)),
    ("dolina", 40.0, None, "P09", "Dolina jorgovana", (0.5, -0.2)),
    ("sin-dragutin", 43.5, "DR01", "P10", "Dvojica sinova su kraljevi", (-0.15, 0.15)),
    ("sin-milutin", 46.5, "MI01", "P05", "Stefan Dragutin · Stefan Milutin", (0.2, -0.1)),
    ("nestala", 49.6, "J04", "P02", "Jelena nije nestala", (0.3, -0.1)),
    ("zeta", 52.6, "J07", "P11", "Zeta i Travunija", (-0.4, 0.2)),
    ("gradac", 56.0, "J08", "P12", "Manastir Gradac · ktitorka", (-0.2, 0.1)),
    ("svetica", 60.2, "J09", "P13", "Sveta Jelena Srpska", (0.25, -0.1)),
    ("zitije", 63.1, None, "P14", "Žitije", (0.0, -0.1)),
    ("procvetaju", 67.6, None, "P15", "Kada jorgovani procvetaju", (-0.4, 0.2)),
    ("prica", 72.0, "J02", "P02", "Priča koja traje vekovima", (0.2, -0.2)),
    ("lepota", 75.6, "J01", "P08", "Lepota koja ostaje", (-0.2, 0.0)),
    ("zaprati", 80.1, "J06", "P16", "Ako želiš da vidiš još ovakvih videa,\nzaprati nas!", (-0.3, 0.0)),
]

TEXT_FONT = "assets/fonts/Roboto.ttf"
CROSSFADE = 1.2  # seconds; long and soft, so cuts do not feel abrupt
FIGURE_H = 3.4   # screen units; the figure is 2:3, so it is wider than the frame and its sides leave the frame
FIGURE_Y = -0.15  # centre: top ~1.55, bottom ~-1.85 (outside the frame)
# Only the opening title and the closing call to action are on screen; the other captions stay removed.
TEXT_SCENES = {"uvod", "zaprati"}


def caption_layer(text: str, title: bool) -> dict:
    style = {"content": text, "font": TEXT_FONT, "color": "#F7F3EA", "label": {"color": "#6B1E2E"}}
    if title:
        return {"id": "naslov", "text": style, "z": -1, "screen_height": 0.42, "pos": [0, 1.2]}
    return {"id": "natpis", "text": style, "z": -1, "screen_height": 0.2, "pos": [0, -1.36]}


scenes = []
for i, (sid, end, ch, bg, text, pan) in enumerate(SCENES):
    background = {"id": "pozadina", "src": f"img/{BG[bg]}", "z": 30, "fit": "cover", "edge": False,
                  "keyframes": [{"t": 0, "offset": [pan[0], 0]}, {"t": "scene.end", "offset": [pan[1], 0]}]}
    layers = [background]
    if ch:
        title = sid == "uvod"
        # Figures are cut at the waist in the source. Sized so the crown top sits at y~1.55 and the cut bottom
        # edge falls below the frame (y -1.78): the cut never shows inside the frame.
        layers.append({"id": "lik", "src": f"img/{CH[ch]}", "z": 0,
                       "screen_height": FIGURE_H, "pos": [0, FIGURE_Y],
                       "edge": False, "shadow": False})
    if sid in TEXT_SCENES:
        layers.append(caption_layer(text, title=False))  # title sits at the bottom, clear of the crown
    scene = {
        "id": sid,
        "end": round(end, 2),
        "camera": {"dof": {"aperture": 0},
                   "keyframes": [{"t": 0, "pos": [0, 0, -10]},
                                 {"t": "scene.end", "pos": [0.04, 0.02, -8.9]}]},
        "layers": layers,
    }
    if i > 0:
        scene["transition_in"] = {"type": "crossfade", "duration": CROSSFADE}
    scenes.append(scene)

scenario = {
    "output": {"width": 720, "height": 1280, "fps": 30, "path": "out/dolina-jorgovana-720x1280.mp4"},
    "audio": {"tracks": [
        {"id": "vo", "src": "audio/narracija.wav", "role": "voiceover",
         "transcript": "audio/narracija.words.json"},
        {"id": "muzika", "src": "audio/muzika-tiha.wav", "role": "music", "gain_db": -16,
         "fade_in": 0.6, "fade_out": 1.5, "duck": {"under": "vo", "amount_db": -10}},
    ]},
    "style": {"grain": 0.03},
    "scenes": scenes,
}
(ROOT / "scenario.json").write_text(json.dumps(scenario, ensure_ascii=False, indent=2), encoding="utf-8")
print("scenes:", len(scenes), "last end:", SCENES[-1][1])
