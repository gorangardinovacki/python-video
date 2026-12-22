"""Audio decoding and rhythm analysis (numpy only; ffmpeg does the decoding).

Beat tracking is the classic dynamic-programming tracker (Ellis, 2007): find
the tempo from the autocorrelation of an onset-strength envelope, then pick the
sequence of beats that best trades onset strength against a steady period.
"""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np

from ..core.errors import EnvError, Issue
from ..tools import binary, run

SR = 48000
HOP = 480  # 100 analysis frames per second
N_FFT = 2048
FRAME_RATE = SR / HOP


def decode(path: Path | str, channels: int = 2, sr: int = SR) -> np.ndarray:
    """Decode any audio file to float32 samples, shape (n, channels)."""
    proc = run([binary("ffmpeg"), "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-acodec", "pcm_f32le",
                "-ac", str(channels), "-ar", str(sr), "-"])
    if proc.returncode != 0 or not proc.stdout:
        raise EnvError(Issue(
            "MEDIA_UNREADABLE",
            f"ffmpeg could not decode '{path}': {proc.stderr.decode(errors='replace').strip()[-300:]}",
            hint="Check that the file is valid audio.",
        ))
    data = np.frombuffer(proc.stdout, dtype="<f4")
    return data[: len(data) // channels * channels].reshape(-1, channels).copy()


# ------------------------------------------------------------------- onset envelope


def _band_edges(n_bins: int, n_bands: int = 40) -> np.ndarray:
    lo, hi = 2, n_bins - 1  # skip DC; log-spaced bands
    edges = np.unique(np.round(np.geomspace(lo, hi, n_bands + 1)).astype(int))
    return edges


def onset_envelope(mono: np.ndarray) -> np.ndarray:
    """Spectral-flux onset strength, one value per analysis frame (100 per second)."""
    n = len(mono)
    if n < N_FFT:
        mono = np.pad(mono, (0, N_FFT - n))
        n = N_FFT
    window = np.hanning(N_FFT).astype(np.float32)
    n_frames = 1 + (n - N_FFT) // HOP
    edges = _band_edges(N_FFT // 2 + 1)
    bands = np.empty((n_frames, len(edges) - 1), dtype=np.float32)
    chunk = 2048
    for start in range(0, n_frames, chunk):
        stop = min(n_frames, start + chunk)
        idx = (np.arange(start, stop)[:, None] * HOP) + np.arange(N_FFT)[None, :]
        mag = np.abs(np.fft.rfft(mono[idx] * window, axis=1)).astype(np.float32) / (N_FFT / 4)
        csum = np.concatenate([np.zeros((mag.shape[0], 1), np.float32), np.cumsum(mag, axis=1)], axis=1)
        bands[start:stop] = csum[:, edges[1:]] - csum[:, edges[:-1]]
    comp = np.log1p(200.0 * bands)
    flux = np.maximum(comp[1:] - comp[:-1], 0.0).sum(axis=1)
    env = np.concatenate([[0.0], flux]).astype(np.float32)
    # remove the slow-moving floor so sustained loud passages do not count as onsets
    win = int(FRAME_RATE)  # 1 s
    if len(env) > win:
        kernel = np.ones(win, np.float32) / win
        env = np.maximum(env - np.convolve(env, kernel, mode="same"), 0.0)
    std = float(env.std())
    return env / std if std > 1e-9 else env


def detect_onsets(env: np.ndarray, min_gap: float = 0.07) -> list[float]:
    if len(env) < 5 or env.max() <= 0:
        return []
    w = 3
    padded = np.pad(env, w, mode="edge")
    local_max = np.max(np.stack([padded[i : i + len(env)] for i in range(2 * w + 1)]), axis=0)
    thresh = env.mean() + 0.6 * env.std()
    peaks = np.flatnonzero((env >= local_max) & (env > thresh))
    out: list[float] = []
    for p in peaks:
        t = (p * HOP + N_FFT / 2) / SR
        if not out or t - out[-1] >= min_gap:
            out.append(round(t, 4))
    return out


# ---------------------------------------------------------------------------- tempo


def estimate_tempo(env: np.ndarray, bpm_range: tuple[float, float] = (50.0, 210.0)) -> tuple[float, float]:
    """(bpm, confidence 0..1) from the autocorrelation of the onset envelope."""
    n = len(env)
    if n < int(FRAME_RATE * 3) or env.max() <= 0:
        return 0.0, 0.0
    size = 1 << int(math.ceil(math.log2(2 * n)))
    spec = np.fft.rfft(env - env.mean(), size)
    ac = np.fft.irfft(np.abs(spec) ** 2)[:n]
    if ac[0] <= 0:
        return 0.0, 0.0
    ac = ac / ac[0]
    lag_min = max(2, int(math.floor(60.0 * FRAME_RATE / bpm_range[1])))
    lag_max = min(n - 2, int(math.ceil(60.0 * FRAME_RATE / bpm_range[0])))
    if lag_max <= lag_min:
        return 0.0, 0.0
    lags = np.arange(lag_min, lag_max + 1)
    bpm = 60.0 * FRAME_RATE / lags
    prior = np.exp(-0.5 * (np.log2(bpm / 115.0) / 0.9) ** 2)
    # a real beat period also correlates at twice the lag; this breaks ties towards the true pulse
    double = np.where(2 * lags < n, ac[np.minimum(2 * lags, n - 1)], 0.0)
    score = (ac[lags] + 0.5 * double) * prior
    best = int(np.argmax(score))
    lag = float(lags[best])
    if 0 < best < len(lags) - 1:  # parabolic refinement
        y0, y1, y2 = ac[lags[best] - 1], ac[lags[best]], ac[lags[best] + 1]
        denom = y0 - 2 * y1 + y2
        if abs(denom) > 1e-12:
            lag += float(np.clip(0.5 * (y0 - y2) / denom, -0.5, 0.5))
    return 60.0 * FRAME_RATE / lag, float(np.clip(ac[lags[best]], 0.0, 1.0))


def track_beats(env: np.ndarray, bpm: float, tightness: float = 100.0) -> list[float]:
    if bpm <= 0 or len(env) < 4:
        return []
    period = 60.0 * FRAME_RATE / bpm
    # smooth the envelope a little so near-misses still score
    half = max(1, int(round(period)))
    kernel = np.exp(-0.5 * (np.arange(-half, half + 1) * 32.0 / period) ** 2)
    local = np.convolve(env, kernel, mode="same")
    n = len(local)
    window = np.arange(-int(round(2 * period)), -int(round(period / 2)) + 1)
    txwt = -tightness * (np.log(-window / period) ** 2)
    cum = np.zeros(n)
    back = np.full(n, -1, dtype=np.int64)
    first = True
    floor = 0.01 * local.max()
    for i in range(n):
        prev = i + window
        valid = prev >= 0
        cand = txwt.copy()
        cand[valid] += cum[prev[valid]]
        j = int(np.argmax(cand))
        cum[i] = local[i] + cand[j]
        if first and local[i] < floor:
            back[i] = -1  # still in the lead-in silence
        else:
            back[i] = prev[j]  # negative means "no earlier beat"
            first = False
    # last beat: the best local maximum of the cumulative score near the end
    tail_start = max(0, n - int(round(2 * period)))
    last = tail_start + int(np.argmax(cum[tail_start:]))
    beats = [last]
    while back[beats[-1]] >= 0:
        beats.append(int(back[beats[-1]]))
    beats.reverse()
    # trim leading/trailing beats that sit on silence
    strength = local[beats]
    keep = strength > 0.5 * math.sqrt(float(np.mean(strength**2)))
    if keep.any():
        idx = np.flatnonzero(keep)
        beats = beats[idx[0] : idx[-1] + 1]
    return [round((b * HOP + N_FFT / 2) / SR, 4) for b in beats]


# ------------------------------------------------------------------------- top level


def analyze(path: Path | str, beats: bool = True, onsets: bool = True) -> dict[str, Any]:
    """Duration, tempo, beat times, onset times (seconds from the start of the file)."""
    mono = decode(path, channels=2).mean(axis=1)
    result: dict[str, Any] = {
        "path": str(path),
        "duration": round(len(mono) / SR, 4),
        "sample_rate": SR,
        "peak_dbfs": round(20 * math.log10(max(1e-9, float(np.abs(mono).max()) if len(mono) else 1e-9)), 2),
    }
    if not (beats or onsets) or len(mono) < N_FFT:
        return result
    env = onset_envelope(mono)
    if onsets:
        result["onsets"] = detect_onsets(env)
    if beats:
        bpm, conf = estimate_tempo(env)
        result["tempo"] = round(bpm, 2)
        result["beat_confidence"] = round(conf, 3)
        result["beats"] = track_beats(env, bpm)
        if conf < 0.25:
            result["note"] = ("low beat confidence: this audio has no steady pulse (speech, ambient). "
                              "Prefer 'markers' or 'onset:' expressions.")
    return result
