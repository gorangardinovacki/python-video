"""MCP server: the same pipeline, exposed as tools for agents that are not in the repo.

    kolaz mcp            # stdio transport
    python -m kolaz.mcp_server

Every tool returns structured data. Scenario problems come back as
{"ok": false, "errors": [{code, path, message, hint, suggested_patch}]} instead
of protocol errors, so the calling model can read them and fix the scenario.
Long renders run as background jobs: `render_video` returns a job id at once,
`job_status` reports progress and the final report.
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any, Optional, Union

from .core.errors import EnvError, Issue, KolazError, ScenarioError

INSTRUCTIONS = """kolaz renders 2.5D collage explainer videos from still images and audio, described by a JSON scenario.

Workflow:
1. get_reference("presets") for units, presets and time expressions; get_reference("example") for a working scenario.
2. probe_assets on the image/audio folders; analyze_audio on music if you want to cut on beats.
   No images? list_art shows the built-in illustrations (buildings, balloons, clouds, icons, charts, ...): a layer
   with "art": {"kind": "balloon"} needs no file. render_art lets you look at one.
3. Write the scenario JSON to disk next to the assets (paths in it are relative to the scenario file).
4. validate_scenario until ok is true. Apply `suggested_patch` values where given.
5. render_still (overlay=true shows layer boxes, z and blur) or render_sheet to LOOK at the result.
6. render_video with draft=true to check motion, then draft=false for the final file. Poll job_status.

Layout is in screen units as the rest camera sees it: 1.0 = half the frame's short side, origin at the centre, y up.
Depth z: 0 = subject plane, positive = further, negative = nearer. Parallax appears when the camera moves."""

_jobs: dict[str, dict[str, Any]] = {}


def _guard(fn):
    """Turn KolazError into a structured result; anything else is a bug and is reported as INTERNAL."""
    import functools

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except KolazError as e:
            errors = [i.to_dict() for i in e.issues if i.severity == "error"] or [i.to_dict() for i in e.issues]
            warnings = [i.to_dict() for i in e.issues if i.severity != "error"]
            return {"ok": False, "errors": errors, "warnings": warnings}
        except Exception as e:  # pragma: no cover
            return {"ok": False, "errors": [{"code": "INTERNAL", "severity": "error",
                                             "message": f"{type(e).__name__}: {e}"}]}

    return wrapper


def _resolve_time(tl, at: str, scene: Optional[str]) -> float:
    from .core.timeline import TimeCtx, TimeExprError, parse_time

    ctx = TimeCtx(tl.audio, tl.scenario.markers)
    if scene:
        rs = next((s for s in tl.scenes if s.spec.id == scene), None)
        if rs is None:
            raise ScenarioError(Issue("UNKNOWN_SCENE", f"No scene with id '{scene}'.",
                                      hint=f"Scenes: {[s.spec.id for s in tl.scenes]}."))
        ctx = TimeCtx(tl.audio, tl.scenario.markers, rs.start, rs.end)
    try:
        return parse_time(at, ctx, local=False)
    except TimeExprError as e:
        raise ScenarioError(Issue(e.code, e.message, hint=e.hint)) from None


def build_server():
    try:
        from mcp.server.mcpserver import Image, MCPServer
    except ImportError as e:
        raise EnvError(Issue("MCP_NOT_INSTALLED", f"The MCP server needs the 'mcp' package, version 2 or newer ({e}).",
                             hint="pip install 'mcp>=2'")) from e

    from . import __version__

    server = MCPServer("kolaz", instructions=INSTRUCTIONS, version=__version__, log_level="WARNING")

    @server.tool(structured_output=False)
    @_guard
    def get_reference(part: str = "presets") -> dict[str, Any]:
        """Reference material. part: 'presets' (units, camera moves, animations, transitions, easings, time
        expressions), 'example' (a minimal working scenario), 'art' (built-in illustrations and palettes) or
        'schema' (the full JSON Schema)."""
        from .cli import EXAMPLE, _presets
        from .core.art import catalog
        from .core.schema import json_schema

        if part == "schema":
            return json_schema()
        if part == "art":
            return catalog()
        if part == "example":
            return EXAMPLE
        if part == "presets":
            return _presets()
        raise ScenarioError(Issue("BAD_ARGUMENT", f"Unknown part '{part}'.",
                                  hint="Use 'presets', 'example', 'art' or 'schema'."))

    @server.tool(structured_output=False)
    @_guard
    def list_rules() -> list[dict[str, Any]]:
        """Production rules for finished videos (from docs/PRODUKCIJA.md): id, priority (MUST or SHOULD), text,
        and what checks it (validate_scenario with production=true or font, or a manual review)."""
        from .production import catalogue

        return catalogue()

    @server.tool(structured_output=False)
    @_guard
    def list_art(kind: Optional[str] = None) -> dict[str, Any]:
        """Built-in illustrations that need no image file. Without `kind`: every kind with a one-line summary,
        the shared parameters, colour tokens and palettes. With `kind`: its parameters, defaults and a
        ready-to-paste layer."""
        from .art import spec_of
        from .core.art import catalog, describe

        if kind is None:
            return catalog()
        if kind != "drawing":
            spec_of(kind)  # unknown kinds fail here, with suggestions
        return describe(kind)

    @server.tool(structured_output=False)
    @_guard
    def render_art(art: Union[str, dict[str, Any], None] = None, kinds: Optional[list[str]] = None,
                   palette: Optional[str] = None,
                   height: int = 512, output_path: Optional[str] = None):
        """Look at built-in illustrations. `art`: a kind name or an object {"kind": ..., ...params}; it is drawn
        to a transparent PNG at `output_path` (usable as a layer src) and a preview on paper is returned.
        Without `art`: a sheet of `kinds` (default: all of them) with their names."""
        import tempfile

        from .art import on_paper, render, save, sheet, spec_of

        tmp = Path(tempfile.gettempdir()) / "kolaz_art"
        if art is None:
            out = save(sheet(kinds, palette=palette, cell=260), Path(output_path) if output_path else tmp / "sheet.png")
            return [json.dumps({"ok": True, "out": str(out.resolve())}), Image(path=str(out))]
        spec = spec_of(art)
        img = render(spec, height=height, palette=palette)
        info: dict[str, Any] = {"ok": True, "kind": spec.kind, "width": int(img.shape[1]), "height": int(img.shape[0])}  # type: ignore[attr-defined]
        if output_path:
            info["out"] = str(save(img, output_path).resolve())
        preview = save(on_paper(img), tmp / f"{spec.kind}_preview.png")  # type: ignore[attr-defined]
        return [json.dumps(info), Image(path=str(preview))]

    @server.tool(structured_output=False)
    @_guard
    def probe_assets(paths: list[str]) -> list[dict[str, Any]]:
        """Size, aspect ratio and alpha of images; duration of audio files. Folders are expanded."""
        from .assets.probe import probe

        return probe(paths)

    @server.tool(structured_output=False)
    @_guard
    def analyze_audio(path: str, beats: bool = True, onsets: bool = False) -> dict[str, Any]:
        """Duration, tempo, beat times and (optionally) onset times of an audio file, in seconds from its start."""
        from .audio import analyze

        if not Path(path).is_file():
            raise ScenarioError(Issue("ASSET_NOT_FOUND", f"Audio file not found: {path}"))
        return analyze(path, beats=beats, onsets=onsets)

    @server.tool(structured_output=False)
    @_guard
    def validate_scenario(scenario_path: Optional[str] = None, scenario: Optional[dict[str, Any]] = None,
                          base_dir: Optional[str] = None, production: bool = False,
                          font: Optional[str] = None) -> dict[str, Any]:
        """Check a scenario without rendering. Pass the path of a JSON/YAML file, or the scenario object inline
        together with base_dir (the folder its relative asset paths start from). Returns every error and warning
        with a JSON pointer path, a hint and, where possible, a suggested_patch. production=True also checks the
        production rules (see list_rules); font, e.g. 'Roboto', requires every text layer to use that family."""
        from .core.schema import parse_scenario
        from .pipeline import validate

        if scenario_path:
            return validate(scenario_path, production=production, font=font)
        if scenario is None:
            raise ScenarioError(Issue("BAD_ARGUMENT", "Give scenario_path, or scenario with base_dir."))
        return validate(parse_scenario(scenario, base_dir=base_dir or "."), production=production, font=font)

    @server.tool(structured_output=False)
    @_guard
    def inspect_frame(scenario_path: str, at: str = "0", scene: Optional[str] = None) -> dict[str, Any]:
        """Numbers for one moment, without rendering: camera pose and, per layer, on-screen box, scale, blur,
        opacity and why it is hidden. `at` is seconds or a time expression ('beat:8', 'marker:x'); with `scene`
        it is relative to that scene ('50%', 'scene.end-0.5')."""
        from .pipeline import inspect, resolve

        tl = resolve(scenario_path)
        return inspect(tl, t=_resolve_time(tl, at, scene))

    @server.tool(structured_output=False)
    @_guard
    def render_still(scenario_path: str, at: str = "0", scene: Optional[str] = None, overlay: bool = False,
                     scale: float = 0.5, size: Optional[str] = None, output_path: Optional[str] = None):
        """Render one frame to PNG and return it. overlay=true outlines each layer with its id, z and blur.
        scale < 1 renders smaller (faster, lighter to look at). size ('1920x1080', '16:9', '1:1', '4k')
        previews the same scenario in another format."""
        from .pipeline import parse_size, render_frame, resolve, save_image

        tl = resolve(scenario_path, scale=scale, size=parse_size(size) if size else None)
        t = tl.frame_at(_resolve_time(tl, at, scene)) / tl.fps
        img = render_frame(tl, t=t, overlay=overlay)
        out = Path(output_path) if output_path else Path(scenario_path).resolve().parent / "build" / f"still_{t:.2f}s.png"
        save_image(img, out)
        info = {"ok": True, "out": str(out.resolve()), "t": round(t, 4), "width": int(img.shape[1]),
                "height": int(img.shape[0]), "warnings": [w.to_dict() for w in tl.warnings]}
        return [json.dumps(info, ensure_ascii=False), Image(path=str(out))]

    @server.tool(structured_output=False)
    @_guard
    def render_sheet(scenario_path: str, count: int = 12, every: Optional[float] = None, overlay: bool = False,
                     output_path: Optional[str] = None):
        """Contact sheet: several moments of the video in one image (count evenly spaced frames, or one every
        N seconds). The quickest way to review pacing and composition of the whole timeline."""
        from .pipeline import render_sheet as sheet
        from .pipeline import resolve, save_image

        full = resolve(scenario_path)
        tl = resolve(scenario_path, scale=min(1.0, 480 / max(full.width, full.height)))
        img, times = sheet(tl, every=every, count=count, overlay=overlay)
        out = Path(output_path) if output_path else Path(scenario_path).resolve().parent / "build" / "sheet.png"
        save_image(img, out)
        info = {"ok": True, "out": str(out.resolve()), "times": [round(t, 3) for t in times]}
        return [json.dumps(info), Image(path=str(out))]

    @server.tool(structured_output=False)
    @_guard
    def render_video(scenario_path: str, draft: bool = False, t_from: Optional[float] = None,
                     t_to: Optional[float] = None, size: Optional[str] = None,
                     output_path: Optional[str] = None) -> dict[str, Any]:
        """Start rendering the video in the background and return a job id immediately. draft=true renders at
        half size with a fast encoder into build/<name>.draft.mp4. t_from/t_to (seconds) render only a part.
        size ('1920x1080', '16:9', '1:1', '4k') renders the same scenario in another format.
        Call job_status(job_id) to follow progress and get the final report."""
        from .pipeline import validate

        check = validate(scenario_path)
        if not check["ok"]:
            return check
        job_id = uuid.uuid4().hex[:10]
        jobs_dir = Path(scenario_path).resolve().parent / "build" / "jobs"
        jobs_dir.mkdir(parents=True, exist_ok=True)
        job_file, log_file = jobs_dir / f"{job_id}.json", jobs_dir / f"{job_id}.log"
        cmd = [sys.executable, "-m", "kolaz", "render", str(scenario_path), "--json", "--quiet",
               "--job-file", str(job_file)]
        if draft:
            cmd.append("--draft")
        if t_from is not None:
            cmd += ["--from", str(t_from)]
        if t_to is not None:
            cmd += ["--to", str(t_to)]
        if size:
            cmd += ["--size", size]
        if output_path:
            cmd += ["-o", output_path]
        log = open(log_file, "wb")
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        _jobs[job_id] = {"proc": proc, "job_file": job_file, "log_file": log_file, "log": log, "started": time.time()}
        return {"ok": True, "job_id": job_id, "status": "started", "job_file": str(job_file),
                "warnings": check["warnings"], "next": "call job_status with this job_id"}

    @server.tool(structured_output=False)
    @_guard
    def job_status(job_id: str) -> dict[str, Any]:
        """Progress of a render started with render_video: status (rendering | done | failed), frames done,
        percent, eta, and the final report with the output path when done."""
        job = _jobs.get(job_id)
        if job is None:
            raise ScenarioError(Issue("UNKNOWN_JOB", f"No job '{job_id}' in this server session.",
                                      hint=f"Known jobs: {list(_jobs)}. Jobs do not survive a server restart; "
                                           f"the render report is in build/<name>.report.json."))
        code = job["proc"].poll()
        data: dict[str, Any] = {"status": "starting"}
        if job["job_file"].exists():
            try:
                data = json.loads(job["job_file"].read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                pass
        if code is not None:
            job["log"].close()
            if code != 0 and data.get("status") != "failed":
                tail = job["log_file"].read_text(encoding="utf-8", errors="replace")[-1500:]
                data = {"status": "failed", "exit_code": code, "log_tail": tail}
        data["job_id"] = job_id
        data["elapsed_seconds"] = round(time.time() - job["started"], 1)
        data["ok"] = data.get("status") != "failed"
        return data

    @server.tool(structured_output=False)
    @_guard
    def doctor() -> dict[str, Any]:
        """Check the machine: ffmpeg, encoders, GPU renderer, optional packages."""
        proc = subprocess.run([sys.executable, "-m", "kolaz", "doctor", "--json"], capture_output=True)
        return json.loads(proc.stdout.decode("utf-8", errors="replace"))

    return server


def main() -> None:
    build_server().run("stdio")


if __name__ == "__main__":
    main()
