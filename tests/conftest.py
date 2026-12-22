from __future__ import annotations

import json
import shutil
import wave
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageDraw

SR = 48000


def write_click_track(path: Path, seconds: float = 12.0, bpm: float = 120.0, offset: float = 0.2) -> list[float]:
    """A kick on every beat. Returns the true beat times."""
    n = int(seconds * SR)
    out = np.zeros(n, np.float32)
    kt = np.arange(int(0.2 * SR)) / SR
    kick = np.sin(2 * np.pi * (55 * kt + 25 * (1 - np.exp(-kt * 30)))) * np.exp(-kt * 14)
    beats = []
    t = offset
    while t < seconds - 0.25:
        i = int(t * SR)
        out[i : i + len(kick)] += kick[: n - i]
        beats.append(t)
        t += 60.0 / bpm
    pcm = (np.stack([out, out], axis=1) * 0.7 * 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return beats


@pytest.fixture(scope="session")
def has_ffmpeg() -> bool:
    return shutil.which("ffmpeg") is not None and shutil.which("ffprobe") is not None


@pytest.fixture()
def project(tmp_path: Path) -> Path:
    """A small project folder with one cut-out PNG, one opaque JPG and a 4 s click track."""
    (tmp_path / "img").mkdir()
    (tmp_path / "audio").mkdir()
    cut = Image.new("RGBA", (300, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(cut)
    d.ellipse((20, 20, 280, 380), fill=(220, 80, 50, 255))
    d.rectangle((120, 150, 180, 250), fill=(250, 240, 220, 255))
    cut.save(tmp_path / "img" / "cut.png")
    rng = np.random.default_rng(0)
    photo = (rng.random((240, 320, 3)) * 60 + np.linspace(60, 190, 320)[None, :, None]).astype(np.uint8)
    Image.fromarray(photo).save(tmp_path / "img" / "bg.jpg", quality=90)
    write_click_track(tmp_path / "audio" / "click.wav", seconds=4.0)
    return tmp_path


def base_scenario(**overrides) -> dict:
    sc = {
        "output": {"width": 320, "height": 568, "fps": 12, "path": "out/test.mp4"},
        "scenes": [{
            "id": "s1", "duration": 2,
            "camera": {"dof": {"aperture": 0.03}, "keyframes": [
                {"t": 0, "pos": [0, 0, -10], "focus_on": "subject"},
                {"t": "scene.end", "pos": [0.4, 0.1, -8], "focus_on": "subject"}]},
            "layers": [
                {"id": "bg", "src": "img/bg.jpg", "z": 30, "fit": "cover"},
                {"id": "subject", "src": "img/cut.png", "z": 0, "screen_height": 1.0, "pos": [0, 0.2]},
                {"id": "label", "text": {"content": "TEST", "label": {}}, "z": -1, "screen_height": 0.25,
                 "pos": [0, -0.9], "rot_deg": -4},
                {"id": "near", "color": "#224466", "z": -5, "screen_width": 0.6, "screen_height": 0.5,
                 "pos": [-0.7, -1.3], "rot_deg": 10},
            ],
        }],
    }
    sc.update(overrides)
    return sc


@pytest.fixture()
def scenario_file(project: Path) -> Path:
    path = project / "scenario.json"
    path.write_text(json.dumps(base_scenario()), encoding="utf-8")
    return path
