"""Turn a layer's source (image, text, colour, built-in art) into render-ready textures.

Everything expensive that does not change per frame is baked here once:
resize to the largest size the layer ever has on screen, premultiplied linear
colour, the paper cut-out edge, and the soft shadow silhouette.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np
from PIL import Image, ImageOps

from ..core.timeline import Timeline
from ..render.color import decode_rgba, hex_linear

MAX_TEXTURE = 8192
Image.MAX_IMAGE_PIXELS = 400_000_000  # large scans are fine; they are downscaled on load


@dataclass
class PreparedAsset:
    key: str
    rgba: list[np.ndarray]  # mip pyramid: float32 HxWx4, premultiplied linear, padded
    shadow: Optional[list[np.ndarray]]  # mip pyramid: float32 HxW coverage of the soft shadow
    pad_x: float  # transparent padding on each side, as a fraction of the content width
    pad_y: float
    fill_color: Optional[tuple[float, float, float]] = None  # linear RGB for LayerState.fill layers

    @property
    def size(self) -> tuple[int, int]:
        h, w = self.rgba[0].shape[:2]
        return w, h

    def nbytes(self) -> int:
        return sum(a.nbytes for a in self.rgba) + sum(a.nbytes for a in (self.shadow or []))


def _pyramid(img: np.ndarray) -> list[np.ndarray]:
    levels = [img]
    while min(levels[-1].shape[:2]) > 4 and len(levels) < 12:
        h, w = levels[-1].shape[:2]
        levels.append(cv2.resize(levels[-1], (max(1, w // 2), max(1, h // 2)), interpolation=cv2.INTER_AREA))
    return levels


def load_rgba(path: str, target_w: int, target_h: int) -> np.ndarray:
    """Load an image as uint8 RGBA, downscaled (never upscaled) to about the target size."""
    with Image.open(path) as im:
        if im.format == "JPEG":
            im.draft("RGB", (target_w, target_h))
        im = ImageOps.exif_transpose(im).convert("RGBA")
        sw, sh = im.size
        scale = min(1.0, max(target_w / sw, target_h / sh), MAX_TEXTURE / max(sw, sh))
        if scale < 0.999:
            # Pillow premultiplies RGBA internally for resampling, so no dark fringes
            im = im.resize((max(1, round(sw * scale)), max(1, round(sh * scale))), Image.LANCZOS, reducing_gap=2.0)
        return np.asarray(im, dtype=np.uint8)


def bake_edge(img: np.ndarray, edge_px: float, color_linear: tuple[float, float, float]) -> np.ndarray:
    """Slide a paper-coloured outline of width `edge_px` under a premultiplied image."""
    a = img[..., 3]
    transparent = (a < 0.5).astype(np.uint8)
    if not transparent.any() or transparent.all():
        return img
    dist = cv2.distanceTransform(transparent, cv2.DIST_L2, 5)  # px to the nearest opaque pixel
    ea = np.clip(edge_px - dist + 0.5, 0.0, 1.0).astype(np.float32)
    ea[dist == 0] = 1.0
    under = (1.0 - a) * ea
    out = img.copy()
    for c in range(3):
        out[..., c] += under * color_linear[c]
    out[..., 3] += under
    return out


def blur_gray(img: np.ndarray, sigma: float) -> np.ndarray:
    if sigma < 0.3:
        return img
    k = 2 * int(math.ceil(3 * sigma)) + 1
    return cv2.GaussianBlur(img, (k, k), sigma, borderType=cv2.BORDER_CONSTANT)


class AssetStore:
    """Prepares assets on demand and caches them. Keys are '<scene id>/<layer id>'."""

    def __init__(self, tl: Timeline):
        if not tl.runtimes:
            from ..core.evaluate import prepare

            prepare(tl)
        self.tl = tl
        self._layers = {lr.rl.key: lr for rt in tl.runtimes for lr in rt.layers}
        self._cache: dict[str, PreparedAsset] = {}

    def get(self, key: str) -> PreparedAsset:
        asset = self._cache.get(key)
        if asset is None:
            asset = self._cache[key] = self._prepare(key)
        return asset

    def release(self, keep: set[str] | None = None) -> list[str]:
        """Drop cached assets not in `keep`. Returns the keys that were dropped."""
        dropped = [k for k in self._cache if keep is None or k not in keep]
        for k in dropped:
            del self._cache[k]
        return dropped

    def _prepare(self, key: str) -> PreparedAsset:
        lr = self._layers[key]
        spec = lr.spec
        tl = self.tl
        stats = tl.stats["layers"][key]
        need_w = int(min(MAX_TEXTURE, max(8, math.ceil(stats.max_w_px))))
        need_h = int(min(MAX_TEXTURE, max(8, math.ceil(stats.max_h_px))))
        base_dir = str(tl.scenario.base_dir)
        if lr.is_fill:
            return PreparedAsset(key, [np.zeros((1, 1, 4), np.float32)], None, 0.0, 0.0, hex_linear(spec.color))

        if spec.kind == "image":
            rgba8 = load_rgba(str(tl.scenario.resolve_path(spec.src)), need_w, need_h)
        elif spec.kind == "text":
            from .text import render_text

            rgba8 = np.asarray(render_text(spec.text_spec(), base_dir, min(need_h, 4096)), dtype=np.uint8)
        elif spec.kind == "art":
            from ..art import render_spec

            # drawn at exactly the largest size it has on screen: sharp at any output resolution.
            # Both sides are capped together: the drawer takes its proportions from the pixel size.
            aw, ah = stats.max_w_px, stats.max_h_px
            if aw < 1 or ah < 1:  # never on screen
                aw, ah = 64.0 * lr.rl.aspect, 64.0
            k = min(1.0, MAX_TEXTURE / max(aw, ah))
            rgba8 = render_spec(spec.art, max(8, round(aw * k)), max(8, round(ah * k)), tl.scenario.style.palette)
        else:
            from ..core.schema import parse_color

            r, g, b = (int(round(c * 255)) for c in parse_color(spec.color))
            rgba8 = np.empty((need_h, need_w, 4), dtype=np.uint8)
            rgba8[...] = (r, g, b, 255)

        content = decode_rgba(rgba8)
        ch, cw = content.shape[:2]
        # pixels per screen unit (at the reference camera) in this texture
        ref_h = lr.ref_h * spec.scale * lr.cover_mult
        px_per_unit = ch / ref_h if ref_h > 0 else 0.0
        edge_px = lr.edge_cfg.width * px_per_unit if lr.edge_cfg else 0.0
        soft_px = lr.shadow_cfg.softness * px_per_unit if lr.shadow_cfg else 0.0
        pad = int(math.ceil(edge_px + 3 * soft_px)) + 2
        pad = min(pad, max(cw, ch))

        img = np.zeros((ch + 2 * pad, cw + 2 * pad, 4), dtype=np.float32)
        img[pad : pad + ch, pad : pad + cw] = content
        if lr.edge_cfg and edge_px > 0.05:
            img = bake_edge(img, edge_px, hex_linear(lr.edge_cfg.color))
        shadow = None
        if lr.shadow_cfg:
            shadow = _pyramid(blur_gray(np.ascontiguousarray(img[..., 3]), soft_px))
        return PreparedAsset(key, _pyramid(img), shadow, pad / cw, pad / ch)
