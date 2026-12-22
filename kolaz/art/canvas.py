"""Drawing surface for the built-in illustrations.

Coordinates are in UNITS: the canvas is 1.0 high and `w` wide (w = aspect ratio),
origin top-left, x right, y DOWN. Everything is drawn antialiased straight at the
target pixel size, so the same spec is crisp at any resolution, and all randomness
comes from one seeded generator, so it is also the same drawing at any resolution.

The pixel buffer is uint8 RGBA with PREMULTIPLIED alpha: drawing an opaque,
antialiased polygon into it is then exactly the 'over' operator, and drawing
with fill=None erases.
"""
from __future__ import annotations

import colorsys
import math
import random
from contextlib import contextmanager
from typing import Iterator, Optional, Sequence

import cv2
import numpy as np

from ..core.colors import parse_color

SHIFT = 4  # sub-pixel bits for cv2 drawing
ONE = 1 << SHIFT
Pt = tuple[float, float]
RGB = tuple[int, int, int]


def rgb255(color: str) -> RGB:
    r, g, b = parse_color(color)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def mix(a: RGB, b: RGB, t: float) -> RGB:
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))  # type: ignore[return-value]


def shade(c: RGB, k: float) -> RGB:
    """k > 0 lightens (keeping hue and saturation, so dark colours do not turn grey), k < 0 darkens."""
    if k < 0:
        return mix(c, (0, 0, 0), -k)
    h, l, s = colorsys.rgb_to_hls(c[0] / 255.0, c[1] / 255.0, c[2] / 255.0)
    r, g, b = colorsys.hls_to_rgb(h, l + (1.0 - l) * k, s)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def luma(c: RGB) -> float:
    return (0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) / 255.0


def arc(cx: float, cy: float, rx: float, ry: float, a0: float, a1: float, n: int = 48) -> list[Pt]:
    """Points on an ellipse from angle a0 to a1 (degrees; 0 = right, 90 = down, since y points down)."""
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def rect_pts(x0: float, y0: float, x1: float, y1: float, r: float = 0.0) -> list[Pt]:
    r = min(r, abs(x1 - x0) / 2, abs(y1 - y0) / 2)
    if r <= 1e-6:
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    n = 10
    return (arc(x1 - r, y0 + r, r, r, -90, 0, n) + arc(x1 - r, y1 - r, r, r, 0, 90, n)
            + arc(x0 + r, y1 - r, r, r, 90, 180, n) + arc(x0 + r, y0 + r, r, r, 180, 270, n))


def rotate(pts: Sequence[Pt], deg: float, cx: float, cy: float) -> list[Pt]:
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]


def bezier(p0: Pt, c1: Pt, c2: Pt, p3: Pt, n: int = 20) -> list[Pt]:
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append((a * p0[0] + b * c1[0] + c * c2[0] + d * p3[0], a * p0[1] + b * c1[1] + c * c2[1] + d * p3[1]))
    return out


def smooth(pts: Sequence[Pt], closed: bool = True, steps: int = 8) -> list[Pt]:
    """Catmull-Rom curve through the points."""
    p = list(pts)
    n = len(p)
    if n < 3:
        return p
    out: list[Pt] = []
    for i in range(n if closed else n - 1):
        p0 = p[(i - 1) % n] if closed or i > 0 else p[0]
        p1, p2 = p[i], p[(i + 1) % n]
        p3 = p[(i + 2) % n] if closed or i + 2 < n else p[-1]
        for k in range(steps):
            t = k / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (3 * b - a - 3 * c + d) * t3)
                for a, b, c, d in zip(p0, p1, p2, p3)))  # type: ignore[arg-type]
    if not closed:
        out.append(p[-1])
    return out


class Canvas:
    def __init__(self, width: int, height: int, palette: dict[str, str], seed: int = 0, jitter: float = 0.5):
        self.W, self.H = max(1, int(width)), max(1, int(height))
        self.w, self.h = self.W / self.H, 1.0
        self.img = np.zeros((self.H, self.W, 4), np.uint8)
        self.pal = palette
        self.seed = seed
        self.rng = random.Random(seed)
        self.jit = jitter
        self._t = (1.0, 0.0, 1.0, 0.0)  # x' = ax*x + bx, y' = ay*y + by (local units -> canvas units)

    # ------------------------------------------------------------------- colours

    def col(self, value, default=None) -> RGB:
        v = default if value is None else value
        if isinstance(v, tuple):
            return v  # type: ignore[return-value]
        return rgb255(self.pal.get(v, v))

    # ---------------------------------------------------------------- transforms

    @contextmanager
    def view(self, x: float = 0.0, y: float = 0.0, scale: float = 1.0, flip_x: bool = False, flip_y: bool = False,
             box: Pt = (1.0, 1.0)) -> Iterator[None]:
        """Draw in a local frame: local (0, 0) lands on (x, y) and one local unit is `scale` units.
        flip_x / flip_y mirror the drawing inside a local box of size `box`."""
        ax, bx, ay, by = self._t
        old = self._t
        nax = ax * scale * (-1 if flip_x else 1)
        nbx = ax * (x + (scale * box[0] if flip_x else 0.0)) + bx
        nay = ay * scale * (-1 if flip_y else 1)
        nby = ay * (y + (scale * box[1] if flip_y else 0.0)) + by
        self._t = (nax, nbx, nay, nby)
        try:
            yield
        finally:
            self._t = old

    def _px(self, pts: Sequence[Pt]) -> np.ndarray:
        a = np.asarray(pts, dtype=np.float64).reshape(-1, 2)
        ax, bx, ay, by = self._t
        out = np.empty_like(a)
        out[:, 0] = (a[:, 0] * ax + bx) * self.H
        out[:, 1] = (a[:, 1] * ay + by) * self.H
        return np.rint(out * ONE).astype(np.int32)

    # ------------------------------------------------------------------- filling

    def _fill(self, polys: Sequence[Sequence[Pt]], fill, alpha: float = 1.0) -> None:
        px = [self._px(p) for p in polys if len(p) >= 3]
        if not px:
            return
        if fill is None:
            cv2.fillPoly(self.img, px, (0, 0, 0, 0), cv2.LINE_AA, SHIFT)
        elif alpha >= 0.999:
            r, g, b = self.col(fill)
            cv2.fillPoly(self.img, px, (r, g, b, 255), cv2.LINE_AA, SHIFT)
        elif alpha > 0.002:
            allp = np.concatenate(px)
            x0 = max(0, int(allp[:, 0].min() >> SHIFT) - 2)
            y0 = max(0, int(allp[:, 1].min() >> SHIFT) - 2)
            x1 = min(self.W, int(allp[:, 0].max() >> SHIFT) + 3)
            y1 = min(self.H, int(allp[:, 1].max() >> SHIFT) + 3)
            if x1 <= x0 or y1 <= y0:
                return
            mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
            off = np.array([x0 * ONE, y0 * ONE], np.int32)
            cv2.fillPoly(mask, [p - off for p in px], 255, cv2.LINE_AA, SHIFT)
            self.paint(mask, fill, alpha, x0, y0)

    def paint(self, mask: np.ndarray, fill, alpha: float = 1.0, x0: int = 0, y0: int = 0) -> None:
        """Lay a colour over the canvas through a uint8 coverage mask placed at (x0, y0)."""
        r, g, b = self.col(fill)
        h, w = mask.shape[:2]
        roi = self.img[y0 : y0 + h, x0 : x0 + w]
        a = (mask.astype(np.float32) * (alpha / 255.0))[..., None]
        src = np.array([r, g, b, 255], np.float32)
        roi[...] = np.rint(roi * (1.0 - a) + src * a).astype(np.uint8)

    def _cut(self, pts: Sequence[Pt]) -> Sequence[Pt]:
        """Scissor imperfection: nudge the corners of a simple polygon."""
        if self.jit <= 0 or len(pts) > 8:
            return pts
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        amp = self.jit * min(0.006, 0.05 * min(max(xs) - min(xs), max(ys) - min(ys)))
        u = self.rng.uniform
        return [(x + u(-amp, amp), y + u(-amp, amp)) for x, y in pts]

    def poly(self, pts: Sequence[Pt], fill, cut: bool = True, alpha: float = 1.0) -> None:
        """Filled polygon. fill=None erases. `cut` applies the hand-cut jitter (simple polygons only)."""
        self._fill([self._cut(pts) if cut else pts], fill, alpha)

    def polys(self, polys: Sequence[Sequence[Pt]], fill, alpha: float = 1.0) -> None:
        """Several outlines filled together with the even-odd rule: inner outlines are holes."""
        self._fill(polys, fill, alpha)

    def rect(self, x0: float, y0: float, x1: float, y1: float, fill, r: float = 0.0, rot: float = 0.0,
             cut: bool = True, alpha: float = 1.0) -> None:
        pts = rect_pts(x0, y0, x1, y1, r)
        if rot:
            pts = rotate(pts, rot, (x0 + x1) / 2, (y0 + y1) / 2)
        self.poly(pts, fill, cut, alpha)

    def ellipse(self, cx: float, cy: float, rx: float, ry: Optional[float] = None, fill=None, cut: bool = True,
                alpha: float = 1.0) -> None:
        """Ellipse (circle when ry is omitted). `cut` gives it a slight hand-cut wobble."""
        ry = rx if ry is None else ry
        n = int(min(240, max(20, 2.5 * max(rx, ry) * abs(self._t[0]) * self.H)))
        k1 = k2 = 0.0
        if cut and self.jit > 0:
            k1, k2 = self.jit * self.rng.uniform(0.006, 0.014), self.jit * self.rng.uniform(0.004, 0.010)
        p1, p2 = self.rng.uniform(0, 6.283), self.rng.uniform(0, 6.283)
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            m = 1.0 + k1 * math.sin(2 * a + p1) + k2 * math.sin(3 * a + p2)
            pts.append((cx + rx * m * math.cos(a), cy + ry * m * math.sin(a)))
        self._fill([pts], fill, alpha)

    def line(self, pts: Sequence[Pt], fill, width: float, cap: str = "round", alpha: float = 1.0,
             closed: bool = False) -> None:
        """Stroke a polyline with a constant width (round joins; round or butt caps)."""
        p = list(pts) + ([pts[0]] if closed else [])
        hw = width / 2
        parts: list[list[Pt]] = []
        for (xa, ya), (xb, yb) in zip(p, p[1:]):
            d = math.hypot(xb - xa, yb - ya)
            if d < 1e-9:
                continue
            nx, ny = -(yb - ya) / d * hw, (xb - xa) / d * hw
            parts.append([(xa + nx, ya + ny), (xb + nx, yb + ny), (xb - nx, yb - ny), (xa - nx, ya - ny)])
        joints = p if (cap == "round" or closed) else p[1:-1]
        parts += [arc(x, y, hw, hw, 0, 360, 16)[:-1] for x, y in joints]
        if fill is not None and alpha >= 0.999:
            for part in parts:
                self._fill([part], fill)
            return
        mask = np.zeros((self.H, self.W), np.uint8)
        for part in parts:
            cv2.fillPoly(mask, [self._px(part)], 255, cv2.LINE_AA, SHIFT)
        if fill is None:
            self.img[...] = (self.img.astype(np.uint16) * (255 - mask)[..., None] // 255).astype(np.uint8)
        else:
            self.paint(mask, fill, alpha)

    # ---------------------------------------------------------- gradients & glow

    def gradient(self, colors: Sequence[RGB]) -> None:
        """Opaque vertical gradient over the whole canvas, colours evenly spaced from top to bottom."""
        stops = np.linspace(0.0, 1.0, len(colors))
        y = (np.arange(self.H, dtype=np.float32) + 0.5) / self.H
        cols = np.asarray(colors, np.float32)
        ramp = np.stack([np.interp(y, stops, cols[:, c]) for c in range(3)], axis=1)
        self.img[..., :3] = np.rint(ramp)[:, None, :].astype(np.uint8)
        self.img[..., 3] = 255

    def glow(self, cx: float, cy: float, radius: float, fill, strength: float = 0.5) -> None:
        """Soft round glow (gaussian falloff) laid over the canvas."""
        ax, bx, ay, by = self._t
        px, py, pr = (cx * ax + bx) * self.H, (cy * ay + by) * self.H, max(1.0, radius * abs(ax) * self.H)
        x0, x1 = max(0, int(px - 2.6 * pr)), min(self.W, int(px + 2.6 * pr) + 1)
        y0, y1 = max(0, int(py - 2.6 * pr)), min(self.H, int(py + 2.6 * pr) + 1)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        fall = np.exp(-(((xx - px) ** 2 + (yy - py) ** 2) / (pr * pr)))
        self.paint(np.rint(fall * 255).astype(np.uint8), fill, strength, x0, y0)

    # ---------------------------------------------------------------- compositing

    def sub(self) -> "Canvas":
        """A blank canvas of the same size sharing palette, random stream and transform. Combine with over/atop."""
        c = Canvas.__new__(Canvas)
        c.__dict__.update(self.__dict__)
        c.img = np.zeros_like(self.img)
        return c

    def over(self, top: "Canvas", alpha: float = 1.0) -> None:
        t = top.img.astype(np.float32) * alpha
        self.img[...] = np.rint(t + self.img * (1.0 - t[..., 3:4] / 255.0)).astype(np.uint8)

    def atop(self, top: "Canvas", alpha: float = 1.0) -> None:
        """Lay `top` over this canvas only where this canvas is already painted (patterns, two-tone shapes)."""
        t = top.img.astype(np.float32) * (alpha / 255.0) * self.img[..., 3:4]
        self.img[...] = np.rint(t + self.img * (1.0 - t[..., 3:4] / 255.0)).astype(np.uint8)

    def fade(self, alpha: float) -> None:
        self.img[...] = np.rint(self.img * float(alpha)).astype(np.uint8)

    # -------------------------------------------------------------------- finish

    def finish(self, texture: float = 0.5, size: Optional[tuple[int, int]] = None) -> np.ndarray:
        """Add paper mottle and return uint8 RGBA with STRAIGHT alpha. `size` (w, h) scales a supersampled canvas down."""
        img = self.img
        if size is not None and size != (self.W, self.H):
            img = cv2.resize(img, size, interpolation=cv2.INTER_AREA)  # premultiplied, so averaging is correct
        h, w = img.shape[:2]
        img = img.astype(np.float32)
        a = img[..., 3:4]
        if texture > 0:
            img[..., :3] = np.minimum(img[..., :3] * paper_texture(w, h, self.seed, texture)[..., None], a)
        rgb = np.where(a > 0, img[..., :3] * 255.0 / np.maximum(a, 1.0), 0.0)
        return np.concatenate([np.clip(np.rint(rgb), 0, 255), a], axis=2).astype(np.uint8)


def paper_texture(width: int, height: int, seed: int, amount: float) -> np.ndarray:
    """Multiplicative mottle around 1.0. Built on a grid tied to the drawing's height, so it looks the same at any size."""
    rng = np.random.default_rng(seed + 7919)

    def layer(cells: int, interp: int) -> np.ndarray:
        gw = int(min(4096, max(2, round(cells * width / height))))
        g = rng.standard_normal((cells, gw)).astype(np.float32)
        how = interp if height >= cells else cv2.INTER_AREA
        return cv2.resize(g, (width, height), interpolation=how)

    tex = 0.035 * layer(220, cv2.INTER_LINEAR) + 0.036 * layer(36, cv2.INTER_CUBIC)
    return (1.0 + amount * tex).astype(np.float32)
