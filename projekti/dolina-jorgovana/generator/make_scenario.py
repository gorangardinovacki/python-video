"""Builds dolina-jorgovana/scenario.json (720x1280) from one table of scenes.

Scene ends are the pauses in audio/narracija.words.json (see the transcript), in seconds of the narration.
Adjacent scenes always differ in both character and background (production rule VARIETY_ADJACENT)."""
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

# (scene id, end in narration seconds, character or None, background, on-screen caption or None)
SCENES = [
    ("uvod", 2.9, "J01", "P01", "Dolina jorgovana\nJelene Anžujske"),
    ("kralj-sadi", 10.7, "U04", "P02", "Jedan kralj. Čitava dolina."),
    ("ime", 13.6, "J03", "P03", "Jelena Anžujska"),
    ("rodjena", 18.0, "J02", "P04", "Po nekim izvorima: Francuska"),
    ("kraljica", 24.6, "U01", "P05", "Kralj Stefan Uroš I"),
    ("daleko", 27.9, "J05", "P06", "Daleko od doma"),
    ("predanje", 33.2, "U03", "P07", "Prema predanju"),
    ("miris", 37.2, "J06", "P08", "Miris doma"),
    ("dolina", 40.6, None, "P09", "Dolina jorgovana"),
    ("sin-dragutin", 43.6, "DR01", "P10", "Dvojica sinova su kraljevi"),
    ("sin-milutin", 46.6, "MI01", "P05", "Stefan Dragutin · Stefan Milutin"),
    ("nestala", 49.9, "J04", "P02", "Jelena nije nestala"),
    ("zeta", 52.9, "J07", "P11", "Zeta i Travunija"),
    ("gradac", 56.0, "J08", "P12", "Manastir Gradac · ktitorka"),
    ("svetica", 59.6, "J09", "P13", "Sveta Jelena Srpska"),
    ("zitije", 63.1, None, "P14", "Žitije"),
    ("procvetaju", 67.6, None, "P15", "Kada jorgovani procvetaju"),
    ("prica", 75.6, "J02", "P02", "Priča koja traje vekovima"),
    ("zaprati", 80.1, "J06", "P16", "Zapratite nas!"),
]

TEXT_FONT = "assets/fonts/Roboto.ttf"

# Background pan per scene, in screen units (positive = the picture moves right). Only the background moves;
# the characters and captions stay put. Each pan follows the story of its scene, not a fixed sweep.
PAN = {
    "uvod": [(0, -0.9), ("scene.end", -0.2)],                 # the lilacs open slowly from the left
    "kralj-sadi": [(0, -1.3), ("scene.end", 0.4)],            # the king shows the valley
    "ime": [(0, 0.8), ("scene.end", -0.6)],                   # the road is followed
    "rodjena": [(0, -0.4), ("50%", 0.4), ("scene.end", -0.2)],  # 'po nekim izvorima': a hesitant sway
    "kraljica": [(0, 0.6), ("scene.end", -0.5)],              # slow move across the hall
    "daleko": [(0, -1.2), ("scene.end", 1.0)],                # the path climbs away from home
    "predanje": [(0, -1.4), ("scene.end", 1.4)],              # along the Ibar
    "miris": [(0, -0.3), ("scene.end", 0.5)],                 # close, scented, gentle
    "dolina": [(0, 1.3), ("scene.end", -1.3)],                # the whole valley turns into view
    "sin-dragutin": [(0, -0.3), ("scene.end", 0.3)],
    "sin-milutin": [(0, 0.5), ("scene.end", -0.5)],
    "nestala": [(0, 0.7), ("scene.end", -0.7)],
    "zeta": [(0, -1.0), ("scene.end", 1.0)],                  # along the coast
    "gradac": [(0, -0.4), ("scene.end", 0.4)],
    "svetica": [(0, 0.6), ("scene.end", -0.6)],
    "zitije": [(0, 0.0), ("scene.end", -0.2)],                # a pause on the book
    "procvetaju": [(0, -1.2), ("scene.end", 0.8)],            # the sun over the river
    "prica": [(0, 0.8), ("scene.end", -0.8)],
    "zaprati": [(0, -0.6), ("scene.end", 0.0)],               # settles at the end
}


def caption_layer(text: str, title: bool) -> dict:
    lines = text
    if title:
        return {"id": "naslov", "text": {"content": lines, "font": TEXT_FONT, "color": "#F7F3EA",
                                         "label": {"color": "#6B1E2E"}},
                "z": -1, "screen_height": 0.42, "pos": [0, 1.2]}
    return {"id": "natpis", "text": {"content": lines, "font": TEXT_FONT, "color": "#F7F3EA",
                                     "label": {"color": "#6B1E2E"}},
            "z": -1, "screen_height": 0.2, "pos": [0, -1.36]}


scenes = []
start = 0.0
for i, (sid, end, ch, bg, text) in enumerate(SCENES):
    background = {"id": "pozadina", "src": f"img/{BG[bg]}", "z": 30, "fit": "cover"}
    if sid in PAN:
        background["keyframes"] = [{"t": t, "offset": [dx, 0]} for t, dx in PAN[sid]]
    layers = [background]
    if ch:
        title = sid == "uvod"
        layers.append({"id": "lik", "src": f"img/{CH[ch]}", "z": 0,
                       "screen_height": 2.1 if title else 2.7, "pos": [0, -0.3 if title else 0.0]})
    layers.append(caption_layer(text, title=(sid == "uvod")))
    scene = {
        "id": sid,
        "end": round(end, 2),
        "camera": {"dof": {"aperture": 0},
                   "keyframes": [{"t": 0, "pos": [0, 0, -10]},
                                 {"t": "scene.end", "pos": [0.04, 0.02, -8.9]}]},
        "layers": layers,
    }
    if i > 0:
        scene["transition_in"] = {"type": "crossfade", "duration": 0.5}
    scenes.append(scene)
    start = end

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
