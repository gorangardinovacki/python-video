"""2.5D camera maths. Pure functions, no dependencies.

Model
-----
Layers are flat planes parallel to the sensor at depth z. The camera sits at
(cx, cy, cz) looking towards +z. With D = camera.distance:

    d = z - cz                      distance from camera to the layer plane
    s = zoom * D / d                on-screen scale of that plane
    sx = (X - cx) * s               screen units (1 = half the short side)
    px = W/2 + sx * R/2             R = min(W, H)
    py = H/2 - sy * R/2

Parallax falls out of this: a camera move of dx shifts a layer by -dx * s, so
near planes (large s) move more than far ones. A dolly (cz) changes d and thus
the relative sizes; a zoom scales everything equally.

The reference camera (0, 0, -D), zoom 1 sees the z = 0 plane at scale 1, so
world units equal screen units there. Layout given "as the reference camera
sees it" is back-projected with k = (D + z) / D.
"""
from __future__ import annotations

import math

NEAR_FRACTION = 0.02  # layers closer than D * NEAR_FRACTION to the camera are culled


def ref_factor(z: float, D: float) -> float:
    """World size of one screen unit at depth z, seen from the reference camera."""
    return (D + z) / D


def plane_scale(z: float, cam_z: float, zoom: float, D: float) -> tuple[float, float]:
    """(scale, distance) of depth plane z for a camera at cam_z."""
    d = z - cam_z
    if d <= 0:
        return 0.0, d
    return zoom * D / d, d


def project(X: float, Y: float, s: float, cam_x: float, cam_y: float, roll_deg: float) -> tuple[float, float]:
    """World point on a plane with scale s -> screen units."""
    sx, sy = (X - cam_x) * s, (Y - cam_y) * s
    if roll_deg:
        a = math.radians(-roll_deg)  # camera rolls CCW -> image rotates CW
        c, sn = math.cos(a), math.sin(a)
        sx, sy = sx * c - sy * sn, sx * sn + sy * c
    return sx, sy


def to_px(sx: float, sy: float, W: int, H: int) -> tuple[float, float]:
    r2 = min(W, H) / 2
    return W / 2 + sx * r2, H / 2 - sy * r2


def half_extent(W: int, H: int) -> tuple[float, float]:
    """Half size of the frame in screen units."""
    R = min(W, H)
    return W / R, H / R


def cover_factor(cx: float, cy: float, w: float, h: float, rot_deg: float, W: int, H: int) -> float:
    """How much a quad must be scaled about its centre to contain the whole frame.

    <= 1 means the frame is already covered. Exact for rotated quads: the four
    frame corners are mapped into the quad's local axes.
    """
    if w <= 0 or h <= 0:
        return math.inf
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    need = 0.0
    for fx, fy in ((0, 0), (W, 0), (W, H), (0, H)):
        dx, dy = fx - cx, fy - cy
        # inverse of [x] = [ c  s][u]   (see LayerState.corners)
        #            [y]   [-s  c][v]
        u = c * dx - s * dy
        v = s * dx + c * dy
        need = max(need, abs(u) / (w / 2), abs(v) / (h / 2))
    return need
