"""Built-in illustrations: the parameters of every shape, palettes and aspect ratios.

This module is data only (pydantic, no drawing). `kolaz.art` turns a spec into
pixels. A layer uses one with `"art": {"kind": "balloon", ...}` or the short
form `"art": "balloon"`.

Colours in a spec are '#RRGGBB' or a PALETTE TOKEN (`ink`, `paper`, `light`,
`wood`, `c1`..`c5`, `sky1`..`sky3`, `land1`, `land2`). Tokens follow the
palette (`style.palette`, or `palette` on one art), so one line restyles every
illustration in the video.

Adding a shape: one model here (with `kind`, SUMMARY and, if needed, ASPECT /
FLEXIBLE), listed in `_MODELS`, plus one drawer in `kolaz/art/shapes.py`.
"""
from __future__ import annotations

import re
from typing import Annotated, Any, ClassVar, Literal, Optional, Union

from pydantic import AfterValidator, BaseModel, BeforeValidator, ConfigDict, Field, model_validator

from .colors import is_hex, parse_color

# ------------------------------------------------------------------------- palettes

PaletteName = Literal["sunset", "day", "night", "pastel", "retro", "mono"]

PALETTES: dict[str, dict[str, Any]] = {
    "sunset": {"ink": "#2D3047", "paper": "#F7F3EA", "light": "#FFE5A0", "wood": "#6B4226",
               "colors": ["#E4572E", "#F3A712", "#588B8B", "#F28F3B", "#93B7BE"],
               "sky": ["#264678", "#608CAA", "#F2B279"], "land": ["#5B7C99", "#3E6B5C"]},
    "day": {"ink": "#263238", "paper": "#FBFAF5", "light": "#FFE08A", "wood": "#7A5230",
            "colors": ["#E63946", "#F4A261", "#2A9D8F", "#457B9D", "#E9C46A"],
            "sky": ["#3F8FD6", "#8CC8EE", "#DFF2F8"], "land": ["#8CC084", "#4E9A63"]},
    "night": {"ink": "#0E1428", "paper": "#E9EDF5", "light": "#FFD76A", "wood": "#3B2A22",
              "colors": ["#3D5A80", "#7B6CA8", "#2F6F7E", "#A0527A", "#5C7FA3"],
              "sky": ["#0B1026", "#1A2456", "#3B3F7C"], "land": ["#22335C", "#162242"]},
    "pastel": {"ink": "#4A4E69", "paper": "#FFFDF7", "light": "#FFE9A8", "wood": "#A9826A",
               "colors": ["#F4A6A6", "#F6C99F", "#A8D5BA", "#A7C7E7", "#C9B6E4"],
               "sky": ["#A9CCEE", "#DCE9F6", "#FDE8D7"], "land": ["#B9DDBF", "#8FC49F"]},
    "retro": {"ink": "#2B2118", "paper": "#F3E9D2", "light": "#F6C453", "wood": "#7A4B2A",
              "colors": ["#C8553D", "#E08E36", "#588B8B", "#2E5266", "#D9A441"],
              "sky": ["#EAD7A4", "#F0C27B", "#E9965A"], "land": ["#A9853F", "#6B6F3A"]},
    "mono": {"ink": "#1B1B1B", "paper": "#F2EEE3", "light": "#F2EEE3", "wood": "#4A4A48",
             "colors": ["#D9372A", "#3A3A3A", "#8A877F", "#5E5C57", "#C4C0B6"],
             "sky": ["#C9C5B9", "#DDD9CD", "#EEEADF"], "land": ["#9A978E", "#5E5C57"]},
}
DEFAULT_PALETTE = "sunset"
TOKENS = ("ink", "paper", "light", "wood", "c1", "c2", "c3", "c4", "c5", "sky1", "sky2", "sky3", "land1", "land2")
TOKEN_DOC = "'#RRGGBB' or a palette token: " + ", ".join(TOKENS)


def _check_hex(v: str) -> str:
    parse_color(v)
    return v


def _check_color(v: str) -> str:
    if v in TOKENS or is_hex(v):
        return v
    raise ValueError(f"colour must be {TOKEN_DOC}; got {v!r}")


Hex = Annotated[str, AfterValidator(_check_hex)]
Color = Annotated[str, AfterValidator(_check_color)]
Vec2 = tuple[float, float]


class _M(BaseModel):
    model_config = ConfigDict(extra="forbid")


class PaletteSpec(_M):
    """A named palette, optionally with some of its colours replaced (brand colours)."""

    base: PaletteName = Field(DEFAULT_PALETTE, description="Palette to start from.")
    ink: Optional[Hex] = Field(None, description="Dark neutral: silhouettes, lines, unlit windows.")
    paper: Optional[Hex] = Field(None, description="Light neutral: clouds, sails, highlights.")
    light: Optional[Hex] = Field(None, description="Warm light: sun, lit windows, bulbs.")
    wood: Optional[Hex] = Field(None, description="Trunks, masts, baskets.")
    colors: Optional[list[Hex]] = Field(None, min_length=1, max_length=5,
                                        description="Accent colours c1..c5 (fewer than 5 are cycled).")
    sky: Optional[list[Hex]] = Field(None, min_length=2, max_length=3, description="Sky gradient, top to bottom.")
    land: Optional[list[Hex]] = Field(None, min_length=1, max_length=2, description="Far and near ground colour.")


def _palette_from_name(v: Any) -> Any:
    return {"base": v} if isinstance(v, str) else v


PaletteRef = Annotated[PaletteSpec, BeforeValidator(_palette_from_name)]


def resolve_palette(ref: PaletteSpec | str | None = None) -> dict[str, str]:
    """Palette name or spec -> {token: '#RRGGBB'} for every token."""
    spec = ref if isinstance(ref, PaletteSpec) else PaletteSpec(base=ref or DEFAULT_PALETTE)  # type: ignore[arg-type]
    base = PALETTES[spec.base]
    colors = spec.colors or base["colors"]
    sky = spec.sky or base["sky"]
    land = spec.land or base["land"]
    out = {name: getattr(spec, name) or base[name] for name in ("ink", "paper", "light", "wood")}
    out.update({f"c{i + 1}": colors[i % len(colors)] for i in range(5)})
    out.update({"sky1": sky[0], "sky2": sky[len(sky) // 2] if len(sky) == 3 else _mix_hex(sky[0], sky[-1], 0.5),
                "sky3": sky[-1], "land1": land[0], "land2": land[-1]})
    return out


def _mix_hex(a: str, b: str, t: float) -> str:
    ca, cb = parse_color(a), parse_color(b)
    return "#" + "".join(f"{int(round(255 * (x + (y - x) * t))):02X}" for x, y in zip(ca, cb))


# ----------------------------------------------------------------------- base model


class ArtBase(_M):
    seed: int = Field(0, ge=0, description="Variation. The same seed always gives the same drawing.")
    palette: Optional[PaletteRef] = Field(
        None, description="Palette for this illustration only (name or object). Default: style.palette.")
    texture: float = Field(0.5, ge=0, le=1, description="Paper mottle inside the shapes. 0 = flat colour.")
    jitter: float = Field(0.5, ge=0, le=1, description="Hand-cut imperfection of the outlines. 0 = exact geometry.")
    flip: bool = Field(False, description="Mirror horizontally (a car or a plane facing the other way).")

    SUMMARY: ClassVar[str] = ""
    ASPECT: ClassVar[float] = 1.0  # natural width / height
    FLEXIBLE: ClassVar[bool] = False  # True: has `aspect`, and the layer may give both screen_width and screen_height
    EDGE: ClassVar[bool] = True  # paper edge by default
    SHADOW: ClassVar[bool] = True  # drop shadow by default
    SIZE: ClassVar[float] = 0.6  # screen_height used in the example layer

    def natural_aspect(self) -> float:
        return float(getattr(self, "aspect", None) or self.ASPECT)


class _Flex(ArtBase):
    aspect: Optional[float] = Field(
        None, gt=0.05, le=20,
        description="Width / height of the drawing. Default: the shape's natural ratio; with fit 'cover' the frame's. "
                    "A layer that gives both screen_width and screen_height sets it too.")
    FLEXIBLE: ClassVar[bool] = True


# ---------------------------------------------------------------------- sky & nature


class Sky(_Flex):
    kind: Literal["sky"] = "sky"
    colors: Optional[list[Color]] = Field(None, min_length=2, max_length=5,
                                          description="Gradient from top to bottom. Default: sky1, sky2, sky3.")
    sun: Optional[Vec2] = Field(None, description="Sun position inside the sky: [x from the left, y from the bottom], "
                                                  "each 0..1. null = no sun.")
    sun_size: float = Field(0.07, gt=0, le=0.5, description="Sun radius as a fraction of the height.")
    sun_color: Color = "light"
    glow: float = Field(0.6, ge=0, le=1, description="Strength of the soft glow around the sun.")
    stars: int = Field(0, ge=0, le=600, description="Number of stars in the upper part.")
    SUMMARY = "Opaque gradient background with an optional sun, glow and stars. Use with fit 'cover' at z 30."
    EDGE = SHADOW = False
    SIZE = 2.0


class Sun(ArtBase):
    kind: Literal["sun"] = "sun"
    color: Color = "light"
    rays: int = Field(12, ge=0, le=40, description="Paper rays around the disc. 0 = plain disc.")
    ray_color: Color = "c2"
    SUMMARY = "Cut-out sun: a disc with optional triangular rays."
    SIZE = 0.5


class Moon(ArtBase):
    kind: Literal["moon"] = "moon"
    color: Color = "paper"
    phase: float = Field(1.0, gt=0.05, le=1, description="1 = full moon, 0.3 = crescent.")
    craters: bool = True
    SUMMARY = "Full moon or crescent."
    SIZE = 0.4


class Stars(_Flex):
    kind: Literal["stars"] = "stars"
    count: int = Field(40, ge=1, le=600)
    color: Color = "paper"
    size: float = Field(1.0, gt=0, le=4, description="Relative size of the stars.")
    SUMMARY = "Scattered stars and sparkles on a transparent background."
    ASPECT = 1.5
    EDGE = SHADOW = False
    SIZE = 1.2


class Cloud(_Flex):
    kind: Literal["cloud"] = "cloud"
    puffs: int = Field(5, ge=2, le=12)
    color: Color = "paper"
    shade: Optional[Color] = Field(None, description="Colour of the underside. Default: a cooler, darker paper.")
    SUMMARY = "Puffy cloud with a flat bottom. Change `seed` for another outline."
    ASPECT = 2.2
    SIZE = 0.35


class Hills(_Flex):
    kind: Literal["hills"] = "hills"
    layers: int = Field(2, ge=1, le=4, description="Overlapping ridges, far to near.")
    colors: Optional[list[Color]] = Field(None, min_length=1, max_length=4, description="Default: land1 .. land2.")
    height: float = Field(0.6, ge=0.15, le=0.95, description="Height of the far ridge as a fraction of the box.")
    roughness: float = Field(0.5, ge=0, le=1)
    SUMMARY = "Rolling hills, transparent above the ridge. Anchor it to the bottom of the frame."
    ASPECT = 3.2
    SIZE = 1.0


class Mountains(_Flex):
    kind: Literal["mountains"] = "mountains"
    peaks: int = Field(4, ge=1, le=12)
    color: Color = "land1"
    snow: bool = True
    snow_color: Color = "paper"
    SUMMARY = "Jagged two-tone mountain range with snow caps."
    ASPECT = 2.4
    SIZE = 1.0


class Tree(ArtBase):
    kind: Literal["tree"] = "tree"
    style: Literal["round", "pine", "poplar"] = "round"
    color: Color = "land2"
    trunk_color: Color = "wood"
    SUMMARY = "Tree: round crown, pine or poplar."
    SIZE = 0.8

    def natural_aspect(self) -> float:
        return {"round": 0.78, "pine": 0.58, "poplar": 0.36}[self.style]


class Leaves(ArtBase):
    kind: Literal["leaves"] = "leaves"
    count: int = Field(10, ge=3, le=24)
    color: Color = "land2"
    corner: Literal["bottom_left", "bottom_right", "top_left", "top_right"] = Field(
        "bottom_left", description="Corner the leaves grow from.")
    SUMMARY = "Fan of big leaves growing from a corner: a foreground frame at negative z."
    SIZE = 1.2


# ------------------------------------------------------------------------------ city

Roof = Literal["flat", "pitched", "antenna", "stepped", "tank"]


class Building(ArtBase):
    kind: Literal["building"] = "building"
    floors: int = Field(8, ge=1, le=60)
    columns: int = Field(4, ge=1, le=20, description="Windows per floor.")
    roof: Roof = "flat"
    color: Color = "c3"
    window_color: Optional[Color] = Field(None, description="Unlit windows. Default: ink on a light wall, "
                                                            "a lighter wall tone on a dark one.")
    lit: Optional[float] = Field(None, ge=0, le=1, description="Fraction of windows that are lit (colour `light`). "
                                                               "Default: 0 on light walls, 0.8 on dark ones.")
    blank: float = Field(0.12, ge=0, le=1, description="Fraction of window positions left as plain wall.")
    door: bool = True
    SUMMARY = "One building. Its proportions follow floors x columns."
    SIZE = 1.2

    def cells(self) -> tuple[float, float, float]:
        """(body width, body height, roof height) in window-pitch units."""
        bw = self.columns + 0.9
        bh = self.floors * 1.25 + 0.5 + (0.6 if self.door else 0.0)
        roof = {"flat": 0.3, "pitched": 0.36 * bw, "antenna": 2.1, "stepped": 1.5, "tank": 1.7}[self.roof]
        return bw, bh, roof

    def natural_aspect(self) -> float:
        bw, bh, roof = self.cells()
        return (bw + 0.3) / (bh + roof + 0.1)


class Skyline(_Flex):
    kind: Literal["skyline"] = "skyline"
    colors: Optional[list[Color]] = Field(None, min_length=1, max_length=8,
                                          description="Wall colours, picked at random. Default: c1..c5, ink, paper.")
    min_height: float = Field(0.3, gt=0.05, le=1, description="Shortest building as a fraction of the box height.")
    max_height: float = Field(0.95, gt=0.05, le=1)
    width: float = Field(0.2, gt=0.05, le=1, description="Typical building width as a fraction of the box height.")
    lit: Optional[float] = Field(None, ge=0, le=1, description="Lit windows; default as in `building`.")
    roofs: bool = Field(True, description="Mix in pitched roofs, antennas and water tanks.")
    SUMMARY = "Row of random buildings standing on the bottom edge. Change `seed` for another city."
    ASPECT = 3.0
    SIZE = 1.0


class House(ArtBase):
    kind: Literal["house"] = "house"
    color: Color = "paper"
    roof_color: Color = "c1"
    door_color: Color = "c3"
    windows: int = Field(2, ge=0, le=3)
    chimney: bool = True
    SUMMARY = "Small house with a pitched roof."
    ASPECT = 1.1
    SIZE = 0.7


# ---------------------------------------------------------------------------- things


class Balloon(ArtBase):
    kind: Literal["balloon"] = "balloon"
    stripes: int = Field(9, ge=1, le=21, description="Vertical panels visible on the envelope (odd numbers look best).")
    colors: Optional[list[Color]] = Field(None, min_length=1, max_length=6,
                                          description="Panel colours from the edge inwards. Default: c1, c2, paper.")
    basket_color: Color = "wood"
    SUMMARY = "Hot-air balloon with a basket."
    ASPECT = 0.7
    SIZE = 0.9


class Plane(ArtBase):
    kind: Literal["plane"] = "plane"
    color: Color = "paper"
    SUMMARY = "Paper plane flying to the right (`flip` turns it)."
    ASPECT = 1.6
    SIZE = 0.3


class Car(ArtBase):
    kind: Literal["car"] = "car"
    color: Color = "c1"
    SUMMARY = "Side view of a small car driving to the right (`flip` turns it)."
    ASPECT = 2.0
    SIZE = 0.35


class Boat(ArtBase):
    kind: Literal["boat"] = "boat"
    color: Color = "c1"
    sail_colors: Optional[list[Color]] = Field(None, min_length=1, max_length=2, description="Default: paper, c2.")
    SUMMARY = "Sailboat."
    ASPECT = 0.95
    SIZE = 0.6


class Rocket(ArtBase):
    kind: Literal["rocket"] = "rocket"
    color: Color = "paper"
    accent: Color = "c1"
    flame: bool = True
    SUMMARY = "Rocket pointing up."
    ASPECT = 0.5
    SIZE = 0.8


class Birds(_Flex):
    kind: Literal["birds"] = "birds"
    count: int = Field(3, ge=1, le=30)
    color: Color = "ink"
    SUMMARY = "Distant birds in flight (one or a flock)."
    ASPECT = 2.0
    EDGE = SHADOW = False
    SIZE = 0.3


class Person(ArtBase):
    kind: Literal["person"] = "person"
    pose: Literal["bust", "standing"] = "bust"
    color: Color = "ink"
    SUMMARY = "Silhouette of a person: head and shoulders, or a standing figure."
    SIZE = 0.8

    def natural_aspect(self) -> float:
        return {"bust": 0.85, "standing": 0.42}[self.pose]


class Portrait(ArtBase):
    kind: Literal["portrait"] = "portrait"
    background: Color = "#D9C5A0"
    color: Color = "ink"
    halo: Optional[Color] = Field("c1", description="Disc behind the head. null = none.")
    dots: bool = Field(True, description="Halftone dots on the background.")
    SUMMARY = "Photo-like card with a silhouette: a stand-in for a portrait photo."
    ASPECT = 0.8
    SIZE = 1.0


# ------------------------------------------------------------------- explainer props


class Arrow(_Flex):
    kind: Literal["arrow"] = "arrow"
    color: Color = "c1"
    curve: float = Field(0.0, ge=-1, le=1, description="0 = straight; positive bends upwards, negative downwards.")
    thickness: float = Field(0.22, gt=0.02, le=0.6, description="Shaft thickness as a fraction of the height.")
    head: float = Field(0.42, gt=0.1, le=1, description="Arrow head size as a fraction of the height.")
    SUMMARY = "Block arrow pointing right. Rotate the layer (rot_deg) for other directions."
    ASPECT = 2.6
    SIZE = 0.25


class SpeechBubble(_Flex):
    kind: Literal["speech_bubble"] = "speech_bubble"
    color: Color = "paper"
    shape: Literal["round", "rect", "thought"] = "round"
    tail: Literal["bottom_left", "bottom_right", "top_left", "top_right", "none"] = "bottom_left"
    SUMMARY = "Speech or thought bubble. Put a text layer on top of it (same z, listed after it)."
    ASPECT = 1.6
    SIZE = 0.6


class Burst(ArtBase):
    kind: Literal["burst"] = "burst"
    color: Color = "c2"
    points: int = Field(16, ge=5, le=48)
    depth: float = Field(0.2, gt=0.02, le=0.8, description="How deep the notches between the points are.")
    SUMMARY = "Starburst badge for a price, a number or a 'NEW'."
    SIZE = 0.6


class Star(ArtBase):
    kind: Literal["star"] = "star"
    color: Color = "c2"
    points: int = Field(5, ge=3, le=12)
    depth: float = Field(0.58, gt=0.05, le=0.9)
    SUMMARY = "Star."
    SIZE = 0.4


IconName = Literal["lightbulb", "gear", "heart", "pin", "check", "cross", "plus", "bolt", "magnifier", "clock",
                   "envelope", "coin", "flag", "lock", "play", "target"]


class Icon(ArtBase):
    kind: Literal["icon"] = "icon"
    name: IconName = "lightbulb"
    color: Optional[Color] = Field(None, description="Dominant colour (bulb glass, heart, flag cloth, lock body, ...). "
                                                     "Default depends on the icon.")
    accent: Optional[Color] = Field(None, description="Detail colour (bulb socket, gear hub, clock centre, flag pole, ...).")
    badge: Optional[Color] = Field(None, description="Draw the icon on a round paper badge of this colour.")
    SUMMARY = "Cut-paper pictogram: " + ", ".join(IconName.__args__) + "."  # type: ignore[attr-defined]
    SIZE = 0.4


class Bars(_Flex):
    kind: Literal["bars"] = "bars"
    values: list[float] = Field(default_factory=lambda: [3, 5, 4, 7], min_length=1, max_length=24,
                                description="One bar per value (values >= 0).")
    colors: Optional[list[Color]] = Field(None, min_length=1, max_length=24, description="Cycled. Default: c1..c5.")
    highlight: Optional[int] = Field(None, ge=0, description="Index of one bar to keep in full colour; others fade.")
    gap: float = Field(0.3, ge=0, le=0.8, description="Space between bars as a fraction of the bar pitch.")
    baseline: bool = True
    SUMMARY = "Bar chart made of paper strips, one per value."
    ASPECT = 1.4
    SIZE = 0.8

    @model_validator(mode="after")
    def _non_negative(self):
        if any(v < 0 for v in self.values) or not any(v > 0 for v in self.values):
            raise ValueError("'values' must be >= 0 with at least one above 0")
        return self


class Pie(ArtBase):
    kind: Literal["pie"] = "pie"
    values: list[float] = Field(default_factory=lambda: [5, 3, 2], min_length=1, max_length=12)
    colors: Optional[list[Color]] = Field(None, min_length=1, max_length=12, description="Cycled. Default: c1..c5.")
    donut: float = Field(0.0, ge=0, le=0.85, description="Hole radius as a fraction of the radius.")
    explode: float = Field(0.02, ge=0, le=0.2, description="Gap between the slices.")
    SUMMARY = "Pie or donut chart, slices clockwise from the top."
    SIZE = 0.8

    @model_validator(mode="after")
    def _positive(self):
        if any(v < 0 for v in self.values) or not any(v > 0 for v in self.values):
            raise ValueError("'values' must be >= 0 with at least one above 0")
        return self


# ---------------------------------------------------------------- paper & primitives

Pattern = Literal["none", "dots", "stripes", "grid", "lines"]


class Scrap(_Flex):
    kind: Literal["scrap"] = "scrap"
    color: Color = "paper"
    edge: Literal["torn", "zigzag", "wavy", "straight"] = "torn"
    pattern: Pattern = "none"
    pattern_color: Optional[Color] = Field(None, description="Default: a darker tone of `color`.")
    SUMMARY = "Scrap of paper with a torn, zigzag or wavy edge: a backing for text or pictures."
    ASPECT = 2.0
    SIZE = 0.5


class Tape(_Flex):
    kind: Literal["tape"] = "tape"
    color: Color = "c2"
    opacity: float = Field(0.8, gt=0, le=1)
    stripes: bool = False
    SUMMARY = "Strip of translucent washi tape. Rotate it and place it over a corner of another layer."
    ASPECT = 3.5
    EDGE = False
    SIZE = 0.12


class Shape(_Flex):
    kind: Literal["shape"] = "shape"
    shape: Literal["rect", "rounded", "ellipse", "triangle", "diamond", "polygon", "ring", "blob", "arch"] = "rect"
    color: Color = "c1"
    sides: int = Field(6, ge=3, le=24, description="For 'polygon'.")
    radius: float = Field(0.2, ge=0, le=0.5, description="For 'rounded': corner radius as a fraction of the short side. "
                                                         "For 'ring': hole size is 1 - 2*radius.")
    pattern: Pattern = "none"
    pattern_color: Optional[Color] = None
    SUMMARY = "Geometric paper shape, optionally patterned."
    SIZE = 0.5


_PATH_TOKEN = re.compile(r"([A-Za-z])|(-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)")
_PATH_ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "Z": 0}


def parse_path(d: str, steps: int = 18) -> list[tuple[list[tuple[float, float]], bool]]:
    """SVG path data (M L H V C S Q T Z, absolute or relative) -> [(points, closed), ...]. Curves are flattened."""
    if re.sub(r"[\s,]+", "", _PATH_TOKEN.sub("", d)):
        raise ValueError("path contains characters that are not path commands or numbers")
    toks = [(m.group(1), m.group(2)) for m in _PATH_TOKEN.finditer(d)]
    subs: list[tuple[list[tuple[float, float]], bool]] = []
    pts: list[tuple[float, float]] = []
    cur = start = (0.0, 0.0)
    ctrl: Optional[tuple[float, float]] = None  # last control point, for S and T
    cmd, prev, i = "", "", 0

    def flush(closed: bool) -> None:
        nonlocal pts
        if len(pts) > 1:
            subs.append((pts, closed))
        pts = []

    while i < len(toks):
        letter, _num = toks[i]
        if letter:
            cmd = letter
            i += 1
            if cmd.upper() not in _PATH_ARGS:
                extra = " Arcs are not supported: use C/Q curves, or a circle/ellipse item." if cmd.upper() == "A" else ""
                raise ValueError(f"unsupported path command '{cmd}'. Supported: M L H V C S Q T Z.{extra}")
            if cmd.upper() == "Z":
                flush(True)
                cur, prev, ctrl = start, "Z", None
                continue
        elif not cmd or cmd.upper() == "Z":
            raise ValueError("path data must start with an M command")
        up, rel = cmd.upper(), cmd.islower()
        n = _PATH_ARGS[up]
        args = toks[i : i + n]
        if len(args) < n or any(a[0] for a in args):
            raise ValueError(f"path command '{cmd}' needs {n} numbers")
        v = [float(a[1]) for a in args]
        i += n
        ox, oy = cur if rel else (0.0, 0.0)
        if up == "M":
            flush(False)
            cur = start = (ox + v[0], oy + v[1])
            pts = [cur]
            cmd = "l" if rel else "L"  # further pairs are implicit line-tos
            ctrl = None
        elif up in "LHV":
            if up == "L":
                cur = (ox + v[0], oy + v[1])
            elif up == "H":
                cur = (ox + v[0], cur[1])
            else:
                cur = (cur[0], oy + v[0])
            pts = pts or [start]
            pts.append(cur)
            ctrl = None
        else:
            p0 = cur
            if up == "C":
                c1, c2, p3 = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3]), (ox + v[4], oy + v[5])
            elif up == "S":
                c1 = (2 * p0[0] - ctrl[0], 2 * p0[1] - ctrl[1]) if ctrl and prev in "CS" else p0
                c2, p3 = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3])
            else:
                if up == "Q":
                    q, p3 = (ox + v[0], oy + v[1]), (ox + v[2], oy + v[3])
                else:
                    q = (2 * p0[0] - ctrl[0], 2 * p0[1] - ctrl[1]) if ctrl and prev in "QT" else p0
                    p3 = (ox + v[0], oy + v[1])
                c1 = (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1]))
                c2 = (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1]))
            pts = pts or [start]
            for k in range(1, steps + 1):
                t = k / steps
                a, b, c, e = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
                pts.append((a * p0[0] + b * c1[0] + c * c2[0] + e * p3[0], a * p0[1] + b * c1[1] + c * c2[1] + e * p3[1]))
            ctrl = q if up in "QT" else c2
            cur = p3
        prev = up
    flush(False)
    if not subs:
        raise ValueError("path draws nothing")
    return subs


class DrawItem(_M):
    """One primitive of a `drawing`. Give exactly one geometry: rect, circle, ellipse, polygon, line or path."""

    rect: Optional[tuple[float, float, float, float]] = Field(None, description="[x, y, width, height]")
    circle: Optional[tuple[float, float, float]] = Field(None, description="[cx, cy, r]")
    ellipse: Optional[tuple[float, float, float, float]] = Field(None, description="[cx, cy, rx, ry]")
    polygon: Optional[list[Vec2]] = Field(None, min_length=3, description="[[x, y], ...] closed shape")
    line: Optional[list[Vec2]] = Field(None, min_length=2, description="[[x, y], ...] open polyline (stroked)")
    path: Optional[str] = Field(None, description="SVG path data with M L H V C S Q T Z, e.g. 'M10 80 Q50 10 90 80 Z'. "
                                                  "Several sub-paths in one item cut holes (even-odd).")
    fill: Optional[Color] = Field(None, description="Fill colour. Default: ink, unless only `stroke` is given.")
    stroke: Optional[Color] = Field(None, description="Outline colour.")
    stroke_width: Optional[float] = Field(None, gt=0, description="In viewbox units. Default: 2% of the viewbox height.")
    opacity: float = Field(1.0, ge=0, le=1)
    radius: float = Field(0.0, ge=0, description="Corner radius of a rect, viewbox units.")
    rotate: float = Field(0.0, description="Degrees clockwise about the item's centre.")
    smooth: bool = Field(False, description="Round a polygon/line into a smooth curve through its points.")
    erase: bool = Field(False, description="Cut this shape out of what was drawn before it.")
    cut: bool = Field(True, description="Apply the hand-cut jitter to this item.")

    @model_validator(mode="after")
    def _one_geometry(self):
        given = [n for n in ("rect", "circle", "ellipse", "polygon", "line", "path") if getattr(self, n) is not None]
        if len(given) != 1:
            raise ValueError(f"item needs exactly one of rect, circle, ellipse, polygon, line, path (got {given or 'none'})")
        if self.path is not None:
            parse_path(self.path)
        return self


class Drawing(ArtBase):
    kind: Literal["drawing"] = "drawing"
    viewbox: tuple[float, float] = Field((100.0, 100.0), description="[width, height] of the coordinate system. "
                                                                    "Origin top-left, x right, y DOWN (as in SVG).")
    items: list[DrawItem] = Field(min_length=1, description="Drawn in order, later items on top.")
    SUMMARY = "Your own illustration from primitives (rect, circle, ellipse, polygon, line, path), like a small SVG."
    SIZE = 0.6

    @model_validator(mode="after")
    def _viewbox(self):
        if self.viewbox[0] <= 0 or self.viewbox[1] <= 0:
            raise ValueError("'viewbox' must be [width, height] with both above 0")
        return self

    def natural_aspect(self) -> float:
        return self.viewbox[0] / self.viewbox[1]


# -------------------------------------------------------------------------- registry

_MODELS: tuple[type[ArtBase], ...] = (
    Sky, Sun, Moon, Stars, Cloud, Hills, Mountains, Tree, Leaves,
    Building, Skyline, House,
    Balloon, Plane, Car, Boat, Rocket, Birds, Person, Portrait,
    Arrow, SpeechBubble, Burst, Star, Icon, Bars, Pie,
    Scrap, Tape, Shape, Drawing,
)
ART_KINDS: dict[str, type[ArtBase]] = {m.model_fields["kind"].default: m for m in _MODELS}
ArtSpec = Annotated[Union[_MODELS], Field(discriminator="kind")]  # type: ignore[valid-type]
_COMMON = tuple(ArtBase.model_fields)


def art_from_shorthand(v: Any) -> Any:
    """'balloon' -> {'kind': 'balloon'}."""
    return {"kind": v} if isinstance(v, str) else v


def make_spec(spec: Any, **params: Any) -> ArtBase:
    """Kind name, dict or model (+ keyword parameters) -> validated spec. Raises pydantic.ValidationError."""
    if isinstance(spec, ArtBase):
        return spec.model_copy(update=params) if params else spec
    data = dict(art_from_shorthand(spec))
    data.update(params)
    model = ART_KINDS.get(data.get("kind"))  # type: ignore[arg-type]
    if model is None:
        raise KeyError(data.get("kind"))
    return model.model_validate(data)


def art_aspect(spec: ArtBase, both: Optional[float] = None, frame_aspect: Optional[float] = None) -> float:
    """Width / height the art is drawn at. `both`: ratio given by the layer; `frame_aspect`: set for fit 'cover'."""
    if spec.FLEXIBLE:
        if both:
            return both
        if getattr(spec, "aspect", None):
            return float(spec.aspect)  # type: ignore[attr-defined]
        if frame_aspect:
            return frame_aspect
    return spec.natural_aspect()


def _param_info(prop: dict[str, Any]) -> dict[str, Any]:
    variants = [v for v in prop.get("anyOf", [prop]) if v.get("type") != "null"]
    v = variants[0] if variants else {}
    info: dict[str, Any] = {}
    if "enum" in v:
        info["choices"] = v["enum"]
    typ = v.get("type", "object" if "$ref" in v else "any")
    if typ == "array":
        item = v.get("items", {})
        typ = f"list of {item.get('type', 'object')}" if item else "list"
        if "prefixItems" in v:
            typ = f"[{', '.join(p.get('type', 'any') for p in v['prefixItems'])}]"
    info["type"] = typ + (" or null" if len(variants) < len(prop.get("anyOf", [prop])) else "")
    for src, dst in (("minimum", "min"), ("exclusiveMinimum", "above"), ("maximum", "max")):
        if src in v:
            info[dst] = v[src]
    info["default"] = prop.get("default")
    if prop.get("description"):
        info["description"] = prop["description"]
    return info


def describe(kind: str) -> dict[str, Any]:
    """Everything an author needs about one kind: summary, parameters with defaults, and a ready layer."""
    model = ART_KINDS[kind]
    props = model.model_json_schema()["properties"]
    required = [n for n, f in model.model_fields.items() if f.is_required()]
    art: Any = kind
    if required:  # only `drawing` has a required parameter
        art = {"kind": kind, "items": [{"circle": [50, 50, 40], "fill": "c1"}, {"rect": [30, 44, 40, 12], "fill": "paper"}]}
    default = model.model_validate(art_from_shorthand(art))
    return {
        "kind": kind,
        "summary": model.SUMMARY,
        "aspect": round(default.natural_aspect(), 3),
        "flexible_aspect": model.FLEXIBLE,
        "paper_edge_by_default": model.EDGE,
        "shadow_by_default": model.SHADOW,
        "params": {n: _param_info(p) for n, p in props.items() if n != "kind" and n not in _COMMON},
        "example_layer": {"id": kind, "art": art, "z": 0, "pos": [0, 0], "screen_height": model.SIZE},
    }


def catalog() -> dict[str, Any]:
    """The whole library: every kind, the parameters all kinds share, palettes and colour tokens."""
    base = ArtBase.model_json_schema()["properties"]
    return {
        "usage": "Layer source: \"art\": \"<kind>\" or \"art\": {\"kind\": \"<kind>\", ...params}. Size the layer with "
                 "screen_height or screen_width (flexible kinds accept both, or fit 'cover').",
        "kinds": {k: m.SUMMARY for k, m in ART_KINDS.items()},
        "common_params": {n: _param_info(p) for n, p in base.items()},
        "colors": TOKEN_DOC,
        "palettes": {name: resolve_palette(name) for name in PALETTES},
        "default_palette": DEFAULT_PALETTE,
    }


def luma(color: tuple[float, float, float]) -> float:
    return 0.2126 * color[0] + 0.7152 * color[1] + 0.0722 * color[2]


__all__ = [
    "ART_KINDS", "ArtBase", "ArtSpec", "Color", "DEFAULT_PALETTE", "PALETTES", "PaletteRef", "PaletteSpec", "TOKENS",
    "art_aspect", "art_from_shorthand", "catalog", "describe", "luma", "make_spec", "parse_path",
    "resolve_palette",
]
