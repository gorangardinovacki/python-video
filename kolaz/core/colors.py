"""Colour parsing shared by the scenario schema and the built-in art."""
from __future__ import annotations

import re

_HEX = re.compile(r"^#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")


def is_hex(value: object) -> bool:
    return isinstance(value, str) and bool(_HEX.match(value))


def parse_color(value: str) -> tuple[float, float, float]:
    """'#RRGGBB' or '#RGB' -> sRGB floats in [0, 1]."""
    if not is_hex(value):
        raise ValueError(f"colour must be '#RRGGBB' or '#RGB', got {value!r}")
    h = value[1:]
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i : i + 2], 16) / 255.0 for i in (0, 2, 4))  # type: ignore[return-value]
