"""evaluate(timeline, frame) -> FrameState. A pure function of the frame number.

Nothing here accumulates between frames, so any frame can be computed on its
own: stills, parallel rendering and re-renders all give identical results.
"""
from __future__ import annotations

import math
from bisect import bisect_right
from dataclasses import dataclass, field
from typing import Any, Optional

from . import camera as cam_math
from . import dof as dof_math
from .easing import EASINGS, ease
from .schema import ANCHOR_VECTORS, Anim, PaperEdge, Shadow, ShadowOverride
from .state import CameraState, FrameState, LayerState, ScenePass, ShadowState, TransitionState
from .timeline import ResolvedLayer, ResolvedScene, Timeline, Track

_DIR = {"left": (-1.0, 0.0), "right": (1.0, 0.0), "up": (0.0, 1.0), "down": (0.0, -1.0)}
MIN_OPACITY = 0.002
MAX_COVER_MULT = 4.0


def _lerp(a: Any, b: Any, p: float) -> Any:
    if isinstance(a, tuple):
        return tuple(x + (y - x) * p for x, y in zip(a, b))
    return a + (b - a) * p


class _Sampler:
    """Keyframe track with easing. Holds the first/last value outside its range."""

    __slots__ = ("track", "times")

    def __init__(self, track: Track):
        self.track = track
        self.times = [k[0] for k in track]

    def __call__(self, t: float) -> Any:
        tr = self.track
        if t <= self.times[0]:
            return tr[0][1]
        if t >= self.times[-1]:
            return tr[-1][1]
        i = bisect_right(self.times, t) - 1
        t0, v0, _ = tr[i]
        t1, v1, e1 = tr[i + 1]
        if t1 <= t0:
            return v1
        return _lerp(v0, v1, EASINGS[e1]((t - t0) / (t1 - t0)))


def _pulse(beats: list[float], t: float, amount: float, decay: float) -> float:
    i = bisect_right(beats, t) - 1
    if i < 0:
        return 0.0
    return amount * math.exp(-(t - beats[i]) / decay)


@dataclass
class LayerStats:
    key: str
    scene_id: str
    layer_id: str
    path: str
    samples: int = 0
    visible_samples: int = 0
    max_w_px: float = 0.0
    max_h_px: float = 0.0
    max_sigma: float = 0.0
    min_sigma: float = math.inf
    cover_need: float = 0.0
    cover_worst_t: Optional[float] = None
    behind_t: Optional[float] = None


class LayerRuntime:
    def __init__(self, rl: ResolvedLayer, scene: "SceneRuntime"):
        spec = rl.spec
        self.rl, self.spec, self.scene = rl, spec, scene
        D = scene.D
        self.k = cam_math.ref_factor(spec.z, D) if spec.space == "screen" else 1.0
        hx, hy = cam_math.half_extent(scene.W, scene.H)
        ax, ay = ANCHOR_VECTORS[spec.anchor]
        self.pos = (spec.pos[0] + ax * hx, spec.pos[1] + ay * hy)  # from the frame centre, screen units
        self.base_x, self.base_y = self.pos[0] * self.k, self.pos[1] * self.k
        a = rl.aspect if rl.aspect > 0 else 1.0
        if spec.fit == "cover":
            h_s = max(2 * hy, 2 * hx / a)
            w_s = h_s * a
        elif spec.screen_height is not None and spec.screen_width is not None:
            w_s, h_s = spec.screen_width, spec.screen_height
        elif spec.screen_height is not None:
            h_s = spec.screen_height
            w_s = h_s * a
        else:
            w_s = spec.screen_width or 1.0
            h_s = w_s / a
        self.ref_w, self.ref_h = w_s, h_s  # screen units at the reference camera, before `scale`
        # a solid colour with fit: cover has no edges worth tracking: it simply fills the frame
        self.is_fill = spec.kind == "color" and spec.fit == "cover"
        self.cover_mult = 1.0
        self.sampler = {name: _Sampler(tr) for name, tr in rl.tracks.items() if tr}
        style = scene.tl.scenario.style

        # shadow / edge configuration (also read by asset preparation)
        sh = spec.shadow
        self.shadow_cfg: Optional[Shadow] = None
        art = spec.art
        if sh is True or (sh is None and spec.fit != "cover" and (art is None or art.SHADOW)):
            self.shadow_cfg = style.shadow
        elif isinstance(sh, ShadowOverride):
            self.shadow_cfg = style.shadow.model_copy(update=sh.model_dump(exclude_none=True))
        if self.shadow_cfg is not None and self.shadow_cfg.opacity <= 0:
            self.shadow_cfg = None
        auto_edge = spec.fit != "cover" and (
            spec.kind == "image" or (spec.kind == "text" and spec.text_spec().label is not None)
            or (art is not None and art.EDGE)
        )
        want_edge = auto_edge if spec.edge is None else spec.edge
        self.edge_cfg: Optional[PaperEdge] = style.paper_edge if (want_edge and style.paper_edge) else None
        if self.edge_cfg is not None and self.edge_cfg.width <= 0:
            self.edge_cfg = None
        lx, ly = style.light_dir
        n = math.hypot(lx, ly) or 1.0
        self.light = (lx / n, ly / n)

        bp = spec.beat_pulse
        self.beats = scene.local_beats(bp.track) if bp else []

    # ------------------------------------------------------------------ animation

    def _slide_distance(self, anim: Anim) -> float:
        if anim.distance is not None:
            return anim.distance
        hx, hy = cam_math.half_extent(self.scene.W, self.scene.H)
        half = math.hypot(self.ref_w, self.ref_h) * self.spec.scale / 2
        dx, dy = _DIR[anim.dir or "left"]
        px, py = self.pos
        edge = (hx - px * dx) if dx else (hy - py * dy)
        return max(0.2, edge + half + 0.1)

    def _enter(self, anim: Anim, te: float) -> tuple[float, float, float, float, float]:
        """(dx, dy, scale, rot, opacity) contribution while entering."""
        p = 1.0 if anim.duration <= 0 else min(1.0, te / anim.duration)
        if anim.preset == "cut" or p >= 1.0:
            return 0.0, 0.0, 1.0, 0.0, 1.0
        quick = min(1.0, p * 4)
        if anim.preset == "fade":
            return 0.0, 0.0, 1.0, 0.0, ease(anim.ease or "outCubic", p)
        if anim.preset in ("slide_from", "slide_to"):
            e = ease(anim.ease or "outCubic", p)
            dx, dy = _DIR[anim.dir or "left"]
            dist = self._slide_distance(anim) * (1 - e)
            return dx * dist, dy * dist, 1.0, 0.0, 1.0
        if anim.preset in ("drop_in", "drop_out"):
            e = ease(anim.ease or "outBack", p)
            sign = 1.0 if (self.rl.index % 2 == 0) else -1.0
            return 0.0, 0.0, 1.0 + 0.3 * (1 - e), sign * 6.0 * (1 - e), quick
        if anim.preset in ("pop", "pop_out"):
            return 0.0, 0.0, max(0.0, ease(anim.ease or "outBack", p)), 0.0, quick
        if anim.preset == "swing":
            return 0.0, 0.0, 1.0, 18.0 * (1 - p) ** 2 * math.cos(p * 3 * math.pi), quick
        return 0.0, 0.0, 1.0, 0.0, 1.0

    def _exit(self, anim: Anim, tx: float) -> tuple[float, float, float, float, float]:
        p = 1.0 if anim.duration <= 0 else min(1.0, tx / anim.duration)
        if anim.preset == "cut":
            return 0.0, 0.0, 1.0, 0.0, 0.0
        late = max(0.0, min(1.0, (1 - p) * 4))
        if anim.preset == "fade":
            return 0.0, 0.0, 1.0, 0.0, 1 - ease(anim.ease or "inCubic", p)
        if anim.preset in ("slide_to", "slide_from"):
            e = ease(anim.ease or "inCubic", p)
            dx, dy = _DIR[anim.dir or "left"]
            dist = self._slide_distance(anim) * e
            return dx * dist, dy * dist, 1.0, 0.0, 1.0
        if anim.preset in ("drop_out", "drop_in"):
            e = ease(anim.ease or "inCubic", p)
            sign = 1.0 if (self.rl.index % 2 == 0) else -1.0
            hy = cam_math.half_extent(self.scene.W, self.scene.H)[1]
            dist = anim.distance if anim.distance is not None else hy + self.pos[1] + self.ref_h
            return 0.0, -dist * e, 1.0, sign * 25.0 * e, 1.0
        if anim.preset in ("pop_out", "pop"):
            return 0.0, 0.0, max(0.0, 1 - ease(anim.ease or "inBack", p)), 0.0, late
        if anim.preset == "swing":
            return 0.0, 0.0, 1.0, 18.0 * p * p, 1 - p
        return 0.0, 0.0, 1.0, 0.0, 1.0

    def in_transition(self, t_anim: float) -> bool:
        """True while the enter or exit animation is playing (or the layer is gone)."""
        spec = self.spec
        if spec.enter is not None and self.rl.enter_at is not None:
            if t_anim < self.rl.enter_at + spec.enter.duration:
                return True
        if spec.exit is not None and self.rl.exit_at is not None and t_anim >= self.rl.exit_at:
            return True
        return False

    # ---------------------------------------------------------------------- state

    def state(self, cam: CameraState, t_anim: float) -> LayerState:
        spec, scene = self.spec, self.scene
        W, H, D = scene.W, scene.H, scene.D
        dx = dy = 0.0
        scale = spec.scale * self.cover_mult
        rot = spec.rot_deg
        op = spec.opacity

        if spec.enter is not None and self.rl.enter_at is not None:
            te = t_anim - self.rl.enter_at
            if te < 0:
                op = 0.0
            else:
                ex, ey, es, er, eo = self._enter(spec.enter, te)
                dx += ex; dy += ey; scale *= es; rot += er; op *= eo
        if spec.exit is not None and self.rl.exit_at is not None:
            tx = t_anim - self.rl.exit_at
            if tx >= 0:
                if tx >= spec.exit.duration:
                    op = 0.0
                else:
                    ex, ey, es, er, eo = self._exit(spec.exit, tx)
                    dx += ex; dy += ey; scale *= es; rot += er; op *= eo
        smp = self.sampler
        if smp:
            if "offset" in smp:
                ox, oy = smp["offset"](t_anim)
                dx += ox; dy += oy
            if "scale" in smp:
                scale *= smp["scale"](t_anim)
            if "rot" in smp:
                rot += smp["rot"](t_anim)
            if "opacity" in smp:
                op *= smp["opacity"](t_anim)
        wg = spec.wiggle
        if wg is not None:
            ph = 2 * math.pi * (wg.hz * t_anim + wg.phase)
            rot += wg.rot_deg * math.sin(ph)
            dx += wg.pos[0] * math.sin(ph * 0.83 + 1.3)
            dy += wg.pos[1] * math.cos(ph * 1.17)
            scale *= 1 + wg.scale * math.sin(ph * 1.31 + 0.7)
        if self.beats:
            scale *= 1 + _pulse(self.beats, t_anim, spec.beat_pulse.amount, spec.beat_pulse.decay)  # type: ignore[union-attr]

        s, d = cam_math.plane_scale(spec.z, cam.z, cam.zoom, D)
        behind = d <= D * cam_math.NEAR_FRACTION
        if behind:
            return LayerState(spec.id, self.rl.key, spec.z, d, 0.0, 0.0, 0.0, 0.0, 0.0, rot, 0.0, 0.0, 0.0, False)
        if self.is_fill:
            return LayerState(spec.id, self.rl.key, spec.z, d, s, W / 2, H / 2, float(W), float(H), 0.0, op,
                              0.0, 0.0, op > MIN_OPACITY, None, True)
        r2 = min(W, H) / 2
        X, Y = self.base_x + dx * self.k, self.base_y + dy * self.k
        sx, sy = cam_math.project(X, Y, s, cam.x, cam.y, cam.roll_deg)
        cx, cy = cam_math.to_px(sx, sy, W, H)
        world_w, world_h = self.ref_w * self.k * scale, self.ref_h * self.k * scale
        w_px, h_px = world_w * s * r2, world_h * s * r2
        rot_screen = rot - cam.roll_deg

        dcfg = scene.spec.camera.dof
        coc_u = dof_math.coc(d, cam.focus_z - cam.z, dcfg.aperture, D, cam.zoom, dcfg.max_blur)
        sigma, radius = dof_math.sigma_px(coc_u, spec.blur, W, H)
        if sigma < 0.3:
            sigma = 0.0

        shadow = None
        cfg = self.shadow_cfg
        if cfg is not None and op > MIN_OPACITY:
            s_r, d_r = cam_math.plane_scale(spec.z + cfg.distance, cam.z, cam.zoom, D)
            if d_r > 0:
                Xs = X + self.light[0] * cfg.offset * self.k
                Ys = Y + self.light[1] * cfg.offset * self.k
                ssx, ssy = cam_math.project(Xs, Ys, s_r, cam.x, cam.y, cam.roll_deg)
                scx, scy = cam_math.to_px(ssx, ssy, W, H)
                shadow = ShadowState(scx, scy, world_w * s_r * r2, world_h * s_r * r2, cfg.opacity * op, cfg.color)

        st = LayerState(spec.id, self.rl.key, spec.z, d, s, cx, cy, w_px, h_px, rot_screen, op, sigma, radius,
                        False, shadow)
        if op > MIN_OPACITY and w_px > 0.25 and h_px > 0.25:
            margin = 3 * sigma + 4 + (scene.pad_px if (cfg or self.edge_cfg) else 0)
            xs, ys = zip(*st.corners(margin, margin))
            st.visible = max(xs) > 0 and min(xs) < W and max(ys) > 0 and min(ys) < H
            if not st.visible and shadow is not None:
                # the layer itself is off-screen but its shadow may still be in frame
                half = math.hypot(shadow.w, shadow.h) / 2 + margin
                st.visible = (shadow.cx + half > 0 and shadow.cx - half < W
                              and shadow.cy + half > 0 and shadow.cy - half < H)
        return st


class SceneRuntime:
    def __init__(self, rs: ResolvedScene, tl: Timeline):
        self.rs, self.spec, self.tl = rs, rs.spec, tl
        self.W, self.H = tl.width, tl.height
        cam = rs.spec.camera
        self.D = cam.distance
        self.cam_sampler = {name: _Sampler(tr) for name, tr in rs.cam_tracks.items() if tr}
        style = tl.scenario.style
        self.background = rs.spec.background or style.background
        self.sm_fps = style.stop_motion_fps
        # generous on-screen allowance for edge + shadow softness when culling
        self.pad_px = (0.03 + style.shadow.softness * 3 + style.shadow.offset) * min(self.W, self.H) / 2
        self.cam_beats = self.local_beats(cam.beat_pulse.track) if cam.beat_pulse else []
        self.layers = [LayerRuntime(rl, self) for rl in rs.layers]
        # draw order: far to near; ties keep declaration order (later = on top)
        self.order = sorted(range(len(self.layers)), key=lambda i: (-self.layers[i].spec.z, i))

    def local_beats(self, track: str | None) -> list[float]:
        infos = self.tl.audio
        info = infos.get(track) if track else next((a for a in infos.values() if a.beats), None)
        return [b - self.rs.start for b in info.beats] if info else []

    def camera_at(self, t: float) -> CameraState:
        cam = self.spec.camera
        smp = self.cam_sampler
        x, y, z = smp["pos"](t) if "pos" in smp else (0.0, 0.0, -self.D)
        zoom = smp["zoom"](t) if "zoom" in smp else 1.0
        roll = smp["roll"](t) if "roll" in smp else 0.0
        focus = smp["focus"](t) if "focus" in smp else self.rs.default_focus
        if cam.drift is not None:
            w = 2 * math.pi * cam.drift.hz * t
            ph = self.rs.index * 1.7
            x += cam.drift.amp * (math.sin(w + ph) + 0.5 * math.sin(w * 1.71 + 2.1 + ph))
            y += cam.drift.amp * (math.cos(w * 0.87 + ph) + 0.5 * math.sin(w * 2.13 + 0.4 + ph))
        if self.cam_beats:
            zoom *= 1 + _pulse(self.cam_beats, t, cam.beat_pulse.amount, cam.beat_pulse.decay)  # type: ignore[union-attr]
        return CameraState(x, y, z, zoom, roll, focus)

    def anim_time(self, t: float) -> float:
        if self.sm_fps:
            return math.floor(t * self.sm_fps + 1e-6) / self.sm_fps
        return t

    def all_states(self, t: float) -> tuple[CameraState, list[LayerState]]:
        cam = self.camera_at(t)
        ta = self.anim_time(t)
        return cam, [self.layers[i].state(cam, ta) for i in self.order]

    def scene_pass(self, t: float) -> ScenePass:
        cam, states = self.all_states(t)
        return ScenePass(
            self.spec.id, self.rs.index, t, self.background, cam,
            [s for s in states if s.visible], [s for s in states if not s.visible],
        )


# --------------------------------------------------------------------------- survey


def _survey(tl: Timeline) -> dict[str, Any]:
    """Walk the whole timeline frame by frame and collect per-layer extremes.

    Every frame counts: a layer on screen for one or two frames (a counter digit) would otherwise be
    missed and rasterized far too small.
    """
    step = 1
    layers: dict[str, LayerStats] = {}
    scenes: dict[str, dict[str, Any]] = {}
    W, H = tl.width, tl.height
    for idx, rt in enumerate(tl.runtimes):
        rs = rt.rs
        by_key = {lr.rl.key: lr for lr in rt.layers}
        for lr in rt.layers:
            layers[lr.rl.key] = LayerStats(lr.rl.key, rs.spec.id, lr.spec.id, lr.rl.path)
        # the scene stays on screen under the next scene's transition
        tail = 0.0
        if idx + 1 < len(tl.scenes) and tl.scenes[idx + 1].transition_in is not None:
            tail = tl.scenes[idx + 1].transition_in.duration
        n_frames = rs.end_frame - rs.start_frame + int(math.ceil(tail * tl.fps))
        frames = list(range(0, n_frames, step))
        if frames[-1] != n_frames - 1:
            frames.append(n_frames - 1)
        worst_focus, worst_t, soft_samples = 0.0, None, 0
        soft_limit = max(2.5, 0.004 * min(W, H))
        for f in frames:
            t = f / tl.fps
            _cam, states = rt.all_states(t)
            t_anim = rt.anim_time(t)
            sharpest = math.inf
            for st in states:
                ls = layers[st.asset]
                ls.samples += 1
                if st.distance <= rt.D * cam_math.NEAR_FRACTION:
                    if ls.behind_t is None:
                        ls.behind_t = t
                    continue
                if st.opacity <= MIN_OPACITY:
                    continue
                ls.max_w_px = max(ls.max_w_px, st.w)
                ls.max_h_px = max(ls.max_h_px, st.h)
                ls.max_sigma = max(ls.max_sigma, st.blur_px)
                ls.min_sigma = min(ls.min_sigma, st.blur_px)
                if not by_key[st.asset].in_transition(t_anim):  # a layer sliding in/out is meant to uncover
                    need = cam_math.cover_factor(st.cx, st.cy, st.w, st.h, st.rot_deg, W, H)
                    if need > ls.cover_need:
                        ls.cover_need, ls.cover_worst_t = need, t
                if st.visible:
                    ls.visible_samples += 1
                    sharpest = min(sharpest, st.blur_px)
            if sharpest != math.inf:
                if sharpest > worst_focus:
                    worst_focus, worst_t = sharpest, t
                if sharpest > soft_limit:
                    soft_samples += 1
        scenes[rs.spec.id] = {"worst_focus_sigma": worst_focus, "worst_focus_t": worst_t,
                              "soft_seconds": soft_samples * step / tl.fps}
    return {"layers": layers, "scenes": scenes}


def prepare(tl: Timeline) -> Timeline:
    """Build per-scene runtimes, size `fit: cover` layers for the whole camera path, and survey the timeline."""
    tl.runtimes = [SceneRuntime(rs, tl) for rs in tl.scenes]
    stats = _survey(tl)
    resized = False
    for rt in tl.runtimes:
        for lr in rt.layers:
            if lr.spec.fit == "cover":
                need = stats["layers"][lr.rl.key].cover_need
                if need > 1.0 and math.isfinite(need):
                    # capped: a cover layer that is animated out of frame is reported by validate instead
                    lr.cover_mult = min(MAX_COVER_MULT, need * 1.02)
                    resized = True
    tl.stats = _survey(tl) if resized else stats
    return tl


# ------------------------------------------------------------------------- evaluate


def _blank_pass(tl: Timeline, index: int, background: str) -> ScenePass:
    return ScenePass("", index, 0.0, background, CameraState(0, 0, -10, 1, 0, 0))


def evaluate(tl: Timeline, frame: int | None = None, t: float | None = None) -> FrameState:
    """State of one frame. Give `frame`, or `t` in seconds (snapped to the nearest frame)."""
    if not tl.runtimes:
        prepare(tl)
    if frame is None:
        frame = tl.frame_at(t or 0.0)
    frame = max(0, min(tl.total_frames - 1, int(frame)))
    time = frame / tl.fps
    i = tl.scene_index_at(frame)
    rs, rt = tl.scenes[i], tl.runtimes[i]
    lt = time - rs.start
    style = tl.scenario.style
    paper = style.paper_edge.color if style.paper_edge else "#F7F3EA"

    def trans_color(tr) -> str:
        if tr.color:
            return tr.color
        return paper if tr.type == "paper_wipe" else style.background

    cur = rt.scene_pass(lt)
    passes = [cur]
    trans = None
    tin, tout = rs.transition_in, rs.transition_out
    if tin is not None and lt < tin.duration:
        if i > 0:
            prev_rt = tl.runtimes[i - 1]
            prev = prev_rt.scene_pass(time - tl.scenes[i - 1].start)
        else:
            prev = _blank_pass(tl, -1, style.background)
        passes = [prev, cur]
        trans = TransitionState(tin.type, ease(tin.ease, lt / tin.duration), tin.dir, trans_color(tin), i)
    elif tout is not None and lt > rs.duration - tout.duration:
        p = (lt - (rs.duration - tout.duration)) / tout.duration
        passes = [cur, _blank_pass(tl, i + 1, style.background)]
        trans = TransitionState(tout.type, ease(tout.ease, p), tout.dir, trans_color(tout), i + 1)

    grain_index = int(math.floor(time * style.stop_motion_fps + 1e-6)) if style.stop_motion_fps else frame
    return FrameState(frame, time, tl.width, tl.height, passes, trans, style.grain, grain_index, style.vignette)
