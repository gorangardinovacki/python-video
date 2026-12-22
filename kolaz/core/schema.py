"""Scenario schema: the single source of truth.

The JSON Schema (`kolaz schema`), CLI validation and MCP tool inputs are all
generated from these models. Field descriptions are written for an LLM agent.

Units
-----
* Screen unit: 1.0 = half of the SHORT side of the frame. Origin is the frame
  centre, x to the right, y UP. A 9:16 frame spans x in [-1, 1], y in
  [-1.78, 1.78]; a 16:9 frame spans x in [-1.78, 1.78], y in [-1, 1].
* Depth `z`: 0 is the reference plane. Positive z is further away, negative z
  is closer to the camera. The reference camera sits at z = -camera.distance.
* Layout (`pos`, `screen_height`, ...) is described as the REFERENCE CAMERA
  sees it (pos [0, 0, -distance], zoom 1). The engine back-projects it to
  world space, so a layer keeps its on-screen size whatever z you give it and
  parallax appears only when the camera moves.
* Times are seconds, or time expressions (see `TimeExpr`).
"""
from __future__ import annotations

import difflib
import json
import re
from pathlib import Path
from typing import Any, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field, PrivateAttr, ValidationError, field_validator, model_validator

from .art import ART_KINDS, ArtBase, ArtSpec, PaletteRef, PaletteSpec, art_aspect, art_from_shorthand
from .colors import parse_color
from .easing import EASE_NAMES
from .errors import Issue, ScenarioError

SCHEMA_VERSION = "1.0"

TimeExpr = Union[float, str]
TIME_EXPR_DOC = (
    "Seconds (number) or a time expression string: '2.5', '50%' (of the scene), "
    "'scene.start', 'scene.end', 'audio.end', 'audio:<track>.start|end', "
    "'beat:<n>' / 'beat:<track>:<n>' (n-th detected beat, 0-based, global), "
    "'scene.beat:<n>' (n-th beat at or after the scene start), 'onset:<n>', "
    "'marker:<name>', 'word:<text>' / 'word:<text>#<k>' (k-th occurrence, 0-based, "
    "needs a transcript). An optional offset in seconds may follow: 'scene.end-0.5', "
    "'beat:8+0.1'. Inside a scene, plain numbers are scene-local seconds."
)

Vec2 = tuple[float, float]
Vec3 = tuple[float, float, float]
Ease = Literal[EASE_NAMES]  # type: ignore[valid-type]
Direction = Literal["left", "right", "up", "down"]
Anchor = Literal["center", "top", "bottom", "left", "right", "top_left", "top_right", "bottom_left", "bottom_right"]
ANCHOR_VECTORS = {
    "center": (0, 0), "top": (0, 1), "bottom": (0, -1), "left": (-1, 0), "right": (1, 0),
    "top_left": (-1, 1), "top_right": (1, 1), "bottom_left": (-1, -1), "bottom_right": (1, -1),
}

class _Model(BaseModel):
    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def _check_colors(self):
        for name in type(self).model_fields:
            if name in ("color", "background"):
                v = getattr(self, name)
                if isinstance(v, str):
                    parse_color(v)
        return self


# --------------------------------------------------------------------------- output


class Output(_Model):
    width: int = Field(1920, ge=16, le=8192, description="Frame width in pixels (even).")
    height: int = Field(1080, ge=16, le=8192, description="Frame height in pixels (even).")
    fps: float = Field(30, gt=0, le=120)
    path: str = Field("out/video.mp4", description="Output file, relative to the scenario file.")
    codec: Literal["h264", "h265", "h264_nvenc", "hevc_nvenc"] = "h264"
    crf: int = Field(20, ge=0, le=51, description="Quality: lower is better and bigger. 18 is visually lossless, 23 is small.")
    max_bitrate: Optional[str] = Field(
        None, pattern=r"^\d+(\.\d+)?[kM]$",
        description="Optional cap such as '12M' (grain and paper texture make files large; social uploads rarely need more).",
    )
    audio_bitrate: str = Field("192k", pattern=r"^\d+k$")


# ---------------------------------------------------------------------------- audio


class Duck(_Model):
    under: str = Field(description="Id of the track that should stay on top (usually the voiceover).")
    amount_db: float = Field(-10, le=0, description="Gain applied to this track while the other is active.")
    attack: float = Field(0.08, gt=0)
    release: float = Field(0.5, gt=0)


class AudioTrack(_Model):
    id: str
    src: str = Field(description="WAV/MP3/any ffmpeg-readable file, relative to the scenario file.")
    role: Literal["voiceover", "music", "sfx"] = "music"
    start: float = Field(0.0, ge=0, description="Where the track starts on the video timeline (seconds).")
    gain_db: float = 0.0
    fade_in: float = Field(0.0, ge=0)
    fade_out: float = Field(0.0, ge=0)
    analyze: list[Literal["beats", "onsets"]] = Field(
        default_factory=list, description="Run beat/onset detection so 'beat:<n>' expressions work."
    )
    transcript: Optional[str] = Field(
        None,
        description="JSON file with word timings: [{\"word\": \"...\", \"start\": s, \"end\": s}, ...] "
        "(track-local seconds). Enables 'word:<text>' expressions.",
    )
    duck: Optional[Duck] = None


class Audio(_Model):
    tracks: list[AudioTrack] = Field(default_factory=list)


# ---------------------------------------------------------------------------- style


class PaperEdge(_Model):
    width: float = Field(0.008, ge=0, le=0.2, description="Cut-out border width in screen units.")
    color: str = "#F7F3EA"


class Shadow(_Model):
    opacity: float = Field(0.35, ge=0, le=1)
    offset: float = Field(0.02, ge=0, description="How far the shadow falls, screen units.")
    softness: float = Field(0.015, ge=0, description="Shadow blur, screen units.")
    distance: float = Field(
        0.5, ge=0, description="Depth gap to the surface the shadow lands on; gives the shadow its own parallax."
    )
    color: str = "#000000"


class ShadowOverride(_Model):
    opacity: Optional[float] = Field(None, ge=0, le=1)
    offset: Optional[float] = Field(None, ge=0)
    softness: Optional[float] = Field(None, ge=0)
    distance: Optional[float] = Field(None, ge=0)
    color: Optional[str] = None


class Style(_Model):
    background: str = Field("#EFE9DD", description="Colour behind all layers.")
    paper_edge: Optional[PaperEdge] = Field(
        default_factory=PaperEdge, description="Paper border baked around cut-outs. null disables it."
    )
    shadow: Shadow = Field(default_factory=Shadow, description="Default drop shadow for non-background layers.")
    light_dir: Vec2 = Field((0.5, -0.8), description="Direction shadows fall on screen (x right, y up).")
    grain: float = Field(0.0, ge=0, le=1, description="Film/paper grain amount. 0.1 is subtle, 0.3 is heavy.")
    vignette: float = Field(0.0, ge=0, le=1)
    stop_motion_fps: Optional[float] = Field(
        None, gt=0, description="Quantise LAYER animation to this rate (e.g. 12) for a cut-out feel. Camera stays smooth."
    )
    palette: PaletteRef = Field(
        default_factory=PaletteSpec,
        description="Colours of the built-in illustrations (`art` layers): a name (sunset, day, night, pastel, retro, "
                    "mono) or an object {base, ink, paper, light, wood, colors, sky, land} to swap in your own colours.",
    )


# --------------------------------------------------------------------------- camera


class DoF(_Model):
    aperture: float = Field(
        0.02, ge=0, le=1, description="Depth-of-field strength. 0 disables blur; 0.02 is gentle, 0.05 is strong."
    )
    max_blur: float = Field(0.04, ge=0, le=0.5, description="Cap on the blur radius, screen units.")


class CameraKeyframe(_Model):
    t: TimeExpr = Field(description=TIME_EXPR_DOC)
    pos: Optional[Vec3] = Field(
        None, description="Camera position [x, y, z]. Rest pose is [0, 0, -distance]. Larger z = closer to the scene."
    )
    zoom: Optional[float] = Field(None, gt=0, description="Lens zoom, 1 = neutral. Scales all layers equally (no parallax).")
    roll_deg: Optional[float] = None
    focus: Optional[float] = Field(None, description="z of the focus plane.")
    focus_on: Optional[str] = Field(None, description="Layer id to keep sharp (rack focus when it changes).")
    ease: Ease = Field("inOutCubic", description="Easing used to ARRIVE at this keyframe.")

    @model_validator(mode="after")
    def _one_focus(self):
        if self.focus is not None and self.focus_on is not None:
            raise ValueError("give either 'focus' or 'focus_on', not both")
        return self


class CameraMove(_Model):
    preset: Literal["static", "push_in", "pull_out", "pan_left", "pan_right", "pan_up", "pan_down"]
    amount: Optional[float] = Field(
        None,
        gt=0,
        description="push/pull: fraction of camera distance travelled (default 0.25). pan: screen units (default 0.3).",
    )
    ease: Ease = "inOutSine"


class Drift(_Model):
    amp: float = Field(0.01, ge=0, description="Handheld sway amplitude, screen units.")
    hz: float = Field(0.15, gt=0)


class BeatPulse(_Model):
    track: Optional[str] = Field(None, description="Audio track id with beats; default: first analysed track.")
    amount: float = Field(0.03, description="Scale bump on each beat (0.03 = +3%).")
    decay: float = Field(0.18, gt=0, description="Seconds for the bump to fade.")


class Camera(_Model):
    distance: float = Field(
        10.0, gt=0, description="Rest distance from the camera to the z=0 plane. Smaller = stronger perspective."
    )
    dof: DoF = Field(default_factory=DoF)
    focus: float = Field(0.0, description="Default focus plane z when no keyframe sets one.")
    focus_on: Optional[str] = Field(None, description="Default layer id to focus on.")
    keyframes: list[CameraKeyframe] = Field(default_factory=list)
    move: Union[CameraMove, list[CameraMove], None] = Field(
        None, description="Preset move(s) spanning the whole scene. Use instead of keyframes."
    )
    drift: Optional[Drift] = None
    beat_pulse: Optional[BeatPulse] = None

    @model_validator(mode="after")
    def _exclusive(self):
        if self.move is not None and self.keyframes:
            raise ValueError("use either 'move' (preset) or 'keyframes', not both")
        return self


# --------------------------------------------------------------------------- layers


class Label(_Model):
    color: str = "#F7F3EA"
    pad: float = Field(0.35, ge=0, description="Padding around the text, in em.")
    radius: float = Field(0.0, ge=0, description="Corner radius, in em.")


class TextSpec(_Model):
    content: str = Field(description="Text. Use \\n for line breaks.")
    font: Optional[str] = Field(
        None, description="Font file path (relative to the scenario) or an installed font name, e.g. 'Arial Bold'."
    )
    color: str = "#1B1B1B"
    align: Literal["left", "center", "right"] = "center"
    line_spacing: float = Field(1.15, gt=0)
    label: Optional[Label] = Field(None, description="Paper strip behind the text (gets the cut-out edge and shadow).")


class Anim(_Model):
    preset: Literal[
        "cut", "fade", "slide_from", "slide_to", "drop_in", "drop_out", "pop", "pop_out", "swing"
    ]
    at: Optional[TimeExpr] = Field(
        None, description="When it starts. Default: 0 for enter, scene end minus duration for exit. " + TIME_EXPR_DOC
    )
    duration: float = Field(0.5, ge=0)
    ease: Optional[Ease] = None
    dir: Optional[Direction] = Field(None, description="slide_from: side it comes from. slide_to: side it leaves to.")
    distance: Optional[float] = Field(None, gt=0, description="Travel in screen units. Default: just off-screen.")


class Wiggle(_Model):
    rot_deg: float = 0.0
    pos: Vec2 = (0.0, 0.0)
    scale: float = 0.0
    hz: float = Field(0.5, gt=0)
    phase: float = Field(0.0, description="Phase offset in turns (0..1) so layers do not move in unison.")


class LayerKeyframe(_Model):
    t: TimeExpr = Field(description=TIME_EXPR_DOC)
    offset: Optional[Vec2] = Field(None, description="Offset from `pos`, screen units.")
    scale: Optional[float] = Field(None, ge=0)
    rot_deg: Optional[float] = None
    opacity: Optional[float] = Field(None, ge=0, le=1)
    ease: Ease = "inOutCubic"


class Layer(_Model):
    id: str
    src: Optional[str] = Field(None, description="PNG (with alpha = cut-out) or JPG, relative to the scenario file.")
    text: Union[str, TextSpec, None] = Field(None, description="Render text instead of an image.")
    color: Optional[str] = Field(None, description="Solid colour paper shape instead of an image.")
    art: Optional[ArtSpec] = Field(
        None,
        description="Built-in illustration drawn at exactly the size needed: \"balloon\", or {\"kind\": \"skyline\", "
                    "\"seed\": 3, ...}. Run `kolaz art list` for the kinds and `kolaz art show <kind>` for parameters.",
    )
    z: float = Field(0.0, description="Depth. 0 = reference plane, >0 further away, <0 closer to the camera.")
    pos: Vec2 = Field((0.0, 0.0), description="Centre of the layer in screen units, as the reference camera sees it, "
                                               "measured from `anchor`.")
    anchor: Anchor = Field(
        "center",
        description="Where `pos` is measured from: the frame centre or an edge/corner. Use 'bottom', 'top', ... for "
                    "things that belong to an edge (skyline, caption) so the scenario works in any aspect ratio. "
                    "Example: anchor 'bottom', pos [0, 0.5] = 0.5 above the bottom edge.",
    )
    screen_height: Optional[float] = Field(None, gt=0, description="Height in screen units (2.0 = the frame's short side).")
    screen_width: Optional[float] = Field(None, gt=0, description="Width in screen units. Give height OR width for images.")
    fit: Optional[Literal["cover"]] = Field(
        None, description="'cover': auto-size so the layer fills the frame for the whole camera path (backgrounds)."
    )
    space: Literal["screen", "world"] = Field(
        "screen", description="'world': pos/size are raw world units, not compensated for z."
    )
    scale: float = Field(1.0, gt=0)
    rot_deg: float = Field(0.0, description="Counter-clockwise rotation.")
    opacity: float = Field(1.0, ge=0, le=1)
    blur: float = Field(0.0, ge=0, description="Extra constant blur, screen units (added to depth-of-field).")
    shadow: Union[bool, ShadowOverride, None] = Field(
        None, description="true/false, or overrides of style.shadow. Default: on, except for fit='cover'."
    )
    edge: Optional[bool] = Field(None, description="Paper edge on/off. Default: on for images and text labels.")
    enter: Optional[Anim] = None
    exit: Optional[Anim] = None
    wiggle: Optional[Wiggle] = None
    keyframes: list[LayerKeyframe] = Field(default_factory=list)
    beat_pulse: Optional[BeatPulse] = None

    _art_shorthand = field_validator("art", mode="before")(art_from_shorthand)

    @model_validator(mode="after")
    def _one_source(self):
        given = [n for n in ("src", "text", "color", "art") if getattr(self, n) is not None]
        if len(given) != 1:
            raise ValueError(f"layer needs exactly one of 'src', 'text', 'color', 'art' (got {given or 'none'})")
        sized = [n for n in ("screen_height", "screen_width") if getattr(self, n) is not None]
        if self.fit is not None and sized:
            raise ValueError("'fit' cannot be combined with screen_height/screen_width")
        if self.fit is None and not sized:
            raise ValueError("layer needs a size: 'screen_height', 'screen_width' or fit='cover'")
        if len(sized) == 2 and self.art is not None and not self.art.FLEXIBLE:
            raise ValueError(f"art '{self.art.kind}' has fixed proportions: give 'screen_height' OR 'screen_width'")
        if len(sized) == 2 and self.color is None and self.art is None:
            raise ValueError("give 'screen_height' OR 'screen_width' (aspect ratio comes from the image/text)")
        if self.color is not None and self.fit is None and len(sized) != 2:
            raise ValueError("a 'color' layer needs both screen_width and screen_height, or fit='cover'")
        return self

    @property
    def kind(self) -> str:
        if self.art is not None:
            return "art"
        return "image" if self.src is not None else "text" if self.text is not None else "color"

    def text_spec(self) -> TextSpec:
        return self.text if isinstance(self.text, TextSpec) else TextSpec(content=str(self.text))


def layer_aspect(layer: Layer, frame_aspect: float) -> float:
    """Width / height of an `art` layer. Pure; images and text are measured in kolaz.assets."""
    both = None
    if layer.screen_width is not None and layer.screen_height is not None:
        both = layer.screen_width / layer.screen_height
    return art_aspect(layer.art, both, frame_aspect if layer.fit == "cover" else None)  # type: ignore[arg-type]


# --------------------------------------------------------------------------- scenes


class Transition(_Model):
    type: Literal["cut", "crossfade", "dip", "wipe", "paper_wipe", "push"] = "crossfade"
    duration: float = Field(0.5, ge=0)
    dir: Direction = Field("left", description="Direction of travel for wipe/paper_wipe/push.")
    color: Optional[str] = Field(None, description="dip colour / paper band colour.")
    ease: Ease = "inOutCubic"


class Scene(_Model):
    id: str
    duration: Optional[float] = Field(None, gt=0, description="Length in seconds. Give this OR `end`.")
    end: Optional[TimeExpr] = Field(
        None,
        description="Global time where the scene ends (scenes play back to back). The last scene "
        "defaults to 'audio.end'. " + TIME_EXPR_DOC,
    )
    background: Optional[str] = None
    camera: Camera = Field(default_factory=Camera)
    layers: list[Layer] = Field(min_length=1)
    transition_in: Optional[Transition] = Field(
        None, description="How this scene replaces the previous one (plays over this scene's first seconds)."
    )
    transition_out: Optional[Transition] = Field(
        None, description="Alias for the NEXT scene's transition_in; on the last scene it fades to the background."
    )

    @model_validator(mode="after")
    def _one_length(self):
        if self.duration is not None and self.end is not None:
            raise ValueError("give either 'duration' or 'end', not both")
        return self


class Scenario(_Model):
    version: Literal["1.0"] = "1.0"
    output: Output = Field(default_factory=Output)
    audio: Audio = Field(default_factory=Audio)
    style: Style = Field(default_factory=Style)
    markers: dict[str, float] = Field(
        default_factory=dict, description="Named global times in seconds, usable as 'marker:<name>'."
    )
    scenes: list[Scene] = Field(min_length=1)

    _base_dir: Path = PrivateAttr(default_factory=Path.cwd)
    _source: Optional[Path] = PrivateAttr(default=None)

    @property
    def base_dir(self) -> Path:
        return self._base_dir

    @property
    def source(self) -> Optional[Path]:
        return self._source

    def resolve_path(self, rel: str) -> Path:
        p = Path(rel)
        return p if p.is_absolute() else (self._base_dir / p)


# -------------------------------------------------------------------------- loading


def _all_field_names() -> list[str]:
    names: set[str] = set()
    for obj in list(globals().values()) + list(ART_KINDS.values()):
        if isinstance(obj, type) and issubclass(obj, BaseModel):
            names.update(obj.model_fields)
    return sorted(names)


def _art_model_at(loc: tuple, data: Any) -> Optional[type[ArtBase]]:
    """The art model an error location lies in, if any (for parameter suggestions)."""
    cur, found = data, None
    for comp in loc:
        if isinstance(cur, dict) and comp in cur:
            cur = cur[comp]
        elif isinstance(cur, list) and isinstance(comp, int) and 0 <= comp < len(cur):
            cur = cur[comp]
        else:
            continue
        if comp == "art" and isinstance(cur, dict):
            found = ART_KINDS.get(cur.get("kind"))  # type: ignore[arg-type]
    return found


def _pointer(loc: tuple, data: Any) -> str:
    """Pydantic `loc` -> JSON pointer, dropping union-branch tags that are not in the data."""
    parts: list[str] = []
    cur = data
    for comp in loc:
        if isinstance(cur, dict) and isinstance(comp, str) and comp in cur:
            parts.append(comp)
            cur = cur[comp]
        elif isinstance(cur, list) and isinstance(comp, int) and 0 <= comp < len(cur):
            parts.append(str(comp))
            cur = cur[comp]
        elif isinstance(cur, dict) and comp == cur.get("kind") and comp in ART_KINDS:
            continue  # discriminator tag of an `art` spec
        elif isinstance(cur, dict) and isinstance(comp, str) and not comp[:1].isupper() and "[" not in comp:
            parts.append(comp)  # missing key (e.g. required field)
            cur = None
        # else: union tag such as 'TextSpec' or 'function-after[...]' -> skip
    return "/" + "/".join(parts) if parts else ""


def issues_from_validation(exc: ValidationError, data: Any, model: Optional[type[BaseModel]] = None) -> list[Issue]:
    """Pydantic errors -> Issues with JSON pointers and hints. `model`: set when `data` is a bare art spec."""
    vocab = _all_field_names()
    seen: set[tuple[str, str]] = set()
    out: list[Issue] = []
    for err in exc.errors():
        path = _pointer(tuple(err["loc"]), data)
        kind = err["type"]
        msg = err["msg"]
        hint = None
        code = "SCHEMA_" + kind.upper()
        if kind == "extra_forbidden":
            key = str(err["loc"][-1])
            art = _art_model_at(tuple(err["loc"][:-1]), data) or (model if len(err["loc"]) == 1 else None)
            names = [n for n in art.model_fields if n != "kind"] if art else vocab
            close = difflib.get_close_matches(key, names, n=3, cutoff=0.6)
            msg = f"Unknown field '{key}'."
            hint = (f"Did you mean {', '.join(repr(c) for c in close)}? " if close else "") + (
                f"Parameters of art '{art.model_fields['kind'].default}': {', '.join(names)}." if art and "kind" in art.model_fields
                else "Run `kolaz schema` for the full list of fields."
            )
            code = "SCHEMA_UNKNOWN_FIELD"
        elif kind in ("union_tag_invalid", "union_tag_not_found"):
            got = err.get("ctx", {}).get("tag")
            close = difflib.get_close_matches(str(got), list(ART_KINDS), n=3, cutoff=0.5) if got else []
            msg = f"Unknown art kind {got!r}." if got else "An art object needs a 'kind'."
            hint = (f"Did you mean {', '.join(repr(c) for c in close)}? " if close else "") + (
                f"Kinds: {', '.join(ART_KINDS)}. Run `kolaz art list`.")
            code = "ART_UNKNOWN_KIND"
        elif kind == "missing":
            msg = f"Required field '{err['loc'][-1]}' is missing."
            code = "SCHEMA_MISSING_FIELD"
        elif kind == "literal_error":
            expected = err.get("ctx", {}).get("expected", "")
            got = err.get("input")
            options = re.findall(r"'([^']+)'", str(expected))
            close = difflib.get_close_matches(str(got), options, n=1, cutoff=0.5)
            msg = f"Invalid value {got!r}."
            hint = (f"Did you mean '{close[0]}'? " if close else "") + f"Allowed: {expected}."
            code = "SCHEMA_INVALID_CHOICE"
        elif kind == "value_error":
            msg = str(err.get("ctx", {}).get("error", msg))
            code = "SCHEMA_INVALID"
        if (path, msg) in seen:
            continue
        seen.add((path, msg))
        out.append(Issue(code=code, message=msg, path=path, hint=hint))
    # A wrong union branch produces noise for the other branches; keep the most specific paths.
    return out


def read_scenario_file(path: Path) -> Any:
    if not path.exists():
        raise ScenarioError(Issue("SCENARIO_NOT_FOUND", f"Scenario file not found: {path}"))
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore
        except ImportError as e:  # pragma: no cover
            raise ScenarioError(
                Issue("YAML_NOT_INSTALLED", "YAML scenarios need PyYAML.", hint="pip install pyyaml, or use JSON.")
            ) from e
        try:
            return yaml.safe_load(text)
        except yaml.YAMLError as e:
            raise ScenarioError(Issue("SCENARIO_PARSE_ERROR", f"Invalid YAML: {e}")) from e
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        raise ScenarioError(
            Issue(
                "SCENARIO_PARSE_ERROR",
                f"Invalid JSON at line {e.lineno}, column {e.colno}: {e.msg}",
                hint="Check for trailing commas, missing quotes or unescaped backslashes in paths (use forward slashes).",
            )
        ) from e


def parse_scenario(data: Any, base_dir: Path | str | None = None, source: Path | None = None) -> Scenario:
    """Validate a dict against the schema. Raises ScenarioError with every problem found."""
    if not isinstance(data, dict):
        raise ScenarioError(Issue("SCENARIO_PARSE_ERROR", "Scenario must be a JSON object at the top level."))
    try:
        sc = Scenario.model_validate(data)
    except ValidationError as e:
        raise ScenarioError(issues_from_validation(e, data)) from e
    sc._base_dir = Path(base_dir).resolve() if base_dir else Path.cwd()
    sc._source = source
    return sc


def load_scenario(path: Path | str) -> Scenario:
    p = Path(path).resolve()
    return parse_scenario(read_scenario_file(p), base_dir=p.parent, source=p)


def json_schema() -> dict[str, Any]:
    schema = Scenario.model_json_schema()
    schema["$comment"] = __doc__
    return schema
