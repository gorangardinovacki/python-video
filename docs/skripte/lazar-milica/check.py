"""Every 0.2 s of a scenario: are cut picture edges hidden, are faces whole and uncovered?"""
import sys, json, math, collections, numpy as np
from PIL import Image
from kolaz import resolve, evaluate
from film import FACE
V = sys.argv[1]; tl = resolve(f"scenario-{V}.json"); doc = json.load(open(f"scenario-{V}.json", encoding="utf-8")); X, Y = tl.width, tl.height
src = {(s["id"], l["id"]): l.get("src") for s in doc["scenes"] for l in s["layers"]}
A, C = {}, {}
F = {f: v for f, v in FACE.values()}
def alpha(p):
    if p not in A:
        im = Image.open(p); im.thumbnail((500, 700)); A[p] = np.asarray(im.convert("RGBA"))[..., 3] / 255
    return A[p]
def cuts(p):
    if p not in C:
        a = np.asarray(Image.open(p).convert("RGBA"))[..., 3] > 128; H, W = a.shape; ys, xs = np.where(a[::2, ::2]); y1, x0, x1 = ys.max() * 2, xs.min() * 2, xs.max() * 2; out = []
        if y1 > .985 * H: out += [((x + .5) / W, y1 / H) for x in np.linspace(x0, x1, 28).astype(int) if a[y1 - 4, x]]
        for x, q in ((x0, x0 + 3), (x1, x1 - 3)):
            col = a[:, q]
            if col.mean() > .055 and p.split("/")[-1][0] == "L": out += [(x / W, y / H) for y in np.linspace(0, H - 1, 60).astype(int) if col[y]]
        C[p] = out
    return C[p]
def place(l, u, v):
    a = math.radians(l.rot_deg); x, y = (u - .5) * l.w, (v - .5) * l.h; return l.cx + math.cos(a) * x + math.sin(a) * y, l.cy - math.sin(a) * x + math.cos(a) * y
def cover(l, p, x, y):
    a = math.radians(l.rot_deg); dx, dy = x - l.cx, y - l.cy; u = (math.cos(a) * dx - math.sin(a) * dy) / max(l.w, 1) + .5; v = (math.sin(a) * dx + math.cos(a) * dy) / max(l.h, 1) + .5
    if not (0 <= u < 1 and 0 <= v < 1): return 0.0
    m = alpha(p); return float(m[int(v * m.shape[0]), int(u * m.shape[1])]) * l.opacity
bad = collections.defaultdict(list)
for t in np.arange(0, tl.duration, .2):
    for n, ps in enumerate(evaluate(tl, t=float(t)).passes):
        sid = getattr(ps, "scene", None) or getattr(ps, "scene_id", ""); ls = [(l, src.get((sid, l.id.split("/")[-1]))) for l in ps.layers]
        for i, (l, p) in enumerate(ls):
            if p not in F or l.opacity < .05: continue
            over = [(m, q) for m, q in ls[i + 1:] if q]
            pts = [place(l, *c) for c in cuts(p)]; vis = [(round(x), round(y)) for x, y in pts if 2 < x < X - 2 and 2 < y < Y - 2 and not any(cover(m, q, x, y) > .93 for m, q in over)]
            if vis: bad[("REZ", sid, p[4:12])].append((round(float(t), 1), len(vis), vis[0], vis[-1]))
            for k, (u, v) in enumerate(F[p]):
                r = {"L04": .035, "L08": .06, "L12": .045}.get(p[4:7], .075); asp = l.h / l.w; g = [place(l, u + r * asp * a, v + r * 1.25 * b) for a, b in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))]
                if l.opacity > .6 and len(ps.layers) and n == 0:
                    if any(not (0 < x < X and 0 < y < Y) for x, y in g): bad[("LICE VAN KADRA", sid, p[4:12], k)].append((round(float(t), 1),))
                    c = [q.split("/")[-1] for m, q in over for x, y in g if cover(m, q, x, y) > .4 and "latica" not in q and "kap" not in q]
                    if c: bad[("LICE POKRIVENO", sid, p[4:12], k)].append((round(float(t), 1), sorted(set(c))[:3]))
print(V, "problema:", len(bad))
for k, v in bad.items(): print("  ", *k, "|", len(v), "x", v[0], "...", v[-1])
