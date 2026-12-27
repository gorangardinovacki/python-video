"""Bakes derived pictures into img/d (depth planes) and img/e (elements). Source pictures stay untouched."""
import glob, json, math, pathlib, random
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).parent
D, E = HERE / "img/d", HERE / "img/e"
D.mkdir(exist_ok=True); E.mkdir(exist_ok=True)
CUTS = [0.12, 0.27, 0.42, 0.57, 0.72, 0.86]
SOFT = 0.03


def z_of(d):  # inverse depth is linear in the model output: 0 -> z 30, 1 -> z -3
    return 1 / (1 / 40 + d * (1 / 7 - 1 / 40)) - 10


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def planes(path):
    name = pathlib.Path(path).name[:3]
    W, H = 1440, 2560
    im = cv2.resize(cv2.imread(path), (W, H), interpolation=cv2.INTER_AREA if cv2.imread(path).shape[1] > W else cv2.INTER_LANCZOS4)
    if name in ("B07", "B11"):
        im = cv2.addWeighted(im, 1.35, cv2.GaussianBlur(im, (0, 0), 1.6), -0.35, 0)
    d = cv2.resize(np.load(HERE / f"build/depth/{name}.npy"), (W, H), interpolation=cv2.INTER_CUBIC)
    d = cv2.ximgproc.guidedFilter(im, d, 6, 30) if hasattr(cv2, "ximgproc") else d
    out, edges = [], [None] + CUTS
    for k, lo in enumerate(edges):
        hi = edges[k + 1] if k + 1 < len(edges) else None
        a = np.ones((H, W), np.float32) if lo is None else smooth(d, lo - SOFT, lo + SOFT)
        if a.mean() < 0.004:
            continue
        if hi is not None and (d > hi).mean() > 0.985:
            continue
        rgb = im
        if hi is not None:  # fill what stands in front, so nothing shows twice when the camera moves
            s = 4
            sm = cv2.resize(im, (W // s, H // s), interpolation=cv2.INTER_AREA)
            m = (cv2.resize(d, (W // s, H // s)) > hi + 0.10).astype(np.uint8)
            m = cv2.dilate(m, np.ones((3, 3), np.uint8))
            if m.any() and not m.all():
                fill = cv2.resize(cv2.inpaint(sm, m, 4, cv2.INPAINT_TELEA), (W, H), interpolation=cv2.INTER_CUBIC)
                mm = cv2.GaussianBlur(cv2.resize(m.astype(np.float32), (W, H)), (0, 0), 3)[..., None]
                rgb = (im * (1 - mm) + fill * mm).astype(np.uint8)
        band = d[(d >= (lo or 0)) & (d < (hi or 1.01))]
        dz = float(np.median(band)) if band.size else (lo or 0)
        f = f"{name}-{k}.png"
        if lo is None:
            cv2.imwrite(str(D / f), rgb, [cv2.IMWRITE_PNG_COMPRESSION, 2])
        else:
            cv2.imwrite(str(D / f), np.dstack([rgb, (a * 255).astype(np.uint8)]), [cv2.IMWRITE_PNG_COMPRESSION, 2])
        out.append({"src": f"img/d/{f}", "z": round(z_of(dz), 2)})
    return name, out


def save(a, name):
    a = np.asarray(a, np.float32).copy()
    if a.shape[2] == 4:   # dither soft light: one alpha step is visible on a dark picture
        q = a[..., 3]; a[..., 3] = np.where((q > .02) & (q < 252), q + np.random.default_rng(2).uniform(0, 1, q.shape), q)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(E / name)


def gold(n_h, n_w, seed=1):
    """Brushed gold colour field."""
    y = np.linspace(0, 1, n_h)[:, None] + 0.12 * np.linspace(0, 1, n_w)[None]
    v = 0.5 + 0.5 * np.sin(y * 9.0 + 0.6)
    c0, c1, c2 = np.array([132, 84, 24.]), np.array([214, 160, 62.]), np.array([255, 234, 168.])
    v = v[..., None]
    c = np.where(v < 0.5, c0 + (c1 - c0) * v * 2, c1 + (c2 - c1) * (v * 2 - 1))
    g = np.random.default_rng(seed).normal(0, 5, (n_h, 1, 1)) + np.random.default_rng(seed + 1).normal(0, 3, (n_h, n_w, 1))
    return c + g


def relief(mask, seed=1):
    """Turns a 0..1 mask into embossed gold RGBA."""
    h, w = mask.shape
    hgt = cv2.GaussianBlur(mask, (0, 0), 2.2)
    gx, gy = cv2.Sobel(hgt, cv2.CV_32F, 1, 0), cv2.Sobel(hgt, cv2.CV_32F, 0, 1)
    c = gold(h, w, seed) * (1 + np.clip(-(gx + gy) * 0.55, -0.6, 0.7))[..., None]
    return np.dstack([np.clip(c, 0, 255), mask * 255])


def rosette(n=700):
    S = 2; N = n * S
    im = Image.new("L", (N, N), 0); d = ImageDraw.Draw(im); c = N / 2
    def ring(r, w): d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=int(w))
    ring(N * .485, N * .03); ring(N * .43, N * .012)
    for k in range(12):
        a = 2 * math.pi * k / 12
        x, y = c + N * .30 * math.cos(a), c + N * .30 * math.sin(a); r = N * .105
        d.ellipse([x - r, y - r, x + r, y + r], outline=255, width=int(N * .018))
        x, y = c + N * .30 * math.cos(a), c + N * .30 * math.sin(a); r = N * .035
        d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    for k in range(6):
        a = 2 * math.pi * k / 6
        x, y = c + N * .10 * math.cos(a), c + N * .10 * math.sin(a); r = N * .10
        d.ellipse([x - r, y - r, x + r, y + r], outline=255, width=int(N * .016))
    r = N * .035; d.ellipse([c - r, c - r, c + r, c + r], fill=255)
    return np.asarray(im.resize((n, n), Image.LANCZOS)) / 255.0


def halo(n=1100):
    """Fresco nimbus: gold disc, engraved rays, pearl rim."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x = (x - n / 2) / (n / 2); y = (y - n / 2) / (n / 2)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    base = np.stack([np.interp(r, [0, .6, .95], [250, 226, 176]), np.interp(r, [0, .6, .95], [214, 172, 112]), np.interp(r, [0, .6, .95], [120, 74, 34])], -1)
    shine = 1 + 0.20 * np.cos(a * 4 + 0.7) + 0.07 * np.sign(np.sin(a * 48)) * smooth(r, .45, .6)
    base = base * shine[..., None]
    rim = np.exp(-((r - .80) / .010) ** 2) + np.exp(-((r - .95) / .014) ** 2)
    base = base * (1 - .55 * np.clip(rim, 0, 1))[..., None]
    out = Image.fromarray(np.dstack([np.clip(base, 0, 255), smooth(-r, -.985, -.972) * 255]).astype(np.uint8))
    d = ImageDraw.Draw(out)
    for k in range(40):
        t = 2 * math.pi * k / 40; cx, cy, q = n / 2 * (1 + .875 * math.cos(t)), n / 2 * (1 + .875 * math.sin(t)), n * .0125
        d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=(120, 74, 30, 255)); q *= .78
        d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=(255, 244, 214, 255))
    out.save(E / "oreol.png")


def portal(color, name):
    """Burgundy/blue wall with an arched opening and a braided gold band. 1.36 x the frame."""
    K, U = 1.36, 540          # px per screen unit
    w, h = int(2 * K * U), int(2 * 16 / 9 * K * U)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); X = (x - w / 2) / U; Y = -(y - h / 2) / U
    spring, half, bottom = 0.10, 0.83, -1.50
    dist = np.where(Y > spring, np.hypot(X, Y - spring) - half, np.maximum(np.abs(X) - half, bottom - Y))
    rng = np.random.default_rng(4)
    noise = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 14); noise /= noise.std()
    fine = rng.normal(0, 1, (h, w)).astype(np.float32)
    wall = np.array(color, np.float32) * (1 + .10 * noise + .035 * fine)[..., None]
    # quiet lattice of small crosses on the wall
    q = 0.17; lx, ly = (X / q + .5) % 1 - .5, (Y / q + .5) % 1 - .5
    lat = ((np.abs(lx) < .035) & (np.abs(ly) < .16)) | ((np.abs(ly) < .035) & (np.abs(lx) < .16))
    wall += (lat * 16)[..., None]
    wall *= (1 - .45 * np.exp(-np.clip(dist - .17, 0, 9) / .10))[..., None]   # shade next to the band
    # coordinate along the arch for the braid
    s = np.where(Y > spring, spring - bottom + (np.pi - np.arctan2(Y - spring, X)) * half,
                 np.where(X < 0, Y - bottom, spring - bottom + np.pi * half + spring - Y))
    onsill = (Y < bottom) & (np.abs(X) < half + .15)
    s = np.where(onsill, X, s); dd = np.where(onsill, bottom - Y, dist)
    m = np.zeros((h, w), np.float32)
    def line(v, t): return smooth(-np.abs(v), -t - .004, -t + .004)
    for c0 in (.012, .148): m = np.maximum(m, line(dd - c0, .008))
    P = .20
    for ph in (0, 1 / 3, 2 / 3): m = np.maximum(m, line(dd - (.08 + .040 * np.sin(2 * np.pi * (s / P + ph))), .0085))
    m *= (dd > 0) & (dd < .165)
    g = relief(m, 3)
    band = ((dd > 0) & (dd < .16))[..., None]
    base = np.where(band, np.array(color, np.float32) * .42, wall)
    rgb = base * (1 - m[..., None]) + g[..., :3] * m[..., None]
    alpha = smooth(dist, -.003, .003) * 255
    # inner shadow falling into the opening
    sh = np.exp(-np.clip(-dist, 0, 9) / .045) * 120 * (dist <= 0)
    save(np.dstack([np.where(dist[..., None] > -.002, rgb, 0), np.maximum(alpha, sh)]), name)


def soft_disc(name, color, n=1300, p=2.0):
    y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - n / 2, y - n / 2) / (n / 2)
    save(np.dstack([np.full((n, n), c) for c in color] + [np.clip(1 - r, 0, 1) ** p * 255]), name)


def rays(name, color, n=1500, count=22, seed=5):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); X, Y = x - n / 2, y - n / 2
    r, a = np.hypot(X, Y) / (n / 2), np.arctan2(Y, X)
    rnd = random.Random(seed); v = np.zeros((n, n), np.float32)
    for k in range(count):
        c, wd = rnd.uniform(-math.pi, math.pi), rnd.uniform(.025, .10)
        v += rnd.uniform(.35, 1) * np.exp(-(np.angle(np.exp(1j * (a - c))) / wd) ** 2)
    v = np.clip(v, 0, 1) * np.clip(1 - r, 0, 1) ** 1.3 * smooth(r, 0, .12)
    save(np.dstack([np.full((n, n), c) for c in color] + [v * 190]), name)


def beam(name, n=1300):
    """Cone of light opening upwards."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); Y = 1 - y / n; X = (x / n - .5) * 2
    half = .16 + .80 * Y; e = np.clip(1 - np.abs(X) / half, 0, 1)
    v = smooth(e, 0, 1) ** 1.1 * (1 - Y) ** 1.7 * (.8 + .2 * np.sin(X / half * 17 + 1))
    v *= smooth(Y, 0, .04)
    save(np.dstack([np.full((n, n), 255), np.full((n, n), 222), np.full((n, n), 140), v * 215]), name)


def scrim(name, color, n=900):
    y = np.linspace(0, 1, n)[:, None].repeat(int(n * 1.55), 1)
    save(np.dstack([np.full_like(y, c) for c in color] + [(1 - smooth(y, .25, 1)) * 235]), name)


def backdrop(name, inner, outer, cy, lattice):
    W, H = 1440, 2560
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); X, Y = (x - W / 2) / (W / 2), (y - H * cy) / (W / 2)
    t = np.clip(np.hypot(X, Y) / 1.9, 0, 1)[..., None] ** .85
    rng = np.random.default_rng(8); n = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 30); n /= n.std()
    c = np.array(inner) * (1 - t) + np.array(outer) * t
    c = c * (1 + .07 * n)[..., None]
    if lattice:
        ros = cv2.resize(rosette(400).astype(np.float32), (240, 240)); tile = np.tile(ros, (H // 240 + 1, W // 240 + 1))[:H, :W]
        c += (tile * 13)[..., None] * np.array([1, .75, .4])
    c += rng.normal(0, 1.6, c.shape)
    save(c, name)


def pieces():
    """Separate petals (from the peony) and wine drops (from the goblet)."""
    meta = {}
    for src, key, lo in (("P03-bozur", "latica", 4000), ("P01-zlatna-casa", "kap", 300)):
        im = np.asarray(Image.open(HERE / f"img/{src}.png")).copy()
        n, lab, st, _ = cv2.connectedComponentsWithStats((im[..., 3] > 60).astype(np.uint8), connectivity=8)
        order = np.argsort(-st[1:, 4]) + 1; k = 0
        for i in order[1:]:
            if st[i, 4] < lo: continue
            x, y, w, h = st[i, :4]; p = 6
            sl = np.s_[max(0, y - p):y + h + p, max(0, x - p):x + w + p]
            c = im[sl].copy(); near = cv2.dilate((lab[sl] == i).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
            c[..., 3] = np.where(near, c[..., 3], 0)
            Image.fromarray(c).save(E / f"{key}{k}.png"); k += 1
        meta[key] = k
        main = im.copy(); near = cv2.dilate((lab == order[0]).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        main[..., 3] = np.where(near, main[..., 3], 0)
        Image.fromarray(main).save(E / f"{src}-bez-delova.png")
    return meta


def medallion(src, u, v, r, name, n=900):
    """Round portrait in a gold ring."""
    im = Image.open(HERE / f"img/{src}.png"); w, h = im.size; R = r * h
    c = im.crop([int(u * w - R), int(v * h - R), int(u * w + R), int(v * h + R)]).resize((n, n), Image.LANCZOS)
    y, x = np.mgrid[0:n, 0:n]; q = np.hypot(x - n / 2, y - n / 2) / (n / 2)
    bg = np.dstack([np.interp(q, [0, 1], [150, 40]), np.interp(q, [0, 1], [70, 8]), np.interp(q, [0, 1], [40, 16]), np.full((n, n), 255)])
    b = Image.fromarray(bg.astype(np.uint8)); b.alpha_composite(c); a = np.asarray(b).astype(np.float32).copy()
    ring = smooth(q, .855, .865) * smooth(-q, -.985, -.975)
    beads = ring * (.75 + .25 * np.cos(np.arctan2(y - n / 2, x - n / 2) * 60) * np.exp(-((q - .92) / .03) ** 2))
    g = relief(beads.astype(np.float32), 6)
    a[..., :3] = a[..., :3] * (1 - ring[..., None]) + g[..., :3] * ring[..., None]
    a[..., 3] = smooth(-q, -.985, -.975) * 255
    save(a, name)


def elements(_):
    halo(); save(relief(rosette().astype(np.float32)), "rozeta.png")
    portal((92, 14, 28), "portal-bordo.png"); portal((20, 34, 74), "portal-plavi.png"); portal((24, 58, 44), "portal-zeleni.png")
    soft_disc("sjaj.png", (255, 214, 130)); soft_disc("sjaj-beli.png", (255, 246, 222), p=2.6); soft_disc("sjaj-bordo.png", (190, 24, 44))
    soft_disc("senka.png", (18, 10, 4), p=1.2); soft_disc("prah.png", (255, 232, 170), n=96, p=1.6)
    rays("zraci.png", (255, 226, 150)); beam("snop.png")
    scrim("sen-gore.png", (22, 6, 8))
    backdrop("P-bordo.png", (150, 26, 44), (38, 4, 12), .42, True); backdrop("P-noc.png", (120, 66, 22), (16, 7, 8), .62, False)
    backdrop("P-zlato.png", (226, 150, 74), (92, 20, 30), .45, False)
    medallion("L01-lazar-pehar", .505, .315, .20, "M-lazar.png"); medallion("L03-milica-portret", .53, .345, .245, "M-milica.png")
    for s in ("L01-lazar-pehar", "L06-lazar-susret"):
        Image.open(HERE / f"img/{s}.png").transpose(Image.FLIP_LEFT_RIGHT).save(E / f"{s}-okrenut.png", compress_level=3)
    return pieces()


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        el = ex.submit(elements, 0)
        res = dict(ex.map(planes, sorted(glob.glob(str(HERE / "img/B*.png")))))
        meta = el.result()
    json.dump({"planes": res, "pieces": meta}, open(HERE / "build/meta.json", "w"), indent=1)
    print(meta); print({k: [p["z"] for p in v] for k, v in res.items()})
