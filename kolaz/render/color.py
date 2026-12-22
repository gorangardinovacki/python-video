"""sRGB <-> linear helpers. Compositing and blurring happen in linear light."""
from __future__ import annotations

import numpy as np

from ..core.schema import parse_color


def _to_linear(v: np.ndarray) -> np.ndarray:
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def _to_srgb(v: np.ndarray) -> np.ndarray:
    return np.where(v <= 0.0031308, v * 12.92, 1.055 * np.power(np.maximum(v, 0), 1 / 2.4) - 0.055)


# uint8 sRGB -> float32 linear
DECODE_LUT = _to_linear(np.arange(256, dtype=np.float64) / 255.0).astype(np.float32)
# 12-bit linear -> float32 sRGB in 0..255 (kept float so grain can be added before rounding)
ENCODE_BITS = 4095
ENCODE_LUT = (_to_srgb(np.arange(ENCODE_BITS + 1, dtype=np.float64) / ENCODE_BITS) * 255.0).astype(np.float32)


def hex_linear(color: str) -> tuple[float, float, float]:
    r, g, b = parse_color(color)
    lin = _to_linear(np.array([r, g, b], dtype=np.float64))
    return float(lin[0]), float(lin[1]), float(lin[2])


def decode_rgba(arr: np.ndarray) -> np.ndarray:
    """uint8 HxWx4 straight-alpha sRGB -> float32 HxWx4 premultiplied linear."""
    out = np.empty(arr.shape, dtype=np.float32)
    a = arr[..., 3].astype(np.float32) / 255.0
    out[..., :3] = DECODE_LUT[arr[..., :3]] * a[..., None]
    out[..., 3] = a
    return out


def encode_rgb(lin: np.ndarray) -> np.ndarray:
    """float32 HxWx3 linear -> float32 HxWx3 sRGB in 0..255."""
    idx = np.clip(lin * ENCODE_BITS + 0.5, 0, ENCODE_BITS).astype(np.uint16)
    return ENCODE_LUT[idx]
