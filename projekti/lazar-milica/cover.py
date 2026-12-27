"""Cover image 1080x1920 for each variant: the couple, the title, no captions. Everything sits inside the 3:4 profile crop."""
import json, re, sys
from PIL import Image
import film
from kolaz import resolve, evaluate
from kolaz.render.gl import GlRenderer
film.ASPECT.update({k: (lambda q: q[0] / q[1])(Image.open(film.R / f).size) for k, (f, _) in film.FACE.items()})
V = sys.argv[1]; T = 2.75
doc = json.load(open(f"scenario-{V}.json", encoding="utf-8")); sc = next(s for s in doc["scenes"] if s["id"] == "pogled")
i = film.IDS.index("pogled"); a = film.CUTTIME["pogled"]; n = film.CUTTIME[film.IDS[i + 1]] - a
s = film.Scene(V, "pogled", [(k["t"], tuple(k["pos"]), k["ease"]) for k in sc["camera"]["keyframes"] if "pos" in k]); s.n = 900
film.EXTRA.update({"c": a - 1})
up = [("c", w) for w in "NAJLEPŠA SRPSKA LJUBAVNA PRIČA".split()]; ti = [("c", w) for w in "LAZAR I MILICA".split()]
foil = V != "A"; z = -5.2 if V == "B" else -4.6
s.words(up, 1.13 if V != "B" else 1.12, .16, {"foil": "krem", "shadow": film.SH} if foil else {"color": film.CREAM, "shadow": film.SH}, None, 1.62, z)
s.words(ti, .80 if V != "B" else .86, .40, {"foil": "zlato", "shadow": film.SH} if foil else {"color": film.GOLD, "shadow": film.SH}, None, 1.74 if V != "B" else 1.62, z)
new = [l for l in s.layers if not l["id"].startswith("g")]
for l in new: l["enter"] = {"preset": "cut", "at": 0}
keep = [l for l in sc["layers"] if not ("latica" in l.get("src", "") and l["z"] < -3) and not re.fullmatch(r"(t|g|s|traka|prsten)\d+", l["id"])]
sc["layers"] = keep + new; sc["end"] = round(n, 3); sc.pop("transition_in", None); doc["scenes"] = [sc]; doc.pop("audio", None)
p = f"build/naslovna-{V}.json"; doc["output"]["path"] = "x.mp4"
p = f"naslovna-{V}.json"; json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False)
tl = resolve(p); Image.fromarray(GlRenderer(tl).render(evaluate(tl, t=T))).save(f"out/naslovna-{V}.png"); film.pathlib.Path(p).unlink()
