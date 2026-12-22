"""Mix the scenario's audio tracks into one WAV that is exactly as long as the video."""
from __future__ import annotations

import math
import wave
from pathlib import Path
from typing import Any

import numpy as np

from ..core.schema import Scenario
from ..core.timeline import AudioInfo
from .analyze import SR, decode

CONTROL_RATE = 100  # Hz, for gain envelopes
AUTO_TAIL_FADE = 0.6  # seconds, applied to tracks cut off by the end of the video


def db_to_gain(db: float) -> float:
    return 10.0 ** (db / 20.0)


def duck_envelope(other: np.ndarray, n: int, amount_db: float, attack: float, release: float) -> np.ndarray:
    """Per-sample gain (length n) that dips to `amount_db` while `other` (mono, same timeline) is audible."""
    hop = SR // CONTROL_RATE
    frames = int(math.ceil(n / hop))
    padded = np.zeros(frames * hop, np.float32)
    m = min(len(other), len(padded))
    padded[:m] = other[:m]
    rms = np.sqrt((padded.reshape(frames, hop) ** 2).mean(axis=1))
    active = rms > 0.012  # about -38 dBFS
    # hold through short pauses between words so the music does not pump
    hold = int(0.35 * CONTROL_RATE)
    if active.any():
        idx = np.flatnonzero(active)
        gaps = np.diff(idx)
        for i in np.flatnonzero((gaps > 1) & (gaps <= hold)):
            active[idx[i] : idx[i + 1]] = True
    target = np.where(active, amount_db, 0.0)
    out = np.empty(frames, np.float64)
    a_coef = math.exp(-1.0 / (attack * CONTROL_RATE))
    r_coef = math.exp(-1.0 / (release * CONTROL_RATE))
    # look ahead by three attack times so the dip is ~95% in place when speech starts
    look = int(round(3 * attack * CONTROL_RATE))
    if look:
        target = np.minimum(target, np.concatenate([target[look:], np.full(look, target[-1])]))
    level = 0.0
    for i in range(frames):
        coef = a_coef if target[i] < level else r_coef
        level = target[i] + (level - target[i]) * coef
        out[i] = level
    gain_db = np.interp(np.arange(n) / hop, np.arange(frames) + 0.5, out)
    return (10.0 ** (gain_db / 20.0)).astype(np.float32)


def _fade(buf: np.ndarray, seconds: float, at_end: bool) -> None:
    n = min(len(buf), int(round(seconds * SR)))
    if n <= 1:
        return
    ramp = np.linspace(0.0, 1.0, n, dtype=np.float32) ** 2
    if at_end:
        buf[-n:] *= ramp[::-1, None]
    else:
        buf[:n] *= ramp[:, None]


def mix(scenario: Scenario, infos: dict[str, AudioInfo], duration: float, out_path: Path | str,
        t_from: float = 0.0) -> dict[str, Any]:
    """Write the mix for [t_from, t_from + duration) as 16-bit stereo WAV. Returns a small report."""
    n = int(round(duration * SR))
    start_sample = int(round(t_from * SR))
    total = start_sample + n
    master = np.zeros((total, 2), np.float32)
    placed: dict[str, np.ndarray] = {}
    report: dict[str, Any] = {"tracks": {}}

    for tr in scenario.audio.tracks:
        info = infos.get(tr.id)
        if info is None:
            continue
        samples = decode(info.path, channels=2)
        if tr.fade_in:
            _fade(samples, tr.fade_in, at_end=False)
        if tr.fade_out:
            _fade(samples, tr.fade_out, at_end=True)
        offset = int(round(tr.start * SR))
        buf = np.zeros((total, 2), np.float32)
        end = min(total, offset + len(samples))
        cut = offset + len(samples) - total
        if end > offset:
            buf[offset:end] = samples[: end - offset]
            if cut > SR // 20:  # the video ends before this track does
                _fade(buf[offset:end], min(AUTO_TAIL_FADE, (end - offset) / SR), at_end=True)
        buf *= db_to_gain(tr.gain_db)
        placed[tr.id] = buf
        report["tracks"][tr.id] = {"cut_seconds": round(max(0, cut) / SR, 3)}

    for tr in scenario.audio.tracks:
        if tr.id not in placed:
            continue
        buf = placed[tr.id]
        if tr.duck and tr.duck.under in placed:
            other = placed[tr.duck.under].mean(axis=1)
            buf = buf * duck_envelope(other, total, tr.duck.amount_db, tr.duck.attack, tr.duck.release)[:, None]
        master += buf

    master = master[start_sample:]
    peak = float(np.abs(master).max()) if len(master) else 0.0
    if peak > 0.98:
        master *= 0.98 / peak
        report["normalized_db"] = round(20 * math.log10(0.98 / peak), 2)
    report["peak_dbfs"] = round(20 * math.log10(max(peak, 1e-9)), 2)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(np.rint(master * 32767.0), -32768, 32767).astype("<i2")
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    report["path"] = str(out_path)
    report["duration"] = round(len(master) / SR, 4)
    return report
