"""What every renderer shares: the protocol, transition plans, grain and vignette.

Anything that must look identical in the CPU and GL renderers is computed here
in numpy and handed to both.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from functools import lru_cache
from typing import Protocol

import numpy as np

from ..core.state import FrameState, TransitionState
from .color import hex_linear

GRAIN_TILE = 512
GRAIN_GAIN = 0.15  # style.grain 1.0 -> noise std of 15% of full scale


class Renderer(Protocol):
    name: str

    def render(self, state: FrameState) -> np.ndarray:
        """Draw one frame. Returns uint8 HxWx3 sRGB."""
        ...

    def close(self) -> None: ...


# ---------------------------------------------------------------------------- grain


@lru_cache(maxsize=1)
def grain_tile() -> np.ndarray:
    import cv2

    rng = np.random.default_rng(20240607)
    noise = rng.standard_normal((GRAIN_TILE, GRAIN_TILE)).astype(np.float32)
    pad = 8  # blur with wrap-around so the tile stays seamless
    soft = cv2.GaussianBlur(np.pad(noise, pad, mode="wrap"), (0, 0), 0.75)[pad:-pad, pad:-pad]
    soft /= float(soft.std())
    return np.clip(soft, -2.5, 2.5).astype(np.float32)


def grain_offset(index: int) -> tuple[int, int]:
    return (index * 197) % GRAIN_TILE, (index * 353) % GRAIN_TILE


@lru_cache(maxsize=2)
def _grain_field(W: int, H: int) -> np.ndarray:
    reps = (math.ceil((H + GRAIN_TILE) / GRAIN_TILE), math.ceil((W + GRAIN_TILE) / GRAIN_TILE))
    return np.tile(grain_tile(), reps)


def grain_crop(W: int, H: int, index: int) -> np.ndarray:
    ox, oy = grain_offset(index)
    return _grain_field(W, H)[oy : oy + H, ox : ox + W]


# ------------------------------------------------------------------------- vignette

VIGNETTE_INNER, VIGNETTE_OUTER = 0.35, 1.0


@lru_cache(maxsize=2)
def vignette_map(W: int, H: int) -> np.ndarray:
    """0 at the centre .. 1 in the corners, smoothstepped; multiply colour by (1 - amount * map)."""
    x = (np.arange(W, dtype=np.float32) + 0.5 - W / 2) / (W / 2)
    y = (np.arange(H, dtype=np.float32) + 0.5 - H / 2) / (H / 2)
    r = np.sqrt(x[None, :] ** 2 + y[:, None] ** 2) / math.sqrt(2.0)
    t = np.clip((r - VIGNETTE_INNER) / (VIGNETTE_OUTER - VIGNETTE_INNER), 0.0, 1.0)
    return (t * t * (3 - 2 * t)).astype(np.float32)


# ---------------------------------------------------------------------- transitions


@dataclass
class TransitionPlan:
    """How to combine pass A (outgoing) and pass B (incoming).

    mask[..., 0] mix towards B, mask[..., 1] opacity of the colour band drawn on
    top, mask[..., 2] darkening applied before the band. The mask is (1|H, 1|W, 3)
    and broadcasts over the frame.
    out = lerp(A', B', mix) * (1 - shade); out = lerp(out, band_color, band)
    where A', B' are the passes shifted by whole pixels.
    """

    mask: np.ndarray
    shift_a: tuple[int, int]
    shift_b: tuple[int, int]
    band_color: tuple[float, float, float]


def _smooth(t: np.ndarray) -> np.ndarray:
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=8)
def _torn_profile(n: int, amp: float, seed: int) -> np.ndarray:
    """Deterministic jagged 1D profile in [-amp, amp], like a torn paper edge."""
    rng = np.random.default_rng(1000 + seed)
    x = np.arange(n, dtype=np.float32)
    out = np.zeros(n, dtype=np.float32)
    for period, weight in ((n / 3.0, 0.55), (n / 11.0, 0.28), (n / 37.0, 0.12), (max(3.0, n / 140.0), 0.05)):
        knots = int(math.ceil(n / period)) + 2
        vals = rng.uniform(-1, 1, knots).astype(np.float32)
        out += weight * np.interp(x / period, np.arange(knots), vals).astype(np.float32)
    return out * amp


def _oriented(mask_left: np.ndarray, direction: str) -> np.ndarray:
    """A mask built for an edge travelling left -> the requested direction."""
    if direction == "left":
        return mask_left
    if direction == "right":
        return mask_left[:, ::-1]
    m = np.transpose(mask_left, (1, 0, 2))  # edge now travels up
    return m if direction == "up" else m[::-1]


def transition_plan(tr: TransitionState, W: int, H: int) -> TransitionPlan:
    p = min(1.0, max(0.0, tr.progress))
    R = min(W, H)
    band = hex_linear(tr.color)
    horizontal = tr.dir in ("left", "right")
    L, M = (W, H) if horizontal else (H, W)  # L: along travel, M: across

    if tr.type == "crossfade":
        return TransitionPlan(np.array([[[p, 0, 0]]], np.float32), (0, 0), (0, 0), band)

    if tr.type == "dip":
        return TransitionPlan(
            np.array([[[1.0 if p >= 0.5 else 0.0, 1 - abs(2 * p - 1), 0]]], np.float32), (0, 0), (0, 0), band)

    if tr.type == "push":
        s = int(round(p * L))
        m = np.zeros((1, L, 3), np.float32)
        m[0, L - s :, 0] = 1.0  # built for content moving left
        mask = _oriented(m, tr.dir)
        sign = -1 if tr.dir in ("left", "up") else 1
        shift_a = (sign * s, 0) if horizontal else (0, sign * s)
        # B starts one frame-length away on the opposite side and follows A
        shift_b = (sign * (s - L), 0) if horizontal else (0, sign * (s - L))
        return TransitionPlan(np.ascontiguousarray(mask), shift_a, shift_b, band)

    x = np.arange(L, dtype=np.float32) + 0.5
    if tr.type == "wipe":
        soft = 0.04 * R
        edge = (L + 2 * soft) * (1 - p) - soft
        m = np.zeros((1, L, 3), np.float32)
        m[0, :, 0] = _smooth((x - (edge - soft)) / (2 * soft))
        return TransitionPlan(np.ascontiguousarray(_oriented(m, tr.dir)), (0, 0), (0, 0), band)

    # paper_wipe: a torn sheet carrying scene B slides over A, with a paper fringe and a soft shadow
    amp, bw, sh = 0.05 * R, 0.03 * R, 0.035 * R
    outer = _torn_profile(M, amp, tr.seed)[:, None]
    inner = _torn_profile(M, bw * 0.45, tr.seed + 77)[:, None]
    start, end = L + amp + 2, -(amp + bw * 1.5 + 2)
    edge = start + (end - start) * p + outer  # (M, 1)
    xx = x[None, :]
    m = np.zeros((M, L, 3), np.float32)
    mix = np.clip(xx - (edge + bw + inner) + 0.5, 0.0, 1.0)
    on_sheet = np.clip(xx - edge + 0.5, 0.0, 1.0)
    m[..., 0] = mix
    m[..., 1] = on_sheet * (1 - mix)
    m[..., 2] = 0.4 * np.exp(-np.maximum(edge - xx, 0.0) / sh) * (1 - on_sheet)
    return TransitionPlan(np.ascontiguousarray(_oriented(m, tr.dir)), (0, 0), (0, 0), band)
