"""Turn a scenario's symbolic times into seconds and frames.

`resolve_times()` needs only data: the scenario, what is known about each audio
track (`AudioInfo`) and each layer's aspect ratio. It never touches files.
"""
from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import Any, Optional

from .errors import Issue, ScenarioError, split
from .schema import Camera, CameraMove, Layer, LayerKeyframe, Scenario, Scene, Transition, layer_aspect


@dataclass
class AudioInfo:
    """What the timeline needs to know about one audio track. Times are GLOBAL seconds."""

    id: str
    path: str
    duration: float
    start: float = 0.0
    role: str = "music"
    tempo: Optional[float] = None
    beat_confidence: Optional[float] = None
    beats: list[float] = field(default_factory=list)
    onsets: list[float] = field(default_factory=list)
    words: list[dict[str, Any]] = field(default_factory=list)

    @property
    def end(self) -> float:
        return self.start + self.duration


class TimeExprError(Exception):
    def __init__(self, code: str, message: str, hint: str | None = None):
        super().__init__(message)
        self.code, self.message, self.hint = code, message, hint


class _Unavailable(Exception):
    """Refers to an audio track that already failed to load; the real error is reported elsewhere."""


@dataclass
class TimeCtx:
    audio: dict[str, AudioInfo]
    markers: dict[str, float]
    scene_start: Optional[float] = None
    scene_end: Optional[float] = None
    unavailable: frozenset[str] = frozenset()

    # -- helpers
    def primary_end(self) -> float:
        if not self.audio:
            if self.unavailable:
                raise _Unavailable()
            raise TimeExprError(
                "NO_AUDIO", "'audio.end' used but the scenario has no audio tracks.",
                "Add a track under audio.tracks, or give the scene an explicit 'duration'.",
            )
        vo = [a for a in self.audio.values() if a.role == "voiceover"]
        return vo[0].end if vo else max(a.end for a in self.audio.values())

    def track(self, track_id: str) -> AudioInfo:
        if track_id in self.audio:
            return self.audio[track_id]
        if track_id in self.unavailable:
            raise _Unavailable()
        known = sorted(self.audio)
        close = difflib.get_close_matches(track_id, known, n=1)
        raise TimeExprError(
            "UNKNOWN_TRACK", f"No audio track with id '{track_id}'.",
            (f"Did you mean '{close[0]}'? " if close else "") + f"Tracks: {known or 'none'}.",
        )

    def series(self, kind: str, track_id: str | None) -> list[float]:
        attr = "beats" if kind == "beat" else "onsets"
        if track_id is not None:
            info = self.track(track_id)
        else:
            cands = [a for a in self.audio.values() if getattr(a, attr)]
            if not cands:
                if self.unavailable:
                    raise _Unavailable()
                raise TimeExprError(
                    f"NO_{attr.upper()}", f"'{kind}:' used but no track has {attr} analysed.",
                    f"Add \"analyze\": [\"{attr}\"] to the music track in audio.tracks.",
                )
            info = cands[0]
        values = getattr(info, attr)
        if not values:
            raise TimeExprError(
                f"NO_{attr.upper()}", f"Track '{info.id}' has no {attr}.",
                f"Add \"analyze\": [\"{attr}\"] to that track (or the audio has no clear rhythm; use 'marker:' instead).",
            )
        return values


_NUM = r"[+-]?(?:\d+\.?\d*|\.\d+)"
_OFFSET = re.compile(rf"^(?P<base>.+?)\s*(?P<off>[+-]\s*(?:\d+\.?\d*|\.\d+))$")
_SERIES = re.compile(r"^(?P<scene>scene\.)?(?P<kind>beat|onset):(?:(?P<track>[^:]+):)?(?P<n>-?\d+)$")
_AUDIO = re.compile(r"^audio:(?P<track>.+)\.(?P<edge>start|end)$")
_WORD = re.compile(r"^word:(?P<text>.+?)(?:#(?P<k>\d+))?$")


def _norm_word(w: str) -> str:
    return re.sub(r"[^\w]+", "", w, flags=re.UNICODE).casefold()


def _anchor(base: str, ctx: TimeCtx) -> tuple[float, str]:
    """Resolve an anchor. Returns (seconds, kind) with kind 'number' | 'local' | 'global'."""
    if re.fullmatch(_NUM, base):
        return float(base), "number"
    if base.endswith("%") and re.fullmatch(_NUM, base[:-1]):
        if ctx.scene_start is None or ctx.scene_end is None:
            raise TimeExprError("PERCENT_OUTSIDE_SCENE", "Percent times only work inside a scene.")
        return (ctx.scene_end - ctx.scene_start) * float(base[:-1]) / 100.0, "local"
    if base == "scene.start":
        return 0.0, "local"
    if base == "scene.end":
        if ctx.scene_start is None or ctx.scene_end is None:
            raise TimeExprError("SCENE_END_UNKNOWN", "'scene.end' cannot be used to define the scene's own end.")
        return ctx.scene_end - ctx.scene_start, "local"
    if base == "audio.end":
        return ctx.primary_end(), "global"
    m = _AUDIO.match(base)
    if m:
        info = ctx.track(m["track"])
        return (info.start if m["edge"] == "start" else info.end), "global"
    m = _SERIES.match(base)
    if m:
        values = ctx.series(m["kind"], m["track"])
        n = int(m["n"])
        if m["scene"]:
            if ctx.scene_start is None:
                raise TimeExprError("SCENE_ANCHOR_OUTSIDE_SCENE", f"'{base}' only works inside a scene.")
            values = [v for v in values if v >= ctx.scene_start - 1e-6]
        if not 0 <= n < len(values):
            where = "at or after the scene start" if m["scene"] else "in the track"
            raise TimeExprError(
                f"{m['kind'].upper()}_OUT_OF_RANGE",
                f"'{base}': index {n} is out of range, there are {len(values)} {m['kind']}s {where}.",
                f"Valid indices: 0..{len(values) - 1}." if values else "Use 'marker:' or seconds instead.",
            )
        return values[n], "global"
    if base.startswith("marker:"):
        name = base[7:]
        if name not in ctx.markers:
            close = difflib.get_close_matches(name, list(ctx.markers), n=1)
            raise TimeExprError(
                "UNKNOWN_MARKER", f"Marker '{name}' is not defined.",
                (f"Did you mean '{close[0]}'? " if close else "") + f"Defined markers: {sorted(ctx.markers) or 'none'}.",
            )
        return float(ctx.markers[name]), "global"
    m = _WORD.match(base)
    if m:
        words = [w for a in ctx.audio.values() for w in a.words]
        if not words:
            if ctx.unavailable:
                raise _Unavailable()
            raise TimeExprError(
                "NO_TRANSCRIPT", "'word:' used but no audio track has a transcript.",
                "Set audio.tracks[].transcript to a JSON file with [{\"word\", \"start\", \"end\"}, ...].",
            )
        target, k = _norm_word(m["text"]), int(m["k"] or 0)
        hits = sorted(w["start"] for w in words if _norm_word(str(w.get("word", ""))) == target)
        if k >= len(hits):
            vocab = sorted({_norm_word(str(w.get("word", ""))) for w in words})
            close = difflib.get_close_matches(target, vocab, n=3, cutoff=0.6)
            raise TimeExprError(
                "WORD_NOT_FOUND",
                f"Word '{m['text']}' occurrence #{k} not found in the transcript ({len(hits)} occurrence(s)).",
                (f"Similar words in the transcript: {close}. " if close else
                 f"The transcript has {len(vocab)} distinct words, e.g. {vocab[:8]}. ")
                + "Matching ignores case and punctuation; '#k' picks the k-th occurrence (0-based).",
            )
        return hits[k], "global"
    raise TimeExprError(
        "BAD_TIME_EXPR", f"Cannot understand time expression '{base}'.",
        "Use seconds, 'N%', 'scene.end', 'audio.end', 'beat:N', 'scene.beat:N', 'marker:name' or 'word:text', "
        "optionally followed by +/- seconds.",
    )


def parse_time(expr: float | int | str, ctx: TimeCtx, local: bool, numbers_local: bool | None = None) -> float:
    """Resolve a time expression to seconds.

    `local=True` returns seconds from the scene start, otherwise global seconds.
    Plain numbers are scene-local when a scene is in context, unless
    `numbers_local=False` (used for a scene's own `end`, which is a global time).
    """
    if isinstance(expr, (int, float)) and not isinstance(expr, bool):
        value, kind = float(expr), "number"
    else:
        text = str(expr).strip()
        try:
            value, kind = _anchor(text, ctx)
        except TimeExprError as first:
            m = _OFFSET.match(text)
            if not m:
                raise
            try:
                value, kind = _anchor(m["base"].strip(), ctx)
            except TimeExprError as second:
                raise (second if first.code == "BAD_TIME_EXPR" else first) from None
            value += float(m["off"].replace(" ", ""))
    if numbers_local is None:
        numbers_local = ctx.scene_start is not None
    if kind == "number":
        kind = "local" if numbers_local else "global"
    start = ctx.scene_start or 0.0
    if kind == "global":
        return value - start if local else value
    return value if local else value + start


# ------------------------------------------------------------------------- resolved


Track = list[tuple[float, Any, str]]  # (time, value, ease-to-arrive)


@dataclass
class ResolvedLayer:
    spec: Layer
    index: int
    path: str
    key: str
    aspect: float
    enter_at: Optional[float] = None
    exit_at: Optional[float] = None
    tracks: dict[str, Track] = field(default_factory=dict)  # offset, scale, rot, opacity


@dataclass
class ResolvedScene:
    index: int
    spec: Scene
    path: str
    start: float
    end: float
    start_frame: int
    end_frame: int
    cam_tracks: dict[str, Track] = field(default_factory=dict)  # pos, zoom, roll, focus
    default_focus: float = 0.0
    layers: list[ResolvedLayer] = field(default_factory=list)
    transition_in: Optional[Transition] = None
    transition_out: Optional[Transition] = None

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Timeline:
    scenario: Scenario
    fps: float
    width: int
    height: int
    scenes: list[ResolvedScene]
    audio: dict[str, AudioInfo]
    warnings: list[Issue] = field(default_factory=list)
    runtimes: list[Any] = field(default_factory=list)  # filled by evaluate.prepare()
    stats: dict[str, Any] = field(default_factory=dict)  # per-layer survey, filled by evaluate.prepare()

    @property
    def total_frames(self) -> int:
        return self.scenes[-1].end_frame

    @property
    def duration(self) -> float:
        return self.total_frames / self.fps

    def scene_index_at(self, frame: int) -> int:
        for sc in self.scenes:
            if frame < sc.end_frame:
                return sc.index
        return len(self.scenes) - 1

    def frame_at(self, t: float) -> int:
        return max(0, min(self.total_frames - 1, int(round(t * self.fps))))

    def summary(self) -> dict[str, Any]:
        return {
            "width": self.width,
            "height": self.height,
            "fps": self.fps,
            "duration": round(self.duration, 4),
            "total_frames": self.total_frames,
            "scenes": [
                {
                    "id": s.spec.id,
                    "start": round(s.start, 4),
                    "end": round(s.end, 4),
                    "frames": [s.start_frame, s.end_frame],
                    "layers": [l.spec.id for l in s.layers],
                    "transition_in": s.transition_in.type if s.transition_in else None,
                }
                for s in self.scenes
            ],
            "audio": {
                a.id: {
                    "start": round(a.start, 4),
                    "duration": round(a.duration, 4),
                    "tempo": a.tempo,
                    "beats": len(a.beats),
                    "words": len(a.words),
                }
                for a in self.audio.values()
            },
        }


_MOVE_DEFAULTS = {"push_in": 0.25, "pull_out": 0.25}


def _move_tracks(cam: Camera, dur: float) -> dict[str, Track]:
    moves: list[CameraMove] = cam.move if isinstance(cam.move, list) else [cam.move]  # type: ignore[list-item]
    D = cam.distance
    x = y = 0.0
    z = -D
    for mv in moves:
        a = mv.amount if mv.amount is not None else _MOVE_DEFAULTS.get(mv.preset, 0.3)
        if mv.preset == "push_in":
            z += D * min(a, 0.9)
        elif mv.preset == "pull_out":
            z -= D * a
        elif mv.preset == "pan_right":
            x += a
        elif mv.preset == "pan_left":
            x -= a
        elif mv.preset == "pan_up":
            y += a
        elif mv.preset == "pan_down":
            y -= a
    if (x, y, z) == (0.0, 0.0, -D):
        return {}
    ease = moves[0].ease
    return {"pos": [(0.0, (0.0, 0.0, -D), ease), (dur, (x, y, z), ease)]}


def resolve_times(
    scenario: Scenario,
    audio: dict[str, AudioInfo] | None = None,
    aspects: dict[str, float] | None = None,
    unavailable_tracks: frozenset[str] | set[str] = frozenset(),
    size: tuple[int, int] | None = None,
) -> Timeline:
    """Resolve every time expression. Raises ScenarioError listing ALL problems found.

    `aspects` maps "<scene id>/<layer id>" to width / height (default 1.0).
    `size` overrides output width/height (draft renders).
    """
    audio = audio or {}
    aspects = aspects or {}
    issues: list[Issue] = []
    fps = float(scenario.output.fps)
    W, H = size or (scenario.output.width, scenario.output.height)
    unavailable = frozenset(unavailable_tracks)

    def err(code: str, msg: str, path: str, hint: str | None = None, severity: str = "error", patch=None):
        issues.append(Issue(code, msg, path, severity, hint, patch))

    def timeval(expr, ctx: TimeCtx, local: bool, path: str, fallback: float,
                numbers_local: bool | None = None) -> float:
        try:
            return parse_time(expr, ctx, local, numbers_local)
        except _Unavailable:
            return fallback
        except TimeExprError as e:
            err(e.code, e.message, path, e.hint)
            return fallback

    # ---- ids
    seen: dict[str, int] = {}
    for i, sc in enumerate(scenario.scenes):
        if sc.id in seen:
            err("DUPLICATE_ID", f"Scene id '{sc.id}' is used more than once.", f"/scenes/{i}/id",
                "Scene ids must be unique.")
        seen[sc.id] = i
        lseen: set[str] = set()
        for j, ly in enumerate(sc.layers):
            if ly.id in lseen:
                err("DUPLICATE_ID", f"Layer id '{ly.id}' is used more than once in scene '{sc.id}'.",
                    f"/scenes/{i}/layers/{j}/id", "Layer ids must be unique within a scene.")
            lseen.add(ly.id)
    tseen: set[str] = set()
    for i, tr in enumerate(scenario.audio.tracks):
        if tr.id in tseen:
            err("DUPLICATE_ID", f"Audio track id '{tr.id}' is used more than once.", f"/audio/tracks/{i}/id")
        tseen.add(tr.id)
        if tr.duck and tr.duck.under not in {t.id for t in scenario.audio.tracks}:
            err("UNKNOWN_TRACK", f"duck.under refers to unknown track '{tr.duck.under}'.",
                f"/audio/tracks/{i}/duck/under", f"Tracks: {[t.id for t in scenario.audio.tracks]}.")

    # ---- scene boundaries
    resolved: list[ResolvedScene] = []
    cursor = 0.0
    n = len(scenario.scenes)
    for i, sc in enumerate(scenario.scenes):
        path = f"/scenes/{i}"
        ctx = TimeCtx(audio, scenario.markers, scene_start=cursor, scene_end=None, unavailable=unavailable)
        if sc.duration is not None:
            end = cursor + sc.duration
        elif sc.end is not None:
            end = timeval(sc.end, ctx, False, f"{path}/end", cursor + 1.0, numbers_local=False)
        elif i == n - 1 and (audio or unavailable):
            end = timeval("audio.end", ctx, False, f"{path}/end", cursor + 1.0)
        else:
            err("DURATION_MISSING", f"Scene '{sc.id}' has no length.", path,
                "Add 'duration' (seconds) or 'end' (e.g. 'marker:part2', 'beat:16', 'audio:vo.end'). "
                "Only the last scene may omit it, and only when there is audio.",
                patch={"op": "add", "path": f"{path}/duration", "value": 4.0})
            end = cursor + 1.0
        sf, ef = int(round(cursor * fps)), int(round(end * fps))
        if ef <= sf:
            err("SCENE_EMPTY",
                f"Scene '{sc.id}' would end at {end:.3f}s, not after its start at {cursor:.3f}s.",
                f"{path}/end" if sc.end is not None else path,
                "Scenes play back to back; 'end' is a GLOBAL time and must be later than the previous scene's end.")
            ef = sf + max(1, int(round(fps)))
        resolved.append(ResolvedScene(i, sc, path, sf / fps, ef / fps, sf, ef))
        cursor = ef / fps

    # ---- transitions
    for i, rs in enumerate(resolved):
        sc = rs.spec
        tin = sc.transition_in
        if i > 0 and resolved[i - 1].spec.transition_out is not None:
            if tin is not None:
                err("TRANSITION_CONFLICT",
                    f"Scene '{resolved[i - 1].spec.id}' has transition_out and scene '{sc.id}' has transition_in.",
                    f"{rs.path}/transition_in", "They describe the same cut; keep only one.")
            else:
                tin = resolved[i - 1].spec.transition_out
        if tin is not None and tin.type != "cut" and tin.duration > 0:
            if tin.duration > rs.duration:
                err("TRANSITION_TOO_LONG",
                    f"Transition into '{sc.id}' lasts {tin.duration}s but the scene is only {rs.duration:.2f}s.",
                    f"{rs.path}/transition_in", "It will be shortened to the scene length.", severity="warning")
                tin = tin.model_copy(update={"duration": rs.duration})
            rs.transition_in = tin
        if i == n - 1 and sc.transition_out is not None and sc.transition_out.type != "cut":
            tout = sc.transition_out
            if tout.duration > rs.duration:
                tout = tout.model_copy(update={"duration": rs.duration})
            if tout.duration > 0:
                rs.transition_out = tout

    # ---- per-scene content
    for rs in resolved:
        sc, cam = rs.spec, rs.spec.camera
        dur = rs.duration
        ctx = TimeCtx(audio, scenario.markers, rs.start, rs.end, unavailable)
        layer_z = {ly.id: ly.z for ly in sc.layers}

        def focus_z(layer_id: str, path: str) -> float:
            if layer_id in layer_z:
                return layer_z[layer_id]
            close = difflib.get_close_matches(layer_id, list(layer_z), n=1)
            err("UNKNOWN_LAYER", f"focus_on refers to unknown layer '{layer_id}'.", path,
                (f"Did you mean '{close[0]}'? " if close else "") + f"Layers in this scene: {list(layer_z)}.",
                patch={"op": "replace", "path": path, "value": close[0]} if close else None)
            return 0.0

        rs.default_focus = focus_z(cam.focus_on, f"{rs.path}/camera/focus_on") if cam.focus_on else cam.focus

        if cam.move is not None:
            rs.cam_tracks = _move_tracks(cam, dur)
        else:
            tracks: dict[str, Track] = {}
            last_t = -1e9
            for k, kf in enumerate(cam.keyframes):
                kpath = f"{rs.path}/camera/keyframes/{k}"
                t = timeval(kf.t, ctx, True, f"{kpath}/t", 0.0)
                if t < last_t - 1e-9:
                    err("KEYFRAMES_NOT_SORTED",
                        f"Camera keyframe {k} is at {t:.3f}s, before the previous one at {last_t:.3f}s.",
                        f"{kpath}/t", "List keyframes in time order.")
                last_t = max(last_t, t)
                if t < -1e-6 or t > dur + 1e-6:
                    err("TIME_OUTSIDE_SCENE",
                        f"Camera keyframe {k} is at {t:.3f}s but scene '{sc.id}' runs 0..{dur:.3f}s.",
                        f"{kpath}/t", "The camera holds the nearest keyframe outside this range.", severity="warning")
                if kf.pos is not None:
                    tracks.setdefault("pos", []).append((t, tuple(kf.pos), kf.ease))
                if kf.zoom is not None:
                    tracks.setdefault("zoom", []).append((t, kf.zoom, kf.ease))
                if kf.roll_deg is not None:
                    tracks.setdefault("roll", []).append((t, kf.roll_deg, kf.ease))
                if kf.focus is not None:
                    tracks.setdefault("focus", []).append((t, kf.focus, kf.ease))
                elif kf.focus_on is not None:
                    tracks.setdefault("focus", []).append((t, focus_z(kf.focus_on, f"{kpath}/focus_on"), kf.ease))
            for tr in tracks.values():
                tr.sort(key=lambda it: it[0])
            rs.cam_tracks = tracks

        for j, ly in enumerate(sc.layers):
            lpath = f"{rs.path}/layers/{j}"
            key = f"{sc.id}/{ly.id}"
            aspect = aspects.get(key)
            if aspect is None:
                aspect = layer_aspect(ly, W / H) if ly.art is not None else 1.0
            rl = ResolvedLayer(ly, j, lpath, key, float(aspect))
            if ly.enter is not None:
                rl.enter_at = timeval(ly.enter.at if ly.enter.at is not None else 0.0, ctx, True, f"{lpath}/enter/at", 0.0)
                if rl.enter_at > dur + 1e-6:
                    err("TIME_OUTSIDE_SCENE",
                        f"Layer '{ly.id}' enters at {rl.enter_at:.3f}s, after scene '{sc.id}' ends ({dur:.3f}s).",
                        f"{lpath}/enter/at", "It will never be visible.", severity="warning")
            if ly.exit is not None:
                default_exit = max(0.0, dur - ly.exit.duration)
                rl.exit_at = timeval(ly.exit.at if ly.exit.at is not None else default_exit, ctx, True,
                                     f"{lpath}/exit/at", default_exit)
                if rl.enter_at is not None and rl.exit_at < rl.enter_at:
                    err("EXIT_BEFORE_ENTER",
                        f"Layer '{ly.id}' exits at {rl.exit_at:.3f}s before it enters at {rl.enter_at:.3f}s.",
                        f"{lpath}/exit/at")
            last_t = -1e9
            for k, kf in enumerate(ly.keyframes):
                kpath = f"{lpath}/keyframes/{k}"
                t = timeval(kf.t, ctx, True, f"{kpath}/t", 0.0)
                if t < last_t - 1e-9:
                    err("KEYFRAMES_NOT_SORTED",
                        f"Keyframe {k} of layer '{ly.id}' is at {t:.3f}s, before the previous one at {last_t:.3f}s.",
                        f"{kpath}/t", "List keyframes in time order.")
                last_t = max(last_t, t)
                for name, value in (("offset", kf.offset), ("scale", kf.scale), ("rot", kf.rot_deg),
                                    ("opacity", kf.opacity)):
                    if value is not None:
                        rl.tracks.setdefault(name, []).append(
                            (t, tuple(value) if name == "offset" else value, kf.ease))
            for tr in rl.tracks.values():
                tr.sort(key=lambda it: it[0])
            rs.layers.append(rl)

        for owner, bp, ppath in [(None, cam.beat_pulse, f"{rs.path}/camera/beat_pulse")] + [
            (rl, rl.spec.beat_pulse, f"{rl.path}/beat_pulse") for rl in rs.layers
        ]:
            if bp is not None:
                try:
                    ctx.series("beat", bp.track)
                except _Unavailable:
                    pass
                except TimeExprError as e:
                    err(e.code, e.message.replace("'beat:' used", "beat_pulse used"), ppath, e.hint)

    errors, warnings = split(issues)
    if errors:
        raise ScenarioError(errors + warnings)
    return Timeline(scenario, fps, int(W), int(H), resolved, audio, warnings)
