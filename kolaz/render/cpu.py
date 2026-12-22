"""Reference renderer: numpy + OpenCV, no GPU needed.

Slower than the GL renderer but simple, and the two are tested against each
other. Each layer is warped into a small region of interest, blurred there,
and composited with premultiplied "over" in linear light.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

from ..assets.prepare import AssetStore
from ..core.dof import blur_downscale
from ..core.state import FrameState, LayerState, ScenePass
from ..core.timeline import Timeline
from .base import GRAIN_GAIN, TransitionPlan, grain_crop, transition_plan, vignette_map
from .color import encode_rgb, hex_linear


def warp(levels: list[np.ndarray], cx: float, cy: float, qw: float, qh: float, rot_deg: float,
         x0: int, y0: int, k: int, rw: int, rh: int) -> np.ndarray:
    """Draw a textured quad (centre, size, CCW rotation; frame pixels) into an ROI buffer.

    The ROI starts at (x0, y0) in the frame and is `k` times smaller than the frame.
    A mip level close to 1 texel per destination pixel is used to avoid aliasing.
    """
    tw0 = levels[0].shape[1]
    texels_per_px = tw0 / max(qw / k, 1e-6)
    level = min(len(levels) - 1, max(0, int(round(math.log2(max(texels_per_px, 1e-6))))))
    tex = levels[level]
    th, tw = tex.shape[:2]
    c, s = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
    ax, ay = qw / tw, qh / th  # frame px per texel
    u0, v0 = 0.5 * ax - qw / 2, 0.5 * ay - qh / 2  # local position of texel (0, 0)
    m = np.array([
        [c * ax / k, s * ay / k, (cx + c * u0 + s * v0 - x0) / k - 0.5],
        [-s * ax / k, c * ay / k, (cy - s * u0 + c * v0 - y0) / k - 0.5],
    ], dtype=np.float64)
    return cv2.warpAffine(tex, m, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def gaussian(buf: np.ndarray, sigma: float) -> np.ndarray:
    k = 2 * int(math.ceil(3 * sigma)) + 1
    return cv2.GaussianBlur(buf, (k, k), sigma, borderType=cv2.BORDER_REPLICATE)


def _roll(img: np.ndarray, shift: tuple[int, int]) -> np.ndarray:
    if shift == (0, 0):
        return img
    return np.roll(img, (shift[1], shift[0]), axis=(0, 1))


def mix_passes(a: np.ndarray, b: np.ndarray, plan: TransitionPlan) -> np.ndarray:
    a, b = _roll(a, plan.shift_a), _roll(b, plan.shift_b)
    m = plan.mask
    out = a + (b - a) * m[..., 0:1]
    out *= 1.0 - m[..., 2:3]
    out += (np.array(plan.band_color, np.float32) - out) * m[..., 1:2]
    return out


def finish(canvas: np.ndarray, state: FrameState) -> np.ndarray:
    """Linear float canvas -> uint8 sRGB, with vignette and grain."""
    H, W = canvas.shape[:2]
    if state.vignette > 0:
        canvas = canvas * (1.0 - state.vignette * vignette_map(W, H))[..., None]
    out = encode_rgb(canvas)
    if state.grain > 0:
        out = out + grain_crop(W, H, state.grain_index)[..., None] * (state.grain * GRAIN_GAIN * 255.0)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)


class CpuRenderer:
    name = "cpu"

    def __init__(self, tl: Timeline, store: AssetStore | None = None):
        self.tl = tl
        self.store = store or AssetStore(tl)

    def close(self) -> None:
        self.store.release()

    def retain(self, keys: set[str]) -> None:
        """Free prepared assets that are not in `keys` (called when the scene changes)."""
        self.store.release(keep=keys)

    def render(self, state: FrameState) -> np.ndarray:
        W, H = state.width, state.height
        canvases = [self.render_pass(p, W, H) for p in state.passes]
        if state.transition is not None and len(canvases) == 2:
            canvas = mix_passes(canvases[0], canvases[1], transition_plan(state.transition, W, H))
        else:
            canvas = canvases[0]
        return finish(canvas, state)

    def render_pass(self, p: ScenePass, W: int, H: int) -> np.ndarray:
        canvas = np.empty((H, W, 3), dtype=np.float32)
        canvas[...] = hex_linear(p.background)
        for ls in p.layers:
            self._layer(canvas, ls, W, H)
        return canvas

    def _layer(self, canvas: np.ndarray, ls: LayerState, W: int, H: int) -> None:
        asset = self.store.get(ls.asset)
        if ls.fill:
            canvas *= 1.0 - ls.opacity
            canvas += np.array(asset.fill_color, np.float32) * ls.opacity
            return
        k = blur_downscale(ls.blur_px)
        sigma = ls.blur_px / k
        px, py = 1 + 2 * asset.pad_x, 1 + 2 * asset.pad_y
        sh = ls.shadow if asset.shadow is not None else None

        pts = ls.corners(ls.w * asset.pad_x, ls.h * asset.pad_y)
        if sh is not None:
            c, s = math.cos(math.radians(ls.rot_deg)), math.sin(math.radians(ls.rot_deg))
            hw, hh = sh.w * px / 2, sh.h * py / 2
            pts += [(sh.cx + c * u + s * v, sh.cy - s * u + c * v) for u, v in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))]
        margin = 3 * ls.blur_px + 2
        xs, ys = zip(*pts)
        x0 = max(0, int(math.floor(min(xs) - margin)))
        y0 = max(0, int(math.floor(min(ys) - margin)))
        x1 = min(W, int(math.ceil(max(xs) + margin)))
        y1 = min(H, int(math.ceil(max(ys) + margin)))
        if x1 <= x0 or y1 <= y0:
            return
        x0, y0 = (x0 // k) * k, (y0 // k) * k
        rw, rh = -(-(x1 - x0) // k), -(-(y1 - y0) // k)

        lay = warp(asset.rgba, ls.cx, ls.cy, ls.w * px, ls.h * py, ls.rot_deg, x0, y0, k, rw, rh)
        if ls.opacity < 1.0:
            lay *= ls.opacity
        if sh is not None:
            cov = warp(asset.shadow, sh.cx, sh.cy, sh.w * px, sh.h * py, ls.rot_deg, x0, y0, k, rw, rh)  # type: ignore[arg-type]
            cov *= sh.opacity
            buf = np.empty_like(lay)
            col = hex_linear(sh.color)
            for i in range(3):
                buf[..., i] = cov * col[i]
            buf[..., 3] = cov
            buf *= 1.0 - lay[..., 3:4]
            buf += lay
        else:
            buf = lay
        if sigma >= 0.3:
            buf = gaussian(buf, sigma)
        if k > 1:
            buf = cv2.resize(buf, (rw * k, rh * k), interpolation=cv2.INTER_LINEAR)
        xe, ye = min(x0 + rw * k, W), min(y0 + rh * k, H)
        src = buf[: ye - y0, : xe - x0]
        dst = canvas[y0:ye, x0:xe]
        dst *= 1.0 - src[..., 3:4]
        dst += src[..., :3]
