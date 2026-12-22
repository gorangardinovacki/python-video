"""Semantic checks on a resolved, prepared timeline.

Schema errors and time-expression errors are raised earlier; these are the
problems you can only see by walking the camera path: uncovered backgrounds,
layers behind the camera, nothing in focus, assets too small for their size
on screen.
"""
from __future__ import annotations

import math
from typing import Any

from .errors import Issue
from .timeline import Timeline


def check_output(scenario) -> list[Issue]:
    out: list[Issue] = []
    for name in ("width", "height"):
        v = getattr(scenario.output, name)
        if v % 2:
            out.append(Issue(
                "ODD_DIMENSIONS", f"output.{name} is {v}; H.264/H.265 with yuv420p needs even dimensions.",
                f"/output/{name}", hint=f"Use {v + 1} or {v - 1}.",
                suggested_patch={"op": "replace", "path": f"/output/{name}", "value": v + 1},
            ))
    return out


def check(tl: Timeline, sources: dict[str, dict[str, Any]] | None = None) -> list[Issue]:
    """`sources` maps a layer key to {"width", "height"} of its image file, for resolution checks."""
    sources = sources or {}
    out: list[Issue] = []
    R = min(tl.width, tl.height)

    for rt in tl.runtimes:
        rs = rt.rs
        cam = rs.spec.camera
        if "focus" in rs.cam_tracks and (cam.focus_on is not None or cam.focus != 0.0):
            out.append(Issue(
                "FOCUS_DEFAULT_IGNORED",
                f"Scene '{rs.spec.id}': camera.focus/focus_on is ignored because keyframes set the focus.",
                f"{rs.path}/camera", "warning",
                "A property animates only between keyframes that set it. Put the starting focus in the first keyframe.",
            ))
        for lr in rt.layers:
            st = tl.stats["layers"][lr.rl.key]
            spec = lr.spec
            if st.behind_t is not None:
                out.append(Issue(
                    "LAYER_BEHIND_CAMERA",
                    f"Layer '{spec.id}' (z={spec.z:g}) is at or behind the camera at t={st.behind_t:.2f}s "
                    f"in scene '{rs.spec.id}'.",
                    lr.rl.path,
                    hint=f"Keep the camera's z below {spec.z - rt.D * 0.1:g} (camera pos[2] must stay well under the "
                         f"layer's z), or move the layer further away.",
                ))
                continue
            if st.visible_samples == 0:
                out.append(Issue(
                    "LAYER_NEVER_VISIBLE",
                    f"Layer '{spec.id}' is never visible in scene '{rs.spec.id}' (off-screen or fully transparent).",
                    lr.rl.path, "warning",
                    "Check pos (screen units, y up), opacity and enter/exit times. `kolaz inspect --at T` shows where it is.",
                ))
            if spec.fit == "cover" and st.cover_need > 1.001:
                need = spec.scale * st.cover_need * 1.02
                out.append(Issue(
                    "LAYER_UNDERCOVERS_FRAME",
                    f"Layer '{spec.id}' does not cover the frame at t={st.cover_worst_t:.2f}s in scene "
                    f"'{rs.spec.id}' (it would need to be {st.cover_need:.2f}x larger).",
                    lr.rl.path,
                    hint=f"The camera move is too large for automatic sizing. Set scale to at least {need:.2f} "
                         f"(the image will be enlarged that much), or reduce the camera travel / pull-out.",
                    suggested_patch={"op": "add", "path": f"{lr.rl.path}/scale", "value": round(need, 2)},
                ))
            src = sources.get(lr.rl.key)
            if src and st.max_h_px > 0 and st.visible_samples:
                need_h = st.max_h_px
                if src["height"] * 1.5 < need_h:
                    out.append(Issue(
                        "LOW_RES_ASSET",
                        f"Layer '{spec.id}' is shown up to {need_h:.0f}px tall but its image is only "
                        f"{src['height']}px tall; it will look soft.",
                        f"{lr.rl.path}/src", "warning",
                        f"Use an image at least {math.ceil(need_h)}px tall, make the layer smaller, or avoid "
                        f"pushing the camera this close.",
                    ))
        sc_stats = tl.stats["scenes"][rs.spec.id]
        if cam.dof.aperture > 0 and sc_stats["worst_focus_t"] is not None:
            # a rack focus briefly passes through empty depth; only sustained softness is a problem
            if sc_stats["soft_seconds"] >= 1.0:
                out.append(Issue(
                    "NO_LAYER_IN_FOCUS",
                    f"Scene '{rs.spec.id}': nothing is sharp for about {sc_stats['soft_seconds']:.1f}s "
                    f"(worst at t={sc_stats['worst_focus_t']:.2f}s, where the sharpest visible layer is blurred "
                    f"by {sc_stats['worst_focus_sigma']:.1f}px).",
                    f"{rs.path}/camera", "warning",
                    "Set camera.focus_on (or a keyframe's focus_on) to the layer the viewer should look at, "
                    "or lower camera.dof.aperture.",
                ))

    vend = tl.duration
    for i, tr in enumerate(tl.scenario.audio.tracks):
        info = tl.audio.get(tr.id)
        if info is None:
            continue
        if info.role == "voiceover" and info.end > vend + 0.25:
            out.append(Issue(
                "AUDIO_TRUNCATED",
                f"Voiceover '{tr.id}' ends at {info.end:.2f}s but the video ends at {vend:.2f}s; "
                f"{info.end - vend:.2f}s of speech will be cut.",
                f"/audio/tracks/{i}", "warning",
                "Make the last scene end at 'audio.end' (omit its duration/end) or lengthen the scenes.",
            ))
        if tr.analyze and "beats" in tr.analyze and info.beat_confidence is not None and info.beat_confidence < 0.25:
            out.append(Issue(
                "LOW_BEAT_CONFIDENCE",
                f"Beat detection on '{tr.id}' is unreliable (confidence {info.beat_confidence:.2f}).",
                f"/audio/tracks/{i}/analyze", "warning",
                "Check `kolaz audio analyze` output; prefer 'markers' with hand-picked times for this track.",
            ))
    return out
