"""Command line interface. Every command is a thin wrapper over the Python API.

Conventions (for agents and scripts):
* `--json` prints exactly one JSON document on stdout; logs and progress go to stderr.
* Exit codes: 0 ok, 1 scenario problem (fix the scenario), 2 bad command line,
  3 environment problem (ffmpeg, GPU, missing package), 4 internal error.
* Nothing is interactive.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Callable

from . import __version__
from .core.errors import EnvError, Issue, KolazError, ScenarioError

EXAMPLE = {
    "version": "1.0",
    "output": {"width": 1080, "height": 1920, "fps": 30, "path": "out/example.mp4"},
    "style": {"grain": 0.08, "stop_motion_fps": 12, "palette": "sunset"},
    "scenes": [
        {
            "id": "intro",
            "duration": 5,
            "camera": {
                "dof": {"aperture": 0.03},
                "keyframes": [
                    {"t": 0, "pos": [0, 0, -10], "focus_on": "title"},
                    {"t": "scene.end", "pos": [0.15, 0.05, -7.5], "focus_on": "title"},
                ],
            },
            "layers": [
                {"id": "sky", "art": {"kind": "sky", "sun": [0.7, 0.42]}, "z": 30, "fit": "cover"},
                {"id": "cloud", "art": "cloud", "z": 14, "anchor": "top", "pos": [-0.4, -0.7], "screen_width": 0.9,
                 "wiggle": {"pos": [0.04, 0], "hz": 0.08}},
                {"id": "hills", "art": "hills", "z": 8, "anchor": "bottom", "pos": [0, 0.6], "screen_width": 3.6},
                {"id": "city", "art": {"kind": "skyline", "seed": 3}, "z": 3, "anchor": "bottom", "pos": [0, 0.42],
                 "screen_width": 3.0},
                {"id": "balloon", "art": "balloon", "z": 1, "anchor": "top", "pos": [0.6, -0.85], "screen_height": 0.62,
                 "wiggle": {"pos": [0, 0.03], "rot_deg": 1.5, "hz": 0.25}},
                {"id": "title", "text": {"content": "HELLO\n2.5D", "label": {"color": "#F2C14E"}}, "z": 0,
                 "screen_height": 0.6, "pos": [-0.05, 0.1], "rot_deg": -4,
                 "enter": {"preset": "drop_in", "at": 0.3}, "wiggle": {"rot_deg": 1.2, "hz": 0.4}},
                {"id": "near", "art": "leaves", "z": -6, "anchor": "bottom_left", "pos": [0.4, 0.4],
                 "screen_height": 1.1, "enter": {"preset": "slide_from", "dir": "left", "at": 0.8}},
            ],
        }
    ],
}

PRESETS = {
    "units": {
        "screen": "1.0 = half the frame's SHORT side; origin at the centre, x right, y UP. "
                  "9:16 spans x -1..1, y -1.78..1.78. 16:9 spans x -1.78..1.78, y -1..1.",
        "z": "0 = reference plane, positive = further away, negative = closer to the camera. "
             "The camera rests at z = -camera.distance (default -10).",
        "layout": "pos / screen_height describe what the REST camera sees, whatever the layer's z. "
                  "Parallax appears only when the camera moves.",
        "typical_depths": {"background": 20, "far": 8, "subject": 0, "near": -3, "foreground": -6},
        "anchor": "layer.anchor moves the origin of pos to a frame edge or corner (top, bottom, left, right, "
                  "top_left, ...). Edge-anchored layers stay put when the aspect ratio changes; content placed "
                  "from the centre within x,y in -1..1 is visible in every format.",
    },
    "camera_moves": {
        "static": "no movement",
        "push_in": "dolly towards the scene; amount = fraction of distance (default 0.25)",
        "pull_out": "dolly away; amount = fraction of distance (default 0.25)",
        "pan_left": "camera moves left (content slides right); amount in screen units (default 0.3)",
        "pan_right": "camera moves right", "pan_up": "camera moves up", "pan_down": "camera moves down",
        "_note": "camera.move takes one preset or a list (they add up). Use camera.keyframes for full control.",
    },
    "layer_enter": {
        "cut": "appears instantly at `at`", "fade": "opacity 0 -> 1",
        "slide_from": "slides in from `dir` (left/right/up/down), from just off-screen",
        "drop_in": "placed onto the collage: scales down from 130% with a small twist",
        "pop": "scales up from 0 with overshoot", "swing": "swings into place like a hanging cut-out",
    },
    "layer_exit": {
        "cut": "disappears at `at`", "fade": "opacity 1 -> 0", "slide_to": "slides out towards `dir`",
        "drop_out": "falls out of the bottom of the frame, rotating", "pop_out": "shrinks to 0",
    },
    "transitions": {
        "cut": "hard cut", "crossfade": "dissolve", "dip": "fade through `color`",
        "wipe": "soft-edged wipe travelling in `dir`",
        "paper_wipe": "torn sheet carrying the new scene slides over the old one (paper fringe + shadow)",
        "push": "new scene pushes the old one out in `dir`",
    },
    "art": {
        "what": "Built-in illustrations drawn in code at exactly the size the video needs: no image files. "
                "Layer source \"art\": \"<kind>\" or {\"kind\": \"<kind>\", ...parameters}.",
        "commands": "`kolaz art list` (kinds), `kolaz art show <kind>` (parameters), `kolaz art sheet` (picture of "
                    "all of them), `kolaz art render <kind> -o file.png` (export a PNG), `kolaz art palettes`.",
        "colors": "'#RRGGBB' or a palette token (ink, paper, light, wood, c1..c5, sky1..sky3, land1, land2). "
                  "Tokens follow style.palette: sunset, day, night, pastel, retro, mono, or your own colours.",
        "common_params": "seed (variation), palette, texture (paper mottle 0..1), jitter (hand-cut look 0..1), flip.",
        "custom": "kind 'drawing' takes a viewbox and a list of items (rect, circle, ellipse, polygon, line, "
                  "SVG-style path) for anything the library lacks.",
    },
    "time_expressions": {
        "2.5": "seconds (scene-local inside a scene)", "50%": "percent of the scene",
        "scene.start / scene.end": "scene boundaries", "audio.end": "end of the voiceover (or longest track)",
        "audio:<track>.start|end": "a track's boundaries",
        "beat:<n> / beat:<track>:<n>": "n-th detected beat of the track, 0-based (needs analyze: ['beats'])",
        "scene.beat:<n>": "n-th beat at or after the scene start, 0-based",
        "onset:<n> / scene.onset:<n>": "detected note/hit onsets (needs analyze: ['onsets'])",
        "marker:<name>": "a time from the top-level `markers` map",
        "word:<text> / word:<text>#<k>": "start of a spoken word (needs audio.tracks[].transcript)",
        "offsets": "append +/- seconds: 'scene.end-0.5', 'beat:8+0.1'",
    },
}


def _presets() -> dict[str, Any]:
    from .core.easing import EASE_NAMES

    from .core.art import catalog

    out = {**PRESETS, "easings": list(EASE_NAMES)}
    out["art"] = {**PRESETS["art"], "kinds": catalog()["kinds"]}
    return out


# --------------------------------------------------------------------------- output


def _log(msg: str) -> None:
    print(msg, file=sys.stderr, flush=True)


def _issues_text(items: list[dict[str, Any]]) -> str:
    lines = []
    for it in items:
        where = f" at {it['path']}" if it.get("path") else ""
        lines.append(f"  [{it.get('severity', 'error')}] {it['code']}{where}: {it['message']}")
        if it.get("hint"):
            lines.append(f"      hint: {it['hint']}")
        if it.get("suggested_patch"):
            lines.append(f"      patch: {json.dumps(it['suggested_patch'], ensure_ascii=False)}")
    return "\n".join(lines)


def _fmt_validate(r: dict[str, Any]) -> str:
    out = []
    if r["ok"]:
        s = r["summary"]
        out.append(f"OK  {len(s['scenes'])} scene(s), {s['duration']}s, {s['total_frames']} frames @ {s['fps']:g} fps, "
                   f"{s['width']}x{s['height']}")
        for sc in s["scenes"]:
            out.append(f"  scene '{sc['id']}': {sc['start']}s -> {sc['end']}s  layers: {', '.join(sc['layers'])}")
        for tid, a in s["audio"].items():
            extra = f", {a['tempo']} BPM, {a['beats']} beats" if a.get("beats") else ""
            out.append(f"  audio '{tid}': {a['duration']}s from {a['start']}s{extra}")
    else:
        out.append(f"INVALID  {len(r['errors'])} error(s), {len(r['warnings'])} warning(s)")
        out.append(_issues_text(r["errors"]))
    if r["warnings"]:
        out.append(f"warnings ({len(r['warnings'])}):")
        out.append(_issues_text(r["warnings"]))
    return "\n".join(out)


def _fmt_inspect(r: dict[str, Any]) -> str:
    out = [f"frame {r['frame']}  t={r['t']}s  {r['width']}x{r['height']}"]
    if r.get("transition"):
        tr = r["transition"]
        out.append(f"transition {tr['type']} {tr['progress'] * 100:.0f}%")
    for p in r["passes"]:
        if not p["scene_id"]:
            continue
        c = p["camera"]
        out.append(f"scene '{p['scene_id']}' (+{p['local_t']}s)  camera pos=({c['x']}, {c['y']}, {c['z']}) "
                   f"zoom={c['zoom']} roll={c['roll_deg']} focus_z={c['focus_z']}")
        out.append("  far -> near:")
        for l in p["layers"]:
            focus = "sharp" if l["in_focus"] else f"blur {l['blur_px']}px"
            out.append(f"    {l['id']:<16} z={l['z']:<6g} scale={l['scale']:<6} bbox={l.get('bbox_px')} "
                       f"opacity={l['opacity']} {focus}")
        for l in p["hidden"]:
            out.append(f"    {l['id']:<16} HIDDEN: {l.get('why_hidden')}")
    return "\n".join(out)


def _fmt_doctor(r: dict[str, Any]) -> str:
    out = [f"kolaz {r['kolaz']}  python {r['python']}", ""]
    for c in r["checks"]:
        mark = "ok  " if c["ok"] else ("MISSING" if c["required"] else "n/a ")
        out.append(f"  [{mark}] {c['name']}: {c['detail']}")
        if not c["ok"] and c.get("hint"):
            out.append(f"           hint: {c['hint']}")
    out.append("")
    out.append("Ready." if r["ok"] else "Not ready: fix the MISSING items above.")
    return "\n".join(out)


def _emit(result: Any, args, fmt: Callable[[Any], str] | None = None) -> None:
    if getattr(args, "json", False) or fmt is None:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(fmt(result))


# ------------------------------------------------------------------------- commands


def cmd_doctor(args) -> int:
    from .render import gl_available

    checks: list[dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str, required: bool = False, hint: str | None = None) -> None:
        checks.append({"name": name, "ok": ok, "detail": detail, "required": required, "hint": hint})

    try:
        from .tools import binary, encoder_usable, run

        ff = binary("ffmpeg")
        ver = run([ff, "-version"]).stdout.decode(errors="replace").splitlines()[0]
        add("ffmpeg", True, f"{ver}  ({ff})", True)
        add("ffprobe", True, binary("ffprobe"), True)
        for codec, name, required in (("h264", "libx264", True), ("h265", "libx265", False),
                                      ("h264_nvenc", "h264_nvenc", False), ("hevc_nvenc", "hevc_nvenc", False)):
            ok, reason = encoder_usable(name)  # actually opens the encoder; a listed encoder may still not work
            add(f"output.codec '{codec}' ({name})", ok, reason, required,
                "Install a full ffmpeg build." if required else "Use output.codec 'h264'.")
    except EnvError as e:
        add("ffmpeg", False, e.issues[0].message, True, e.issues[0].hint)
    ok, detail = gl_available()
    add("GPU renderer (OpenGL 3.3)", ok, detail, False, "Rendering falls back to the slower CPU renderer.")
    for mod, why in (("yaml", "YAML scenarios"), ("mcp", "MCP server (`kolaz mcp`)")):
        try:
            __import__(mod)
            add(f"python package '{mod}'", True, f"installed ({why})")
        except ImportError:
            add(f"python package '{mod}'", False, f"not installed ({why})", False, f"pip install {'pyyaml' if mod == 'yaml' else mod}")
    from .assets.text import find_font

    font = find_font(None, ".")
    add("default font", font is not None, font or "Pillow built-in font (limited glyphs)")
    result = {"ok": all(c["ok"] for c in checks if c["required"]), "kolaz": __version__,
              "python": sys.version.split()[0], "checks": checks}
    _emit(result, args, _fmt_doctor)
    return 0 if result["ok"] else 3


def cmd_schema(args) -> int:
    from .core.schema import json_schema

    print(json.dumps(EXAMPLE if args.example else json_schema(), indent=2, ensure_ascii=False))
    return 0


def cmd_presets(args) -> int:
    print(json.dumps(_presets(), indent=2, ensure_ascii=False))
    return 0


def cmd_init(args) -> int:
    target = Path(args.dir)
    scenario = target / "scenario.json"
    if scenario.exists() and not args.force:
        raise ScenarioError(Issue("FILE_EXISTS", f"{scenario} already exists.", hint="Pass --force to overwrite it."))
    for sub in ("img", "audio"):
        (target / sub).mkdir(parents=True, exist_ok=True)
    scenario.write_text(json.dumps(EXAMPLE, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    _emit({"ok": True, "scenario": str(scenario),
           "next": [f"kolaz validate {scenario}", f"kolaz still {scenario} --at 2 --overlay", f"kolaz render {scenario} --draft"]},
          args, lambda r: f"Wrote {r['scenario']}\nNext:\n  " + "\n  ".join(r["next"]))
    return 0


def cmd_probe(args) -> int:
    from .assets.probe import probe

    result = probe(args.paths)

    def fmt(items):
        lines = []
        for it in items:
            if "error" in it:
                lines.append(f"{it['path']}: ERROR {it['error']}")
            elif it["kind"] == "image":
                alpha = "alpha (cut-out)" if it.get("alpha_used") else "opaque"
                lines.append(f"{it['path']}: image {it['width']}x{it['height']} aspect {it['aspect']} {alpha}")
            else:
                lines.append(f"{it['path']}: audio {it['duration']}s {it['sample_rate']} Hz {it['channels']}ch {it['codec']}")
        return "\n".join(lines)

    _emit(result, args, fmt)
    return 0 if all("error" not in r for r in result) else 1


def cmd_audio_analyze(args) -> int:
    from .audio import analyze

    path = Path(args.file)
    if not path.is_file():
        raise ScenarioError(Issue("ASSET_NOT_FOUND", f"Audio file not found: {path}"))
    result = analyze(path, beats=not args.no_beats, onsets=not args.no_onsets)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        _log(f"wrote {args.output}")

    def fmt(r):
        lines = [f"{r['path']}: {r['duration']}s, peak {r['peak_dbfs']} dBFS"]
        if "tempo" in r:
            lines.append(f"tempo {r['tempo']} BPM (confidence {r['beat_confidence']}), {len(r['beats'])} beats")
            lines.append("beats: " + ", ".join(f"{b:.2f}" for b in r["beats"][:16]) + (" ..." if len(r["beats"]) > 16 else ""))
        if "onsets" in r:
            lines.append(f"{len(r['onsets'])} onsets")
        if r.get("note"):
            lines.append("note: " + r["note"])
        return "\n".join(lines)

    _emit(result, args, fmt)
    return 0


def cmd_validate(args) -> int:
    from .pipeline import validate

    result = validate(args.scenario, production=args.production, font=args.font)
    _emit(result, args, _fmt_validate)
    return 0 if result["ok"] else 1


def cmd_rules(args) -> int:
    from .production import catalogue

    rules = catalogue()
    if args.json:
        print(json.dumps(rules, indent=2, ensure_ascii=False))
        return 0
    for r in rules:
        print(f"{r['priority']:6} {r['id']:30} {r['text']}")
        print(f"{'':6} {'':30} checked by: {r['checked_by']}")
    return 0


def _time_arg(tl, args) -> float:
    """--at accepts seconds or a time expression; --scene makes it relative to that scene."""
    from .core.timeline import TimeCtx, TimeExprError, parse_time

    at = args.at if args.at is not None else "0"
    scene = getattr(args, "scene", None)
    ctx = TimeCtx(tl.audio, tl.scenario.markers)
    if scene is not None:
        rs = next((s for s in tl.scenes if s.spec.id == scene), None)
        if rs is None:
            raise ScenarioError(Issue("UNKNOWN_SCENE", f"No scene with id '{scene}'.",
                                      hint=f"Scenes: {[s.spec.id for s in tl.scenes]}."))
        ctx = TimeCtx(tl.audio, tl.scenario.markers, rs.start, rs.end)
    try:
        return parse_time(at, ctx, local=False)
    except TimeExprError as e:
        raise ScenarioError(Issue(e.code, e.message, hint=e.hint)) from None


def _size(args):
    from .pipeline import parse_size

    return parse_size(args.size) if getattr(args, "size", None) else None


def cmd_inspect(args) -> int:
    from .pipeline import inspect, resolve

    tl = resolve(args.scenario, size=_size(args))
    result = inspect(tl, frame=args.frame) if args.frame is not None else inspect(tl, t=_time_arg(tl, args))
    _emit(result, args, _fmt_inspect)
    return 0


def _default_out(scenario_path: str, name: str) -> Path:
    return Path(scenario_path).resolve().parent / "build" / name


def cmd_still(args) -> int:
    from .pipeline import render_frame, resolve, save_image

    tl = resolve(args.scenario, scale=args.scale, size=_size(args))
    t = tl.frame_at(_time_arg(tl, args)) / tl.fps if args.frame is None else args.frame / tl.fps
    img = render_frame(tl, t=t, renderer=args.renderer, overlay=args.overlay)
    out = Path(args.output) if args.output else _default_out(args.scenario, f"still_{t:.2f}s.png")
    save_image(img, out)
    result = {"ok": True, "out": str(out.resolve()), "t": round(t, 4), "frame": tl.frame_at(t),
              "width": int(img.shape[1]), "height": int(img.shape[0]),
              "warnings": [w.to_dict() for w in tl.warnings]}
    _emit(result, args, lambda r: f"wrote {r['out']}  (t={r['t']}s, {r['width']}x{r['height']})")
    return 0


def cmd_sheet(args) -> int:
    from .pipeline import render_sheet, resolve, save_image

    full = resolve(args.scenario, size=_size(args))
    # keep the sheet light: render each cell at a reduced size
    scale = args.scale if args.scale else min(1.0, 640 / max(full.width, full.height))
    tl = resolve(args.scenario, scale=scale, size=_size(args))
    times = [float(x) for x in args.times.split(",")] if args.times else None
    img, used = render_sheet(tl, times=times, every=args.every, count=args.count, renderer=args.renderer,
                             overlay=args.overlay, columns=args.columns)
    out = Path(args.output) if args.output else _default_out(args.scenario, "sheet.png")
    save_image(img, out)
    result = {"ok": True, "out": str(out.resolve()), "times": [round(t, 3) for t in used],
              "width": int(img.shape[1]), "height": int(img.shape[0])}
    _emit(result, args, lambda r: f"wrote {r['out']}  ({len(r['times'])} frames)")
    return 0


def cmd_render(args) -> int:
    from .pipeline import render_video

    state = {"last": 0.0}

    def progress(done: int, total: int, rate: float) -> None:
        now = time.time()
        if now - state["last"] >= 2.0 or done == total:
            state["last"] = now
            _log(f"render {done}/{total}  {100 * done / total:.0f}%  {rate:.1f} fps  eta {max(0, total - done) / rate:.0f}s")

    report = render_video(args.scenario, out=args.output, draft=args.draft, scale=args.scale, renderer=args.renderer,
                          t_from=args.t_from, t_to=args.t_to, progress=None if args.quiet else progress,
                          job_file=args.job_file, size=_size(args))

    def fmt(r):
        c = r["check"]
        lines = [f"wrote {r['out']}",
                 f"  {r['width']}x{r['height']} @ {r['fps']:g} fps, {r['frames']} frames, {r['duration']}s, "
                 f"{c['size_bytes'] / 1e6:.1f} MB, {c['video']['codec']}"
                 + (f" + {c['audio']['codec']}" if c.get("audio") else " (no audio)"),
                 f"  rendered with {r['renderer']} in {r['render_seconds']}s ({r['render_fps']} fps)"]
        if c.get("audio"):
            lines.append(f"  audio/video duration difference: {c['av_offset']:+.3f}s")
        if c["problems"]:
            lines.append("  PROBLEMS: " + "; ".join(c["problems"]))
        if r["warnings"]:
            lines.append(f"warnings ({len(r['warnings'])}):")
            lines.append(_issues_text(r["warnings"]))
        return "\n".join(lines)

    _emit(report, args, fmt)
    return 0 if report["ok"] else 4


def cmd_fx(args) -> int:
    import numpy as np
    from PIL import Image

    from .assets.prepare import bake_edge
    from .render.color import decode_rgba, encode_rgb, hex_linear
    from .render.cpu import gaussian

    src = Path(args.input)
    if not src.is_file():
        raise ScenarioError(Issue("ASSET_NOT_FOUND", f"Image not found: {src}"))
    img = decode_rgba(np.asarray(Image.open(src).convert("RGBA"), dtype=np.uint8))
    if args.fx == "blur":
        pad = int(3 * args.sigma) + 1
        img = np.pad(img, ((pad, pad), (pad, pad), (0, 0)))
        img = gaussian(img, args.sigma)
    else:
        pad = int(args.width) + 2
        img = bake_edge(np.pad(img, ((pad, pad), (pad, pad), (0, 0))), args.width, hex_linear(args.color))
    a = np.clip(img[..., 3:4], 0, 1)
    rgb = encode_rgb(np.where(a > 1e-6, img[..., :3] / np.maximum(a, 1e-6), 0.0))
    out8 = np.concatenate([np.clip(np.rint(rgb), 0, 255), np.rint(a * 255)], axis=2).astype(np.uint8)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out8, "RGBA").save(out)
    _emit({"ok": True, "out": str(out.resolve()), "width": out8.shape[1], "height": out8.shape[0]}, args,
          lambda r: f"wrote {r['out']}  ({r['width']}x{r['height']})")
    return 0


def _art_value(text: str) -> Any:
    try:
        return json.loads(text)
    except ValueError:
        return text


def _art_spec(args) -> Any:
    """`kolaz art render` input: a kind name, a JSON object, or a .json file holding an art object or a layer."""
    from .art import spec_of
    from .core.art import ART_KINDS, describe

    raw = args.spec
    if raw.lstrip().startswith("{") or raw.lower().endswith(".json"):
        try:
            data = json.loads(raw if raw.lstrip().startswith("{") else Path(raw).read_text(encoding="utf-8-sig"))
        except (OSError, ValueError) as e:
            raise ScenarioError(Issue("BAD_ARGUMENT", f"Cannot read the art spec: {e}")) from None
        data = data.get("art", data) if isinstance(data, dict) else data
        data = {"kind": data} if isinstance(data, str) else dict(data)
    else:
        data = {"kind": raw}
    lists = {n for n, p in describe(data["kind"])["params"].items()
             if p["type"].startswith(("list", "["))} if data.get("kind") in ART_KINDS else set()
    for item in args.set or []:
        if "=" not in item:
            raise ScenarioError(Issue("BAD_ARGUMENT", f"--set expects name=value, got '{item}'.",
                                      hint="Example: --set stripes=7 --set colors=c1,paper"))
        key, text = item.split("=", 1)
        value = _art_value(text)
        if isinstance(value, str) and (key in lists or "," in value):
            value = [_art_value(part) for part in value.split(",")]
        data[key] = value
    if args.seed is not None:
        data["seed"] = args.seed
    return spec_of(data)


def cmd_art_list(args) -> int:
    from .core.art import catalog

    result = catalog()

    def fmt(r):
        width = max(len(k) for k in r["kinds"])
        lines = [f"{k:<{width}}  {v}" for k, v in r["kinds"].items()]
        lines += ["", "Use:      " + r["usage"], "Colours:  " + r["colors"],
                  "Palettes: " + ", ".join(r["palettes"]) + f" (default {r['default_palette']})",
                  "Next:     kolaz art show <kind>   |   kolaz art sheet"]
        return "\n".join(lines)

    _emit(result, args, fmt)
    return 0


def cmd_art_show(args) -> int:
    from .art import spec_of
    from .core.art import catalog, describe

    spec_of(args.kind) if args.kind != "drawing" else None  # unknown kinds fail here, with suggestions
    result = describe(args.kind)
    result["common_params"] = catalog()["common_params"]

    def fmt(r):
        lines = [f"{r['kind']}: {r['summary']}",
                 f"  aspect {r['aspect']}" + (" (flexible: set `aspect`, or give the layer both sizes, or fit 'cover')"
                                             if r["flexible_aspect"] else " (fixed: size the layer with one side)"),
                 "  parameters:"]
        for group in ("params", "common_params"):
            for name, p in r[group].items():
                extra = f" one of {p['choices']}" if "choices" in p else ""
                lines.append(f"    {name:<14} {p['type']}{extra}, default {json.dumps(p.get('default'))}"
                             + (f"  - {p['description']}" if p.get("description") else ""))
            if group == "params":
                lines.append("  shared by every kind:")
        lines += ["  example layer:", "    " + json.dumps(r["example_layer"], ensure_ascii=False)]
        return "\n".join(lines)

    _emit(result, args, fmt)
    return 0


def cmd_art_palettes(args) -> int:
    from .core.art import catalog

    c = catalog()
    result = {"default": c["default_palette"], "tokens": c["colors"], "palettes": c["palettes"]}
    _emit(result, args, lambda r: "\n".join(
        [f"{name}{' (default)' if name == r['default'] else ''}\n  " + "  ".join(f"{t}={v}" for t, v in pal.items())
         for name, pal in r["palettes"].items()]
        + ["", "Set it with style.palette: \"night\", or {\"base\": \"day\", \"colors\": [\"#0057B8\", \"#FFD700\"]}."]))
    return 0


def cmd_art_render(args) -> int:
    from .art import on_paper, render, save

    spec = _art_spec(args)
    img = render(spec, height=args.height, width=args.width, palette=args.palette)
    alpha_used = bool((img[..., 3] < 250).any())
    out = Path(args.output) if args.output else Path("build") / "art" / f"{spec.kind}.png"  # type: ignore[attr-defined]
    save(on_paper(img, args.background) if args.preview else img, out)
    result = {"ok": True, "out": str(out.resolve()), "width": int(img.shape[1]), "height": int(img.shape[0]),
              "transparent": alpha_used and not args.preview, "art": spec.model_dump(exclude_defaults=True) | {"kind": spec.kind}}  # type: ignore[attr-defined]
    _emit(result, args, lambda r: f"wrote {r['out']}  ({r['width']}x{r['height']}"
                                  f"{', transparent' if r['transparent'] else ''})")
    return 0


def cmd_art_sheet(args) -> int:
    from .art import save, sheet

    kinds = [k.strip() for k in args.kinds.split(",") if k.strip()] if args.kinds else None
    img = sheet(kinds, palette=args.palette, cell=args.cell, columns=args.columns, seed=args.seed,
                background=args.background)
    out = Path(args.output) if args.output else Path("build") / "art" / "sheet.png"
    save(img, out)
    _emit({"ok": True, "out": str(out.resolve()), "width": int(img.shape[1]), "height": int(img.shape[0])}, args,
          lambda r: f"wrote {r['out']}  ({r['width']}x{r['height']})")
    return 0


def cmd_encode(args) -> int:
    from .encode import encode_frames

    report = encode_frames(args.frames, args.output, args.fps, args.audio, args.codec, args.crf)
    _emit(report, args, lambda r: f"wrote {r['path']}  ({r['video']['frames']} frames, {r['video']['duration']}s)")
    return 0 if report["ok"] else 4


def cmd_mcp(args) -> int:
    from .mcp_server import main as mcp_main

    mcp_main()
    return 0


# --------------------------------------------------------------------------- parser


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true", help="print one JSON document on stdout")

    p = argparse.ArgumentParser(prog="kolaz", description="2.5D collage explainer videos from stills and audio.")
    p.add_argument("--version", action="version", version=f"kolaz {__version__}")
    sub = p.add_subparsers(dest="command", required=True, metavar="command")

    def add(name: str, func, help_: str, **kw):
        sp = sub.add_parser(name, parents=[common], help=help_, description=help_, **kw)
        sp.set_defaults(func=func)
        return sp

    add("doctor", cmd_doctor, "check ffmpeg, GPU and optional packages")
    sp = add("schema", cmd_schema, "print the scenario JSON Schema")
    sp.add_argument("--example", action="store_true", help="print a minimal working scenario instead")
    add("presets", cmd_presets, "list units, camera moves, animations, transitions, easings, time expressions")
    sp = add("init", cmd_init, "write a starter scenario.json (built-in art, renders as is) with img/ and audio/ folders")
    sp.add_argument("dir", nargs="?", default=".")
    sp.add_argument("--force", action="store_true")
    sp = add("probe", cmd_probe, "size/alpha of images and duration of audio files (folders are expanded)")
    sp.add_argument("paths", nargs="+")

    audio = sub.add_parser("audio", help="audio tools").add_subparsers(dest="audio_command", required=True)
    sp = audio.add_parser("analyze", parents=[common], help="duration, tempo, beats and onsets of an audio file")
    sp.set_defaults(func=cmd_audio_analyze)
    sp.add_argument("file")
    sp.add_argument("-o", "--output", help="also write the JSON here")
    sp.add_argument("--no-beats", action="store_true")
    sp.add_argument("--no-onsets", action="store_true")

    sp = add("validate", cmd_validate, "check a scenario without rendering; lists every problem with a fix hint")
    sp.add_argument("scenario")
    sp.add_argument("--production", action="store_true",
                    help="also check the production rules that a scenario can decide (see `kolaz rules`)")
    sp.add_argument("--font", metavar="FAMILY",
                    help="every text layer must use this font family, e.g. Roboto (implies --production)")
    sp = add("rules", cmd_rules, "production rules for finished videos: MUST/SHOULD, and what checks each one")

    def time_args(sp):
        sp.add_argument("--at", help="time: seconds or an expression such as 'beat:8', 'marker:x', 'audio.end-1'")
        sp.add_argument("--scene", help="make --at relative to this scene (enables 'scene.end', '50%%')")
        sp.add_argument("--frame", type=int, help="frame number instead of --at")

    def size_arg(sp):
        sp.add_argument("--size", help="override the output size: WIDTHxHEIGHT or 16:9, 9:16, 1:1, 4:5, 4k, 4k-vertical")

    def render_args(sp):
        sp.add_argument("--renderer", choices=["auto", "gl", "cpu"], default="auto")
        sp.add_argument("-o", "--output")
        size_arg(sp)

    sp = add("inspect", cmd_inspect, "numbers for one frame without rendering: camera, layer boxes, blur, visibility")
    sp.add_argument("scenario")
    time_args(sp)
    size_arg(sp)

    sp = add("still", cmd_still, "render one frame to PNG")
    sp.add_argument("scenario")
    time_args(sp)
    render_args(sp)
    sp.add_argument("--overlay", "--debug-overlay", action="store_true", dest="overlay",
                    help="draw layer outlines with id, z and blur")
    sp.add_argument("--scale", type=float, default=1.0, help="render at a fraction of the output size")

    sp = add("sheet", cmd_sheet, "contact sheet of several moments in one PNG")
    sp.add_argument("scenario")
    sp.add_argument("--every", type=float, help="one frame every N seconds")
    sp.add_argument("--count", type=int, help="N evenly spaced frames (default 12)")
    sp.add_argument("--times", help="comma separated seconds, e.g. 0,1.5,3")
    sp.add_argument("--columns", type=int)
    sp.add_argument("--overlay", action="store_true")
    sp.add_argument("--scale", type=float, help="cell render scale (default: fit 640 px)")
    render_args(sp)

    sp = add("render", cmd_render, "render the video (with mixed audio) and verify it")
    sp.add_argument("scenario")
    render_args(sp)
    sp.add_argument("--draft", action="store_true", help="half size, fast encoder, into build/<name>.draft.mp4")
    sp.add_argument("--scale", type=float, help="render at a fraction of the output size")
    sp.add_argument("--from", dest="t_from", type=float, help="start time in seconds")
    sp.add_argument("--to", dest="t_to", type=float, help="end time in seconds")
    sp.add_argument("--job-file", help="write progress JSON here (for background jobs)")
    sp.add_argument("--quiet", action="store_true", help="no progress lines on stderr")

    art = sub.add_parser("art", help="built-in illustrations: buildings, balloons, clouds, icons, charts, ...")
    art = art.add_subparsers(dest="art_command", required=True)

    def art_cmd(name: str, func, help_: str):
        sp = art.add_parser(name, parents=[common], help=help_, description=help_)
        sp.set_defaults(func=func)
        return sp

    def art_look(sp):
        sp.add_argument("--palette", help="sunset, day, night, pastel, retro or mono")
        sp.add_argument("--seed", type=int, help="variation")
        sp.add_argument("--background", default="#EFE9DD", help="backdrop colour of previews")
        sp.add_argument("-o", "--output")

    art_cmd("list", cmd_art_list, "every kind of illustration with a one-line description")
    sp = art_cmd("show", cmd_art_show, "parameters, defaults and a ready-to-paste layer for one kind")
    sp.add_argument("kind")
    art_cmd("palettes", cmd_art_palettes, "the colour palettes and their tokens")
    sp = art_cmd("render", cmd_art_render, "draw one illustration to a PNG (transparent, usable as a layer src)")
    sp.add_argument("spec", help="kind name, a JSON object, or a .json file with an art object")
    sp.add_argument("--set", action="append", metavar="NAME=VALUE",
                    help="set a parameter; repeatable. Lists are comma separated: --set colors=c1,paper")
    sp.add_argument("--height", type=int, help="pixels (default 512)")
    sp.add_argument("--width", type=int, help="pixels (instead of, or for flexible kinds together with, --height)")
    sp.add_argument("--preview", action="store_true", help="flatten onto a paper backdrop with a shadow, to look at")
    art_look(sp)
    sp = art_cmd("sheet", cmd_art_sheet, "one picture of all illustrations (or of --kinds) with their names")
    sp.add_argument("--kinds", help="comma separated kinds (default: all)")
    sp.add_argument("--cell", type=int, default=300, help="cell size in pixels")
    sp.add_argument("--columns", type=int)
    art_look(sp)

    fx = sub.add_parser("fx", help="single-image effects").add_subparsers(dest="fx", required=True)
    sp = fx.add_parser("blur", parents=[common], help="gaussian blur with correct alpha handling")
    sp.set_defaults(func=cmd_fx)
    sp.add_argument("input")
    sp.add_argument("-o", "--output", required=True)
    sp.add_argument("--sigma", type=float, required=True, help="blur sigma in pixels")
    sp = fx.add_parser("edge", parents=[common], help="add a paper cut-out border around a transparent PNG")
    sp.set_defaults(func=cmd_fx)
    sp.add_argument("input")
    sp.add_argument("-o", "--output", required=True)
    sp.add_argument("--width", type=float, default=12.0, help="border width in pixels")
    sp.add_argument("--color", default="#F7F3EA")

    sp = add("encode", cmd_encode, "encode a folder of numbered images (+ optional audio) into a video")
    sp.add_argument("frames")
    sp.add_argument("-o", "--output", required=True)
    sp.add_argument("--fps", type=float, default=30.0)
    sp.add_argument("--audio")
    sp.add_argument("--codec", default="h264", choices=["h264", "h265", "h264_nvenc", "hevc_nvenc"])
    sp.add_argument("--crf", type=int, default=18)

    sp = sub.add_parser("mcp", help="run the MCP server on stdio")
    sp.set_defaults(func=cmd_mcp)
    return p


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
        except (AttributeError, ValueError):
            pass
    args = build_parser().parse_args(argv)
    as_json = getattr(args, "json", False)
    try:
        return int(args.func(args) or 0)
    except KolazError as e:
        errors = [i.to_dict() for i in e.issues if i.severity == "error"] or [i.to_dict() for i in e.issues]
        warnings = [i.to_dict() for i in e.issues if i.severity != "error" and i.to_dict() not in errors]
        if as_json:
            print(json.dumps({"ok": False, "errors": errors, "warnings": warnings}, indent=2, ensure_ascii=False))
        else:
            _log(f"FAILED  {len(errors)} error(s)")
            _log(_issues_text(errors))
            if warnings:
                _log(_issues_text(warnings))
        return e.exit_code
    except KeyboardInterrupt:
        _log("interrupted")
        return 130
    except Exception as e:  # unexpected: report as data, keep the traceback for KOLAZ_DEBUG
        if os.environ.get("KOLAZ_DEBUG"):
            raise
        payload = {"ok": False, "errors": [{
            "code": "INTERNAL", "severity": "error", "message": f"{type(e).__name__}: {e}",
            "hint": "This is a bug in kolaz, not in the scenario. Re-run with KOLAZ_DEBUG=1 for a traceback."}]}
        if as_json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            _log(f"INTERNAL ERROR  {type(e).__name__}: {e}\n  hint: {payload['errors'][0]['hint']}")
        return 4


if __name__ == "__main__":
    sys.exit(main())
