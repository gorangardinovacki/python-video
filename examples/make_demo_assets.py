"""Generate the demo's input files: paper-cut images, a music loop and a narration.

    python examples/make_demo_assets.py

Everything is procedural, so the example needs no downloaded assets. The
narration uses the Windows speech synthesiser when available (and records real
word timings); elsewhere a soft placeholder track is written instead.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / "demo"
IMG, AUD = OUT / "img", OUT / "audio"
SS = 2  # supersampling for clean edges

PHRASES = [
    "This is collage in depth.", "Flat pictures,", "stacked at different distances.",
    "Move the camera,", "and the layers slide apart.",
    "Things far away,", "and things too close,", "fall out of focus.",
]


def canvas(w: int, h: int) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def finish(im: Image.Image, seed: int, grain: float = 0.05) -> Image.Image:
    """Downsample and add a paper-like texture to the opaque parts."""
    im = im.resize((im.width // SS, im.height // SS), Image.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    rng = np.random.default_rng(seed)
    fine = rng.standard_normal(arr.shape[:2]).astype(np.float32)
    coarse = np.asarray(Image.fromarray((rng.random((arr.shape[0] // 24 + 2, arr.shape[1] // 24 + 2)) * 255)
                                        .astype(np.uint8)).resize(im.size, Image.BICUBIC), dtype=np.float32) / 255 - 0.5
    tex = 1.0 + grain * fine + 0.10 * coarse
    arr[..., :3] = np.clip(arr[..., :3] * tex[..., None], 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def P(*xy: float) -> list[tuple[float, float]]:
    return [(x * SS, y * SS) for x, y in zip(xy[0::2], xy[1::2])]


def sky() -> None:
    w = h = 2400
    y = np.linspace(0, 1, h)[:, None]
    stops = [(0.0, (38, 70, 120)), (0.45, (96, 140, 170)), (0.72, (242, 178, 121)), (1.0, (247, 217, 168))]
    rgb = np.zeros((h, 1, 3), np.float32)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        t = np.clip((y - p0) / (p1 - p0), 0, 1)
        seg = (y >= p0) & (y <= p1)
        rgb = np.where(seg[..., None], np.array(c0) + (np.array(c1) - np.array(c0)) * t[..., None], rgb)
    arr = np.repeat(rgb, w, axis=1)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.hypot(xx - 1500, yy - 1500)
    glow = np.exp(-(d / 520) ** 2)[..., None]
    arr = arr + glow * np.array([70, 55, 20])
    arr = np.where((d < 230)[..., None], np.array([255, 243, 200]), arr)
    rng = np.random.default_rng(1)
    arr = arr * (1 + 0.035 * rng.standard_normal((h, w, 1)))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(IMG / "sky.jpg", quality=92)


def hills() -> None:
    w, h = 3200, 1000
    im, d = canvas(w, h)
    xs = np.linspace(0, w, 200)
    for base, amp, color, seed in ((430, 190, (91, 124, 153, 255), 3), (640, 150, (62, 107, 92, 255), 4)):
        rng = np.random.default_rng(seed)
        ph = rng.uniform(0, 6.28, 3)
        ys = base + amp * (0.6 * np.sin(xs / 520 + ph[0]) + 0.3 * np.sin(xs / 210 + ph[1]) + 0.1 * np.sin(xs / 90 + ph[2]))
        pts = [(x * SS, y * SS) for x, y in zip(xs, ys)] + [(w * SS, h * SS), (0, h * SS)]
        d.polygon(pts, fill=color)
    finish(im, 5).save(IMG / "hills.png")


def city() -> None:
    w, h = 3000, 1400
    im, d = canvas(w, h)
    rng = np.random.default_rng(11)
    palette = [(200, 85, 61), (242, 143, 59), (88, 139, 139), (45, 48, 71), (255, 213, 194), (147, 183, 190)]
    x = -40
    while x < w:
        bw = int(rng.integers(150, 330))
        bh = int(rng.integers(380, 1250))
        col = palette[int(rng.integers(len(palette)))]
        top = h - bh
        d.rectangle(P(x, top, x + bw, h), fill=col + (255,))
        if rng.random() < 0.35:  # pitched roof
            d.polygon(P(x - 10, top, x + bw / 2, top - bw * 0.35, x + bw + 10, top), fill=tuple(int(c * 0.75) for c in col) + (255,))
        elif rng.random() < 0.3:  # antenna
            d.rectangle(P(x + bw * 0.45, top - 130, x + bw * 0.45 + 8, top), fill=(45, 48, 71, 255))
        light = sum(col) > 420
        win = (45, 48, 71, 255) if light else (255, 229, 160, 255)
        cols, gap = max(2, bw // 70), 26
        ww = (bw - gap * (cols + 1)) / cols
        for r in range((bh - 60) // 96):
            for c in range(cols):
                if rng.random() < 0.82:
                    wx, wy = x + gap + c * (ww + gap), top + 44 + r * 96
                    d.rectangle(P(wx, wy, wx + ww, wy + 54), fill=win)
        x += bw + int(rng.integers(-20, 26))
    finish(im, 12).save(IMG / "city.png")


def balloon() -> None:
    w, h = 900, 1300
    im, d = canvas(w, h)
    cx, cy, rx, ry = 450, 470, 380, 440
    stripes = [(228, 87, 46), (243, 167, 18), (247, 243, 234)]
    for i, f in enumerate((1.0, 0.78, 0.55, 0.32, 0.12)):
        d.ellipse(P(cx - rx * f, cy - ry, cx + rx * f, cy + ry), fill=stripes[i % 3] + (255,))
    d.polygon(P(cx - 150, cy + ry - 70, cx + 150, cy + ry - 70, cx + 70, cy + ry + 60, cx - 70, cy + ry + 60),
              fill=(150, 60, 35, 255))
    for dx in (-66, 66):
        d.line(P(cx + dx, cy + ry + 60, cx + dx * 0.9, 1110), fill=(60, 45, 35, 255), width=5 * SS)
    d.rounded_rectangle(P(cx - 90, 1105, cx + 90, 1250), radius=14 * SS, fill=(107, 66, 38, 255))
    for yy in (1140, 1180, 1220):
        d.line(P(cx - 90, yy, cx + 90, yy), fill=(84, 50, 28, 255), width=4 * SS)
    finish(im, 21).save(IMG / "balloon.png")


def cloud(name: str, seed: int) -> None:
    w, h = 1400, 620
    im, d = canvas(w, h)
    rng = np.random.default_rng(seed)
    blobs = [(250 + i * 150 + rng.integers(-30, 30), 330 + rng.integers(-70, 50), rng.integers(120, 200)) for i in range(7)]
    for off, col in ((28, (214, 224, 234, 255)), (0, (251, 250, 245, 255))):
        for bx, by, br in blobs:
            d.ellipse(P(bx - br, by - br + off, bx + br, by + br + off), fill=col)
        d.rounded_rectangle(P(150, 360 + off, 1250, 500 + off), radius=70 * SS, fill=col)
    finish(im, seed + 1, grain=0.03).save(IMG / f"{name}.png")


def leaves() -> None:
    w = h = 2000
    im, d = canvas(w, h)
    rng = np.random.default_rng(31)
    greens = [(31, 75, 58), (44, 110, 73), (24, 64, 52), (60, 130, 80)]
    for i in range(11):
        ang = math.radians(-8 - i * 8.5 + rng.uniform(-4, 4))
        length = rng.uniform(1100, 1750)
        width = length * rng.uniform(0.13, 0.19)
        ox, oy = rng.uniform(-60, 160), h - rng.uniform(-60, 160)
        us = np.linspace(0, 1, 40)
        half = width * np.sin(np.pi * us) ** 0.75
        upper = [(u * length, -hw) for u, hw in zip(us, half)]
        lower = [(u * length, hw) for u, hw in zip(us[::-1], half[::-1])]
        ca, sa = math.cos(ang), math.sin(ang)
        pts = [((ox + x * ca - y * sa) * SS, (oy + x * sa + y * ca) * SS) for x, y in upper + lower]
        col = greens[i % len(greens)]
        d.polygon(pts, fill=col + (255,))
        d.line([(ox * SS, oy * SS), ((ox + length * 0.93 * ca) * SS, (oy + length * 0.93 * sa) * SS)],
               fill=tuple(min(255, c + 45) for c in col) + (255,), width=7 * SS)
    finish(im, 32).save(IMG / "leaves.png")


def photo() -> None:
    w, h = 1000, 1250
    im = Image.new("RGB", (w * SS, h * SS), (217, 197, 160))
    d = ImageDraw.Draw(im)
    for yy in range(0, h, 34):  # halftone dots
        for xx in range((yy // 34 % 2) * 17, w, 34):
            r = 3 + 7 * (yy / h)
            d.ellipse(P(xx - r, yy - r, xx + r, yy + r), fill=(198, 172, 128))
    d.ellipse(P(250, 150, 750, 650), fill=(228, 87, 46))
    d.ellipse(P(330, 300, 670, 660), fill=(59, 59, 88))
    d.ellipse(P(120, 700, 880, 1700), fill=(59, 59, 88))
    d.rectangle(P(450, 610, 550, 760), fill=(59, 59, 88))
    im = im.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    arr = np.asarray(im, dtype=np.float32) * (1 + 0.05 * np.random.default_rng(41).standard_normal((h, w, 1)))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(IMG / "photo.jpg", quality=92)


# ---------------------------------------------------------------------------- audio

SR = 48000


def write_wav(path: Path, data: np.ndarray, sr: int = SR) -> None:
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    pcm = np.clip(np.rint(data * 32767), -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def music(seconds: float = 32.0, bpm: float = 100.0) -> None:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    beat = 60.0 / bpm
    rng = np.random.default_rng(7)
    out = np.zeros(n, np.float32)

    def add(at: float, sig: np.ndarray, gain: float) -> None:
        i = int(at * SR)
        if i < n:
            m = min(len(sig), n - i)
            out[i : i + m] += sig[:m] * gain

    kt = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 * kt + 30 * (1 - np.exp(-kt * 28)))) * np.exp(-kt * 11)
    st = np.arange(int(0.18 * SR)) / SR
    snare = (rng.standard_normal(len(st)) * np.exp(-st * 28) * 0.7 + np.sin(2 * np.pi * 190 * st) * np.exp(-st * 32) * 0.5)
    ht = np.arange(int(0.05 * SR)) / SR
    hat = np.diff(rng.standard_normal(len(ht) + 1)) * np.exp(-ht * 90)
    roots = [110.0, 87.31, 130.81, 98.0]  # A, F, C, G
    thirds = [1.189, 1.26, 1.26, 1.26]  # minor, major, major, major
    n_beats = int(seconds / beat)
    for b in range(n_beats):
        at = 0.25 + b * beat
        add(at, kick, 0.9)
        if b % 2 == 1:
            add(at, snare, 0.33)
        add(at + beat / 2, hat, 0.16)
        add(at, hat, 0.09)
        root = roots[(b // 4) % 4]
        bt = np.arange(int(beat * 0.9 * SR)) / SR
        bass = np.sin(2 * np.pi * root / 2 * bt) * np.exp(-bt * 3.5) * (1 - np.exp(-bt * 200))
        add(at, bass, 0.36)
    for bar in range(n_beats // 4 + 1):  # soft pad chords, one per bar
        at = 0.25 + bar * 4 * beat
        ct = np.arange(int(4 * beat * SR)) / SR
        env = (1 - np.exp(-ct * 6)) * np.exp(-ct * 0.5)
        root = roots[bar % 4] * 2
        chord = sum(np.sin(2 * np.pi * root * r * ct + i) for i, r in enumerate((1.0, thirds[bar % 4], 1.498, 2.0)))
        add(at, (chord * env).astype(np.float32), 0.045)
    out *= 0.8 / np.abs(out).max()
    fade = int(1.5 * SR)
    out[-fade:] *= np.linspace(1, 0, fade) ** 2
    write_wav(AUD / "music.wav", out)


def _speak_phrases(tmp: Path) -> list[tuple[np.ndarray, int]] | None:
    """Synthesise each phrase to its own WAV with the Windows speech engine. None if unavailable."""
    if sys.platform != "win32":
        return None
    script = tmp / "speak.ps1"
    script.write_text(r"""
param([string]$Dir, [string]$Phrases)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$i = 0
foreach ($p in (Get-Content -Raw -Encoding UTF8 $Phrases | ConvertFrom-Json)) {
    $s.SetOutputToWaveFile((Join-Path $Dir ("p{0:d2}.wav" -f $i)))
    $s.Speak([string]$p)
    $i++
}
$s.SetOutputToNull()
$s.Dispose()
""", encoding="utf-8")
    (tmp / "phrases.json").write_text(json.dumps(PHRASES), encoding="utf-8")
    try:
        proc = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script),
                               "-Dir", str(tmp), "-Phrases", str(tmp / "phrases.json")],
                              capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"speech synthesis unavailable: {e}", file=sys.stderr)
        return None
    files = sorted(tmp.glob("p*.wav"))
    if proc.returncode != 0 or len(files) != len(PHRASES):
        print("speech synthesis failed:", (proc.stderr or proc.stdout).strip()[-400:], file=sys.stderr)
        return None
    out = []
    for f in files:
        with wave.open(str(f)) as wf:
            sr, ch = wf.getframerate(), wf.getnchannels()
            x = np.frombuffer(wf.readframes(wf.getnframes()), "<i2").astype(np.float32) / 32768
        x = x.reshape(-1, ch).mean(axis=1)
        loud = np.flatnonzero(np.abs(x) > 0.015)  # trim the engine's leading/trailing silence
        if len(loud):
            x = x[max(0, loud[0] - sr // 100) : loud[-1] + sr // 20]
        out.append((x, sr))
    return out


def voice() -> str:
    """Narration + word timings. Phrase starts are exact; words inside a phrase are spread by length."""
    wav, words_json = AUD / "voice.wav", AUD / "voice.words.json"
    with tempfile.TemporaryDirectory() as tmp:
        clips = _speak_phrases(Path(tmp))
    how = "Windows speech synthesiser"
    if clips is None:  # placeholder: a soft hum per phrase so the example still runs anywhere
        how = "placeholder tones (no speech synthesiser on this platform)"
        rng = np.random.default_rng(5)
        clips = []
        for ph in PHRASES:
            dur = 0.25 + 0.065 * len(ph)
            tt = np.arange(int(dur * SR)) / SR
            f0 = 150 + rng.uniform(-25, 35)
            sig = (np.sin(2 * np.pi * f0 * tt) + 0.4 * np.sin(4 * np.pi * f0 * tt)) * np.sin(np.pi * tt / dur) ** 0.5 * 0.2
            clips.append((sig.astype(np.float32), SR))
    sr = clips[0][1]
    t, parts, words = 0.3, [], []
    for ph, (x, _) in zip(PHRASES, clips):
        dur = len(x) / sr
        toks = ph.split()
        weights = np.array([len(tok.strip(".,")) + 2 for tok in toks], dtype=np.float64)
        edges = np.concatenate([[0.0], np.cumsum(weights) / weights.sum()]) * dur
        for tok, a, b in zip(toks, edges[:-1], edges[1:]):
            words.append({"word": tok.strip(".,"), "start": round(t + a, 3), "end": round(t + b, 3)})
        parts.append((t, x))
        t += dur + (0.45 if ph.endswith(".") else 0.12)
    out = np.zeros(int((t + 0.2) * sr), np.float32)
    for at, x in parts:
        i = int(at * sr)
        out[i : i + len(x)] += x
    out *= 0.85 / max(1e-6, float(np.abs(out).max()))
    write_wav(wav, out, sr)
    words_json.write_text(json.dumps(words, indent=1), encoding="utf-8")
    return f"{how}, {len(words)} word timings"


def main() -> None:
    IMG.mkdir(parents=True, exist_ok=True)
    AUD.mkdir(parents=True, exist_ok=True)
    for fn in (sky, hills, city, balloon, leaves, photo):
        fn()
    cloud("cloud1", 51)
    cloud("cloud2", 61)
    music()
    how = voice()
    print(f"wrote {len(list(IMG.iterdir()))} images to {IMG}")
    print(f"wrote music.wav and voice.wav ({how}) to {AUD}")


if __name__ == "__main__":
    main()
