"""Easing curves. Each maps progress p in [0, 1] to an eased value (may overshoot)."""
from __future__ import annotations

import math
from typing import Callable


def _out_back(p: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2


def _in_back(p: float) -> float:
    c1 = 1.70158
    c3 = c1 + 1
    return c3 * p**3 - c1 * p**2


def _out_elastic(p: float) -> float:
    if p <= 0:
        return 0.0
    if p >= 1:
        return 1.0
    c4 = (2 * math.pi) / 3
    return 2 ** (-10 * p) * math.sin((p * 10 - 0.75) * c4) + 1


def _out_bounce(p: float) -> float:
    n1, d1 = 7.5625, 2.75
    if p < 1 / d1:
        return n1 * p * p
    if p < 2 / d1:
        p -= 1.5 / d1
        return n1 * p * p + 0.75
    if p < 2.5 / d1:
        p -= 2.25 / d1
        return n1 * p * p + 0.9375
    p -= 2.625 / d1
    return n1 * p * p + 0.984375


EASINGS: dict[str, Callable[[float], float]] = {
    "linear": lambda p: p,
    "hold": lambda p: 1.0 if p >= 1 else 0.0,
    "inQuad": lambda p: p * p,
    "outQuad": lambda p: 1 - (1 - p) ** 2,
    "inOutQuad": lambda p: 2 * p * p if p < 0.5 else 1 - (-2 * p + 2) ** 2 / 2,
    "inCubic": lambda p: p**3,
    "outCubic": lambda p: 1 - (1 - p) ** 3,
    "inOutCubic": lambda p: 4 * p**3 if p < 0.5 else 1 - (-2 * p + 2) ** 3 / 2,
    "inOutSine": lambda p: -(math.cos(math.pi * p) - 1) / 2,
    "outExpo": lambda p: 1.0 if p >= 1 else 1 - 2 ** (-10 * p),
    "inBack": _in_back,
    "outBack": _out_back,
    "outElastic": _out_elastic,
    "outBounce": _out_bounce,
}

EASE_NAMES = tuple(EASINGS)


def ease(name: str, p: float) -> float:
    p = 0.0 if p < 0 else 1.0 if p > 1 else p
    return EASINGS[name](p)
