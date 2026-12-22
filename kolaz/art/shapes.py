"""The drawers: one function per art kind, `draw(cv, spec)`.

Units: the canvas is 1.0 high and `cv.w` wide, origin top-left, y down (see canvas.py).
A drawer only calls Canvas methods and takes all randomness from `cv.rng`, in a fixed
order, so a spec is the same picture at every size.
"""
from __future__ import annotations

import math
import random
from typing import Any, Callable

from ..core import art as A
from .canvas import Canvas, arc, bezier, luma, mix, rect_pts, rotate, shade, smooth

DRAWERS: dict[str, Callable[[Canvas, Any], None]] = {}


def draws(kind: str):
    def deco(fn):
        DRAWERS[kind] = fn
        return fn

    return deco


def _polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


def _star_pts(cx: float, cy: float, r: float, n: int, inner: float, start: float = -90.0) -> list:
    return [_polar(cx, cy, r if i % 2 == 0 else r * inner, start + 180.0 * i / n) for i in range(2 * n)]


def _pattern(cv: Canvas, name: str, color) -> None:
    """Lay a paper pattern over everything already drawn."""
    if name == "none":
        return
    top = cv.sub()
    w = cv.w
    if name == "dots":
        pitch, row = 0.075, 0
        y = pitch / 2
        while y < 1:
            x = pitch / 2 + (pitch / 2 if row % 2 else 0)
            while x < w:
                top.ellipse(x, y, 0.017, fill=color, cut=False)
                x += pitch
            y += pitch * 0.87
            row += 1
    elif name == "stripes":
        x = -1.0
        while x < w:
            top.poly([(x, 1.0), (x + 0.045, 1.0), (x + 1.045, 0.0), (x + 1.0, 0.0)], color, cut=False)
            x += 0.11
    elif name == "grid":
        for i in range(1, int(w / 0.08) + 1):
            top.rect(i * 0.08 - 0.003, 0, i * 0.08 + 0.003, 1, color, cut=False)
        for i in range(1, 13):
            top.rect(0, i * 0.08 - 0.003, w, i * 0.08 + 0.003, color, cut=False)
    elif name == "lines":
        for i in range(1, 11):
            top.rect(0, i * 0.095 - 0.0025, w, i * 0.095 + 0.0025, color, cut=False)
    cv.atop(top)


# ---------------------------------------------------------------------- sky & nature


@draws("sky")
def sky(cv: Canvas, s: A.Sky) -> None:
    cv.gradient([cv.col(c) for c in (s.colors or ["sky1", "sky2", "sky3"])])
    rng = cv.rng
    for _ in range(s.stars):
        x, y = rng.uniform(0, cv.w), rng.random() ** 1.6 * 0.8
        cv.ellipse(x, y, rng.uniform(0.0014, 0.004), fill="paper", cut=False, alpha=rng.uniform(0.45, 1.0))
    if s.sun is not None:
        cx, cy = s.sun[0] * cv.w, 1.0 - s.sun[1]
        if s.glow > 0:
            cv.glow(cx, cy, s.sun_size * 5.5, s.sun_color, 0.45 * s.glow)
            cv.glow(cx, cy, s.sun_size * 2.2, s.sun_color, 0.55 * s.glow)
        cv.ellipse(cx, cy, s.sun_size, fill=shade(cv.col(s.sun_color), 0.25), cut=False)


@draws("sun")
def sun(cv: Canvas, s: A.Sun) -> None:
    c, col = 0.5, cv.col(s.color)
    r = 0.47
    if s.rays:
        r, n = 0.29, s.rays
        turn = cv.rng.uniform(0, 360.0 / n)
        half = 180.0 / n * 0.55
        for i in range(n):
            a = turn + 360.0 * i / n
            cv.poly([_polar(c, c, 0.335, a - half), _polar(c, c, 0.49, a), _polar(c, c, 0.335, a + half)], s.ray_color)
    cv.ellipse(c, c, r, fill=col)
    cv.ellipse(c - r * 0.06, c - r * 0.06, r * 0.78, fill=shade(col, 0.28))


@draws("moon")
def moon(cv: Canvas, s: A.Moon) -> None:
    col, r = cv.col(s.color), 0.46
    cv.ellipse(0.5, 0.5, r, fill=col)
    if s.craters:
        for x, y, cr in ((0.36, 0.36, 0.075), (0.60, 0.58, 0.10), (0.40, 0.70, 0.05), (0.64, 0.30, 0.04)):
            cv.ellipse(x, y, cr, fill=shade(col, -0.10))
    if s.phase < 0.999:
        cv.ellipse(0.5 + 2 * r * s.phase, 0.5 - 0.03, r * 1.02, fill=None, cut=False)


@draws("stars")
def stars(cv: Canvas, s: A.Stars) -> None:
    rng = cv.rng
    for i in range(s.count):
        x, y = rng.uniform(0.03, cv.w - 0.03), rng.uniform(0.03, 0.97)
        if i % 4 == 0:  # four-point sparkle
            r = rng.uniform(0.014, 0.034) * s.size
            pts = [(0, -1), (0.2, -0.2), (1, 0), (0.2, 0.2), (0, 1), (-0.2, 0.2), (-1, 0), (-0.2, -0.2)]
            cv.poly([(x + px * r, y + py * r) for px, py in pts], s.color, cut=False)
        else:
            cv.ellipse(x, y, rng.uniform(0.003, 0.008) * s.size, fill=s.color, cut=False, alpha=rng.uniform(0.55, 1.0))


@draws("cloud")
def cloud(cv: Canvas, s: A.Cloud) -> None:
    rng, w, n = cv.rng, cv.w, s.puffs
    main = cv.col(s.color)
    under = cv.col(s.shade) if s.shade else mix(shade(main, -0.12), cv.col("sky2"), 0.18)
    big = min(0.36, max(0.14, 0.92 * w / n * 0.9))
    puffs = []
    for i in range(n):
        u = i / (n - 1)
        r = big * (0.60 + 0.40 * math.sin(math.pi * u) ** 0.8) * rng.uniform(0.86, 1.08)
        edge = big * 0.62
        x = 0.04 * w + edge + u * (0.92 * w - 2 * edge)
        puffs.append((x, 0.62 - 0.32 * r + rng.uniform(-0.03, 0.03), r))
    for dy, col in ((0.05, under), (0.0, main)):
        for x, y, r in puffs:
            cv.ellipse(x, y + dy, r, fill=col)
        cv.rect(0.04 * w, 0.56 + dy, 0.96 * w, 0.92 + dy, col, r=0.18)


def _ramp(cv: Canvas, colors: list, t: float):
    cols = [cv.col(c) for c in colors]
    if len(cols) == 1:
        return cols[0]
    x = min(max(t, 0.0), 1.0) * (len(cols) - 1)
    i = min(int(x), len(cols) - 2)
    return mix(cols[i], cols[i + 1], x - i)


@draws("hills")
def hills(cv: Canvas, s: A.Hills) -> None:
    rng, w, n = cv.rng, cv.w, s.layers
    colors = s.colors or ["land1", "land2"]
    for i in range(n):
        f = i / max(1, n - 1)
        base = 1.0 - s.height * (1.0 - 0.42 * f)
        amp = min(0.15, 0.6 * (base - 0.01)) * (0.7 + 0.3 * s.roughness)
        p1, p2, p3 = (rng.uniform(0, 6.283) for _ in range(3))
        pts = []
        for k in range(97):
            x = -0.02 + (w + 0.04) * k / 96
            y = base + amp * (0.6 * math.sin(x / 0.42 + p1) + 0.3 * math.sin(x / 0.17 + p2)
                              + 0.22 * s.roughness * math.sin(x / 0.07 + p3))
            pts.append((x, max(0.01, y)))
        cv.poly(pts + [(w + 0.02, 1.02), (-0.02, 1.02)], _ramp(cv, colors, f), cut=False)


def _ridge(rng: random.Random, w: float, n: int, top: tuple[float, float], valley: tuple[float, float]) -> list:
    """Alternating valleys and peaks from left to right: [valley, peak, valley, ..., valley]."""
    peaks = [((i + 0.5 + rng.uniform(-0.22, 0.22)) * w / n, rng.uniform(*top)) for i in range(n)]
    pts = [(-0.06, rng.uniform(*valley))]
    for i, pk in enumerate(peaks):
        pts.append(pk)
        nx = (pk[0] + peaks[i + 1][0]) / 2 + rng.uniform(-0.08, 0.08) * w / n if i + 1 < n else w + 0.06
        pts.append((nx, rng.uniform(*valley)))
    return pts


@draws("mountains")
def mountains(cv: Canvas, s: A.Mountains) -> None:
    rng, w = cv.rng, cv.w
    col = cv.col(s.color)
    back = _ridge(rng, w, s.peaks + 1, (0.05, 0.30), (0.42, 0.58))
    cv.poly(back + [(w + 0.06, 1.02), (-0.06, 1.02)], mix(col, cv.col("paper"), 0.38), cut=False)
    front = _ridge(rng, w, s.peaks, (0.14, 0.44), (0.62, 0.84))
    cv.poly(front + [(w + 0.06, 1.02), (-0.06, 1.02)], col, cut=False)
    for i in range(1, len(front) - 1, 2):
        lv, pk, rv = front[i - 1], front[i], front[i + 1]
        cv.poly([pk, rv, (rv[0], 1.02), (pk[0] + 0.22 * (rv[0] - pk[0]), 1.02)], shade(col, -0.16), cut=False)
        if s.snow:
            cap = rng.uniform(0.09, 0.14)
            tl, tr = min(0.7, cap / max(0.05, lv[1] - pk[1])), min(0.7, cap / max(0.05, rv[1] - pk[1]))
            a = (pk[0] + (lv[0] - pk[0]) * tl, pk[1] + (lv[1] - pk[1]) * tl)
            b = (pk[0] + (rv[0] - pk[0]) * tr, pk[1] + (rv[1] - pk[1]) * tr)
            zig = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + dy * cap)
                   for t, dy in ((0.28, 0.42), (0.5, -0.1), (0.72, 0.5))]
            cv.poly([pk, a] + zig + [b], s.snow_color, cut=False)


@draws("tree")
def tree(cv: Canvas, s: A.Tree) -> None:
    col, cx = cv.col(s.color), cv.w / 2
    if s.style == "round":
        cv.rect(cx - 0.045, 0.56, cx + 0.045, 0.99, s.trunk_color)
        cv.poly([(cx + 0.02, 0.72), (cx + 0.13, 0.60), (cx + 0.15, 0.63), (cx + 0.04, 0.76)], s.trunk_color)
        for dx, y, r, k in ((-0.16, 0.46, 0.18, -0.22), (0.17, 0.47, 0.17, -0.30), (0.0, 0.42, 0.22, -0.12),
                            (0.10, 0.28, 0.19, 0.0), (-0.10, 0.27, 0.19, 0.10), (-0.02, 0.17, 0.14, 0.2)):
            cv.ellipse(cx + dx, y, r, fill=shade(col, k))
    elif s.style == "pine":
        cv.rect(cx - 0.04, 0.80, cx + 0.04, 0.99, s.trunk_color)
        for half, y0, y1, k in ((0.27, 0.87, 0.42, -0.25), (0.22, 0.63, 0.22, -0.08), (0.16, 0.39, 0.03, 0.10)):
            cv.poly([(cx - half, y0), (cx + half, y0), (cx, y1)], shade(col, k))
    else:
        cv.rect(cx - 0.03, 0.78, cx + 0.03, 0.99, s.trunk_color)
        cv.ellipse(cx, 0.45, 0.155, 0.43, fill=shade(col, -0.15))
        cv.ellipse(cx - 0.035, 0.43, 0.085, 0.34, fill=shade(col, 0.08))


@draws("leaves")
def leaves(cv: Canvas, s: A.Leaves) -> None:
    rng, col = cv.rng, cv.col(s.color)
    greens = [shade(col, -0.30), col, shade(col, -0.45), shade(col, 0.16)]
    with cv.view(flip_x="right" in s.corner, flip_y="top" in s.corner):
        for i in range(s.count):
            ang = math.radians(-5 - i * 86.0 / (s.count - 1) + rng.uniform(-4, 4))
            length = rng.uniform(0.55, 0.88)
            width = length * rng.uniform(0.13, 0.19)
            ox, oy = rng.uniform(-0.03, 0.08), 1.0 - rng.uniform(-0.03, 0.08)
            us = [k / 31 for k in range(32)]
            half = [width * math.sin(math.pi * u) ** 0.75 for u in us]
            outline = [(u * length, -h) for u, h in zip(us, half)] + [(u * length, h) for u, h in zip(us[::-1], half[::-1])]
            ca, sa = math.cos(ang), math.sin(ang)
            g = greens[i % len(greens)]
            cv.poly([(ox + x * ca - y * sa, oy + x * sa + y * ca) for x, y in outline], g, cut=False)
            cv.line([(ox, oy), (ox + length * 0.93 * ca, oy + length * 0.93 * sa)], shade(g, 0.2), 0.0035)


# ------------------------------------------------------------------------------ city

ROOF_CELLS = {"flat": 0.3, "antenna": 2.1, "stepped": 1.5, "tank": 1.7}


def _building(cv: Canvas, x0: float, ground: float, c: float, columns: int, floors: int, roof: str, wall_color,
              window_color, lit, blank: float, door: bool, seed: int) -> None:
    """One building standing on `ground`, left edge at x0. `c` is the window pitch in units."""
    rng = random.Random(seed)
    bw, bh = (columns + 0.9) * c, (floors * 1.25 + 0.5 + (0.6 if door else 0.0)) * c
    x1, top = x0 + bw, ground - bh
    wall = cv.col(wall_color)
    dark = luma(wall) < 0.42
    trim = shade(wall, -0.24) if not dark else shade(wall, 0.14)
    ink = cv.col("ink")
    if roof == "pitched":
        cv.poly([(x0 - 0.14 * c, top + 0.03 * c), (x0 + bw / 2, top - 0.36 * bw), (x1 + 0.14 * c, top + 0.03 * c)], trim)
    elif roof == "antenna":
        xm = x0 + bw * 0.5
        cv.rect(xm - 0.06 * c, top - 2.0 * c, xm + 0.06 * c, top, ink)
        cv.rect(xm - 0.32 * c, top - 1.45 * c, xm + 0.32 * c, top - 1.33 * c, ink)
        cv.rect(xm - 0.2 * c, top - 1.05 * c, xm + 0.2 * c, top - 0.94 * c, ink)
    elif roof == "stepped":
        cv.rect(x0 + 0.16 * bw, top - 0.78 * c, x1 - 0.16 * bw, top + 0.05 * c, shade(wall, -0.10 if not dark else 0.08))
        cv.rect(x0 + 0.33 * bw, top - 1.45 * c, x1 - 0.33 * bw, top - 0.74 * c, shade(wall, -0.2 if not dark else 0.16))
    elif roof == "tank":
        tx, wood = x0 + bw * 0.64, cv.col("wood")
        for dx in (-0.36, 0.36):
            cv.rect(tx + (dx - 0.05) * c, top - 0.6 * c, tx + (dx + 0.05) * c, top, ink)
        cv.rect(tx - 0.5 * c, top - 1.28 * c, tx + 0.5 * c, top - 0.5 * c, wood)
        cv.poly([(tx - 0.6 * c, top - 1.24 * c), (tx, top - 1.68 * c), (tx + 0.6 * c, top - 1.24 * c)], shade(wood, -0.25))
    cv.rect(x0, top, x1, ground + 0.01, wall)
    if roof != "pitched":
        cv.rect(x0 - 0.11 * c, top - 0.24 * c, x1 + 0.11 * c, top + 0.05 * c, trim)
    frac = lit if lit is not None else (0.8 if dark else 0.0)
    off = cv.col(window_color) if window_color else (shade(wall, 0.16) if dark else ink)
    glow = cv.col("light")
    for r in range(floors):
        for k in range(columns):
            lit_now, skip = rng.random() < frac, rng.random() < blank
            if skip:
                continue
            wx, wy = x0 + (0.45 + k + 0.22) * c, top + (0.55 + r * 1.25) * c
            cv.rect(wx, wy, wx + 0.56 * c, wy + 0.72 * c, glow if lit_now else off)
    if door:
        xm = x0 + bw / 2
        cv.rect(xm - 0.36 * c, ground - 0.86 * c, xm + 0.36 * c, ground + 0.01, shade(wall, -0.5) if not dark else ink)


@draws("building")
def building(cv: Canvas, s: A.Building) -> None:
    bw, bh, roof = s.cells()
    c = 1.0 / (bh + roof + 0.1)
    _building(cv, (cv.w - bw * c) / 2, 1.0, c, s.columns, s.floors, s.roof, s.color, s.window_color, s.lit, s.blank,
              s.door, s.seed)


@draws("skyline")
def skyline(cv: Canvas, s: A.Skyline) -> None:
    rng = cv.rng
    colors = s.colors or ["c1", "c2", "c3", "c4", "c5", "ink", "paper"]
    lo, hi = min(s.min_height, s.max_height), max(s.min_height, s.max_height)
    x, last, row = 0.0, None, []
    while x < cv.w:
        columns = rng.randint(2, 5)
        c = s.width / (columns + 0.9) * rng.uniform(0.75, 1.3)
        height = lo + (hi - lo) * rng.random() ** 0.9
        roof = "flat"
        if s.roofs:
            roof = rng.choices(["flat", "pitched", "antenna", "tank", "stepped"], [46, 18, 14, 10, 12])[0]
        bw = (columns + 0.9) * c
        roof_cells = 0.36 * (columns + 0.9) if roof == "pitched" else ROOF_CELLS[roof]
        floors = max(1, int((height / c - roof_cells - 0.5) / 1.25))
        color = rng.choice([k for k in colors if k != last] or colors)
        last = color
        row.append((x, c, columns, floors, roof, color))
        end = x + bw
        x = end + rng.uniform(-0.25, 0.3) * c
    shift = (cv.w - end) / 2  # the row overhangs both edges by the same amount
    for i, (bx, c, columns, floors, roof, color) in enumerate(row):
        _building(cv, bx + shift, 1.0, c, columns, floors, roof, color, None, s.lit, 0.14, False, s.seed * 1000 + i)


@draws("house")
def house(cv: Canvas, s: A.House) -> None:
    wall, roof = cv.col(s.color), cv.col(s.roof_color)
    if s.chimney:
        cv.rect(0.76, 0.13, 0.87, 0.42, shade(roof, -0.3))
    cv.rect(0.14, 0.46, 0.96, 0.99, wall)
    cv.poly([(0.03, 0.50), (0.55, 0.05), (1.07, 0.50)], roof)
    cv.rect(0.47, 0.67, 0.63, 0.99, s.door_color)
    cv.ellipse(0.60, 0.84, 0.012, fill=shade(cv.col(s.door_color), -0.4), cut=False)
    glass, bar = cv.col("light"), shade(wall, -0.3)
    for x in ([0.22, 0.72] if s.windows >= 2 else [0.22] if s.windows == 1 else []):
        cv.rect(x - 0.02, 0.59, x + 0.19, 0.80, bar)
        cv.rect(x, 0.61, x + 0.17, 0.78, glass)
        cv.rect(x + 0.078, 0.61, x + 0.092, 0.78, bar, cut=False)
        cv.rect(x, 0.688, x + 0.17, 0.702, bar, cut=False)
    if s.windows >= 3:
        cv.ellipse(0.55, 0.32, 0.07, fill=shade(roof, -0.3))
        cv.ellipse(0.55, 0.32, 0.05, fill=glass)


# ---------------------------------------------------------------------------- things


@draws("balloon")
def balloon(cv: Canvas, s: A.Balloon) -> None:
    cx, cy, rx, ry = cv.w / 2, 0.362, 0.293, 0.339
    colors = [cv.col(c) for c in (s.colors or ["c1", "c2", "paper"])]
    wood = cv.col(s.basket_color)
    for dx in (-1, 1):  # ropes
        cv.line([(cx + dx * 0.052, 0.72), (cx + dx * 0.046, 0.86)], shade(wood, -0.4), 0.0045)
    cv.poly([(cx - 0.116, 0.645), (cx + 0.116, 0.645), (cx + 0.056, 0.748), (cx - 0.056, 0.748)], shade(colors[0], -0.35))
    n = s.stripes
    widths = [1.0] + [math.cos(j * math.pi / n) for j in range(1, n // 2 + 1)]
    for j, f in enumerate(f for f in widths if f > 0.02):
        cv.ellipse(cx, cy, rx * f, ry, fill=colors[j % len(colors)], cut=(j == 0))
    cv.rect(cx - 0.07, 0.85, cx + 0.07, 0.962, wood, r=0.011)
    for y in (0.878, 0.908, 0.938):
        cv.line([(cx - 0.068, y), (cx + 0.068, y)], shade(wood, -0.22), 0.0032, cap="butt")


@draws("plane")
def plane(cv: Canvas, s: A.Plane) -> None:
    col = cv.col(s.color)
    nose, tail_far, fold, keel, tail_near = (1.56, 0.30), (0.04, 0.08), (0.52, 0.45), (0.62, 0.93), (0.22, 0.60)
    cv.poly([nose, fold, keel], shade(col, -0.30))
    cv.poly([nose, tail_far, fold], col)
    cv.poly([nose, fold, tail_near], shade(col, -0.13))


@draws("car")
def car(cv: Canvas, s: A.Car) -> None:
    body, ink = cv.col(s.color), cv.col("ink")
    glass = mix(cv.col("paper"), cv.col("c5"), 0.55)
    cv.poly([(0.52, 0.50), (0.72, 0.19), (1.28, 0.19), (1.52, 0.50)], body)
    cv.rect(0.05, 0.47, 1.95, 0.80, body, r=0.09)
    cv.poly([(0.64, 0.47), (0.77, 0.25), (0.98, 0.25), (0.98, 0.47)], glass)
    cv.poly([(1.04, 0.25), (1.25, 0.25), (1.42, 0.47), (1.04, 0.47)], glass)
    cv.rect(1.005, 0.50, 1.015, 0.76, shade(body, -0.22), cut=False)
    cv.rect(1.85, 0.54, 1.95, 0.62, cv.col("light"), r=0.02)
    cv.rect(0.05, 0.54, 0.11, 0.62, shade(body, -0.4), r=0.02)
    cv.rect(0.03, 0.70, 1.97, 0.76, shade(body, -0.28), r=0.03)
    for x in (0.47, 1.53):
        cv.ellipse(x, 0.80, 0.175, fill=ink)
        cv.ellipse(x, 0.80, 0.078, fill=mix(cv.col("paper"), ink, 0.25))


@draws("boat")
def boat(cv: Canvas, s: A.Boat) -> None:
    hull = cv.col(s.color)
    sails = [cv.col(c) for c in (s.sail_colors or ["paper", "c2"])]
    cv.rect(0.455, 0.07, 0.485, 0.74, "wood")
    cv.poly([(0.485, 0.06), (0.61, 0.095), (0.485, 0.13)], hull)
    cv.poly([(0.51, 0.12), (0.51, 0.66), (0.88, 0.66)], sails[0])
    cv.poly([(0.43, 0.20), (0.43, 0.66), (0.10, 0.66)], sails[-1])
    cv.poly([(0.04, 0.72), (0.91, 0.72), (0.76, 0.93), (0.19, 0.93)], hull)
    cv.poly([(0.05, 0.72), (0.90, 0.72), (0.875, 0.765), (0.075, 0.765)], shade(hull, 0.55))


@draws("rocket")
def rocket(cv: Canvas, s: A.Rocket) -> None:
    body, acc, cx = cv.col(s.color), cv.col(s.accent), 0.25
    if s.flame:
        cv.poly(smooth([(cx - 0.085, 0.74), (cx - 0.06, 0.86), (cx, 0.985), (cx + 0.06, 0.86), (cx + 0.085, 0.74)], True),
                cv.col("c2"), cut=False)
        cv.poly(smooth([(cx - 0.045, 0.74), (cx - 0.03, 0.82), (cx, 0.90), (cx + 0.03, 0.82), (cx + 0.045, 0.74)], True),
                cv.col("light"), cut=False)
    for d in (-1, 1):
        cv.poly([(cx + d * 0.10, 0.50), (cx + d * 0.225, 0.80), (cx + d * 0.10, 0.74)], acc)
    left = bezier((cx, 0.02), (cx - 0.10, 0.12), (cx - 0.15, 0.34), (cx - 0.135, 0.50), 20)
    hull = left + [(cx - 0.105, 0.745), (cx + 0.105, 0.745)] + [(2 * cx - x, y) for x, y in reversed(left)]
    cv.poly(hull, body, cut=False)
    nose = cv.sub()
    nose.rect(0, 0, cv.w, 0.20, acc, cut=False)
    nose.rect(0, 0.68, cv.w, 0.76, shade(body, -0.25), cut=False)
    cv.atop(nose)
    cv.ellipse(cx, 0.37, 0.068, fill=cv.col("ink"))
    cv.ellipse(cx, 0.37, 0.047, fill=mix(cv.col("paper"), cv.col("c5"), 0.6))
    cv.rect(cx - 0.012, 0.56, cx + 0.012, 0.76, acc)


@draws("birds")
def birds(cv: Canvas, s: A.Birds) -> None:
    rng, n = cv.rng, s.count
    shape = [(-1, -0.12), (-0.52, -0.46), (0, 0.0), (0.52, -0.46), (1, -0.12), (0.5, -0.27), (0, 0.24), (-0.5, -0.27)]
    span = min(0.42 * cv.w, 0.75) if n == 1 else min(0.9 * cv.w / (n ** 0.5 + 1.2), 0.42)
    for i in range(n):
        size = span * (1.0 if n == 1 else rng.uniform(0.45, 1.0))
        if n == 1:
            x, y = cv.w / 2, 0.55
        else:
            x = rng.uniform(size / 2 + 0.02, cv.w - size / 2 - 0.02)
            y = rng.uniform(0.25 * size + 0.04, 0.96 - 0.14 * size)
        tilt = rng.uniform(-9, 9)
        pts = rotate([(x + px * size / 2, y + py * size / 2) for px, py in shape], tilt, x, y)
        cv.poly(smooth(pts, True, 6), s.color, cut=False)


def _bust(cv: Canvas, cx: float, color, head_y: float = 0.31, scale: float = 1.0) -> None:
    cv.ellipse(cx, 1.0, 0.39 * scale, 0.42 * scale, fill=color)
    cv.rect(cx - 0.055 * scale, head_y + 0.12 * scale, cx + 0.055 * scale, head_y + 0.30 * scale, color, cut=False)
    cv.ellipse(cx, head_y, 0.18 * scale, 0.195 * scale, fill=color)


@draws("person")
def person(cv: Canvas, s: A.Person) -> None:
    cx = cv.w / 2
    if s.pose == "bust":
        _bust(cv, cx, s.color)
        return
    cv.ellipse(cx, 0.095, 0.078, 0.082, fill=s.color)
    for d in (-1, 1):
        cv.line([(cx + d * 0.105, 0.245), (cx + d * 0.155, 0.40), (cx + d * 0.15, 0.545)], s.color, 0.052)
        cv.line([(cx + d * 0.052, 0.54), (cx + d * 0.062, 0.955)], s.color, 0.072)
    cv.poly(rect_pts(cx - 0.115, 0.20, cx + 0.115, 0.60, 0.045), s.color, cut=False)


@draws("portrait")
def portrait(cv: Canvas, s: A.Portrait) -> None:
    bg, w = cv.col(s.background), cv.w
    cv.rect(0, 0, w, 1, bg, cut=False)
    if s.dots:
        pitch, row, y = 0.027, 0, 0.0
        while y < 1.01:
            x = (pitch / 2) if row % 2 else 0.0
            while x < w + 0.01:
                cv.ellipse(x, y, 0.0024 + 0.0058 * y, fill=shade(bg, -0.10), cut=False)
                x += pitch
            y += pitch
            row += 1
    if s.halo is not None:
        cv.ellipse(w / 2, 0.32, 0.20, fill=s.halo)
    _bust(cv, w / 2, s.color, head_y=0.385, scale=0.76)


# ------------------------------------------------------------------- explainer props


@draws("arrow")
def arrow(cv: Canvas, s: A.Arrow) -> None:
    w, c, th, hd = cv.w, s.curve, s.thickness, s.head
    y_end, y_ctrl = 0.5 + 0.22 * c, 0.5 - 0.66 * c
    a, m, tip = (0.04 * w, y_end), (0.5 * w, y_ctrl), (0.97 * w, y_end + 0.03 * c)

    def at(t: float) -> tuple[float, float]:
        return ((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * m[0] + t * t * tip[0],
                (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * m[1] + t * t * tip[1])

    head_len = min(hd * 0.95, 0.45 * w)
    t_h = 1.0
    while t_h > 0.3 and math.dist(at(t_h), tip) < head_len:
        t_h -= 0.01
    upper, lower = [], []
    for k in range(25):
        t = t_h * k / 24
        (x0, y0), (x1, y1) = at(max(0.0, t - 0.01)), at(min(1.0, t + 0.01))
        d = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / d * th / 2, (x1 - x0) / d * th / 2
        x, y = at(t)
        upper.append((x + nx, y + ny))
        lower.append((x - nx, y - ny))
    cv.poly(upper + lower[::-1], s.color, cut=False)
    bx, by = at(t_h)
    d = math.dist((bx, by), tip) or 1.0
    ux, uy = (tip[0] - bx) / d, (tip[1] - by) / d
    bx, by = bx - ux * 0.01, by - uy * 0.01
    cv.poly([(bx - uy * hd / 2, by + ux * hd / 2), tip, (bx + uy * hd / 2, by - ux * hd / 2)], s.color)


@draws("speech_bubble")
def speech_bubble(cv: Canvas, s: A.SpeechBubble) -> None:
    w, tail = cv.w, s.tail != "none"
    bottom = 0.74 if tail else 0.97
    with cv.view(flip_x="right" in s.tail, flip_y="top" in s.tail, box=(w, 1.0)):
        if s.shape == "thought":
            cx, cy, rx, ry = w / 2, (0.03 + bottom) / 2, 0.47 * w - 0.03, (bottom - 0.03) / 2
            cv.ellipse(cx, cy, rx * 0.86, ry * 0.86, fill=s.color, cut=False)
            n = max(7, int(round(9 * (w ** 0.5))))
            for i in range(n):
                px, py = cx + rx * 0.80 * math.cos(2 * math.pi * i / n), cy + ry * 0.74 * math.sin(2 * math.pi * i / n)
                cv.ellipse(px, py, min(rx, ry) * cv.rng.uniform(0.30, 0.40), fill=s.color)
            if tail:
                cv.ellipse(0.17 * w, 0.84, 0.055, fill=s.color)
                cv.ellipse(0.10 * w, 0.94, 0.032, fill=s.color)
            return
        if tail:
            cv.poly([(0.19 * w, bottom - 0.06), (0.19 * w + 0.26, bottom - 0.06), (0.10 * w, 0.975)], s.color)
        r = 0.07 if s.shape == "rect" else min(bottom - 0.03, 0.94 * w) * 0.42
        cv.rect(0.03, 0.03, w - 0.03, bottom, s.color, r=r, cut=False)


@draws("burst")
def burst(cv: Canvas, s: A.Burst) -> None:
    rng, amp = cv.rng, 0.007 * cv.jit
    pts = _star_pts(0.5, 0.5, 0.485, s.points, 1.0 - s.depth, rng.uniform(0, 360))
    cv.poly([(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in pts], s.color, cut=False)


@draws("star")
def star(cv: Canvas, s: A.Star) -> None:
    rng, amp = cv.rng, 0.006 * cv.jit
    pts = _star_pts(0.5, 0.53 if s.points == 5 else 0.5, 0.49, s.points, 1.0 - s.depth)
    cv.poly([(x + rng.uniform(-amp, amp), y + rng.uniform(-amp, amp)) for x, y in pts], s.color, cut=False)


def _ic_lightbulb(cv: Canvas, col, acc) -> None:
    for a in (-150, -120, -90, -60, -30):
        cv.line([_polar(0.5, 0.42, 0.30, a), _polar(0.5, 0.42, 0.385, a)], col, 0.032)
    cv.poly([(0.385, 0.56), (0.615, 0.56), (0.585, 0.71), (0.415, 0.71)], col)
    cv.ellipse(0.5, 0.42, 0.225, fill=col)
    cv.ellipse(0.445, 0.36, 0.075, fill=shade(col, 0.5))
    cv.rect(0.405, 0.69, 0.595, 0.845, acc, r=0.025)
    for y in (0.742, 0.794):
        cv.rect(0.405, y - 0.009, 0.595, y + 0.009, shade(acc, 0.45), cut=False)
    cv.rect(0.455, 0.84, 0.545, 0.90, acc, r=0.02)


def _ic_gear(cv: Canvas, col, acc) -> None:
    for i in range(8):
        a = 45.0 * i + 10
        cv.poly([_polar(0.5, 0.5, 0.25, a - 17), _polar(0.5, 0.5, 0.455, a - 8), _polar(0.5, 0.5, 0.455, a + 8),
                 _polar(0.5, 0.5, 0.25, a + 17)], col)
    cv.ellipse(0.5, 0.5, 0.33, fill=col, cut=False)
    cv.ellipse(0.5, 0.5, 0.20, fill=acc, cut=False)
    cv.ellipse(0.5, 0.5, 0.115, fill=None, cut=False)


def _ic_heart(cv: Canvas, col, acc) -> None:
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((0.5 + x / 35.5, 0.46 - y / 35.5))
    cv.poly(pts, col, cut=False)
    cv.ellipse(0.33, 0.30, 0.055, 0.04, fill=shade(col, 0.45), cut=False)


def _ic_pin(cv: Canvas, col, acc) -> None:
    cv.poly(arc(0.5, 0.37, 0.28, 0.28, 140, 400, 40) + [(0.5, 0.95)], col, cut=False)
    cv.ellipse(0.5, 0.37, 0.105, fill=None, cut=False)


def _ic_check(cv: Canvas, col, acc) -> None:
    cv.line([(0.17, 0.53), (0.40, 0.76), (0.84, 0.26)], col, 0.14)


def _ic_cross(cv: Canvas, col, acc) -> None:
    cv.line([(0.22, 0.22), (0.78, 0.78)], col, 0.14)
    cv.line([(0.78, 0.22), (0.22, 0.78)], col, 0.14)


def _ic_plus(cv: Canvas, col, acc) -> None:
    cv.rect(0.425, 0.12, 0.575, 0.88, col)
    cv.rect(0.12, 0.425, 0.88, 0.575, col)


def _ic_bolt(cv: Canvas, col, acc) -> None:
    cv.poly([(0.61, 0.04), (0.21, 0.56), (0.46, 0.56), (0.37, 0.96), (0.80, 0.41), (0.55, 0.41)], col)


def _ic_magnifier(cv: Canvas, col, acc) -> None:
    cv.line([(0.60, 0.60), (0.86, 0.86)], col, 0.12)
    cv.ellipse(0.41, 0.41, 0.31, fill=col)
    cv.ellipse(0.41, 0.41, 0.215, fill=mix(cv.col("paper"), acc, 0.3))
    cv.ellipse(0.345, 0.335, 0.06, fill=cv.col("paper"), cut=False)


def _ic_clock(cv: Canvas, col, acc) -> None:
    cv.ellipse(0.5, 0.5, 0.45, fill=col)
    cv.ellipse(0.5, 0.5, 0.355, fill=cv.col("paper"))
    for a in (0, 90, 180, 270):
        cv.line([_polar(0.5, 0.5, 0.275, a), _polar(0.5, 0.5, 0.315, a)], col, 0.028, cap="butt")
    cv.line([(0.5, 0.5), (0.5, 0.26)], col, 0.05)
    cv.line([(0.5, 0.5), (0.655, 0.585)], col, 0.05)
    cv.ellipse(0.5, 0.5, 0.05, fill=acc, cut=False)


def _ic_envelope(cv: Canvas, col, acc) -> None:
    cv.rect(0.08, 0.24, 0.92, 0.78, col)
    cv.poly([(0.08, 0.78), (0.40, 0.50), (0.60, 0.50), (0.92, 0.78)], shade(col, -0.10), cut=False)
    cv.poly([(0.08, 0.24), (0.92, 0.24), (0.5, 0.60)], shade(col, -0.20), cut=False)
    cv.line([(0.08, 0.24), (0.5, 0.60), (0.92, 0.24)], cv.col("ink"), 0.026)
    cv.ellipse(0.5, 0.585, 0.062, fill=acc)


def _ic_coin(cv: Canvas, col, acc) -> None:
    cv.ellipse(0.5, 0.5, 0.45, fill=col)
    cv.ellipse(0.5, 0.5, 0.36, fill=shade(col, -0.22))
    cv.ellipse(0.5, 0.5, 0.315, fill=shade(col, 0.12))
    cv.poly(_star_pts(0.5, 0.515, 0.19, 5, 0.45), shade(col, -0.3), cut=False)


def _ic_flag(cv: Canvas, col, acc) -> None:
    cv.poly([(0.27, 0.11), (0.88, 0.11), (0.73, 0.30), (0.88, 0.49), (0.27, 0.49)], col)
    cv.line([(0.235, 0.08), (0.235, 0.93)], acc, 0.058)


def _ic_lock(cv: Canvas, col, acc) -> None:
    cv.line(arc(0.5, 0.36, 0.17, 0.19, 180, 360, 20) + [(0.67, 0.50)], acc, 0.085, cap="butt")
    cv.line([(0.33, 0.50), (0.33, 0.36)], acc, 0.085, cap="butt")
    cv.rect(0.21, 0.45, 0.79, 0.91, col, r=0.055)
    cv.ellipse(0.5, 0.63, 0.06, fill=acc, cut=False)
    cv.poly([(0.475, 0.64), (0.525, 0.64), (0.545, 0.78), (0.455, 0.78)], acc, cut=False)


def _ic_play(cv: Canvas, col, acc) -> None:
    cv.poly([(0.26, 0.13), (0.88, 0.5), (0.26, 0.87)], col)


def _ic_target(cv: Canvas, col, acc) -> None:
    paper = cv.col("paper")
    for r, c in ((0.46, col), (0.345, paper), (0.23, col), (0.115, paper)):
        cv.ellipse(0.5, 0.5, r, fill=c)
    cv.ellipse(0.5, 0.5, 0.045, fill=acc, cut=False)


# default (color, accent) per icon: `color` is the dominant area, `accent` the detail
ICON_COLORS = {"lightbulb": ("c2", "ink"), "gear": ("ink", "c2"), "heart": ("c1", "paper"), "pin": ("c1", "paper"),
               "check": ("c3", "paper"), "cross": ("c1", "paper"), "plus": ("c3", "paper"), "bolt": ("c2", "paper"),
               "magnifier": ("ink", "c5"), "clock": ("ink", "c1"), "envelope": ("paper", "c1"), "coin": ("c2", "ink"),
               "flag": ("c1", "ink"), "lock": ("c2", "ink"), "play": ("c1", "paper"), "target": ("c1", "ink")}
ICONS = {"lightbulb": _ic_lightbulb, "gear": _ic_gear, "heart": _ic_heart, "pin": _ic_pin, "check": _ic_check,
         "cross": _ic_cross, "plus": _ic_plus, "bolt": _ic_bolt, "magnifier": _ic_magnifier, "clock": _ic_clock,
         "envelope": _ic_envelope, "coin": _ic_coin, "flag": _ic_flag, "lock": _ic_lock, "play": _ic_play,
         "target": _ic_target}


@draws("icon")
def icon(cv: Canvas, s: A.Icon) -> None:
    base = ICON_COLORS[s.name]
    col, acc = cv.col(s.color, base[0]), cv.col(s.accent, base[1])
    if s.badge is None:
        ICONS[s.name](cv, col, acc)
        return
    cv.ellipse(0.5, 0.5, 0.485, fill=s.badge)
    with cv.view(0.2, 0.2, 0.6):
        ICONS[s.name](cv, col, acc)


@draws("bars")
def bars(cv: Canvas, s: A.Bars) -> None:
    w, n, top = cv.w, len(s.values), 0.04
    base = 0.925 if s.baseline else 0.985
    pitch = (w - 0.1) / n
    peak = max(s.values)
    colors = s.colors or ["c1", "c2", "c3", "c4", "c5"]
    for i, v in enumerate(s.values):
        col = cv.col(colors[i % len(colors)])
        if s.highlight is not None and i != s.highlight:
            col = mix(col, cv.col("paper"), 0.6)
        x0 = 0.05 + i * pitch + pitch * s.gap / 2
        cv.rect(x0, base - max(0.006, v / peak * (base - top)), x0 + pitch * (1 - s.gap), base + 0.004, col)
    if s.baseline:
        cv.rect(0.015, base, w - 0.015, base + 0.03, "ink")


@draws("pie")
def pie(cv: Canvas, s: A.Pie) -> None:
    total = sum(s.values)
    colors = s.colors or ["c1", "c2", "c3", "c4", "c5"]
    live = [(i, v) for i, v in enumerate(s.values) if v > 0]
    gap = s.explode if len(live) > 1 else 0.0
    r, a0 = 0.485 - gap, -90.0
    for i, v in live:
        a1 = a0 + 360.0 * v / total
        mid = math.radians((a0 + a1) / 2)
        cx, cy = 0.5 + gap * math.cos(mid), 0.5 + gap * math.sin(mid)
        n = max(3, int((a1 - a0) / 3))
        outer = arc(cx, cy, r, r, a0, a1, n)
        inner = arc(cx, cy, r * s.donut, r * s.donut, a1, a0, n) if s.donut > 0 else [(cx, cy)]
        if len(live) == 1 and s.donut > 0:
            cv.polys([outer, inner], colors[i % len(colors)])
        else:
            cv.poly(outer + inner, colors[i % len(colors)], cut=False)
        a0 = a1


# ---------------------------------------------------------------- paper & primitives


def _edge(rng: random.Random, style: str, a: tuple[float, float], b: tuple[float, float]) -> list:
    """Points from a to b (b excluded) with the given edge style; the offset is along the outward normal."""
    length = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    nx, ny = uy, -ux  # outward for a clockwise outline in y-down coordinates
    if style == "straight":
        return [a]
    step = {"torn": 0.016, "zigzag": 0.03, "wavy": 0.012}[style]
    n = max(2, int(round(length / step)))
    out, d = [], 0.0
    for k in range(n):
        t = k / n
        if style == "torn":
            d = 0.55 * d + rng.gauss(0, 0.0075)
            off = max(-0.03, min(0.03, d)) if k else 0.0
        elif style == "zigzag":
            off = -0.028 if k % 2 else 0.0
        else:
            off = 0.016 * math.sin(2 * math.pi * t * max(1, round(length / 0.16)))
        out.append((a[0] + ux * length * t + nx * off, a[1] + uy * length * t + ny * off))
    return out


@draws("scrap")
def scrap(cv: Canvas, s: A.Scrap) -> None:
    rng, w, m = cv.rng, cv.w, 0.045
    tilt = rng.uniform(-0.012, 0.012) * cv.jit
    corners = [(m, m + tilt), (w - m, m - tilt), (w - m, 1 - m + tilt), (m, 1 - m - tilt)]
    pts: list = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        pts += _edge(rng, s.edge, a, b)
    col = cv.col(s.color)
    cv.poly(pts, col, cut=(s.edge == "straight"))
    _pattern(cv, s.pattern, cv.col(s.pattern_color) if s.pattern_color else shade(col, -0.14))


@draws("tape")
def tape(cv: Canvas, s: A.Tape) -> None:
    w, col = cv.w, cv.col(s.color)
    left = [(0.03 + (0.045 if k % 2 else 0.0), 0.92 - 0.84 * k / 6) for k in range(7)]
    right = [(w - 0.03 - (0.045 if k % 2 else 0.0), 0.08 + 0.84 * k / 6) for k in range(7)]
    cv.poly(left + right, col, cut=False)
    if s.stripes:
        _pattern(cv, "stripes", shade(col, 0.35))
    cv.fade(s.opacity)


@draws("shape")
def shape(cv: Canvas, s: A.Shape) -> None:
    w, m, rng = cv.w, 0.03, cv.rng
    cx, cy, rx, ry = w / 2, 0.5, w / 2 - m, 0.5 - m
    col = cv.col(s.color)
    if s.shape == "rect":
        cv.rect(m, m, w - m, 1 - m, col)
    elif s.shape == "rounded":
        cv.rect(m, m, w - m, 1 - m, col, r=s.radius * min(w, 1.0), cut=False)
    elif s.shape == "ellipse":
        cv.ellipse(cx, cy, rx, ry, fill=col)
    elif s.shape == "triangle":
        cv.poly([(cx, m), (w - m, 1 - m), (m, 1 - m)], col)
    elif s.shape == "diamond":
        cv.poly([(cx, m), (w - m, cy), (cx, 1 - m), (m, cy)], col)
    elif s.shape == "polygon":
        cv.poly([(cx + rx * math.cos(a), cy + ry * math.sin(a))
                 for a in (math.radians(-90 + 360.0 * i / s.sides) for i in range(s.sides))], col)
    elif s.shape == "ring":
        cv.ellipse(cx, cy, rx, ry, fill=col)
        hole = max(0.02, 1.0 - 2.0 * s.radius)
        cv.ellipse(cx, cy, rx * hole, ry * hole, fill=None)
    elif s.shape == "blob":
        n = 9
        turn = rng.uniform(0, 6.283)
        pts = [(cx + rx * k * math.cos(turn + 2 * math.pi * i / n), cy + ry * k * math.sin(turn + 2 * math.pi * i / n))
               for i, k in ((i, rng.uniform(0.68, 1.0)) for i in range(n))]
        cv.poly(smooth(pts, True, 10), col, cut=False)
    else:  # arch
        top = min(rx, 1 - 2 * m)
        cv.poly(arc(cx, m + top, rx, top, 180, 360, 40) + [(w - m, 1 - m), (m, 1 - m)], col, cut=False)
    _pattern(cv, s.pattern, cv.col(s.pattern_color) if s.pattern_color else shade(col, -0.14))


@draws("drawing")
def drawing(cv: Canvas, s: A.Drawing) -> None:
    vw, vh = s.viewbox
    default_width = 0.02 * vh
    with cv.view(scale=1.0 / vh):
        for it in s.items:
            closed = True
            if it.rect is not None:
                x, y, w, h = it.rect
                outlines = [rect_pts(x, y, x + w, y + h, it.radius)]
            elif it.circle is not None:
                x, y, r = it.circle
                outlines = [arc(x, y, r, r, 0, 360, 72)[:-1]]
            elif it.ellipse is not None:
                x, y, rx, ry = it.ellipse
                outlines = [arc(x, y, rx, ry, 0, 360, 72)[:-1]]
            elif it.polygon is not None:
                outlines = [smooth(it.polygon, True) if it.smooth else list(it.polygon)]
            elif it.line is not None:
                outlines, closed = [smooth(it.line, False) if it.smooth else list(it.line)], False
            else:
                parsed = A.parse_path(it.path)  # type: ignore[arg-type]
                outlines, closed = [p for p, _ in parsed], all(c for _, c in parsed)
            if it.rotate:
                allp = [p for o in outlines for p in o]
                mx = (min(p[0] for p in allp) + max(p[0] for p in allp)) / 2
                my = (min(p[1] for p in allp) + max(p[1] for p in allp)) / 2
                outlines = [rotate(o, it.rotate, mx, my) for o in outlines]
            if it.cut and len(outlines) == 1:
                outlines = [list(cv._cut(outlines[0]))]
            is_line = it.line is not None
            fill = None if it.erase else it.fill if it.fill is not None else ("ink" if it.stroke is None else None)
            if not is_line and (it.erase or fill is not None):
                cv.polys(outlines, fill, it.opacity)
            stroke = it.stroke if it.stroke is not None else ("ink" if is_line and not it.erase else None)
            if stroke is not None or (is_line and it.erase):
                for o in outlines:
                    cv.line(o, None if it.erase else stroke, it.stroke_width or default_width, alpha=it.opacity,
                            closed=closed and not is_line)
