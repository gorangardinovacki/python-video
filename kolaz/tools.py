"""Locating and running ffmpeg / ffprobe."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from functools import lru_cache
from pathlib import Path
from typing import Any

from .core.errors import EnvError, Issue


@lru_cache(maxsize=4)
def binary(name: str) -> str:
    """Path of 'ffmpeg' or 'ffprobe'. Override with KOLAZ_FFMPEG / KOLAZ_FFPROBE."""
    env = os.environ.get(f"KOLAZ_{name.upper()}")
    path = env if env and Path(env).exists() else shutil.which(name)
    if not path:
        raise EnvError(Issue(
            "FFMPEG_NOT_FOUND", f"'{name}' was not found on PATH.",
            hint=f"Install FFmpeg and make sure '{name}' is on PATH, or set KOLAZ_{name.upper()} to its full path.",
        ))
    return path


def run(args: list[str], input_bytes: bytes | None = None, timeout: float | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(args, input=input_bytes, capture_output=True, timeout=timeout)


def ffprobe(path: Path | str) -> dict[str, Any]:
    """Streams and format of a media file as a dict. Raises EnvError if ffprobe cannot read it."""
    proc = run([binary("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)])
    if proc.returncode != 0:
        raise EnvError(Issue(
            "MEDIA_UNREADABLE", f"ffprobe could not read '{path}': {proc.stderr.decode(errors='replace').strip()[-300:]}",
            hint="Check that the file is a valid audio/video file.",
        ))
    return json.loads(proc.stdout.decode("utf-8", errors="replace") or "{}")


@lru_cache(maxsize=16)
def encoder_usable(name: str) -> tuple[bool, str]:
    """Try to actually open an encoder. Hardware encoders are often listed but unusable (old driver, no GPU)."""
    if name not in encoders():
        return False, "not in this ffmpeg build"
    try:
        proc = run([binary("ffmpeg"), "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                    "color=c=gray:s=256x256:r=30", "-frames:v", "3", "-pix_fmt", "yuv420p", "-c:v", name,
                    "-f", "null", "-"], timeout=60)
    except subprocess.TimeoutExpired:
        return False, "timed out while opening the encoder"
    if proc.returncode == 0:
        return True, "works"
    log = proc.stderr.decode(errors="replace")
    lines = [ln.split("] ", 1)[-1].strip() for ln in log.splitlines() if name in ln]
    if not lines:  # failed for a reason unrelated to the encoder (e.g. no lavfi): do not block on it
        return True, "could not be tested"
    return False, " ".join(lines[:2])


@lru_cache(maxsize=1)
def encoders() -> frozenset[str]:
    proc = run([binary("ffmpeg"), "-hide_banner", "-encoders"])
    names = set()
    for line in proc.stdout.decode(errors="replace").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].startswith(("V", "A")):
            names.add(parts[1])
    return frozenset(names)
