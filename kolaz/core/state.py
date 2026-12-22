"""FrameState: everything a renderer needs to draw one frame, as plain data.

`evaluate()` produces it, renderers consume it, `kolaz inspect` prints it.
All pixel values use a top-left origin with y down; a pixel centre is at +0.5.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Optional


@dataclass
class CameraState:
    x: float
    y: float
    z: float
    zoom: float
    roll_deg: float
    focus_z: float


@dataclass
class ShadowState:
    cx: float
    cy: float
    w: float
    h: float
    opacity: float
    color: str


@dataclass
class LayerState:
    id: str
    asset: str  # key into the asset store: "<scene id>/<layer id>"
    z: float
    distance: float  # from the camera, in depth units
    scale: float  # on-screen scale of this depth plane (1 = reference plane at rest)
    cx: float  # centre, px
    cy: float
    w: float  # content size, px (without texture padding)
    h: float
    rot_deg: float  # counter-clockwise as seen on screen
    opacity: float
    blur_px: float  # gaussian sigma
    coc_px: float  # circle-of-confusion radius the sigma came from
    visible: bool
    shadow: Optional[ShadowState] = None
    fill: bool = False  # solid colour covering the whole frame (color + fit: cover)

    def corners(self, pad_x: float = 0.0, pad_y: float = 0.0) -> list[tuple[float, float]]:
        """Corner pixels of the (optionally padded) quad: TL, TR, BR, BL."""
        import math

        hw, hh = self.w / 2 + pad_x, self.h / 2 + pad_y
        c, s = math.cos(math.radians(self.rot_deg)), math.sin(math.radians(self.rot_deg))
        return [
            (self.cx + c * u + s * v, self.cy - s * u + c * v)
            for u, v in ((-hw, -hh), (hw, -hh), (hw, hh), (-hw, hh))
        ]


@dataclass
class ScenePass:
    scene_id: str
    scene_index: int
    local_t: float
    background: str
    camera: CameraState
    layers: list[LayerState] = field(default_factory=list)  # far to near, visible only
    hidden: list[LayerState] = field(default_factory=list)  # culled layers, for inspection


@dataclass
class TransitionState:
    type: str
    progress: float  # eased, 0 = only pass A, 1 = only pass B
    dir: str
    color: str
    seed: int


@dataclass
class FrameState:
    frame: int
    t: float
    width: int
    height: int
    passes: list[ScenePass]
    transition: Optional[TransitionState] = None
    grain: float = 0.0
    grain_index: int = 0
    vignette: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return _round(asdict(self))


def _round(obj: Any) -> Any:
    if isinstance(obj, float):
        return round(obj, 4)
    if isinstance(obj, dict):
        return {k: _round(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_round(v) for v in obj]
    return obj
