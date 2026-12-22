"""Depth of field for flat layers.

Because every layer is a plane parallel to the sensor, defocus is uniform
across a layer: one blur radius per layer, no depth map needed.

Thin-lens circle of confusion, normalised so `aperture` is in screen units:

    coc = aperture * zoom * D * |d - d_f| / (d * d_f)

d is the layer distance, d_f the focus distance, D the rest distance. The
formula is asymmetric on purpose: a layer at half the focus distance blurs as
much as one infinitely far away, so things too close to the camera go soft
much faster than the deep background.
"""
from __future__ import annotations

import math

SIGMA_PER_RADIUS = 0.5  # gaussian sigma that looks like a disc of this radius


def coc(d: float, d_focus: float, aperture: float, D: float, zoom: float = 1.0, max_blur: float = math.inf) -> float:
    """Circle-of-confusion radius in screen units."""
    if aperture <= 0 or d <= 0 or d_focus <= 0:
        return 0.0
    return min(max_blur, aperture * zoom * D * abs(d - d_focus) / (d * d_focus))


def sigma_px(coc_units: float, extra_units: float, W: int, H: int) -> tuple[float, float]:
    """(gaussian sigma px, coc radius px). `extra_units` is a constant per-layer blur added in quadrature."""
    r2 = min(W, H) / 2
    radius = coc_units * r2
    sigma = math.hypot(radius * SIGMA_PER_RADIUS, extra_units * r2 * SIGMA_PER_RADIUS)
    return sigma, radius


def blur_downscale(sigma: float) -> int:
    """Power-of-two factor to shrink a buffer before blurring so the kernel stays small.

    Both renderers use this, so they blur on the same grid.
    """
    if sigma <= 4.0:
        return 1
    return min(8, 2 ** math.ceil(math.log2(sigma / 4.0)))
