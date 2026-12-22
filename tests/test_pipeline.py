"""Tests that touch files: audio analysis, rendering, encoding, CLI."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from kolaz import evaluate, inspect, render_frame, render_video, resolve, validate
from kolaz.render import gl_available, make_renderer

from .conftest import SR, base_scenario, write_click_track

needs_gl = pytest.mark.skipif(not gl_available()[0], reason="no OpenGL 3.3 context on this machine")


def psnr(a: np.ndarray, b: np.ndarray) -> float:
    mse = float(((a.astype(np.float64) - b.astype(np.float64)) ** 2).mean())
    return 99.0 if mse == 0 else 10 * np.log10(255.0**2 / mse)


# ---------------------------------------------------------------------------- audio


def test_beat_tracking_finds_a_known_tempo(tmp_path, has_ffmpeg):
    if not has_ffmpeg:
        pytest.skip("ffmpeg not installed")
    from kolaz.audio import analyze

    truth = write_click_track(tmp_path / "click.wav", seconds=12.0, bpm=120.0, offset=0.2)
    result = analyze(tmp_path / "click.wav")
    assert result["duration"] == pytest.approx(12.0, abs=0.01)
    assert result["tempo"] == pytest.approx(120.0, abs=1.0)
    assert result["beat_confidence"] > 0.5
    beats = np.array(result["beats"])
    assert len(beats) >= len(truth) - 2
    errors = [np.min(np.abs(beats - t)) for t in truth[1:-1]]
    assert max(errors) < 0.04  # every true beat has a detected beat within 40 ms


def test_ducking_dips_only_while_the_voice_is_active():
    from kolaz.audio.mix import duck_envelope

    voice = np.zeros(4 * SR, np.float32)
    voice[SR : 2 * SR] = 0.3 * np.sin(np.linspace(0, 2000, SR))
    gain = duck_envelope(voice, 4 * SR, amount_db=-12, attack=0.05, release=0.3)
    db = 20 * np.log10(gain)
    assert db[int(0.3 * SR)] == pytest.approx(0, abs=0.5)
    assert db[int(1.5 * SR)] == pytest.approx(-12, abs=0.5)
    assert db[int(3.7 * SR)] == pytest.approx(0, abs=0.5)
    assert db[SR] < -9  # already down when the voice starts (look-ahead)


# ----------------------------------------------------------------- validate / inspect


def test_missing_files_are_reported_with_close_matches(project):
    sc = base_scenario()
    sc["scenes"][0]["layers"][1]["src"] = "img/cutt.png"
    sc["audio"] = {"tracks": [{"id": "m", "src": "audio/clik.wav"}]}
    path = project / "bad.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    report = validate(path)
    assert not report["ok"]
    by_path = {e["path"]: e for e in report["errors"]}
    assert by_path["/scenes/0/layers/1/src"]["suggested_patch"]["value"] == "img/cut.png"
    assert by_path["/audio/tracks/0/src"]["suggested_patch"]["value"] == "audio/click.wav"


def test_low_resolution_asset_warning(project):
    sc = base_scenario(output={"width": 2160, "height": 3840, "fps": 12})
    path = project / "big.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    report = validate(path)
    assert report["ok"]
    assert "LOW_RES_ASSET" in {w["code"] for w in report["warnings"]}


def test_inspect_explains_hidden_layers(project):
    sc = base_scenario()
    sc["scenes"][0]["layers"][1]["enter"] = {"preset": "fade", "at": 1.0}
    path = project / "s.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    data = inspect(resolve(path), t=0.25)
    hidden = {l["id"]: l for l in data["passes"][0]["hidden"]}
    assert "before its enter time" in hidden["subject"]["why_hidden"]
    assert data["passes"][0]["draw_order"][0] == "bg"


# ------------------------------------------------------------------------- rendering


def test_cpu_renderer_draws_a_frame(scenario_file):
    tl = resolve(scenario_file)
    img = render_frame(tl, t=1.0, renderer="cpu")
    assert img.shape == (568, 320, 3) and img.dtype == np.uint8
    assert img.std() > 10  # not a flat colour
    again = render_frame(tl, t=1.0, renderer="cpu")
    assert np.array_equal(img, again)  # deterministic


@needs_gl
def test_gl_and_cpu_renderers_agree(project):
    sc = base_scenario(style={"grain": 0.1, "vignette": 0.3})
    sc["scenes"].append({
        "id": "s2", "duration": 2, "transition_in": {"type": "paper_wipe", "duration": 1.0},
        "camera": {"move": {"preset": "pull_out"}},
        "layers": [{"id": "bg", "color": "#D8C9A9", "z": 20, "fit": "cover"},
                   {"id": "subject", "src": "img/cut.png", "z": 0, "screen_height": 1.4, "rot_deg": 15}],
    })
    path = project / "two.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    tl = resolve(path)
    cpu, gl = make_renderer("cpu", tl), make_renderer("gl", tl)
    try:
        for t in (0.0, 1.0, 1.9, 2.4, 3.5):  # includes blurred layers and a mid-transition frame
            state = evaluate(tl, t=t)
            a, b = cpu.render(state), gl.render(state)
            assert psnr(a, b) > 36, f"renderers differ at t={t}"
    finally:
        cpu.close()
        gl.close()


@pytest.mark.parametrize("kind", ["crossfade", "dip", "wipe", "paper_wipe", "push"])
def test_transitions_blend_both_scenes(project, kind):
    sc = base_scenario()
    sc["scenes"][0]["camera"] = {}
    sc["scenes"][0]["layers"] = [{"id": "bg", "color": "#C03030", "z": 10, "fit": "cover"}]
    sc["scenes"].append({"id": "s2", "duration": 2, "transition_in": {"type": kind, "duration": 1.0, "ease": "linear"},
                         "layers": [{"id": "bg", "color": "#3030C0", "z": 10, "fit": "cover"}]})
    path = project / "tr.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    tl = resolve(path)
    r = make_renderer("cpu", tl)
    before, mid, after = (r.render(evaluate(tl, t=t)) for t in (1.9, 2.5, 3.5))
    red, blue = before[0, 0].astype(int), after[0, 0].astype(int)
    assert red[0] > red[2] and blue[2] > blue[0]
    assert not np.array_equal(mid, before) and not np.array_equal(mid, after)


def test_render_video_end_to_end(project, has_ffmpeg):
    if not has_ffmpeg:
        pytest.skip("ffmpeg not installed")
    sc = base_scenario(audio={"tracks": [{"id": "m", "src": "audio/click.wav", "analyze": ["beats"]}]})
    sc["scenes"][0].pop("duration")  # last scene ends with the audio (4 s)
    sc["scenes"][0]["layers"][1]["enter"] = {"preset": "pop", "at": "beat:2"}
    path = project / "v.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    seen = []
    report = render_video(path, renderer="cpu", progress=lambda done, total, rate: seen.append((done, total)))
    out = Path(report["out"])
    assert report["ok"] and out.exists() and out.name == "test.mp4"
    assert report["frames"] == 48 and report["check"]["video"]["frames"] == 48
    assert report["check"]["video"]["pix_fmt"] == "yuv420p"
    assert abs(report["check"]["av_offset"]) < 0.05
    assert seen and seen[-1] == (48, 48)
    assert (project / "build" / "test.report.json").exists()

    part = render_video(path, renderer="cpu", t_from=1.0, t_to=2.0)
    assert part["frames"] == 12 and "draft" in Path(part["out"]).name and part["ok"]


def test_size_override_renders_the_same_scenario_in_another_format(scenario_file):
    from kolaz.pipeline import parse_size

    assert parse_size("16:9") == (1920, 1080) and parse_size("640x360") == (640, 360)
    wide = resolve(scenario_file, size=(640, 360))
    tall = resolve(scenario_file)
    assert (wide.width, wide.height) == (640, 360) and (tall.width, tall.height) == (320, 568)
    img = render_frame(wide, t=1.0, renderer="cpu")
    assert img.shape == (360, 640, 3)
    # the subject keeps its size relative to the short side
    a = next(l for l in evaluate(wide, t=0).passes[0].layers if l.id == "subject")
    b = next(l for l in evaluate(tall, t=0).passes[0].layers if l.id == "subject")
    assert a.h / 360 == pytest.approx(b.h / 320)


# ------------------------------------------------------------------------------- CLI


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, "-m", "kolaz", *args], capture_output=True, text=True, encoding="utf-8")


def test_cli_reports_errors_as_json_with_exit_code_1(project):
    sc = base_scenario()
    sc["scenes"][0]["camera"]["keyframes"][0]["focus_on"] = "subjekt"
    path = project / "bad.json"
    path.write_text(json.dumps(sc), encoding="utf-8")
    proc = run_cli("validate", str(path), "--json")
    assert proc.returncode == 1
    data = json.loads(proc.stdout)
    assert data["ok"] is False and data["errors"][0]["code"] == "UNKNOWN_LAYER"
    assert data["errors"][0]["suggested_patch"]["value"] == "subject"

    proc = run_cli("inspect", str(path), "--at", "1", "--json")  # other commands fail the same way
    assert proc.returncode == 1 and json.loads(proc.stdout)["errors"][0]["code"] == "UNKNOWN_LAYER"


def test_cli_init_validate_still(tmp_path):
    assert run_cli("init", str(tmp_path / "p")).returncode == 0
    scenario = tmp_path / "p" / "scenario.json"
    proc = run_cli("validate", str(scenario), "--json")
    assert proc.returncode == 0 and json.loads(proc.stdout)["summary"]["total_frames"] == 150
    proc = run_cli("still", str(scenario), "--at", "50%", "--scene", "intro", "--scale", "0.25", "--overlay",
                   "--renderer", "cpu", "--json")
    assert proc.returncode == 0, proc.stderr
    info = json.loads(proc.stdout)
    assert info["t"] == 2.5 and Path(info["out"]).exists()
    schema = json.loads(run_cli("schema").stdout)
    assert "scenes" in schema["properties"] and "Layer" in schema["$defs"]
