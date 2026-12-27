"""The public API: each stage of the pipeline as a plain function.

    sc    = load_scenario("scenario.json")
    tl    = resolve(sc)                    # audio + layer sizes + times -> Timeline (raises ScenarioError)
    state = evaluate(tl, t=3.2)            # FrameState: plain data, no GPU
    img   = render_frame(tl, t=3.2)        # uint8 HxWx3
    report = render_video("scenario.json") # full render + audio mix + quality check

The CLI and the MCP server only call these.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Callable, Optional

import numpy as np

from . import audio as audio_mod
from . import production as production_rules
from .assets.probe import measure_layers
from .core.errors import Issue, ScenarioError, split
from .core.evaluate import evaluate, prepare
from .core.schema import Scenario, load_scenario
from .core.state import FrameState
from .core.timeline import Timeline, resolve_times
from .core.validate import check, check_output
from .render import make_renderer

ScenarioLike = Scenario | str | Path


def _load(scenario: ScenarioLike) -> Scenario:
    return scenario if isinstance(scenario, Scenario) else load_scenario(scenario)


def build_dir(scenario: Scenario) -> Path:
    return scenario.base_dir / "build"


def scaled_size(scenario: Scenario, scale: float = 1.0) -> tuple[int, int]:
    out = scenario.output
    return max(2, int(round(out.width * scale / 2)) * 2), max(2, int(round(out.height * scale / 2)) * 2)


def with_size(scenario: Scenario, size: tuple[int, int]) -> Scenario:
    """A copy of the scenario with a different output size. Layout is in screen units, so nothing else changes."""
    sc = scenario.model_copy(deep=True)
    sc.output.width, sc.output.height = int(size[0]), int(size[1])
    sc._base_dir, sc._source = scenario.base_dir, scenario.source
    return sc


def parse_size(text: str) -> tuple[int, int]:
    """'1920x1080' -> (1920, 1080). Also accepts the names 16:9, 9:16, 1:1, 4:5, 4k, 4k-vertical."""
    named = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350),
             "4k": (3840, 2160), "4k-vertical": (2160, 3840)}
    key = text.strip().lower()
    if key in named:
        return named[key]
    try:
        w, h = key.replace("*", "x").split("x")
        return int(w), int(h)
    except ValueError:
        raise ScenarioError(Issue("BAD_SIZE", f"Cannot understand size '{text}'.",
                                  hint=f"Use WIDTHxHEIGHT (e.g. 1920x1080) or one of {sorted(named)}.")) from None


def resolve(scenario: ScenarioLike, scale: float = 1.0, size: tuple[int, int] | None = None) -> Timeline:
    """Scenario -> prepared Timeline. Collects every problem and raises ScenarioError if any is an error.

    `size` overrides output width/height (same scenario, another format).
    `scale` renders at a fraction of the output size (0.5 for drafts); layout is unchanged.
    Warnings end up in `timeline.warnings`.
    """
    sc = _load(scenario)
    if size is not None:
        sc = with_size(sc, size)
    issues: list[Issue] = check_output(sc)
    infos, failed, audio_issues = audio_mod.gather(sc, build_dir(sc) / "cache")
    aspects, sources, asset_issues = measure_layers(sc)
    issues += audio_issues + asset_issues
    try:
        tl = resolve_times(sc, infos, aspects, failed, scaled_size(sc, scale))
    except ScenarioError as e:
        raise ScenarioError(issues + e.issues) from None
    if split(issues)[0]:
        raise ScenarioError(issues + tl.warnings)
    prepare(tl)
    tl.warnings += issues + check(tl, sources)
    errors, warnings = split(tl.warnings)
    if errors:
        raise ScenarioError(errors + warnings)
    tl.warnings = warnings
    return tl


def validate(scenario: ScenarioLike, production: bool = False, font: str | None = None) -> dict[str, Any]:
    """Never raises for scenario problems: returns {ok, errors, warnings, summary}.

    `production=True` also checks the production rules (kolaz/production.py); `font` names the one
    font family every text layer must use and implies the production check.
    """
    extra: list[Issue] = []
    if production or font:
        try:
            extra = production_rules.check(_load(scenario), font=font)
        except ScenarioError:
            extra = []  # the same problem is reported by resolve() below
    try:
        tl = resolve(scenario)
    except ScenarioError as e:
        errors, warnings = split(e.issues + extra)
        return {"ok": False, "errors": [i.to_dict() for i in errors], "warnings": [i.to_dict() for i in warnings]}
    errors, warnings = split(extra)
    all_warnings = [i.to_dict() for i in warnings + tl.warnings]
    if errors:
        return {"ok": False, "errors": [i.to_dict() for i in errors], "warnings": all_warnings}
    return {"ok": True, "errors": [], "warnings": all_warnings, "summary": tl.summary()}


def inspect(tl: Timeline, t: float | None = None, frame: int | None = None) -> dict[str, Any]:
    """Numbers for one frame, without rendering: camera, and every layer's position, size, blur, visibility."""
    state = evaluate(tl, frame=frame, t=t)
    data = state.to_dict()
    r2 = min(tl.width, tl.height) / 2
    for pd, p in zip(data["passes"], state.passes):
        for group in ("layers", "hidden"):
            for ld, ls in zip(pd[group], getattr(p, group)):
                ld.pop("asset", None)
                if ls.w > 0:
                    xs, ys = zip(*ls.corners())
                    ld["bbox_px"] = [round(min(xs)), round(min(ys)), round(max(xs)), round(max(ys))]
                    ld["screen_pos"] = [round((ls.cx - tl.width / 2) / r2, 3), round((tl.height / 2 - ls.cy) / r2, 3)]
                ld["in_focus"] = ls.blur_px < 0.3
                if group == "hidden":
                    if ls.w <= 0:
                        ld["why_hidden"] = "at or behind the camera"
                    elif ls.opacity <= 0.002:
                        ld["why_hidden"] = "opacity 0 (before its enter time, after its exit, or opacity set to 0)"
                    else:
                        ld["why_hidden"] = "completely outside the frame"
        pd["draw_order"] = [l["id"] for l in pd["layers"]]
    return data


def render_frame(tl: Timeline, t: float | None = None, frame: int | None = None, renderer: str = "auto",
                 overlay: bool = False) -> np.ndarray:
    """One frame as uint8 HxWx3. `overlay=True` draws layer outlines, ids, z and blur on top."""
    state = evaluate(tl, frame=frame, t=t)
    r = make_renderer(renderer, tl)
    try:
        img = r.render(state)
    finally:
        r.close()
    if overlay:
        from .render.overlay import draw_overlay

        img = draw_overlay(img, state)
    return img


def render_sheet(tl: Timeline, times: list[float] | None = None, every: float | None = None, count: int | None = None,
                 renderer: str = "auto", overlay: bool = False, columns: int | None = None) -> tuple[np.ndarray, list[float]]:
    """Contact sheet of several moments. Returns (image, times used)."""
    from .render.overlay import contact_sheet, draw_overlay

    if times is None:
        if every:
            times = [i * every for i in range(int(tl.duration / every) + 1)]
        else:
            n = count or 12
            times = [tl.duration * (i + 0.5) / n for i in range(n)]
    times = [min(max(0.0, t), tl.duration - 1 / tl.fps) for t in times]
    r = make_renderer(renderer, tl)
    frames, labels = [], []
    try:
        for t in times:
            state = evaluate(tl, t=t)
            img = r.render(state)
            frames.append(draw_overlay(img, state) if overlay else img)
            scene_id = next((p.scene_id for p in reversed(state.passes) if p.scene_id), "")
            labels.append(f"{state.t:.2f}s  {scene_id}")
    finally:
        r.close()
    return contact_sheet(frames, labels, columns), times


def save_image(img: np.ndarray, path: Path | str) -> Path:
    from PIL import Image

    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(img).save(p)
    return p


def _write_job(job_file: Optional[Path], data: dict[str, Any]) -> None:
    if job_file is None:
        return
    job_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = job_file.with_suffix(".tmp")
    tmp.write_text(json.dumps(data), encoding="utf-8")
    tmp.replace(job_file)


def render_video(
    scenario: ScenarioLike,
    out: Path | str | None = None,
    draft: bool = False,
    scale: float | None = None,
    renderer: str = "auto",
    t_from: float | None = None,
    t_to: float | None = None,
    progress: Callable[[int, int, float], None] | None = None,
    job_file: Path | str | None = None,
    size: tuple[int, int] | None = None,
) -> dict[str, Any]:
    """Render the scenario to a video file with mixed audio. Returns a report (also written next to the build).

    draft=True renders at half size with a fast encoder preset into build/<name>.draft.mp4.
    t_from / t_to (seconds) render only part of the timeline.
    size=(w, h) renders the same scenario in another format, into <name>.<w>x<h>.mp4.
    """
    from .encode import VideoWriter, quality_check
    from .encode.video import check_encoder

    sc = _load(scenario)
    if size is not None:
        sc = with_size(sc, size)
    job = Path(job_file) if job_file else None
    scale = scale if scale is not None else (0.5 if draft else 1.0)
    started = time.time()
    try:
        tl = resolve(sc, scale=scale)
        check_encoder(sc.output.codec)
        build = build_dir(sc)
        target = sc.resolve_path(sc.output.path)
        if out is not None:
            out_path = Path(out).resolve()
        elif draft or scale != 1.0 or t_from is not None or t_to is not None:
            out_path = build / f"{target.stem}.draft.mp4"
        elif size is not None:
            out_path = target.with_name(f"{target.stem}.{sc.output.width}x{sc.output.height}{target.suffix}")
        else:
            out_path = target
        f0 = 0 if t_from is None else max(0, min(tl.total_frames - 1, int(round(t_from * tl.fps))))
        f1 = tl.total_frames if t_to is None else max(f0 + 1, min(tl.total_frames, int(round(t_to * tl.fps))))
        n = f1 - f0

        mix_report = None
        mix_path = None
        if tl.audio:
            mix_path = build / f"{target.stem}.mix.wav"
            mix_report = audio_mod.mix(sc, tl.audio, n / tl.fps, mix_path, t_from=f0 / tl.fps)

        r = make_renderer(renderer, tl)
        key_scene = {lr.rl.key: rt.rs.index for rt in tl.runtimes for lr in rt.layers}
        current_scene = -1
        t0 = time.perf_counter()
        last_report = t0
        _write_job(job, {"status": "rendering", "done": 0, "total": n, "out": str(out_path)})
        try:
            with VideoWriter(out_path, tl.width, tl.height, tl.fps, sc.output.codec,
                             sc.output.crf + (8 if draft else 0), mix_path, sc.output.audio_bitrate, fast=draft,
                             max_bitrate=sc.output.max_bitrate) as writer:
                for i, f in enumerate(range(f0, f1)):
                    state = evaluate(tl, f)
                    scene = state.passes[-1].scene_index if state.transition is None else max(
                        p.scene_index for p in state.passes)
                    if scene != current_scene:
                        current_scene = scene  # free textures of scenes that are no longer on screen
                        keep = {p.scene_index for p in state.passes} | {scene}
                        r.retain({k for k, s in key_scene.items() if s in keep})  # type: ignore[attr-defined]
                    writer.write(r.render(state))
                    now = time.perf_counter()
                    if now - last_report >= 1.0 or i == n - 1:
                        last_report = now
                        rate = (i + 1) / max(now - t0, 1e-6)
                        if progress:
                            progress(i + 1, n, rate)
                        _write_job(job, {"status": "rendering", "done": i + 1, "total": n,
                                         "percent": round(100 * (i + 1) / n, 1), "fps": round(rate, 1),
                                         "eta_seconds": round((n - i - 1) / rate, 1), "out": str(out_path)})
        finally:
            renderer_name = r.name
            r.close()
        render_seconds = time.perf_counter() - t0
        qc = quality_check(out_path, fps=tl.fps, frames=n)
        report: dict[str, Any] = {
            "ok": qc["ok"],
            "out": str(out_path),
            "renderer": renderer_name,
            "width": tl.width, "height": tl.height, "fps": tl.fps,
            "frames": n, "duration": round(n / tl.fps, 4),
            "render_seconds": round(render_seconds, 2),
            "render_fps": round(n / max(render_seconds, 1e-6), 1),
            "draft": bool(draft or scale != 1.0),
            "warnings": [i.to_dict() for i in tl.warnings],
            "audio_mix": mix_report,
            "check": qc,
        }
        build.mkdir(parents=True, exist_ok=True)
        (build / f"{out_path.stem}.report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False),
                                                            encoding="utf-8")
        _write_job(job, {"status": "done", "done": n, "total": n, "percent": 100.0, "out": str(out_path),
                         "seconds": round(time.time() - started, 1), "report": report})
        return report
    except BaseException as e:
        from .core.errors import KolazError

        payload = e.to_dict() if isinstance(e, KolazError) else {"errors": [{"code": "INTERNAL", "message": repr(e)}]}
        _write_job(job, {"status": "failed", **payload})
        raise
